export type Strength='轻度'|'中度'|'高度';
export type SourceType='author'|'personal'|'extracted'|'mixed';
export interface StyleSummary {style_id:string;author_id?:string;name:string;source_type:SourceType;profile_version:number;available?:boolean;aliases?:string[];profile_status?:'cached'|'generatable'|'unavailable'}
export interface StyleProfile extends StyleSummary {core8:Record<string,string|null>;signature_traits:string[];optional_extensions:Record<string,unknown>;source_metadata:Record<string,unknown>;created_at:string;updated_at:string}
export interface Work {id:string;title:string;sourceText:string;currentResult:string;resultVersion:number;style?:StyleSummary;strength:Strength;instruction:string;dirty:boolean;updatedAt:number;createdAt:number}
export interface SavedVersion {id:string;workId:string;styleKey:string;title:string;sourceSnapshot:string;result:string;styleSnapshot:StyleSummary;strength:Strength;instruction:string;updatedAt:number}
export interface Draft {id:string;work:Work;updatedAt:number}
export interface RewriteResponse {request_id:string;result:string;warnings:string[];progress?:number}

