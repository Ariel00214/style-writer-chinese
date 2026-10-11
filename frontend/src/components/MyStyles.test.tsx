// @vitest-environment jsdom
import'fake-indexeddb/auto';
import{fireEvent,render,screen,waitFor}from'@testing-library/react';
import{beforeEach,describe,expect,it}from'vitest';
import{db}from'../storage/db';
import{MyStyles}from'./MyStyles';

describe('MyStyles',()=>{
  beforeEach(async()=>{await db.delete();await db.open();await db.myStyles.put({style_id:'personal:1',name:'提取文风',source_type:'extracted',profile_version:1,core8:{},signature_traits:[],optional_extensions:{},source_metadata:{},created_at:'2026-01-01',updated_at:'2026-01-01'})});
  it('renames a style with the inline editor',async()=>{
    render(<MyStyles onUse={()=>{}}/>);
    await screen.findByText('提取文风');
    fireEvent.click(screen.getByText('重命名'));
    const input=screen.getByLabelText('文风名称');
    fireEvent.change(input,{target:{value:'我的新文风'}});
    fireEvent.click(screen.getByText('确定'));
    await waitFor(async()=>expect((await db.myStyles.get('personal:1'))?.name).toBe('我的新文风'));
    expect(await screen.findByText('我的新文风')).toBeTruthy();
  });
});
