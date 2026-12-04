"""Prepare v6 workbook generation without overwriting the v5 snapshot."""
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def main():
 p=ROOT/'scripts/build_review_workbook.py';s=p.read_text(encoding='utf-8')
 s=s.replace('manual_review_2026-12-03_v5','manual_review_2026-12-03_v6').replace('v5：A0–A3全部决策；v1–v4保留','v6：恢复外部检索后复核；v1–v5保留')
 if 'def raw_decision_for' not in s:
  s=s.replace('def decision_for(candidate: dict)', 'def raw_decision_for(candidate: dict)')
  anchor='\ndef style_sheet(sheet, widths: dict[int, float], freeze: str = "A2") -> None:'
  wrapper='''
LIBRARY_CURRENT = {b["id"]: b for b in json.loads((ROOT / "data" / "books.json").read_text(encoding="utf-8"))["books"]}


def decision_for(candidate: dict) -> tuple[str, ...]:
    """Keep decision identity, but project current verified library fields."""
    result = raw_decision_for(candidate)
    target = LIBRARY_CURRENT.get(result[2])
    if target and result[1] in ("通过", "合并"):
        if target["review_status"] != "approved":
            return ("已归档", "补充资料", "", "", "", "", "未确认", result[7], "未核对", "关联书目本轮外核尚有未解冲突，暂不公开。 " + target.get("notes", ""))
        return (result[0], result[1], result[2], target.get("edition", result[3]), target["isbn"], target.get("translator", ""),
                f"编辑建议{target['age_min']}–{target['age_max']}岁", 
                result[7] + "；" + "; ".join(target["source_urls"]), result[8],
                result[9] + "；当前书库注记：" + target.get("notes", ""))
    return result

'''
  assert anchor in s;s=s.replace(anchor,'\n'+wrapper+anchor)
 s=s.replace('["A3回填", "12条：1条单册入库；11条证据不足归档补充资料。"],','["A3回填", f"12条：{sum(decision_for(r)[1]==\'通过\' for r in enriched if r[\'tier\']==\'A3\')}条单册入库；其余已说明缺项归档。"],')
 s=s.replace('["证据边界", "Evidence 工作表含 B 层平台片段，仅用于本地人工复核；公开仓库或公开报告不要复制这些片段。"],','["证据边界", "Evidence 工作表含 B 层平台片段，仅用于本地人工复核；公开仓库或公开报告不要复制这些片段。外部复核支持的字段见 External Audit，不将partial当完整版权页核实。"],')
 # New sheet carries only bounded factual evidence, not full external text.
 marker='    workbook.save(OUT_XLSX)'
 if 'workbook.create_sheet("External Audit")' not in s:
  section='''    external_path = ROOT / "data" / "review" / "external_audit_final.json"
    external_records = json.loads(external_path.read_text(encoding="utf-8"))["records"] if external_path.exists() else []
    external = workbook.create_sheet("External Audit")
    external.append(["id", "title", "library_status", "external_status", "checked_fields", "actual_source_urls", "evidence", "unresolved_fields"])
    for record in external_records:
        book = library_by_id.get(record["id"], {})
        external.append([record["id"], book.get("title", ""), book.get("review_status", ""), record.get("status", ""),
                         "; ".join(record.get("checked_fields", [])), "; ".join(record.get("actual_source_urls", [])),
                         record.get("evidence", ""), "; ".join(record.get("unresolved_fields", []))])
    style_sheet(external, {1: 30, 2: 30, 3: 16, 4: 20, 5: 40, 6: 75, 7: 85, 8: 45})

'''
  s=s.replace(marker,section+marker)
 s=s.replace('"Risk Triage", "Evidence"]','"Risk Triage", "Evidence", "External Audit"]')
 p.write_text(s,encoding='utf-8')
 p=ROOT/'scripts/make_public_workbook.py';s=p.read_text(encoding='utf-8').replace('manual_review_2026-12-03_v5','manual_review_2026-12-03_v6');p.write_text(s,encoding='utf-8')
 p=ROOT/'.gitignore';s=p.read_text(encoding='utf-8')
 if '!data/review/manual_review_2026-12-03_v6_public.xlsx' not in s:s+='\n!data/review/manual_review_2026-12-03_v6_public.xlsx\n'
 p.write_text(s,encoding='utf-8')
 print('Prepared v6; v5 files left unchanged')
if __name__=='__main__':main()
