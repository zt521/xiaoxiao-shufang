"""Exhaustive local integrity checks; not an external bibliographic re-certification."""
import csv,json,collections,hashlib
from pathlib import Path
from openpyxl import load_workbook
ROOT=Path(__file__).resolve().parents[1];R=ROOT/'data/review'
def main():
 data=json.loads((ROOT/'data/books.json').read_text(encoding='utf-8'));books=data['books'];byid={b['id']:b for b in books};approved=[b for b in books if b['review_status']=='approved']
 wb=load_workbook(R/'manual_review_2026-12-03_v5.xlsx',data_only=False);sheet=wb['Review Queue'];heads=[c.value for c in sheet[1]];queue=[dict(zip(heads,row)) for row in sheet.iter_rows(min_row=2,values_only=True)]
 assert len(queue)==162 and len({r['candidate_id'] for r in queue})==162
 assert all(r['decision']!='待审核' and r['human_status']!='待审核' for r in queue)
 assert sum(r['tier']=='A3' for r in queue)==12
 assert sum(r['tier']=='A3' and r['decision']=='通过' for r in queue)==1
 for r in queue:
  if r['decision'] in ('通过','合并'):
   b=byid[r['library_book_id']];assert b['review_status']=='approved'
   assert r['isbn']==b['isbn'];assert r['verified_title']==b['title'];assert (r['translator'] or '')==b.get('translator','')
  else:assert not r['library_book_id']
 # All previous decisions are preserved; versioned snapshot may update verified fields.
 old=load_workbook(R/'manual_review_2026-12-03_v4.xlsx',read_only=True,data_only=False);oldheads=[c.value for c in old['Review Queue'][1]];oldrows={d['candidate_id']:d for row in old['Review Queue'].iter_rows(min_row=2,values_only=True) for d in [dict(zip(oldheads,row))]}
 assert all(r['decision']==oldrows[r['candidate_id']]['decision'] and r['library_book_id']==oldrows[r['candidate_id']]['library_book_id'] for r in queue if r['tier']!='A3')
 old.close();wb.close()
 public=load_workbook(R/'manual_review_2026-12-03_v5_public.xlsx',read_only=True,data_only=False)
 assert 'Evidence' not in public.sheetnames
 assert list(public['Review Queue'].values)==[tuple(heads)]+[tuple(r[h] for h in heads) for r in queue]
 public.close()
 with (R/'manual_review_2026-12-03_v5.csv').open(encoding='utf-8-sig') as f: cr=list(csv.DictReader(f))
 assert len(cr)==162 and [r['candidate_id'] for r in cr]==[r['candidate_id'] for r in queue]
 bundle=(ROOT/'data/books.js').read_text(encoding='utf-8');payload=json.loads(bundle[len('window.LITTLE_SHELF_BOOKS = '):-2]);assert payload==approved
 assert len(books)==91 and len(approved)==85 and sum(b['review_status']=='pending' for b in books)==6
 assert len({b['isbn'] for b in books if b['isbn']})==sum(bool(b['isbn']) for b in books)
 from build_data import valid_isbn13,AGE_BANDS
 rows=[]
 for b in books:
  assert not b['isbn'] or valid_isbn13(b['isbn']);assert (b['age_min'],b['age_max']) in AGE_BANDS
  assert not b['cover_url'];assert all('9780805017908' not in u for u in b['source_urls'])
  rows.append({'id':b['id'],'title':b['title'],'status':b['review_status'],'isbn':b['isbn'],'age_band':f"{b['age_min']}-{b['age_max']}",'local_integrity':'通过','content_review':'已通读；修正详见final_content_corrections.json','external_reverification':'非逐本外部重验；沿用既有定版证据，sky-house情节/A3编目本轮另核','public':b['review_status']=='approved','notes':b.get('notes','')})
 with (R/'final_library_audit_2026-12-04.csv').open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
 stats={'library_total':len(books),'approved':len(approved),'pending':6,'candidates':len(queue),'decisions':dict(collections.Counter(r['decision'] for r in queue)),'tier_decisions':{t:dict(collections.Counter(r['decision'] for r in queue if r['tier']==t)) for t in ['A0','A1','A2','A3']},'local_integrity':'passed','external_full_reverification':False,'books_sha256':hashlib.sha256((ROOT/'data/books.json').read_bytes()).hexdigest()}
 (R/'final_audit_summary.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(stats,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
