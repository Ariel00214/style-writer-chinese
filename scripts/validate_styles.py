from itertools import combinations
from backend.modules.styles.seed import SYSTEM_STYLES
BANNED={'深刻','细腻','富有哲思','有感染力','孤独','死亡','爱情'}
def main():
    errors=[];styles=list(SYSTEM_STYLES.values())
    for s in styles:
        if not 3<=len(s.signature_traits)<=5:errors.append(f'{s.name}: Signature Traits 数量错误')
        for t in s.signature_traits:
            if t.strip() in BANNED:errors.append(f'{s.name}: 空泛特征 {t}')
    for a,b in combinations(styles,2):
        if a.source_metadata.get('kind')!='curated_analysis' or b.source_metadata.get('kind')!='curated_analysis':continue
        overlap=set(a.signature_traits)&set(b.signature_traits)
        if len(overlap)>=2:errors.append(f'{a.name}/{b.name}: 特征过度重复')
    if errors:raise SystemExit('\n'.join(errors))
    print(f'validated {len(styles)} distinct system style profiles')
if __name__=='__main__':main()

