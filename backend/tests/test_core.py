from backend.modules.rewrite.protection import protect,restore
from backend.modules.rewrite.instructions import parse_instruction
import asyncio
import pytest
from backend.config.settings import settings
from backend.modules.rewrite.service import RewriteError,build_prompt,hard_check,rewrite_with_model
from backend.modules.styles.seed import SYSTEM_STYLES
from backend.modules.styles.catalog import load_authors
from backend.modules.styles.service import extract,search,get_profile,profile_count
from backend.modules.styles.image_extract import extract_style_from_images
def test_protected_tokens_round_trip():
    source='访问 https://example.com，金额 320.5 元，邮箱 a@b.com。';safe,kept=protect(source);assert restore(safe,kept)==source
def test_quoted_source_is_hidden_from_model_and_restored_exactly():
    source='他说：“这句话来自原作，不能改。”随后离开。\n> 这一整行也是引用原文。'
    safe,kept=protect(source)
    assert '这句话来自原作' not in safe and '这一整行也是引用原文' not in safe
    assert restore(safe,kept)==source
def test_instruction_parser():
    x=parse_instruction('第二段短一点，结尾别改，控制在800字左右');assert x['scope']=='第二段';assert x['length']==800;assert x['compression'];assert x['preserve']
def test_short_extraction_is_partial():assert extract('很短。').source_metadata['partial'] is True
def test_image_extraction_rejects_more_than_ten_images():
    with pytest.raises(ValueError,match='最多上传 10 张'):
        asyncio.run(extract_style_from_images([object()]*11,1024))
def test_author_search_alias():assert search('周树人')[0]['name']=='鲁迅'
def test_required_authors_are_local_and_selectable():
    for name in ['鲁迅','张爱玲','汪曾祺','老舍','王小波','余华','史铁生']:
        result=search(name);assert result and result[0]['name']==name and result[0]['available']
def test_keyword_and_partial_search():
    assert any(x['name']=='金庸' for x in search('武侠'))
    assert search('舒庆')[0]['name']=='老舍'
def test_expanded_author_library_stays_compact_until_searched():
    assert len(load_authors())>=100
    assert len(search(''))==10
    for name in ['苏童','毕飞宇','刘震云','阿来','乔叶']:
        assert search(name)[0]['name']==name
def test_profile_is_created_and_reused(tmp_path,monkeypatch):
    cache=tmp_path/'profiles.json';monkeypatch.setenv('STYLE_CACHE_PATH',str(cache))
    assert profile_count()==0
    first=get_profile('author:luxun');assert first and cache.exists() and profile_count()==1
    assert get_profile('author:luxun').model_dump()==first.model_dump()
def test_every_catalog_author_has_a_usable_profile(tmp_path,monkeypatch):
    monkeypatch.setenv('STYLE_CACHE_PATH',str(tmp_path/'profiles.json'))
    assert search('巴金')[0]['name']=='巴金'
    assert get_profile('author:ba_jin') is not None
def test_prompt_contains_real_profile_and_strength():
    prompt=build_prompt('孙怡在2025年完成了作品。',SYSTEM_STYLES['author:luxun'],'中度','保留赞美语气')
    text='\n'.join(x['content'] for x in prompt)
    assert '鲁迅' in text and '冷峻节制' in text and '明显重组语言' in text and '保留赞美语气' in text
    assert '用户附加要求是最高的修改方向' in text and '【最高优先级用户修改方向】' in text
    assert '顺畅、自然、易读' in text and '直接引语' in text
def test_hard_check_allows_restructure_but_keeps_protected_facts():
    source='2025年，孙怡完成了3部作品。大家赞美她的认真。'
    result='孙怡的认真，众人看在眼里。仅在2025年，她便完成3部作品；这份赞美并不偶然。'
    checked=hard_check(source,result,'中度');assert checked.valid and not checked.ineffective
def test_hard_check_rejects_missing_number():
    checked=hard_check('孙怡完成了3部作品。','孙怡完成了作品。','中度');assert not checked.valid
