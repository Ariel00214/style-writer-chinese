import{useState}from'react';
import{useLiveQuery}from'dexie-react-hooks';
import{db}from'../storage/db';
import type{StyleProfile}from'../types';

export function MyStyles({onUse}:{onUse:(s:StyleProfile)=>void}){
  const items=useLiveQuery(()=>db.myStyles.toArray(),[])??[];
  const[editing,setEditing]=useState<string>();
  const[name,setName]=useState('');
  function begin(s:StyleProfile){setEditing(s.style_id);setName(s.name)}
  async function finish(s:StyleProfile){const next=name.trim();if(!next)return;await db.myStyles.put({...s,name:next,updated_at:new Date().toISOString()});setEditing(undefined)}
  return <main className="library"><h1>我的文风</h1>{items.length===0?<div className="empty">还没有个人文风。你可以从范文提取。</div>:<div className="history-grid">{items.map(s=><article key={s.style_id}>{editing===s.style_id?<div className="rename-row"><input autoFocus value={name} maxLength={40} aria-label="文风名称" onChange={e=>setName(e.target.value)} onKeyDown={e=>{if(e.key==='Enter')void finish(s);if(e.key==='Escape')setEditing(undefined)}}/><button onClick={()=>void finish(s)}>确定</button><button onClick={()=>setEditing(undefined)}>取消</button></div>:<strong>{s.name}</strong>}<span>{s.source_type==='author'?'收藏文风':'个人文风'}</span><div className="row"><button onClick={()=>onUse(s)}>使用</button><button onClick={()=>begin(s)}>重命名</button><button className="danger" onClick={()=>confirm('删除这个文风？')&&db.myStyles.delete(s.style_id)}>删除</button></div></article>)}</div>}</main>
}

