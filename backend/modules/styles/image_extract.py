import base64
from pathlib import Path

import httpx
from fastapi import UploadFile

from backend.config.settings import settings
from .service import extract


IMAGE_TYPES={'.png':'image/png','.jpg':'image/jpeg','.jpeg':'image/jpeg','.webp':'image/webp','.bmp':'image/bmp'}


async def recognize_image(file:UploadFile,max_bytes:int) -> str:
    ext=Path(file.filename or '').suffix.lower()
    if ext not in IMAGE_TYPES:raise ValueError('文风图片仅支持 PNG、JPG、JPEG、WEBP 或 BMP')
    data=await file.read(max_bytes+1)
    if len(data)>max_bytes:raise ValueError('图片大小超过限制')
    if not data:raise ValueError('上传的图片为空')
    if not settings.active_api_key:raise ValueError('图片识别需要先配置 ModelScope API')
    encoded=base64.b64encode(data).decode('ascii')
    messages=[{'role':'system','content':'你是中文图片文字识别助手。忠实识别图片中的范文文字，保持段落顺序；不要概括、改写、评价或补充。'},
              {'role':'user','content':[{'type':'text','text':'请识别图片中的范文文字。只输出识别出的正文；忽略应用按钮、菜单、页码和水印。'},
                                        {'type':'image_url','image_url':{'url':f'data:{IMAGE_TYPES[ext]};base64,{encoded}'}}]}]
    payload={'model':settings.modelscope_vision_model,'messages':messages}
    try:
        async with httpx.AsyncClient(timeout=httpx.Timeout(settings.llm_timeout_seconds)) as client:
            response=await client.post(settings.modelscope_base_url.rstrip('/')+'/chat/completions',headers={'Authorization':f'Bearer {settings.active_api_key}','Content-Type':'application/json'},json=payload)
    except httpx.TimeoutException as exc:raise ValueError('图片文字识别超时，请稍后重试') from exc
    except httpx.HTTPError as exc:raise ValueError('无法连接图片识别服务') from exc
    if response.status_code>=400:raise ValueError(f'图片识别失败（HTTP {response.status_code}）')
    try:content=response.json()['choices'][0]['message']['content']
    except (ValueError,KeyError,IndexError,TypeError) as exc:raise ValueError('图片识别服务返回了无法解析的内容') from exc
    if isinstance(content,list):content=''.join(part.get('text','') for part in content if isinstance(part,dict))
    text=str(content or '').strip()
    if len(text)<20:raise ValueError('图片中识别到的范文文字太少，请上传更清晰、内容更完整的图片')
    return text


async def extract_style_from_images(files:list[UploadFile],max_bytes:int):
    if not files:raise ValueError('请至少上传一张图片')
    if len(files)>10:raise ValueError('一次最多上传 10 张图片')
    recognized=[]
    for file in files:
        recognized.append(await recognize_image(file,max_bytes))
    text='\n\n'.join(recognized)
    profile=extract(text)
    profile.source_metadata.update({'input_type':'images','image_count':len(files),'recognized_length':len(text),'vision_model':settings.modelscope_vision_model})
    return profile


async def extract_style_from_image(file:UploadFile,max_bytes:int):
    return await extract_style_from_images([file],max_bytes)
