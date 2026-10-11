from typing import Literal
from pydantic import BaseModel,Field,model_validator
from .style import StyleProfile
class RewriteRequest(BaseModel):
    work_id:str;source_text:str=Field(min_length=1,max_length=80000);previous_result:str=Field(default='',max_length=80000);style_profile_id:str|None=None;resolved_style:StyleProfile|None=None;style_strength:Literal['轻度','中度','高度','强度']='中度';extra_instruction:str=Field(default='',max_length=1000);request_id:str
    @model_validator(mode='after')
    def style_required(self):
        if not self.style_profile_id and not self.resolved_style:raise ValueError('必须选择文风')
        return self
class RefineRequest(BaseModel):
    current_result:str;selected_text:str;selection_start:int;selection_end:int;style_profile_id:str;instruction:str;before_context:str='';after_context:str='';result_version:int

