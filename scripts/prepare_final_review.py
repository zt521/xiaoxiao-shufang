import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; REVIEW=ROOT/'data/review'
def main():
 p=ROOT/'scripts/build_review_workbook.py';s=p.read_text(encoding='utf-8')
 s=s.replace('manual_review_2026-12-03_v4','manual_review_2026-12-03_v5')
 s=s.replace('def decision_for(candidate: dict)', 'A3_DECISIONS_PATH = ROOT / "data" / "review" / "a3_decisions.json"\nA3_DECISIONS = json.loads(A3_DECISIONS_PATH.read_text(encoding="utf-8")) if A3_DECISIONS_PATH.exists() else {}\n\n\ndef decision_for(candidate: dict)') if 'A3_DECISIONS_PATH' not in s else s
 s=s.replace('    if candidate["candidate_id"] in A2_DECISIONS:', '    if candidate["candidate_id"] in A3_DECISIONS:\n        return tuple(A3_DECISIONS[candidate["candidate_id"]])\n    if candidate["candidate_id"] in A2_DECISIONS:') if 'return tuple(A3_DECISIONS' not in s else s
 s=s.replace('v4：A0/A1/A2审核；v1–v3保留','v5：A0–A3全部决策；v1–v4保留')
 s=s.replace('human_status 与 decision 使用下拉；A0、A1、A2已回填，A3保留待审核。','human_status 与 decision 使用下拉；A0–A3共162条均已形成决策；归档不等于出版物不存在。')
 s=s.replace('["库状态", "90条书目记录：84 approved、6 pending；pending不进入books.js。"],','["A3回填", "12条：1条单册入库；11条证据不足归档补充资料。"],\n        ["库状态", f"{len(library)}条书目记录：{sum(b[\'review_status\']==\'approved\' for b in library)} approved、{sum(b[\'review_status\']==\'pending\' for b in library)} pending；pending不进入books.js。"],')
 p.write_text(s,encoding='utf-8')
 p=ROOT/'scripts/make_public_workbook.py';s=p.read_text(encoding='utf-8').replace('manual_review_2026-12-03_v4','manual_review_2026-12-03_v5');p.write_text(s,encoding='utf-8')
 p=ROOT/'.gitignore';s=p.read_text(encoding='utf-8');addition='\n# Local source snapshots and raw text are not public deliverables.\ndata/review/a3_evidence/\ndata/review/a3_group1_evidence/\ndata/review/final_evidence/\n!data/review/manual_review_2026-12-03_v5_public.xlsx\n';s+=addition if 'a3_evidence/' not in s else '';p.write_text(s,encoding='utf-8')
if __name__=='__main__':main()
