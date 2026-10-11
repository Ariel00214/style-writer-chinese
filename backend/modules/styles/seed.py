from backend.schemas.style import StyleProfile
from .catalog import authors_by_id
CORE=['sentence_structure','rhythm','vocabulary','narrative_method','emotional_expression','rhetoric','concrete_abstract_balance','structural_progression']
RAW=[
('luxun','鲁迅',['周树人'],'短句与反诘形成锋利断面','冷峻节制，讽刺由事实反差生出','抽象判断之后紧接具体人事以落地'),
('wangzengqi','汪曾祺',[],'长短句从容交替，口语句自然收束','情绪放在食物、草木与日常动作里，不直接解释','叙述像闲谈，细节轻而准确'),
('zhangailing','张爱玲',['Eileen Chang'],'精密长句之后以短句冷收','以衣物、房间、光色承载关系中的幽微变化','比喻取自具体日常物件，艳丽中保留冷眼'),
('shencongwen','沈从文',[],'舒展句式随景物流动','人物伦理从水土、劳作和习俗中显现','情绪不直陈，让景物与行动慢慢托出'),
('laoshe','老舍',['舒庆春'],'口语短句推动场面，节奏利落','人物性格借语气、动作和市井细节呈现','幽默来自人情和处境的错位'),
('qianzhongshu','钱锺书',['钱钟书'],'复句层层推进并常以机锋转折','抽象议论借新奇而精确的日常譬喻落地','叙述保持智性距离，反讽不替人物下结论'),
('yuhua','余华',[],'平直短句连续推进，关键处突然停顿','残酷事件用近乎日常的语气陈述','重复具体动作形成命运感而不强行升华'),
('shitiesheng','史铁生',[],'叙事与思辨自然往返，长句缓慢展开','从身体和具体处境出发追问存在','疑问保留开放性，不以格言封口'),
('wangxiaobo','王小波',[],'逻辑清楚的口语句突然拐向荒诞','用理性推演暴露常识的滑稽','第一人称坦率，幽默不靠热闹修辞'),
('xiaohong','萧红',[],'短句与并列画面形成跳跃节奏','以儿童般直接观察呈现荒凉与温情','人物命运藏在季节、院落和重复劳作中'),
('linyutang','林语堂',[],'散谈式复句松弛推进','议论由生活趣味和具体经验发端','轻讽与自嘲调节说理的重量'),
('sanmao','三毛',['陈平'],'第一人称叙事明快，段落随见闻推进','情绪由旅途细节与人与人的照拂自然浮现','语言直白温暖，避免过密装饰'),
('longyingtai','龙应台',['龍應台'],'场景叙述与公共思考交替','由一个可见细节逐层扩大问题范围','关键判断克制，留出读者判断空间'),
('jinyong','金庸',['查良镛','金庸'],'动作与对话轮换推进，段落有说书节拍','人物立场通过选择与应答显露','复杂信息藏入场面，不中断故事解释'),
('gulong','古龙',[],'极短句和留白切割动作','关键动作前后省略解释以制造张力','物件与动作承担气氛，少用连续铺陈'),
('liucixin','刘慈欣',[],'清晰因果句承载宏观尺度变化','以可计算细节托住巨大想象','人物反应简洁，让概念冲突推动结构'),
('moyan','莫言',[],'感官密集的长句奔涌后突然断开','颜色、气味、身体感共同放大现实','夸张扎根于乡土物象，不脱离事件因果'),
('jiapingwa','贾平凹',[],'句式朴拙，省略连接形成民间口气','地方物事与人物行动并置','不解释奇异，让日常与神秘同处'),
('chiyzijian','迟子建',['遲子建'],'句子舒缓，景物与人物交替出现','寒暖、明暗和劳作细节托住情绪','温柔叙述不回避生活的损伤'),
('fengjicai','冯骥才',['馮驥才'],'场面起笔迅速，人物由一两个动作立住','民间口吻与精确细节结合','结尾常由小动作回照人物命运'),
('sushi','苏轼',['苏东坡','蘇軾'],'长短句开合自如，转折旷达','从眼前景物转入人生判断再回到当下','比喻明快，议论不压住具体感受'),
('taoyuanming','陶渊明',['陶潜'],'句式平淡整饬，节奏徐缓','物候、饮食与劳作直接入文','情绪含在选择和景物中，少作解释'),
('liyucai','李娟',[],'口语化句子随观察自然伸展','以微小动作和意外细节保持现场感','幽默与寂寥并存而不互相说明'),
('muxin','木心',['孙璞'],'短句与省略形成断续的思辨节拍','判断常由意象轻转，不做完整论证','用词简洁，收束处留有余味')]
def make(row):
    i,n,a,s,r,e=row;author=authors_by_id().get(i);aliases=list(author.aliases) if author else a;vals=[s,'节奏由句长变化和停顿控制','用词准确，避免套语','叙述距离稳定，视角不漂移','情绪经由表达机制间接出现',r,'具体细节优先，抽象判断有落点','段落以观察、转折和回照推进'];return StyleProfile(style_id=f'author:{i}',author_id=i,name=n,source_type='author',aliases=aliases,core8=dict(zip(CORE,vals)),signature_traits=[s,r,e],source_metadata={'kind':'curated_analysis','method':'基于多部公开作品的跨文本表达特征归纳，并经人工复核；不保存原文片段','copyright':'profile_only','raw_text_stored':False})
