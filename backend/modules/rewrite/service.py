import difflib
import json
import re
from dataclasses import dataclass

import httpx

from backend.config.settings import settings
from backend.schemas.style import StyleProfile
from .instructions import parse_instruction
from .local_engine import rewrite_locally
from .protection import protect, restore


class RewriteError(RuntimeError):
    """A user-visible generation failure. The source text is never a fallback."""


@dataclass
class CheckResult:
    valid: bool
    ineffective: bool
    reasons: list[str]


STRENGTH_RULES = {
    "轻度": "保留较多原有表达，但必须有可辨识的风格变化；主要调整措辞、句式和节奏。",
    "中度": "明显重组语言与叙述方式，可调整段落结构、修辞和语言密度，同时完整保留核心内容。",
    "高度": "充分体现风格档案的表达机制，可大幅重组句式与段落，但不得增加事实或扭曲原意。",
    "强度": "充分体现风格档案的表达机制，可大幅重组句式与段落，但不得增加事实或扭曲原意。",
}


def _profile_text(style: StyleProfile) -> str:
    core = "\n".join(f"- {key}: {value}" for key, value in style.core8.items() if value)
    traits = "\n".join(f"- {trait}" for trait in style.signature_traits)
    return f"目标风格：{style.name}\n核心维度：\n{core}\n标志性表达机制：\n{traits}"


def build_prompt(source: str, style: StyleProfile, strength: str, instruction: str, repair: str = "") -> list[dict[str, str]]:
    parsed = parse_instruction(instruction)
    system = """你是中文文风迁移编辑。只迁移表达方式，不模仿或复现作家的名句、惯用口号和可识别片段。
必须保留：事实、人物、事件、时间、数字、核心观点和情感意图。
原文中的直接引语、引号内引用、Markdown 引用块和代码均为不可编辑内容；它们已被保护占位符替代。必须原样保留所有保护占位符，不得改写、移动、拆分或删除。
允许改变：措辞、句式、段落结构、叙述节奏、修辞方式、语言密度和语气。
文风迁移必须依据所给 Style Profile 的表达机制进行整体改写，不能只替换近义词。
执行优先级：第一，事实与引用原样保留；第二，全文必须顺畅、自然、易读，不得为了模仿文风制造生硬倒装、病句、重复或突兀断裂；第三，用户附加要求是最高的修改方向；第四，目标作家文风与迁移强度。用户明确要求的语气、篇幅、结构、增删倾向或修改范围必须在结果中可辨识地落实。
不要添加解释、标题、评价或原文没有的信息。直接输出完整改写文本。"""
    user = f"""{_profile_text(style)}

迁移强度：{strength}
强度要求：{STRENGTH_RULES[strength]}
【最高优先级用户修改方向】
{instruction or '无；按目标作家文风整体改写'}
若此处不是“无”，最终文本必须明显体现该要求，不能仅保持原稿或只改标点。
解析后的要求：{json.dumps(parsed, ensure_ascii=False)}
{repair}

【原文开始】
{source}
【原文结束】"""
    return [{"role": "system", "content": system}, {"role": "user", "content": user}]


async def _call_model(messages: list[dict[str, str]]) -> str:
    if not settings.active_api_key:
        raise RewriteError("AI 服务未配置：请设置 MODELSCOPE_API_KEY 或 LLM_API_KEY 后再生成")
    url = settings.active_base_url.rstrip("/") + "/chat/completions"
    headers = {"Authorization": f"Bearer {settings.active_api_key}", "Content-Type": "application/json"}
    payload = {"model": settings.active_model, "messages": messages}
    try:
        async with httpx.AsyncClient(timeout=httpx.Timeout(settings.llm_timeout_seconds)) as client:
            response = await client.post(url, headers=headers, json=payload)
    except httpx.TimeoutException as exc:
        raise RewriteError("AI 服务响应超时，请稍后重试") from exc
    except httpx.HTTPError as exc:
        raise RewriteError("无法连接 AI 服务，请检查网络或服务地址") from exc
    if response.status_code in (401, 403):
        raise RewriteError("AI 服务认证失败，请检查 API Key")
    if response.status_code == 429:
        try:
            code = response.json().get("error", {}).get("code", "")
        except ValueError:
            code = ""
        if code in {"insufficient_quota", "credit_balance_exhausted"}:
            raise RewriteError("OpenAI API 余额不足，请先在 Platform Billing 页面充值后再生成")
        raise RewriteError("AI 服务请求过于频繁，请稍后重试")
    if response.status_code >= 400:
        raise RewriteError(f"AI 服务调用失败（HTTP {response.status_code}）：{response.text[:300]}")
    try:
        content = response.json()["choices"][0]["message"]["content"]
    except (ValueError, KeyError, IndexError, TypeError) as exc:
        raise RewriteError("AI 服务返回了无法解析的响应") from exc
    if isinstance(content, list):
        content = "".join(part.get("text", "") for part in content if isinstance(part, dict))
    result = str(content or "").strip()
    if not result:
        raise RewriteError("AI 服务返回空内容，未更新生成稿")
    return result


