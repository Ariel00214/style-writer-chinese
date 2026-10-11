from datetime import datetime,timezone
from typing import Any,Literal
from pydantic import BaseModel,Field
class StyleProfile(BaseModel):
    style_id:str;name:str;source_type:Literal['author','personal','extracted','mixed'];profile_version:int=1
    core8:dict[str,str|None]=Field(default_factory=dict);signature_traits:list[str]=Field(default_factory=list,max_length=5);optional_extensions:dict[str,Any]=Field(default_factory=dict);source_metadata:dict[str,Any]=Field(default_factory=dict);created_at:str=Field(default_factory=lambda:datetime.now(timezone.utc).isoformat());updated_at:str=Field(default_factory=lambda:datetime.now(timezone.utc).isoformat());author_id:str|None=None;aliases:list[str]=Field(default_factory=list);available:bool=True