SYSTEM_STYLES={s.style_id:s for s in map(make,RAW)}

GENRE_BLUEPRINTS = {
    '诗歌': ('长短句随意象转换，停顿清楚', '让情绪依附于可见的意象，不作空泛说明', '以凝练意象和适度留白收束'),
    '戏剧': ('对白与动作交替，句式利落', '由人物应答和动作显露冲突', '场面推进优先，不替人物解释'),
    '儿童文学': ('句子清楚明快，叙述有行动感', '从具体动作和可见事物表现情绪', '用准确而有画面感的日常语言'),
    '武侠小说': ('动作、对白与场景轮换推进', '人物立场从选择和应答中显出', '以动作节拍维持叙事张力'),
    '科幻小说': ('因果清楚的句子承载概念变化', '以具体尺度和可验证细节支撑想象', '让概念冲突推动叙事'),
    '散文': ('长短句自然交替，段落舒展', '从日常细节进入感受与判断', '叙述克制，结尾留有回照'),
    '杂文': ('短句与转折推进，判断明确', '议论紧跟事实和具体例子', '语气节制，让反差自行成立'),
    '小说': ('叙述、动作与对白均衡推进', '人物性格由处境和选择呈现', '具体细节优先，不替人物下结论'),
}


def _catalog_profile(author):
    keywords = set(author.keywords)
    genre = next((key for key in GENRE_BLUEPRINTS if key in keywords), '散文')
    sentence, emotion, trait = GENRE_BLUEPRINTS[genre]
    if '古代文学' in keywords:
        sentence = '句式整饬而有开合，转折简洁'
        trait = '由眼前事物进入判断，措辞凝练但保持现代可读性'
    vals = [sentence, '句长变化与停顿共同形成节奏', '用词准确，避免套语和名句复刻',
            '叙述视角稳定，信息随场景推进', emotion, trait,
            '抽象判断由具体事物承接', '段落按观察、变化与回照展开']
    return StyleProfile(style_id=f'author:{author.id}', author_id=author.id, name=author.name,
        source_type='author', aliases=list(author.aliases), core8=dict(zip(CORE, vals)),
        signature_traits=[sentence, emotion, trait],
        source_metadata={'kind':'catalog_analysis','method':f'依据作者所属时期与{genre}类型建立的结构化表达档案；不含原文片段',
                         'copyright':'profile_only','raw_text_stored':False})


for _author in authors_by_id().values():
    SYSTEM_STYLES.setdefault(f'author:{_author.id}', _catalog_profile(_author))

