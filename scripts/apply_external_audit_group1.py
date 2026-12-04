#!/usr/bin/env python3
"""Apply the group-1 external bibliographic audit to data/books.json.

Rules enforced here, so a rerun cannot quietly widen the change set:

* only fields the audit explicitly recommends are touched;
* the only allowed status transition is pending -> approved;
* for books already approved, identity fields (author/illustrator/publisher/
  published_year/isbn) must not change;
* source_urls end up non-empty and never carry the known-wrong ISBN;
* a pre-change baseline and a field-level change log are written next to the
  other audit evidence.

Writes data/books.json, data/review/external_audit_group1_applied.json and
data/review/audit_evidence/group1_baseline/.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
R = ROOT / "data" / "review"
TODAY = "2026-12-04"
BANNED_URL_FRAGMENT = "9780805017908"
IDENTITY = ("author", "illustrator", "publisher", "published_year", "isbn")
ALLOWED = {
    "author", "illustrator", "translator", "original_title", "publisher",
    "published_year", "isbn", "edition", "summary", "tags", "notes",
    "source_urls", "review_status",
}


def dump(path: Path, payload) -> None:
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    audit = json.loads((R / "external_audit_group1.json").read_text(encoding="utf-8-sig"))
    books_path = ROOT / "data" / "books.json"
    data = json.loads(books_path.read_text(encoding="utf-8"))
    by_id = {book["id"]: book for book in data["books"]}

    baseline_dir = R / "audit_evidence" / "group1_baseline"
    baseline_dir.mkdir(parents=True, exist_ok=True)
    if not (baseline_dir / "manifest.json").exists():
        blob = books_path.read_bytes()
        (baseline_dir / "books.json").write_bytes(blob)
        dump(baseline_dir / "manifest.json", {"books.json": hashlib.sha256(blob).hexdigest()})
    before = json.loads((baseline_dir / "books.json").read_text(encoding="utf-8"))
    before_by_id = {book["id"]: book for book in before["books"]}

    records = audit["records"]
    assert len(records) == 23, "group 1 must cover 23 records"
    changes = []
    for record in records:
        book_id = record["id"]
        assert book_id in by_id, f"unknown book id {book_id}"
        book = by_id[book_id]
        rec = record["recommended_changes"]
        unknown = set(rec) - ALLOWED - {"tags_review"}
        assert not unknown, f"{book_id}: unexpected keys {unknown}"
        delta = {}
        for field, new_value in rec.items():
            if field == "tags_review":
                assert "纸板书" in book["tags"], f"{book_id}: expected 纸板书 tag to remove"
                old_tags = list(book["tags"])
                book["tags"] = [tag for tag in book["tags"] if tag != "纸板书"]
                delta["tags"] = {"old": old_tags, "new": book["tags"]}
                continue
            old_value = book.get(field)
            if old_value == new_value:
                continue
            if field == "review_status":
                assert old_value == "pending" and new_value == "approved", f"{book_id}: illegal status transition"
            if field in IDENTITY:
                assert book["review_status"] == "pending", f"{book_id}: identity change on an approved book"
            book[field] = new_value
            delta[field] = {"old": old_value, "new": new_value}
        if not delta:
            continue
        if book["review_status"] == "approved":
            assert book["source_urls"], f"{book_id}: empty source_urls on an approved book"
        assert all(BANNED_URL_FRAGMENT not in url for url in book["source_urls"]), f"{book_id}: banned ISBN URL"
        changes.append({"id": book_id, "title": book["title"], "status": book["review_status"], "fields": delta})

    assert len(changes) == 23, f"expected 23 touched records, got {len(changes)}"

    # Everything outside the audited 23 stays byte-identical.
    for book in data["books"]:
        if book["id"] in {c["id"] for c in changes}:
            continue
        assert book == before_by_id[book["id"]], f"unexpected change outside audit scope: {book['id']}"

    data["updated_at"] = TODAY
    dump(books_path, data)

    status_counts = {}
    for book in data["books"]:
        status_counts[book["review_status"]] = status_counts.get(book["review_status"], 0) + 1
    log = {
        "date": TODAY,
        "source": "data/review/external_audit_group1.json",
        "scope": "全库外部书目复验第1组23条；仅按 recommended_changes 改字段",
        "audit_status_counts": audit["status_counts"],
        "library_total": len(data["books"]),
        "library_statuses": status_counts,
        "changed_records": len(changes),
        "status_promotions": [c["id"] for c in changes if c["fields"].get("review_status")],
        "records": changes,
        "books_sha256_before": hashlib.sha256((baseline_dir / "books.json").read_bytes()).hexdigest(),
        "books_sha256_after": hashlib.sha256(books_path.read_bytes()).hexdigest(),
    }
    dump(R / "external_audit_group1_applied.json", log)
    print(json.dumps({k: log[k] for k in ("library_total", "library_statuses", "changed_records", "status_promotions", "books_sha256_after")}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
