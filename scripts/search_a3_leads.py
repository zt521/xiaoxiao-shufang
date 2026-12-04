import urllib.request,urllib.parse,re,html,json
from pathlib import Path
out=Path('data/review/a3_evidence')
titles=['我的幸运一天','我的牙去哪了','我真的很棒','暴躁的小火柴','沉迷于手机的小猴子','献给了不起的妈妈','被欺负了可以打回去吗','谁吃了我的苹果']
r={}
for t in titles:
 url='https://www.google.com.hk/search?q='+urllib.parse.quote(t+' ISBN')+'&gbv=1'
 try:
  req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'})
  s=urllib.request.urlopen(req,timeout=20).read().decode('utf-8','replace');(out/(t+'_search.html')).write_text(s,encoding='utf-8')
  s=re.sub(r'<(script|style)\b[^>]*>.*?</\1>','',s,flags=re.S)
  text=html.unescape(re.sub('<[^>]+>',' ',s));text=' '.join(text.split());r[t]=text
  print(t,text[:16000],flush=True)
 except Exception as e:r[t]={'error':str(e)}
 (out/'search_leads.json').write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8')
