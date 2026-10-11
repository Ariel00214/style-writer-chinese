import json
import os
import re
import threading
import uuid
from collections import Counter
from pathlib import Path

from backend.config.settings import settings
from backend.schemas.style import StyleProfile
from .catalog import AuthorRecord, authors_by_id, load_authors
from .seed import CORE, SYSTEM_STYLES

_cache_lock = threading.RLock()
FEATURED_AUTHOR_IDS = (
    "luxun", "zhangailing", "wangzengqi", "laoshe", "wangxiaobo",
    "yuhua", "shitiesheng", "moyan", "chiyzijian", "sutong",
)

def _cache_path() -> Path:
    return Path(os.getenv("STYLE_CACHE_PATH", str(settings.style_cache_path)))

def _read_cache() -> dict[str, StyleProfile]:
    path = _cache_path()
    if not path.exists(): return {}
    try:
        rows = json.loads(path.read_text(encoding="utf-8"))
        return {row["style_id"]: StyleProfile.model_validate(row) for row in rows}
    except (OSError, ValueError, KeyError):
        return {}

def _write_cache(profiles: dict[str, StyleProfile]) -> None:
    path = _cache_path();path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps([p.model_dump(mode="json") for p in profiles.values()], ensure_ascii=False, indent=2), encoding="utf-8")
    temporary.replace(path)

def profile_count() -> int:
    with _cache_lock:return len(_read_cache())

def _match_score(author: AuthorRecord, query: str) -> int:
    terms=tuple(term.casefold() for term in author.search_terms);q=query.casefold()
    if any(q==term for term in terms):return 0
    if any(term.startswith(q) for term in terms):return 1
    if any(q in term for term in terms):return 2
    return 99

def search(q: str):
    query=q.strip();cached=set(_read_cache())
    if query:
        ranked=sorted(load_authors(),key=lambda a:(_match_score(a,query),a.name));limit=20
    else:
        by_id=authors_by_id();ranked=[by_id[author_id] for author_id in FEATURED_AUTHOR_IDS];limit=len(FEATURED_AUTHOR_IDS)
    results=[]
    for author in ranked:
        score=_match_score(author,query) if query else 0
        if query and score==99:continue
        style_id=f"author:{author.id}"
        results.append({"style_id":style_id,"author_id":author.id,"name":author.name,"source_type":"author","profile_version":1,"aliases":list(author.aliases),"available":True,"profile_status":"cached" if style_id in cached else "generatable"})
        if len(results)==limit:break
    return results

def get_author(author_id: str) -> AuthorRecord | None:
    return authors_by_id().get(author_id)

def get_profile(style_id: str, create: bool = True) -> StyleProfile | None:
    with _cache_lock:
        cached=_read_cache()
        if style_id in cached:return cached[style_id]
        if not create:return None
        blueprint=SYSTEM_STYLES.get(style_id)
        if blueprint is None:return None
        cached[style_id]=blueprint;_write_cache(cached);return blueprint

def extract(text:str):
    short=len(text)<120;sentences=[x for x in re.split(r'[。！？\n]+',text) if x.strip()];avg=sum(map(len,sentences))/max(1,len(sentences));punct=Counter(re.findall(r'[，、；：——…]',text));core={k:None for k in CORE};core['sentence_structure']='以长句舒展推进' if avg>30 else '以短句和中短句清晰推进';core['rhythm']='逗号形成连续节拍' if punct['，']>len(sentences) else '停顿清楚，节奏简洁';core['vocabulary']='保留样本中可确认的常用词域';traits=[core['sentence_structure'],core['rhythm'],'只沿用表达机制，不带入范文人物、地点、数字、事件或观点'];return StyleProfile(style_id='personal:'+uuid.uuid4().hex,name='提取文风',source_type='extracted',core8=core,signature_traits=traits,source_metadata={'sample_length':len(text),'partial':short,'raw_text_stored':False})
