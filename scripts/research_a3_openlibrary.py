import urllib.request,urllib.parse,json,time
from pathlib import Path
out=Path('data/review/a3_evidence')
queries={'我的幸运一天':'title:"My Lucky Day" author:"Keiko Kasza"','我的牙去哪了':'我的牙去哪了','我真的很棒':'我真的很棒','暴躁的小火柴':'暴躁的小火柴','沉迷于手机的小猴子':'沉迷于手机的小猴子','献给了不起的妈妈':'献给了不起的妈妈','被欺负了可以打回去吗':'被欺负了可以打回去吗','谁吃了我的苹果':'谁吃了我的苹果'}
r={}
def fetch(url):
 with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'LittleShelfBibliographyReview/1.0'}),timeout=25) as res:return json.load(res)
for title,q in queries.items():
 try:
  url='https://openlibrary.org/search.json?q='+urllib.parse.quote(q)+'&limit=5'
  data=fetch(url);r[title]={'url':url,'data':data,'editions':[]}
  for d in data.get('docs',[])[:2]:
   work=d['key'];eu='https://openlibrary.org'+work+'/editions.json?limit=100'; ed=fetch(eu);r[title]['editions'].append({'url':eu,'data':ed})
  print(title,json.dumps(r[title],ensure_ascii=False)[:25000],flush=True)
 except Exception as e:r[title]={'error':str(e)};print(title,str(e),flush=True)
 (out/'openlibrary_checks.json').write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8');time.sleep(.4)
