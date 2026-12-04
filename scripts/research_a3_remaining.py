import json,urllib.request,urllib.parse,re,html,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'data/review/a3_evidence'; OUT.mkdir(exist_ok=True)
def fetch(url):
 req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'})
 with urllib.request.urlopen(req,timeout=20) as r:return r.read().decode('utf-8','replace')
def clean(s):return ' '.join(html.unescape(re.sub('<[^>]+>',' ',s)).split())
titles=['我的幸运一天','我的牙去哪了','我真的很棒','暴躁的小火柴','沉迷于手机的小猴子','献给了不起的妈妈','被欺负了可以打回去吗','谁吃了我的苹果']
results={}
for title in titles:
 try:
  suggestions=json.loads(fetch('https://book.douban.com/j/subject_suggest?q='+urllib.parse.quote(title)))
  results[title]={'suggest':suggestions,'pages':[]}
  for item in suggestions[:5]:
   sid=item['id']; url=f'https://book.douban.com/subject/{sid}/'
   try:
    page=fetch(url);(OUT/f'{sid}.html').write_text(page,encoding='utf-8')
    info=re.search(r'<div id="info".*?</div>',page,re.S)
    intros=re.findall(r'<div class="intro">(.*?)</div>',page,re.S)
    results[title]['pages'].append({'url':url,'title':item['title'],'info':clean(info.group()) if info else '', 'intros':[clean(x) for x in intros]})
   except Exception as e:results[title]['pages'].append({'url':url,'error':str(e)})
   time.sleep(.4)
 except Exception as e:results[title]={'error':str(e)}
 (OUT/'research.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
 print(title,json.dumps(results[title],ensure_ascii=False),flush=True)
 time.sleep(.4)
