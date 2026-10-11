import re
PATTERN=re.compile(r'```[\s\S]*?```|`[^`]+`|“[\s\S]*?”|「[\s\S]*?」|『[\s\S]*?』|‘[\s\S]*?’|"[^"\n]+"|(?m:^\s*>\s?.+$)|https?://\S+|[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}|[A-Za-z]:\\[^\s]+|\$[^$]+\$|\\\([\s\S]*?\\\)|\d+(?:\.\d+)?%?')
def protect(text:str):
    kept=[]
    def sub(m):kept.append(m.group(0));return f'⟦PROTECTED_{len(kept)-1}⟧'
    return PATTERN.sub(sub,text),kept
def restore(text:str,kept:list[str]):
    for i,v in enumerate(kept):text=text.replace(f'⟦PROTECTED_{i}⟧',v)
    return text

