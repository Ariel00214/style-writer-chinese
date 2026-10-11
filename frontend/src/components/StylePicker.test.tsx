// @vitest-environment jsdom
import{fireEvent,render,screen}from'@testing-library/react';
import{describe,expect,it,vi}from'vitest';
import{StylePicker}from'./StylePicker';
import type{StyleSummary}from'../types';

vi.mock('../api/client',()=>({api:{authors:vi.fn(async()=>[])}}));
vi.mock('../storage/db',()=>({db:{myStyles:{toArray:vi.fn(async()=>[])}}}));

const style:StyleSummary={style_id:'author:luxun',author_id:'luxun',name:'鲁迅',source_type:'author',profile_version:1};

describe('adjustment panel',()=>{
  it('submits the selected style and custom instruction together',()=>{
    const apply=vi.fn();
    render(<StylePicker open adjustMode initialStyle={style} initialInstruction="保留事实" onClose={()=>{}} onPick={()=>{}} onExtract={()=>{}} onApply={apply}/>);
    const box=screen.getByPlaceholderText('例如：语言更克制，减少修辞；保留口语感；结尾更有余味');
    fireEvent.change(box,{target:{value:'减少修辞，结尾更克制'}});
    fireEvent.click(screen.getByRole('button',{name:'应用并重新生成'}));
    expect(apply).toHaveBeenCalledWith(style,'减少修辞，结尾更克制');
  });
});
