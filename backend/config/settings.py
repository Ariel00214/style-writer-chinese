from pathlib import Path
from pydantic_settings import BaseSettings,SettingsConfigDict
class Settings(BaseSettings):
    model_config=SettingsConfigDict(env_file='.env',extra='ignore')
    app_env:str='local';database_url:str='postgresql+psycopg://style_writer:style_writer@localhost:5432/style_writer';llm_api_key:str='';llm_model:str='gpt-5-mini';llm_base_url:str='https://api.openai.com/v1';modelscope_api_key:str='';modelscope_model:str='Qwen/Qwen3.8-Flash-Next';modelscope_vision_model:str='Qwen/Qwen3.8-Flash-Next';modelscope_base_url:str='https://api-inference.modelscope.cn/v1';llm_timeout_seconds:float=90.0;temp_dir:Path=Path('backend/tmp');style_cache_path:Path=Path('backend/data/style_profiles.json');max_file_size_mb:int=30;normal_text_limit:int=15000;long_text_warning:int=50000;max_source_chars:int=80000;max_image_count:int=20;max_pdf_pages:int=100;max_scan_pdf_pages:int=50;max_heavy_concurrency:int=3;app_access_secret:str=''

    @property
    def active_api_key(self)->str:return self.modelscope_api_key or self.llm_api_key
    @property
    def active_model(self)->str:return self.modelscope_model if self.modelscope_api_key else self.llm_model
    @property
    def active_base_url(self)->str:return self.modelscope_base_url if self.modelscope_api_key else self.llm_base_url
    @property
    def active_provider(self)->str:return 'modelscope' if self.modelscope_api_key else ('openai' if self.llm_api_key else 'local')
settings=Settings()

