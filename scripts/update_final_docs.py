import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def update(name,replacements):
 p=ROOT/name;s=p.read_text(encoding='utf-8')
 for a,b in replacements:s=s.replace(a,b)
 p.write_text(s,encoding='utf-8')
update('README.md',[
 ('A0/A1/A2 审核后公开 84 本','A0–A3 审核后公开 85 本'),
 ('A0/A1/A2 定版入库：跨平台 6 条、A1 单册 10 条、A2 单册 58 条完成，审核工作簿 v4 可追溯','A0–A3 全部 162 条候选形成决策；A3 新增 1 条、11 条补证归档，审核工作簿 v5 可追溯'),
 ('## 文档入口','## 最终审核状态\n\n书库 91 条：85 approved、6 pending（不公开）；候选 162 条：73通过、7合并、22排除、60补证归档。全库本地一致性、内容安全和数据包复核已完成；不冒充逐本外部版权页重验。\n\n- [A3逐条定版/归档](data/review/a3_finalization_2026-12-04.md)\n- [全库最终复核](data/review/final_library_audit_2026-12-04.md)\n- 当前公开台账：`data/review/manual_review_2026-12-03_v5_public.xlsx`\n\n## 文档入口')])
update('docs/HANDOFF.md',[
 ('> 交接日期：2026-12-03','> 交接日期：2026-12-04'),
 ('> 项目阶段：网页版首版完成，四平台首轮调研完成，候选书目待人工审核','> 项目阶段：网页版首版完成，A0–A3全部候选形成决策，全库本地最终复核完成；归档项和6条pending待补具体版证据'),
 ('| 公共书库 | 84 本已发布 + 6 本待核 | A0/A1/A2 定版完成；90 条记录中 84 条 approved |','| 公共书库 | 85 本已发布 + 6 本待核 | A0–A3定版完成；91条记录中85条approved；全库本地一致性复核通过 |'),
 ('| 候选书目 | 162 个 | 全部 `needs_review`，未自动发布 |','| 候选书目 | 162 个 | 原始采集状态保持历史needs_review；最终决策为73通过、7合并、22排除、60补证归档 |'),
 ('| 人工审核队列 | A0/A1/A2 已定版 | v4 工作簿已回填 A0 12 + A1 63 + A2 75 条；A3 待审 |','| 人工审核队列 | A0–A3全部决策 | v5工作簿已回填A0 12 + A1 63 + A2 75 + A3 12；无待审核 |'),
 ('manual_review_2026-12-03_v4_public.xlsx','manual_review_2026-12-03_v5_public.xlsx'),('manual_review_2026-12-03_v4.csv','manual_review_2026-12-03_v5.csv'),('manual_review_2026-12-03_v4.xlsx','manual_review_2026-12-03_v5.xlsx'),
 ('`A0`、`A1`、`A2` 共 150 条已处理；A2 的 75 条中 58 条定版入库、1 条合并、2 条排除、14 条归档补证。下一步从 `A3` 开始；','`A0`–`A3` 共162条已形成决策；A3的12条中1条定版入库、11条补证归档。下一步只针对归档和pending补证；'),
 ('- [x] 已完成 `A2` 75 条审核（v4）：58 条入库、1 条合并、2 条排除、14 条归档补证','- [x] 已完成 `A2` 75 条审核（历史v4）：58 条入库、1 条合并、2 条排除、14 条归档补证\n- [x] 已完成 `A3` 12条审核（v5）：1条入库、11条补证归档\n- [x] 全库91条本地最终复核通过；修正13条记录；85条公开数据与台账一致；外部逐本重验边界见最终报告')])
update('data/review/manual_review_2026-12-03.md',[
 ('> 状态：A0/A1/A2 已定版并回填书库；A3 待审。v1–v3 工作簿保留，当前主工作簿为 `_v4.xlsx`','> 当前状态：A0–A3共162条均已形成决策，书库85 approved + 6 pending。v1–v4保留，当前主工作簿为 `_v5.xlsx`。最终结论见 `final_library_audit_2026-12-04.md`；下文含历史研究线索，不替代最终版本。'),
 ('manual_review_2026-12-03_v4_public.xlsx','manual_review_2026-12-03_v5_public.xlsx'),('manual_review_2026-12-03_v4.csv','manual_review_2026-12-03_v5.csv'),('manual_review_2026-12-03_v4.xlsx','manual_review_2026-12-03_v5.xlsx')])
update('data/review/a2_finalization_2026-12-04.md',[('# A2 审核与定版记录（2026-12-04）','# A2 审核与定版记录（2026-12-04）\n\n> 历史阶段快照。当前A3及全库最终结果见 `a3_finalization_2026-12-04.md`、`final_library_audit_2026-12-04.md`；当前书库85 approved + 6 pending，主台账v5。')])
update('data/review/a1_finalization_2026-12-04.md',[('> 历史阶段记录。A2 完成后当前书库为 90 条：84 approved、6 pending；A2 结果见 `a2_finalization_2026-12-04.md`。','> 历史阶段记录。当前A3完成后书库为91条：85 approved、6 pending；最新结论见 `final_library_audit_2026-12-04.md`。')])
update('docs/DATA_SCHEMA.md',[('`editorial_seed` 或 `cross_platform_review`','`editorial_seed`、`cross_platform_review`、`a1_review`、`a2_review`、`a3_review`等已审核来源'),('| `published_year` | integer | 否 |','| `published_year` | integer | 是 |'),('## 7. 校验与回滚','## 7. 校验与回滚\n\n最终台账联动复核可运行 `python scripts/audit_final_library.py`；它校验162条决策关联及公开数据，不代替外部书目核查。')])
print('Updated current documentation; historical snapshots preserved.')
