import type {RewriteResponse,Strength,StyleProfile,StyleSummary} from '../types';
const base=import.meta.env.VITE_API_BASE_URL??'';
async function json<T>(url:string,init?:RequestInit):Promise<T>{const r=await fetch(base+url,{credentials:'include',...init,headers:{'Content-Type':'application/json',...(init?.headers??{})}});if(!r.ok){const e=await r.json().catch(()=>({detail:'请求失败'}));throw new Error(e.detail??'请求失败')}return r.json()}
export const api={
  authors:(q='',signal?:AbortSignal)=>json<StyleSummary[]>(`/api/authors?q=${encodeURIComponent(q)}`,{signal}),
  style:(id:string)=>json<StyleProfile>(`/api/styles/${id}`),
  extract:(reference_text:string)=>json<StyleProfile>('/api/styles/extract',{method:'POST',body:JSON.stringify({reference_text})}),
  extractImages:async(files:File[])=>{const f=new FormData();files.forEach(file=>f.append('files',file));const r=await fetch(base+'/api/styles/extract-image',{method:'POST',body:f,credentials:'include'});if(!r.ok)throw new Error((await r.json().catch(()=>({detail:'图片文风提取失败'}))).detail);return r.json() as Promise<StyleProfile>},
  rewrite:(p:{work_id:string;source_text:string;previous_result?:string;style_profile_id?:string;resolved_style?:StyleProfile;style_strength:Strength;extra_instruction:string;request_id:string},signal:AbortSignal)=>json<RewriteResponse>('/api/rewrite',{method:'POST',body:JSON.stringify(p),signal}),
  refine:(p:unknown)=>json<{result:string}>('/api/rewrite/refine',{method:'POST',body:JSON.stringify(p)}),
  parse:async(file:File)=>{const f=new FormData();f.append('file',file);const r=await fetch(base+'/api/documents/parse',{method:'POST',body:f,credentials:'include'});if(!r.ok)throw new Error((await r.json().catch(()=>({detail:'解析失败'}))).detail);return r.json() as Promise<{text:string;warnings:string[]}>}
};

