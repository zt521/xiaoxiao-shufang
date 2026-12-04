import json,re,urllib.request,html
from pathlib import Path
OUT=Path('data/review/a3_evidence/reopened_main');OUT.mkdir(parents=True,exist_ok=True)
urls={'apple_official':'https://www.7jia8.com/book/355.html','apple_sanmin':'https://www.sanmin.com.tw/product/index/004784794','bullied_opac':'http://rx.yunlib.cn:800/Opac/Index/bookview?book_id=1652248','bullied_library':'https://www.hui-ben.com/book_details.php?code=96133634833_rBiCrfuCjbZM','mother_search':'https://www.sanmin.com.tw/search/index/?ct=K&qu=9787576023374'}
r={}
for name,url in urls.items():
 try:
  with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=30) as res:s=res.read().decode('utf-8','replace')
  (OUT/f'{name}.html').write_text(s,encoding='utf-8');text=' '.join(html.unescape(re.sub('<[^>]+>',' ',re.sub(r'<(script|style)\b[^>]*>.*?</\1>','',s,flags=re.S))).split())
  r[name]={'url':url,'text':text,'product_links':list(dict.fromkeys(re.findall(r'/product/index/\d+',s)))};print(name,text[:12000],r[name]['product_links'],flush=True)
 except Exception as e:r[name]={'url':url,'error':str(e)};print(name,e,flush=True)
(OUT/'source_checks.json').write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8')
