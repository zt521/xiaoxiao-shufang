"""Apply reviewed A3 reopening decisions only; preserve old library rows and v5 artifacts."""
import json, hashlib
from pathlib import Path
from collections import Counter
ROOT = Path(__file__).resolve().parents[1]
R = ROOT / 'data/review'
TODAY = '2026-12-04'

def dump(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

def main():
    plan = json.loads((R/'a3_reopened_adoptions.json').read_text(encoding='utf-8'))
    assert (R/'a3_reopened_verification.json').exists(), 'Independent verification report required'
    path = ROOT/'data/books.json'
    data = json.loads(path.read_text(encoding='utf-8'))
    dp = R/'a3_decisions.json'
    decisions = json.loads(dp.read_text(encoding='utf-8'))
    assert len(decisions) == 12
    assert len(plan['records']) + len(plan['deferred']) == 11
    baseline = R/'a3_evidence/reopened_baseline'
    baseline.mkdir(parents=True, exist_ok=True)
    if not (baseline/'manifest.json').exists():
        files = [path, dp, R/'manual_review_2026-12-03_v5.xlsx', R/'manual_review_2026-12-03_v5_public.xlsx', R/'manual_review_2026-12-03_v5.csv']
        manifest = {}
        for p in files:
            blob = p.read_bytes()
            (baseline/p.name).write_bytes(blob)
            manifest[p.name] = hashlib.sha256(blob).hexdigest()
        dump(baseline/'manifest.json', manifest)
    original = json.loads((baseline/'books.json').read_text(encoding='utf-8'))['books']
    existing = {b['id']: b for b in data['books']}
    approved_ids = []
    for record in plan['records']:
        cid = record['candidate_id']
        assert cid in decisions
        book = dict(record['book'])
        book.update(cover_url='', review_status='approved', featured=False, added_at=TODAY, source_type='a3_review')
        book['evidence_scope'] = record['verification_scope']
        book['unresolved_fields'] = record['unresolved_fields']
        if book['id'] in existing:
            assert existing[book['id']] == book, 'Refuse to overwrite a different existing book'
        else:
            assert not any(b['isbn'] == book['isbn'] or (b['title'] == book['title'] and b['author'] == book['author']) for b in data['books']), 'Duplicate edition'
            data['books'].append(book)
            existing[book['id']] = book
        approved_ids.append(book['id'])
        decisions[cid] = ['已核对', '通过', book['id'], book['edition'], book['isbn'], book.get('translator', ''), f"编辑建议{book['age_min']}–{book['age_max']}岁", '实际读取书目与内容边界：' + '; '.join(book['source_urls']), '可占位', book['notes']]
    for record in plan['deferred']:
        cid = record['candidate_id']
        assert cid in decisions
        decisions[cid] = ['已归档', '补充资料', '', '', '', '', '未确认', '; '.join(record['source_urls']), '未核对', record['reason']]
    assert all(existing[b['id']] == b for b in original), 'Old library records must remain unchanged'
    old_decisions = json.loads((baseline/'a3_decisions.json').read_text(encoding='utf-8'))
    assert decisions['mc-三只小猪的真实故事'] == old_decisions['mc-三只小猪的真实故事']
    assert Counter(v[1] for v in decisions.values()) == {'通过': len(plan['records']) + 1, '补充资料': len(plan['deferred'])}
    data['updated_at'] = TODAY
    dump(path, data)
    dump(dp, decisions)
    stats = {'date': TODAY, 'scope': plan['scope'], 'added_book_ids': approved_ids, 'library_total': len(data['books']), 'library_statuses': dict(Counter(b['review_status'] for b in data['books'])), 'a3_decisions': dict(Counter(v[1] for v in decisions.values())), 'original_library_unchanged': True, 'v5_files_unchanged': True, 'books_sha256': hashlib.sha256(path.read_bytes()).hexdigest()}
    dump(R/'a3_reopened_change_log.json', stats)
    print(json.dumps(stats, ensure_ascii=False, indent=2))

if __name__ == '__main__':
    main()