def test_hard_check_rejects_unreadable_output():
    checked=hard_check('这是一段需要改写的普通文字。','这是一段，，读起来不顺的文字。','中度')
    assert not checked.valid and any('标点' in reason for reason in checked.reasons)
def test_ineffective_result_gets_one_targeted_repair(monkeypatch):
    calls=[]
    source='孙怡认真完成了工作，大家都赞美她的努力和真诚。'
    async def fake(messages):
        calls.append(messages)
        return source if len(calls)==1 else '赞美原不必挂在嘴边。孙怡认真做完工作，她的努力与真诚，自会替她说话。'
    monkeypatch.setattr('backend.modules.rewrite.service.settings.llm_api_key','configured')
    monkeypatch.setattr('backend.modules.rewrite.service._call_model',fake)
    result,warnings=asyncio.run(rewrite_with_model(source,SYSTEM_STYLES['author:luxun'],'中度',''))
    assert len(calls)==2 and result!=source and warnings
def test_configured_model_failure_is_reported(monkeypatch):
    async def fail(_):raise RewriteError('AI 服务认证失败')
    monkeypatch.setattr('backend.modules.rewrite.service._call_model',fail)
    monkeypatch.setattr('backend.modules.rewrite.service.settings.llm_api_key','configured')
    source='我认为这件事情非常重要，但是还需要继续讨论。'
    with pytest.raises(RewriteError,match='认证失败'):
        asyncio.run(rewrite_with_model(source,SYSTEM_STYLES['author:luxun'],'中度',''))

def test_no_api_key_still_generates_a_distinct_result(monkeypatch):
    monkeypatch.setattr('backend.modules.rewrite.service.settings.llm_api_key','')
    monkeypatch.setattr('backend.modules.rewrite.service.settings.modelscope_api_key','')
    source='今天下班后，我在菜市场买了两斤番茄。'
    result,warnings=asyncio.run(rewrite_with_model(source,SYSTEM_STYLES['author:wangzengqi'],'中度',''))
    assert result != source and '两斤' in result and warnings

def test_adjustment_retries_when_result_matches_previous(monkeypatch):
    monkeypatch.setattr('backend.modules.rewrite.service.settings.llm_api_key','configured')
    calls=[]
    source='夜里下了一场雨。第二天早晨，我经过街口。'
    previous='夜里落雨。次日清晨，我走过街口。'
    async def fake(messages):
        calls.append(messages)
        return previous if len(calls)==1 else '雨在夜里落下。清晨，我经过街口，天色仍旧冷着。'
    monkeypatch.setattr('backend.modules.rewrite.service._call_model',fake)
    result,warnings=asyncio.run(rewrite_with_model(source,SYSTEM_STYLES['author:luxun'],'中度','语言更冷峻',previous))
    assert len(calls)==2 and result!=previous and warnings
    prompt_text='\n'.join(item['content'] for item in calls[0])
    assert source in prompt_text
    assert previous not in prompt_text

def test_modelscope_configuration_has_priority(monkeypatch):
    monkeypatch.setattr('backend.config.settings.settings.llm_api_key','openai-key')
    monkeypatch.setattr('backend.config.settings.settings.modelscope_api_key','ms-key')
    assert settings.active_provider=='modelscope'
    assert settings.active_model=='Qwen/Qwen3.8-Flash-Next'

def test_every_author_profile_is_injected_into_model_prompt(tmp_path,monkeypatch):
    monkeypatch.setenv('STYLE_CACHE_PATH',str(tmp_path/'all-author-profiles.json'))
    authors=load_authors()
    assert len(authors)>=100
    for author in authors:
        profile=get_profile(f'author:{author.id}')
        assert profile is not None
        prompt='\n'.join(item['content'] for item in build_prompt('测试原文。',profile,'中度',''))
        assert f'目标风格：{author.name}' in prompt
        for value in profile.core8.values():
            if value:assert value in prompt
        for trait in profile.signature_traits:
            assert trait in prompt

