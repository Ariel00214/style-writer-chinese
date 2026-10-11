// @vitest-environment jsdom
import'fake-indexeddb/auto';
import{fireEvent,render,screen,waitFor}from'@testing-library/react';
import{beforeEach,describe,expect,it,vi}from'vitest';
import{db,saveVersion}from'../storage/db';
import type{Work}from'../types';
import{HistoryPanel}from'./HistoryPanel';

const work:Work={id:'work-1',title:'旧名称',sourceText:'原文',currentResult:'生成结果',resultVersion:1,style:{style_id:'author:luxun',name:'鲁迅',source_type:'author',profile_version:1},strength:'中度',instruction:'',dirty:false,createdAt:1,updatedAt:1};
describe('HistoryPanel actions',()=>{
  beforeEach(async()=>{await db.delete();await db.open();await saveVersion(work)});
  it('renames and deletes a collection',async()=>{
    vi.stubGlobal('confirm',vi.fn(()=>true));render(<HistoryPanel onOpen={()=>{}}/>);await screen.findByText('旧名称');
    fireEvent.click(screen.getByText('重命名'));fireEvent.change(screen.getByLabelText('收藏名称'),{target:{value:'新名称'}});fireEvent.click(screen.getByText('确定'));
    await waitFor(async()=>expect((await db.versions.toArray())[0].title).toBe('新名称'));
    fireEvent.click(screen.getByText('删除'));await waitFor(async()=>expect(await db.versions.count()).toBe(0));
  });
});