def _protected_values(text: str) -> list[str]:
    _, values = protect(text)
    return values


def hard_check(source: str, result: str, strength: str) -> CheckResult:
    reasons: list[str] = []
    if not result.strip():
        reasons.append("结果为空")
    missing = [value for value in _protected_values(source) if value not in result]
    if missing:
        reasons.append("遗漏受保护的数字、链接或专有内容：" + "、".join(missing[:8]))
    ratio = len(result.strip()) / max(1, len(source.strip()))
    if ratio < 0.45 or ratio > 2.2:
        reasons.append("篇幅变化过大，存在内容遗漏或无依据扩写风险")
    if re.search(r'[。！？!?，,；;：:]{2,}',result):
        reasons.append("存在连续异常标点，影响顺畅阅读")
    clauses=[part.strip() for part in re.split(r'[。！？!?；;\n]',result) if part.strip()]
    if any(len(part)>180 for part in clauses):
        reasons.append("存在超过 180 字且缺少有效停顿的长句，影响易读性")
    if re.search(r'(.{4,20})\1{2,}',result):
        reasons.append("存在明显的连续重复表达")
    similarity = difflib.SequenceMatcher(None, re.sub(r"\s+", "", source), re.sub(r"\s+", "", result)).ratio()
    thresholds = {"轻度": 0.96, "中度": 0.90, "高度": 0.78, "强度": 0.78}
    return CheckResult(not reasons, similarity >= thresholds[strength], reasons)


def _too_similar(left: str, right: str, threshold: float = 0.985) -> bool:
    if not right.strip():return False
    return difflib.SequenceMatcher(None,re.sub(r"\s+","",left),re.sub(r"\s+","",right)).ratio()>=threshold


async def rewrite_with_model(source: str, style: StyleProfile, strength: str, instruction: str, previous_result: str = "") -> tuple[str, list[str]]:
    if not settings.active_api_key:
        local = rewrite_locally(source, style, strength)
        return local, ["当前使用本地文风引擎；配置 LLM_API_KEY 可获得更深度的语义改写"]
    safe_source, kept = protect(source)
    first = restore(await _call_model(build_prompt(safe_source, style, strength, instruction)), kept)
    check = hard_check(source, first, strength)
    unchanged_from_previous=_too_similar(first,previous_result)
    if check.valid and not check.ineffective and not unchanged_from_previous:
        return first, []
    issue = "；".join(check.reasons) if check.reasons else ("调整后的结果与调整前文本几乎相同，用户要求和新文风未落实" if unchanged_from_previous else "改写与原文过于相似，未形成可辨识的风格迁移")
    repair = f"\n上一次结果未通过检查：{issue}。请在原样保留全部引用与事实的前提下，以顺畅、自然、易读为强制质量标准，严格落实用户修改方向，并重新组织措辞、句式、节奏或段落；不要只改标点，也不要通过增删事实来制造差异。"
    repaired = restore(await _call_model(build_prompt(safe_source, style, strength, instruction, repair)), kept)
    final_check = hard_check(source, repaired, strength)
    if not final_check.valid:
        raise RewriteError("生成结果未通过事实完整性检查："+"；".join(final_check.reasons))
    if final_check.ineffective:
        raise RewriteError("生成结果与原文过于相似，文风迁移未生效")
    if _too_similar(repaired,previous_result):
        raise RewriteError("调整未生效：新结果与调整前文本过于相似，请换一个更明确的修改方向后重试")
    return repaired, ["首次结果未通过检查，已自动完成一次针对性修复"]


def quality_warnings(source: str, result: str) -> list[str]:
    missing = [value for value in _protected_values(source) if value not in result]
    return [f"质量检查：内容 {'、'.join(missing)} 未保留"] if missing else []
