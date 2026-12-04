"""Apply the final A3 decisions and bounded content corrections, idempotently."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; REVIEW=ROOT/'data/review'; TODAY='2026-12-04'
def main():
 p=ROOT/'data/books.json';data=json.loads(p.read_text(encoding='utf-8'));books={b['id']:b for b in data['books']};changes=[]
 def patch(bid,updates,reason):
  b=books[bid];old={k:b.get(k) for k,v in updates.items() if b.get(k)!=v}
  if old:
   b.update(updates);changes.append({'id':bid,'title':b['title'],'before':old,'after':{k:b[k] for k in old},'reason':reason})
 patch('beng-beng-beng',{'original_title':''},'原作名与松冈达英作品身份存疑，撤掉未核定日文名；不猜填替代原名。')
 patch('sky-house',{'summary':'一只山雀找到一粒葵花籽，想找地方种下它，于是飞向天空。在天空的100层房子里，云、雨、彩虹等居民迎接它，寻找种植地点的旅程也变成了一场向上探索。','source_urls':list(dict.fromkeys(books['sky-house']['source_urls']+['https://www.kaiseisha.co.jp/books/9784033326009']))},'偕成社原作官网明确山雀与葵花籽；纠正小女孩/纸飞机错配。原作页仅佐证情节，不替换中文版书目。')
 patch('hug',{'summary':'小猩猩看到动物们互相拥抱，也想要一个属于自己的拥抱。画面和少量重复文字呈现它寻找陪伴的心情，适合家长和孩子一起观察角色的动作。'},'保守撤掉无来源的“抱着妈妈不肯撒手”开场和动物名单，不新增具体结局。')
 patch('play-together',{'summary':'小猩猩和伙伴们的一起玩时光，用简短文字和连续画面呈现。共读时可以观察角色的动作和互动，把“一起玩”变成轮流接话的游戏。','reading_tip':'和孩子一起找出画面中的伙伴，观察它们怎样一起玩；读完后选一个熟悉的玩具，和孩子轮流说“一起玩”。'},'撤掉未核实的“递玩具、妈妈总在忙”具体情节；共读建议不再依赖该情节。')
 patch('a2-5257488',{'summary':'一个还不太会说话的孩子跟爸爸去洗衣店，回家途中发现心爱的兔子玩偶不见了。她用声音和动作努力表达，让大人理解自己的着急。'},'分清孩子与兔子玩偶，撤掉把主角写成小兔的错配。')
 patch('a2-27000118',{'summary':'阿古力变成了一只喷火龙，火让原本熟悉的生活变得麻烦。夸张画面呈现它面对变化时的困境，适合一边观察，一边讨论情绪和身体的感觉。'},'撤掉未核实的“眼泪和呼吸”情节结论；呼气建议仅为编辑共读动作，不冒充书中方案。')
 patch('a2-26933643',{'summary':'爱哭公主遇到不顺心的事就容易哭。夸张表情和画面让孩子看见这种熟悉的情绪，家长可以借共读听听孩子什么时候也想哭。'},'撤掉没有原页证据的“眼泪淹城堡”和特定解决情节，保留题名与情绪主题层面的概括。')
 patch('a2-25835053',{'reading_tip':'读之前问孩子“如果是你，最紧张哪一步”；读完可由成人全程陪同，在安全的小店让孩子练习向店员说出想买的东西，不让孩子独自外出或问路。'},'4–5岁活动必须成人陪同，明确不独自外出。')
 patch('a2-21340176',{'reading_tip':'每读一个办法，让孩子猜故事里会不会奏效；读完数一数角色想了几种办法，只讨论它们为何好笑，不模仿书中的止嗝动作。'},'离谱止嗝法只讨论，不鼓励现实模仿。')
 patch('a2-35283087',{'reading_tip':'每来一位顾客，先让孩子猜适合什么发型；读完可画出一种蔬菜的新发型。若要剪纸，由成人全程陪同，使用儿童安全剪刀。'},'3–4岁剪纸补成人陪同和儿童安全剪刀，提供绘画替代。')
 for bid in ['owl-archie','billy-bunny']:
  b=books[bid]
  if b.get('translator')=='荣信文化':patch(bid,{'translator':'','notes':b['notes']+' 荣信文化为机构，未确认个人译者，译者字段留空。'},'机构不冒充个人译者。')
 for b in data['books']:
  contaminated=[u for u in b['source_urls'] if '9780805017908' in u]
  if contaminated:patch(b['id'],{'source_urls':[u for u in b['source_urls'] if u not in contaminated]},'旧审计已判ISBN对应别书；从来源列表移除污染链接，不仅在notes警告。')
 new={'id':'a3-ol27120705m','title':'三只小猪的真实故事','original_title':'The True Story of the 3 Little Pigs','author':'Jon Scieszka','illustrator':'Lane Smith','translator':'方素珍','age_min':5,'age_max':6,'categories':['幽默','思考'],'tags':['三只小猪','视角','叙述'],'summary':'狼讲述了自己与三只小猪相遇的经过，提出一个与熟悉故事不同的版本。同一件事从另一位角色嘴里说出来，读者也有机会比较说法、留意叙述中的线索。','why_read':'适合已经熟悉三只小猪故事的孩子，和家长一起比较不同角色的说法。共读重点是听懂观点差异，不把角色的辩解当作唯一答案。','reading_tip':'先请孩子回忆熟悉的三只小猪故事；读完各说一个两种版本不同的地方，再问“狼的说法你都相信吗？为什么？”不要求唯一答案。','minutes':10,'difficulty':'共读','cover_url':'','isbn':'9787543464612','publisher':'河北教育出版社','published_year':2007,'source_type':'a3_review','source_urls':['https://openlibrary.org/books/OL27120705M.json','https://openlibrary.org/works/OL2940317W.json'],'review_status':'approved','featured':False,'added_at':TODAY,'edition':'2007 简体中文第1版；启发精选世界优秀畅销绘本；单册','notes':'A3 定版：Open Library OL27120705M 收录SFPL MARC编目，明确Text in simplified Chinese、出版社、ISBN及文/图/翻译。作者绘者保留原文英文名，中文译名拼写未见版权页；月份、装帧不猜填。5–6岁为编辑判断，不冒充出版方官方年龄；封面无授权，标题占位。'}
 if new['id'] not in books:data['books'].append(new)
 data['updated_at']=TODAY;p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 if changes:(REVIEW/'final_content_corrections.json').write_text(json.dumps(changes,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 reasons={
 '农场里面谁在吵':'仅发声商品书线索；缺正式题名、作者、出版社、ISBN和具体装帧版本。补版权页并核安全操作说明后重审。',
 '我就是喜欢我':'“图/文·马克”不足唯一确定作者与作品；缺简体出版页、译者与ISBN，不与同主题书硬匹配。',
 '我是一只猫':'Simon家猫原作身份已有英文出版线索，但未锁定该候选对应的正式简体译本、译者和ISBN，不能把原版字段移作中文。',
 '我的幸运一天':'Open Library实际编目支持Keiko Kasza的小猪/狐狸原作，所读版本为英文或西文；未取得具体简体版出版社、译者、ISBN组合。',
 '我的牙去哪了':'掉牙兔子故事线索不能唯一锁定正式出版单册；缺作者、出版社、ISBN及版权页。',
 '我真的很棒':'小象/小蚂蚁/苹果为平台情节线索；同名题名未唯一锁定正式出版版本，缺作者、出版社和ISBN。',
 '暴躁的小火柴':'仅平台情绪故事，未取得正式出版证据；无证据断言AI或不存在。重审需版权页，且须避免把排斥/孤立当情绪教育手段。',
 '沉迷于手机的小猴子':'仅平台故事梗概，未取得正式出版页；缺作者、出版社、ISBN和授权线索，不推断AI或出版物不存在。',
 '献给了不起的妈妈':'母亲节视频题名不能唯一识别书目；缺作者、出版社、ISBN、简体译本信息。',
 '被欺负了可以打回去吗':'平台动画标题不能替代正式书目；缺作者、出版社、ISBN和原文。复审需确认安全求助边界，不依据摘要定内容。',
 '谁吃了我的苹果':'动物尾巴为内容线索，但未锁定作者、出版社、译者、ISBN；不能把同名书或相似科普书硬配。'}
 decisions={}
 for title,reason in reasons.items():decisions['mc-'+title]=['已归档','补充资料','','','','','未确认','未锁定简体版；检索记录见a3_finalization_2026-12-04.md','未核对',reason]
 decisions['mc-三只小猪的真实故事']=['已核对','通过',new['id'],new['edition'],new['isbn'],'方素珍','编辑建议5–6岁','B：Open Library / SFPL MARC；https://openlibrary.org/books/OL27120705M.json','可占位',new['notes']]
 (REVIEW/'a3_decisions.json').write_text(json.dumps(decisions,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print('A3: 1 approved, 11 archived; corrections:',len(changes),'library:',len(data['books']))
if __name__=='__main__':main()
