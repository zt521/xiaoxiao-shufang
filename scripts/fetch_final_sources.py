import json,urllib.request,re,html
from pathlib import Path
out=Path('data/review/final_evidence');out.mkdir(exist_ok=True)
urls={'sky-house':'https://www.kaiseisha.co.jp/books/9784033326009','knuffle-bunny':'https://www.mowillems.com/books/knuffle-bunny/','beng':'https://www.kaiseisha.co.jp/books/9784031310505'}
r={}
for name,url in urls.items():
 try:
  s=urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=20).read().decode('utf-8','replace');(out/f'{name}.html').write_text(s,encoding='utf-8')
  s=re.sub(r'<(script|style)\b[^>]*>.*?</\1>','',s,flags=re.S);text=' '.join(html.unescape(re.sub('<[^>]+>',' ',s)).split());r[name]={'url':url,'text':text};print(name,text[:16000],flush=True)
 except Exception as e:r[name]={'url':url,'error':str(e)}
(out/'source_checks.json').write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8')
