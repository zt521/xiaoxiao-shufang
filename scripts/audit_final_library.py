"""Exhaustive local integrity checks; not an external bibliographic re-certification.

Reads the current v10 workbook, keeps v9 as the previous snapshot, and never claims a
per-book page-by-page reading that did not happen.
"""
import collections
import csv
import hashlib
import json
from pathlib import Path

from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]
R = ROOT / "data" / "review"
CURRENT = R / "manual_review_2026-12-03_v14.xlsx"
PREVIOUS = R / "manual_review_2026-12-03_v13.xlsx"
PUBLIC = R / "manual_review_2026-12-03_v14_public.xlsx"
CURRENT_CSV = R / "manual_review_2026-12-03_v14.csv"
REOPENED = {
    "a3-farm-sounds",
    "a3-i-like-myself",
    "a3-i-am-a-cat",
    "a3-my-lucky-day",
    "a3-where-is-my-tooth",
}


def read_queue(path):
    workbook = load_workbook(path, data_only=False)
    sheet = workbook["Review Queue"]
    heads = [cell.value for cell in sheet[1]]
    rows = [dict(zip(heads, row)) for row in sheet.iter_rows(min_row=2, values_only=True)]
    return workbook, heads, rows


def main():
    data = json.loads((ROOT / "data" / "books.json").read_text(encoding="utf-8"))
    books = data["books"]
    byid = {book["id"]: book for book in books}
    approved = [book for book in books if book["review_status"] == "approved"]

    workbook, heads, queue = read_queue(CURRENT)
    assert len(queue) == 162 and len({row["candidate_id"] for row in queue}) == 162
    assert all(row["decision"] != "待审核" and row["human_status"] != "待审核" for row in queue)
    assert sum(row["tier"] == "A3" for row in queue) == 12
    assert sum(row["tier"] == "A3" and row["decision"] == "通过" for row in queue) == 6
    assert sum(row["tier"] == "A3" and row["decision"] == "补充资料" for row in queue) == 6
    for row in queue:
        if row["decision"] in ("通过", "合并"):
            book = byid[row["library_book_id"]]
            assert book["review_status"] == "approved"
            assert row["isbn"] == book["isbn"]
            assert row["verified_title"] == book["title"]
            assert (row["translator"] or "") == book.get("translator", "")
        else:
            assert not row["library_book_id"]

    # v6 remains the previous snapshot. Non-A3 decisions must not move, except for the
    # two books the group-1 external audit promoted from pending to approved.
    promoted = {"who-is-hiding", "pu-pu-pu"}
    previous_workbook, _, previous_rows = read_queue(PREVIOUS)
    previous = {row["candidate_id"]: row for row in previous_rows}
    for row in queue:
        if row["tier"] == "A3":
            continue
        prior = previous[row["candidate_id"]]
        if prior["library_book_id"] in promoted:
            assert row["decision"] in ("通过", "合并") and row["library_book_id"] == prior["library_book_id"]
            continue
        assert row["decision"] == prior["decision"]
        assert row["library_book_id"] == prior["library_book_id"]
    assert previous["mc-三只小猪的真实故事"]["decision"] == "通过"
    previous_workbook.close()
    workbook.close()

    public = load_workbook(PUBLIC, read_only=True, data_only=False)
    assert "Evidence" not in public.sheetnames
    assert list(public["Review Queue"].values) == [tuple(heads)] + [
        tuple(row[head] for head in heads) for row in queue
    ]
    public.close()

    with CURRENT_CSV.open(encoding="utf-8-sig") as handle:
        csv_rows = list(csv.DictReader(handle))
    assert len(csv_rows) == 162
    assert [row["candidate_id"] for row in csv_rows] == [row["candidate_id"] for row in queue]

    bundle = (ROOT / "data" / "books.js").read_text(encoding="utf-8")
    payload = json.loads(bundle[len("window.LITTLE_SHELF_BOOKS = "):-2])
    assert payload == approved

    assert len(books) == 96 and len(approved) == 95
    assert sum(book["review_status"] == "pending" for book in books) == 0
    assert len({book["isbn"] for book in books if book["isbn"]}) == sum(bool(book["isbn"]) for book in books)

    external_ids = set()
    for path in sorted(R.glob("external_audit_group*.json")):
        payload = json.loads(path.read_text(encoding="utf-8-sig"))
        external_ids |= {record["id"] for record in payload.get("records", [])}

    from build_data import AGE_BANDS, valid_isbn13

    rows = []
    for book in books:
        assert not book["isbn"] or valid_isbn13(book["isbn"])
        assert (book["age_min"], book["age_max"]) in AGE_BANDS
        assert not book["cover_url"]
        assert all("9780805017908" not in url for url in book["source_urls"])
        if book["id"] in REOPENED:
            assert book["evidence_scope"] and isinstance(book["unresolved_fields"], list)
        content_review = book.get("evidence_scope") or "本地一致性与编辑字段复核；未做逐本外部版权页重验"
        external = "见 External Audit" if book["id"] in external_ids else "未在本轮外部复核范围"
        rows.append(
            {
                "id": book["id"],
                "title": book["title"],
                "status": book["review_status"],
                "isbn": book["isbn"],
                "age_band": f"{book['age_min']}-{book['age_max']}",
                "local_integrity": "通过",
                "content_review": content_review,
                "external_reverification": external,
                "public": book["review_status"] == "approved",
                "notes": book.get("notes", ""),
            }
        )
    with (R / "final_library_audit_2026-12-04.csv").open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    stats = {
        "library_total": len(books),
        "approved": len(approved),
        "pending": 0,
        "candidates": len(queue),
        "decisions": dict(collections.Counter(row["decision"] for row in queue)),
        "tier_decisions": {
            tier: dict(collections.Counter(row["decision"] for row in queue if row["tier"] == tier))
            for tier in ["A0", "A1", "A2", "A3"]
        },
        "local_integrity": "passed",
        "external_full_reverification": False,
        "external_audit_coverage": {"audited": len(external_ids), "library": len(books)},
        "books_sha256": hashlib.sha256((ROOT / "data" / "books.json").read_bytes()).hexdigest(),
    }
    (R / "final_audit_summary.json").write_text(
        json.dumps(stats, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(stats, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
