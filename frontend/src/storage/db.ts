import Dexie,{type EntityTable} from 'dexie';
import type {Draft,SavedVersion,StyleProfile,Work} from '../types';
export const LOCAL_SCHEMA_VERSION=2;
class WriterDB extends Dexie {
  works!:EntityTable<Work,'id'>; versions!:EntityTable<SavedVersion,'id'>; drafts!:EntityTable<Draft,'id'>; myStyles!:EntityTable<StyleProfile,'style_id'>; preferences!:EntityTable<{key:string;value:unknown},'key'>;
  constructor(){super('style-writer');this.version(1).stores({works:'id,updatedAt',versions:'id,[workId+styleKey],workId,updatedAt',drafts:'id,updatedAt',myStyles:'style_id,name',preferences:'key'});this.version(2).stores({works:'id,updatedAt',versions:'id,[workId+styleKey],workId,updatedAt',drafts:'id,updatedAt',myStyles:'style_id,name,source_type',preferences:'key'}).upgrade(()=>{});}
}
export const db=new WriterDB();
export async function saveVersion(work:Work){if(!work.style||!work.currentResult.trim())throw new Error('没有可保存的结果');const styleKey=work.style.style_id;const existing=await db.versions.where('[workId+styleKey]').equals([work.id,styleKey]).first();const row:SavedVersion={id:existing?.id??crypto.randomUUID(),workId:work.id,styleKey,title:work.title,sourceSnapshot:work.sourceText,result:work.currentResult,styleSnapshot:work.style,strength:work.strength,instruction:work.instruction,updatedAt:Date.now()};await db.transaction('rw',db.works,db.versions,async()=>{await db.works.put({...work,dirty:false});await db.versions.put(row)});return row;}
export async function exportData(){return JSON.stringify({schema_version:LOCAL_SCHEMA_VERSION,exported_at:new Date().toISOString(),works:await db.works.toArray(),versions:await db.versions.toArray(),drafts:await db.drafts.toArray(),my_styles:await db.myStyles.toArray(),preferences:await db.preferences.toArray()},null,2)}
export async function importData(raw:string){const data=JSON.parse(raw);if(!data.schema_version||data.schema_version>LOCAL_SCHEMA_VERSION)throw new Error('备份版本不受支持');await db.transaction('rw',db.works,db.versions,db.drafts,db.myStyles,db.preferences,async()=>{for(const x of data.works??[])await db.works.put(x);for(const x of data.versions??[])await db.versions.put(x);for(const x of data.drafts??[])await db.drafts.put(x);for(const x of data.my_styles??[])await db.myStyles.put(x);for(const x of data.preferences??[])await db.preferences.put(x)});}

