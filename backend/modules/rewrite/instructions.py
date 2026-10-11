import re
def parse_instruction(text:str):
    out={'scope':'全文','preserve':[],'length':None,'tone':None,'style_restraint':None,'expansion':False,'compression':False,'formatting':[]}
    if m:=re.search(r'(第[一二三四五六七八九十\d]+段|结尾|开头|第[一二三四五六七八九十\d]+句)',text):out['scope']=m.group(1)
    if '别改' in text or '保留' in text:out['preserve'].append(text)
    if m:=re.search(r'(\d+)\s*字',text):out['length']=int(m.group(1))
    out['expansion']='扩写' in text;out['compression']=any(x in text for x in ['缩写','精简','短一点'])
    if any(x in text for x in ['不要太文艺','少修辞','克制']):out['style_restraint']='high'
    if any(x in text for x in ['口语','轻松','冷静','温暖']):out['tone']=text
    return out

