import re

from backend.schemas.style import StyleProfile


_SPLIT = re.compile(r"([^。！？!?；;]+[。！？!?；;]?)")


def _sentences(text: str) -> list[str]:
    return [part.strip() for part in _SPLIT.findall(text) if part.strip()]


def _shorten(sentence: str) -> str:
    sentence = re.sub(r"，(?:但是|然而|可是)", "。可是", sentence)
    sentence = re.sub(r"，(?:因此|所以)", "。因此", sentence)
    return sentence


def _flow(sentence: str) -> str:
    return re.sub(r"。(?=\S)", "；", sentence)


def rewrite_locally(source: str, style: StyleProfile, strength: str) -> str:
    """Produce a conservative, deterministic style transfer without external services.

    It only changes syntax, connective words and punctuation. Protected facts remain in
    place and no author quotation or new event is introduced.
    """
    traits = " ".join(str(value) for value in [*style.core8.values(), *style.signature_traits] if value)
    parts = _sentences(source)
    if not parts:
        return source

    short = any(word in traits for word in ("短句", "极短句", "利落", "停顿", "断开"))
    conversational = any(word in traits for word in ("口语", "闲谈", "散谈", "说书", "坦率"))
    reflective = any(word in traits for word in ("思辨", "议论", "判断", "追问", "智性"))
    scenic = any(word in traits for word in ("景物", "物象", "感官", "细节", "草木", "光色"))

    replacements = [
        (r"我们可以看到", "细看便会发现" if reflective else "细看就知道"),
        (r"我认为", "在我看来" if conversational else "依我看"),
        (r"非常", "格外" if scenic else "很"),
        (r"但是", "可是" if conversational else "然而"),
        (r"所以", "因而" if reflective else "于是"),
        (r"然后", "随后"),
        (r"进行了", "做了" if conversational else "完成了"),
    ]
    result = source
    for pattern, replacement in replacements:
        result = re.sub(pattern, replacement, result)

    transformed = _sentences(result)
    if short:
        transformed = [_shorten(item) for item in transformed]
    elif scenic or reflective:
        transformed = [_flow(item) for item in transformed]

    separator = "\n" if strength == "高度" and len(transformed) > 1 else ""
    result = separator.join(transformed)

    # Very short/plain inputs may contain none of the safe lexical patterns above.
    # A punctuation-level cadence change guarantees an observable transfer without
    # inventing a fact. The validator still checks the output afterwards.
    if re.sub(r"\s+", "", result) == re.sub(r"\s+", "", source):
        if "，" in result:
            result = result.replace("，", "——", 1) if short else result.replace("，", "；", 1)
        elif result.endswith("。"):
            result = result[:-1] + "……"
        else:
            result = result + ("。" if short else "……")
    return result.strip()
