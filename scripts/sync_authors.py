"""Explicit maintenance sync; application search never calls Wikidata."""
import json
from pathlib import Path

import httpx

DATA_FILE=Path(__file__).parents[1]/"backend/modules/styles/authors.json"
ENDPOINT="https://query.wikidata.org/sparql"

def fetch_aliases(qids:list[str])->dict[str,set[str]]:
    values=" ".join(f"wd:{qid}" for qid in qids)
    query=f"""SELECT ?item ?itemLabel ?alias WHERE {{ VALUES ?item {{ {values} }} OPTIONAL {{ ?item skos:altLabel ?alias FILTER(LANG(?alias) IN (\"zh\",\"zh-cn\",\"zh-hans\",\"zh-hant\")) }} SERVICE wikibase:label {{ bd:serviceParam wikibase:language \"zh,en\". }} }}"""
    response=httpx.get(ENDPOINT,params={"query":query,"format":"json"},headers={"User-Agent":"style-writer-author-index/1.0"},timeout=25)
    response.raise_for_status();result:dict[str,set[str]]={}
    for binding in response.json()["results"]["bindings"]:
        qid=binding["item"]["value"].rsplit("/",1)[-1];result.setdefault(qid,set())
        for field in ("itemLabel","alias"):
            value=binding.get(field,{}).get("value")
            if value:result[qid].add(value)
    return result

def main()->None:
    rows=json.loads(DATA_FILE.read_text(encoding="utf-8"));qids=[row["wikidata_id"] for row in rows if row.get("wikidata_id")]
    try:
        remote={}
        for offset in range(0,len(qids),25):remote.update(fetch_aliases(qids[offset:offset+25]))
    except (httpx.HTTPError,KeyError,ValueError) as exc:
        raise SystemExit(f"Wikidata 同步失败；本地索引未修改：{exc}") from exc
    changed=0
    for row in rows:
        additions=remote.get(row.get("wikidata_id"),set())-{row["name"]}-set(row.get("aliases",[]))
        if additions:row["aliases"]=sorted(set(row.get("aliases",[]))|additions);changed+=1
    temporary=DATA_FILE.with_suffix(".json.tmp");temporary.write_text(json.dumps(rows,ensure_ascii=False,indent=2)+"\n",encoding="utf-8");temporary.replace(DATA_FILE)
    print(f"已核对 {len(qids)} 个 Wikidata 标识，更新 {changed} 位作者；运行时搜索仍只读本地索引")

if __name__=="__main__":main()
