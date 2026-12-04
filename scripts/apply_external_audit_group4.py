#!/usr/bin/env python3
"""Apply the group-4 external bibliographic audit to data/books.json.

Differences from group 3:
  * Group 4 rewrites visible text (summary / why_read / reading_tip) for 20 records
    because the stored plot summaries did not match the same-ISBN page descriptions.
  * No status transition is allowed. `published_year` may still only be filled when it
    was 0; every group-4 record already had a year, so none may change.
  * Identity fields (author / illustrator / publisher / isbn) are frozen.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
R = ROOT / "data" / "review"
TODAY = "2026-12-04"
BANNED_URL_FRAGMENT = "9780805017908"
FROZEN_IDENTITY = ("author", "illustrator", "publisher", "isbn")
ALLOWED = {
    "author", "illustrator", "translator", "original_title", "publisher",
    "published_year", "isbn", "edition", "summary", "why_read", "reading_tip",
    "tags", "notes", "source_urls", "review_status",
}
# Visible fields that must never carry an unresolved marker into the page.
NO_HEDGE = ("edition", "summary", "why_read", "reading_tip")


def dump(path: Path, payload) -> None:
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    audit = json.loads((R / "external_audit_group4.json").read_text(encoding="utf-8"))
    books_path = ROOT / "data" / "books.json"
    data = json.loads(books_path.read_text(encoding="utf-8"))
    by_id ={ book["id"]: book for book in data["books"]}

    baseline_dir = R / "audit_evidence" / "group4_baseline"
    baseline_dir.mkdir(parents=True, exist_ok=True)
    if not (baseline_dir / "manifest.json").exists():
        blob = books_path.read_bytes()
        (baseline_dir / "books.json").write_bytes(blob)
        dump(baseline_dir / "manifest.json", {"books.json": hashlib.sha256(blob).hexdigest()})
    before = json.loads((baseline_dir / "books.json").read_text(encoding="utf-8"))
    before_by_id ={ book["id"]: book for book in before["books"]}

    records = audit["records"]
    assert len(records) == 22
    changes = []
    for record in records:
        book_id = record["id"]
        assert book_id in by_id, "unknown book id " + book_id
        book = by_id[book_id]
        assert book["review_status"] == "approved", book_id + ": group 4 only touches approved records"
        rec = record["recommended_changes"]
        unknown = set(rec) - ALLOWED
        assert not unknown, book_id + ": unexpected keys " + str(sorted(unknown))
        assert "review_status" not in rec, book_id + ": group 4 must not change status"
        delta = {}
        for field, new_value in rec.items():
            old_value = book.get(field)
            if old_value == new_value:
                continue
            if field in FROZEN_IDENTITY:
                raise AssertionError(book_id + ": refusing to change frozen identity field " + field)
            if field == "published_year":
                assert old_value == 0 and isinstance(new_value, int) and new_value > 0, \
                    book_id + ": published_year may only be filled when previously missing"
            if field in NO_HEDGE:
                assert "待核" not in new_value and "两说" not in new_value, \
                    book_id + ": unresolved marker leaked into " + field
            book[field] = new_value
            delta[field] = {"old": old_value, "new": new_value}
        if not delta:
            continue
        assert book["source_urls"], book_id + ": empty source_urls"
        assert all(BANNED_URL_FRAGMENT not in url for url in book["source_urls"]), book_id + ": banned ISBN URL"
        changes.append({"id": book_id, "title": book["title"], "fields": delta})

    touched ={ change["id"] for change in changes}
    assert len(changes) == 22, "expected 22 touched records, got %d" % len(changes)
    for book in data["books"]:
        if book["id"] in touched:
            continue
        assert book == before_by_id[book["id"]], "unexpected change outside audit scope: " + book["id"]

    data["updated_at"] = TODAY
    dump(books_path, data)

    statuses = {}
    for book in data["books"]:
        statuses[book["review_status"]] = statuses.get(book["review_status"], 0) + 1
    log = {
        "date": TODAY,
        "source": "data/review/external_audit_group4.json",
        "scope": "全库外部书目复验第4组22条；仅按 recommended_changes 改字段，无状态变更",
        "audit_status_counts": audit["status_counts"],
        "library_total": len(data["books"]),
        "library_statuses": statuses,
        "changed_records": len(changes),
        "records": changes,
        "books_sha256_before": hashlib.sha256((baseline_dir / "books.json").read_bytes()).hexdigest(),
        "books_sha256_after": hashlib.sha256(books_path.read_bytes()).hexdigest(),
    }
    dump(R / "external_audit_group4_applied.json", log)
    summary ={ k: log[k] for k in ("library_total", "library_statuses", "changed_records", "books_sha256_after")}
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
