#!/usr/bin/env python3
"""Create a public workbook copy without raw platform evidence."""
from pathlib import Path
from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data" / "review" / "manual_review_2026-12-03_v11.xlsx"
TARGET = ROOT / "data" / "review" / "manual_review_2026-12-03_v11_public.xlsx"

workbook = load_workbook(SOURCE)
if "Evidence" in workbook.sheetnames:
    del workbook["Evidence"]
guide = workbook["使用说明"]
guide.append(["公开版说明", "已移除 Evidence 工作表；平台原文片段仅保留在本地审核副本，不进入公开仓库。"])
workbook.save(TARGET)
check = load_workbook(TARGET, read_only=True, data_only=False)
assert "Evidence" not in check.sheetnames
assert check["Review Queue"].max_row == 163
assert check["Review Queue"].max_column == 34
check.close()
print(f"OK:{ TARGET}")
