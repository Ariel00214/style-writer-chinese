import io,re,subprocess,tempfile
from pathlib import Path
from fastapi import UploadFile
from docx import Document
from pypdf import PdfReader
from PIL import Image
import pytesseract
TEXT={'.txt','.md','.csv','.json','.yaml','.yml'};DOCX={'.docx'};LEGACY={'.doc','.wps'};IMAGES={'.png','.jpg','.jpeg','.webp','.bmp','.tif','.tiff'}
def clean(text:str):return re.sub(r'\n{3,}','\n\n',text.replace('\x00','')).strip()
def docx_text(data:bytes):
    d=Document(io.BytesIO(data));out=[]
    for p in d.paragraphs:
        if p.text.strip():out.append(p.text)
    for t in d.tables:
        for row in t.rows:out.append(' | '.join(c.text.strip() for c in row.cells))
    return '\n\n'.join(out)
def pdf_text(data:bytes,max_pages:int):
    r=PdfReader(io.BytesIO(data));
    if len(r.pages)>max_pages:raise ValueError(f'PDF 超过 {max_pages} 页限制')
    pages=[];warnings=[]
    for i,p in enumerate(r.pages):
        text=p.extract_text() or ''
        if len(text.strip())<20:warnings.append(f'第 {i+1} 页可能是扫描页，需要 OCR 环境')
        pages.append(text)
    return '\n\n'.join(pages),warnings
async def parse_upload(file:UploadFile,max_bytes:int,max_pdf_pages:int):
    name=Path(file.filename or 'upload');ext=name.suffix.lower();data=await file.read(max_bytes+1)
    if len(data)>max_bytes:raise ValueError('文件大小超过限制')
    warnings=[]
    if ext in TEXT:text=data.decode('utf-8-sig',errors='replace')
    elif ext in DOCX:text=docx_text(data)
    elif ext=='.pdf':text,warnings=pdf_text(data,max_pdf_pages)
    elif ext in IMAGES:text=pytesseract.image_to_string(Image.open(io.BytesIO(data)),lang='chi_sim+eng');warnings=['图片文字已识别，请检查后再生成']
    elif ext in LEGACY:
        with tempfile.TemporaryDirectory() as td:
            src=Path(td)/name.name;src.write_bytes(data);proc=subprocess.run(['libreoffice','--headless','--convert-to','docx','--outdir',td,str(src)],capture_output=True,timeout=60)
            converted=Path(td)/(name.stem+'.docx')
            if proc.returncode or not converted.exists():raise ValueError('DOC/WPS 转换失败，请安装 LibreOffice 或另存为 DOCX')
            text=docx_text(converted.read_bytes())
    else:raise ValueError('不支持的文件类型')
    return {'text':clean(text),'warnings':warnings,'document':{'title':name.stem,'blocks':[]}}

