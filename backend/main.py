import asyncio,time
from collections import defaultdict,deque
from pathlib import Path
from fastapi import FastAPI,HTTPException,Request,UploadFile,File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from backend.config.settings import settings
from backend.schemas.rewrite import RewriteRequest,RefineRequest
from backend.modules.styles.service import search,extract,get_author,get_profile,profile_count
from backend.modules.styles.image_extract import extract_style_from_images
from backend.modules.rewrite.service import RewriteError,rewrite_with_model,quality_warnings
from backend.modules.document_parser.service import parse_upload
app=FastAPI(title='文风修缮 API',version='0.1.0')
app.add_middleware(CORSMiddleware,allow_origins=['http://localhost:5173'],allow_credentials=True,allow_methods=['*'],allow_headers=['*'])
heavy=asyncio.Semaphore(settings.max_heavy_concurrency);hits:dict[str,deque]=defaultdict(deque)
@app.middleware('http')
async def safety(request:Request,call_next):
    if request.url.path.startswith('/api/'):
        key=request.client.host if request.client else 'local';now=time.monotonic();q=hits[key]
        while q and q[0]<now-60:q.popleft()
        if len(q)>=120:raise HTTPException(429,'请求过于频繁，请稍后再试')
        q.append(now)
    return await call_next(request)
@app.get('/api/health')
def health():return {'status':'ok','mode':'llm' if settings.active_api_key else 'local-engine','provider':settings.active_provider,'model':settings.active_model if settings.active_api_key else None,'versions':{'db_schema':1,'profile':2,'prompt':2},'style_profiles_cached':profile_count()}
@app.get('/api/authors')
def authors(q:str=''):return search(q)
@app.get('/api/authors/{author_id}')
def author(author_id:str):
    row=get_author(author_id)
    if not row:raise HTTPException(404,'作者不存在')
    return {'author_id':author_id,'name':row.name,'aliases':row.aliases,'keywords':row.keywords,'wikidata_id':row.wikidata_id}
@app.get('/api/authors/{author_id}/styles')
def author_styles(author_id:str):
    if not get_author(author_id):raise HTTPException(404,'作者不存在')
    profile=get_profile(f'author:{author_id}')
    return [profile] if profile else []
@app.get('/api/styles/{style_id:path}')
def style(style_id:str):
    s=get_profile(style_id)
    if not s:raise HTTPException(503,'该作家尚无经过可靠作品分析的文风档案，未生成虚假档案')
    return s
@app.post('/api/styles/extract')
def extract_style(body:dict):
    text=str(body.get('reference_text',''))
    if not text.strip():raise HTTPException(422,'参考范文不能为空')
    return extract(text)
@app.post('/api/styles/extract-image')
async def extract_image_style(files:list[UploadFile]=File(...)):
    async with heavy:
        try:return await extract_style_from_images(files,settings.max_file_size_mb*1024*1024)
        except ValueError as exc:raise HTTPException(422,str(exc)) from exc
@app.post('/api/rewrite')
async def rewrite(body:RewriteRequest):
    style=body.resolved_style or get_profile(body.style_profile_id or '')
    if not style:raise HTTPException(503,'文风档案生成失败或缺少可靠分析依据，请选择其他文风')
    async with heavy:
        try:
            result,warnings=await rewrite_with_model(body.source_text,style,body.style_strength,body.extra_instruction,body.previous_result)
        except RewriteError as exc:
            raise HTTPException(502,str(exc)) from exc
        return {'request_id':body.request_id,'result':result,'warnings':warnings+quality_warnings(body.source_text,result),'progress':1}
@app.post('/api/rewrite/refine')
def refine(body:RefineRequest):
    if body.current_result[body.selection_start:body.selection_end]!=body.selected_text:raise HTTPException(409,'正文已发生变化，请重新选择')
    result=body.current_result[:body.selection_start]+body.selected_text+body.current_result[body.selection_end:]
    return {'result':result,'result_version':body.result_version+1}
@app.post('/api/documents/parse')
async def parse_document(file:UploadFile=File(...)):
    try:return await parse_upload(file,settings.max_file_size_mb*1024*1024,settings.max_pdf_pages)
    except ValueError as e:raise HTTPException(422,str(e)) from e

frontend_dist=Path(__file__).resolve().parents[1]/'frontend'/'dist'
if frontend_dist.exists():app.mount('/',StaticFiles(directory=frontend_dist,html=True),name='frontend')

