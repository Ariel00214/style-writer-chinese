import{useState}from'react';
import{useLiveQuery}from'dexie-react-hooks';
import{db}from'../storage/db';
import type{SavedVersion}from'../types';
export function HistoryPanel({onOpen}:{onOpen:(v:SavedVersion)=>void}){
  const items=useLiveQuery(()=>db.versions.orderBy('updatedAt').reverse().toArray(),[])??[];
  const[editing,setEditing]=useState<string>();
  const[title,setTitle]=useState('');
  function begin(v:SavedVersion){setEditing(v.id);setTitle(v.title)}
  async function finish(v:SavedVersion){const next=title.trim();await db.versions.update(v.id,{title:next,updatedAt:Date.now()});const work=await db.works.get(v.workId);if(work)await db.works.update(v.workId,{title:next,updatedAt:Date.now()});setEditing(undefined)}
  async function remove(v:SavedVersion){if(confirm('删除这条收藏？'))await db.versions.delete(v.id)}
  return <main className="library"><h1>收藏</h1>{items.length===0?<div className="empty">还没有收藏的作品。</div>:<div className="history-grid">{items.map(v=><article className="collection-card" key={v.id}>{editing===v.id?<div className="rename-row"><input autoFocus value={title} maxLength={80} aria-label="收藏名称" placeholder="未命名作品" onChange={e=>setTitle(e.target.value)} onKeyDown={e=>{if(e.key==='Enter')void finish(v);if(e.key==='Escape')setEditing(undefined)}}/><button onClick={()=>void finish(v)}>确定</button><button onClick={()=>setEditing(undefined)}>取消</button></div>:<strong>{v.title||'未命名作品'}</strong>}<span>{v.styleSnapshot.name} · {v.strength}</span><p>{v.result.slice(0,110)}</p><time>{new Date(v.updatedAt).toLocaleString()}</time><div className="collection-actions"><button onClick={()=>onOpen(v)}>打开</button><button onClick={()=>begin(v)}>重命名</button><button className="danger" onClick={()=>void remove(v)}>删除</button></div></article>)}</div>}</main>
}

