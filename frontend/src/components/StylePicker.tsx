import{useEffect,useRef,useState}from'react';
import{Search,SlidersHorizontal,X}from'lucide-react';
import{api}from'../api/client';
import{db}from'../storage/db';
import type{StyleSummary}from'../types';

type Props={open:boolean;onClose:()=>void;onPick:(s:StyleSummary)=>void;onExtract:()=>void;adjustMode?:boolean;initialStyle?:StyleSummary;initialInstruction?:string;onApply?:(style:StyleSummary,instruction:string)=>void};

export function StylePicker({open,onClose,onPick,onExtract,adjustMode=false,initialStyle,initialInstruction='',onApply}:Props){
  const[q,setQ]=useState('');const[items,setItems]=useState<StyleSummary[]>([]);const[personal,setPersonal]=useState<StyleSummary[]>([]);const[selected,setSelected]=useState<StyleSummary|undefined>(initialStyle);const[instruction,setInstruction]=useState(initialInstruction);const serial=useRef(0);
  useEffect(()=>{if(open){setSelected(initialStyle);setInstruction(initialInstruction);setQ('')}},[open,initialStyle,initialInstruction]);
  useEffect(()=>{if(!open)return;db.myStyles.toArray().then(setPersonal);const id=++serial.current;const c=new AbortController();const t=setTimeout(()=>api.authors(q,c.signal).then(x=>{if(id===serial.current)setItems(x)}).catch(e=>{if(e.name!=='AbortError')setItems([])}),180);return()=>{clearTimeout(t);c.abort()}},[q,open]);
  if(!open)return null;
  const choose=(s:StyleSummary)=>adjustMode?setSelected(s):onPick(s);
  const item=(s:StyleSummary,label:string)=><button className={selected?.style_id===s.style_id?'selected':''} key={s.style_id} onClick={()=>choose(s)}>{s.name}<small>{label}</small></button>;
  return <div className="scrim" onMouseDown={e=>e.target===e.currentTarget&&onClose()}><section className="sheet" role="dialog" aria-modal="true" aria-label={adjustMode?'调整生成条件':'选择文风'}><header><h2>{adjustMode?'调整并重新生成':'选择文风'}</h2><button className="icon" onClick={onClose} aria-label="关闭"><X/></button></header>{adjustMode&&<p className="adjust-summary">当前选择：<strong>{selected?.name??'尚未选择'}</strong></p>}<label className="search"><Search size={18}/><input autoFocus value={q} onChange={e=>setQ(e.target.value)} placeholder="搜索作者、别名或我的文风"/></label>{!q&&personal.length>0&&<><h3>我的文风</h3><div className="style-list">{personal.slice(0,6).map(s=>item(s,'我的文风'))}</div></>}<h3>{q?'搜索结果':'常用文风'}</h3><div className="style-list">{items.map(s=>item(s,s.profile_status==='cached'?'系统文风':s.profile_status==='generatable'?'系统文风 · 首次使用时准备':'作者已收录'))}</div>{adjustMode&&<><label className="adjust-instruction"><span><SlidersHorizontal size={17}/>自定义修改方向</span><textarea value={instruction} onChange={e=>setInstruction(e.target.value)} placeholder="例如：语言更克制，减少修辞；保留口语感；结尾更有余味" maxLength={1000}/></label><button className="primary apply-adjustment" disabled={!selected} onClick={()=>selected&&onApply?.(selected,instruction)}>应用并重新生成</button></>}{!adjustMode&&<button className="extract-link" onClick={onExtract}>没找到？从范文提取</button>}</section></div>;
}
