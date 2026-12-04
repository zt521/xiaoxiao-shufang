#!/usr/bin/env python3
"""Apply the A3 platform-content review to data/books.json.

Scope: content only. Five A3 books get a rewritten summary (and one why_read) plus
platform source URLs and a notes line. Bibliographic identity, status, age, minutes and
difficulty are untouched.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
R = ROOT / "data" / "review"
TODAY = "2026-12-04"
BANNED_URL_FRAGMENT = "9780805017908"
FROZEN_IDENTITY = ("author", "illustrator", "publisher", "isbn", "published_year")
NO_HEDGE = ("edition", "summary", "why_read", "reading_tip")
ALLOWED = set(["summary", "why_read", "reading_tip", "notes", "source_urls"])


def dump(path, payload):
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def index_by_id(payload):
    return dict((book["id"], book) for book in payload["books"])


def main():
    audit = json.loads((R / "a3_platform_content.json").read_text(encoding="utf-8"))
    books_path = ROOT / "data" / "books.json"
    data = json.loads(books_path.read_text(encoding="utf-8"))
    by_id = index_by_id(data)

    baseline_dir = R / "audit_evidence" / "a3_platform_baseline"
    baseline_dir.mkdir(parents=True, exist_ok=True)
    if not (baseline_dir / "manifest.json").exists():
        blob = books_path.read_bytes()
        (baseline_dir / "books.json").write_bytes(blob)
        dump(baseline_dir / "manifest.json", dict(books_json=hashlib.sha256(blob).hexdigest()))
    before = json.loads((baseline_dir / "books.json").read_text(encoding="utf-8"))
    before_by_id = index_by_id(before)

    records = audit["records"]
    assert len(records) == 5
    changes = []
    for record in records:
        book_id = record["id"]
        assert book_id in by_id, "unknown book id " + book_id
        book = by_id[book_id]
        assert book["review_status"] == "approved", book_id + ": only approved records"
        assert book.get("source_type") == "a3_review", book_id + ": not an A3 record"

        new_values = dict(record["field_changes"])
        assert set(new_values) <= ALLOWED, book_id + ": unexpected keys " + str(sorted(new_values))
        for field, value in new_values.items():
            assert isinstance(value, str) and value.strip(), book_id + ": empty " + field
            if field in NO_HEDGE:
                assert "待核" not in value and "两说" not in value, book_id + ": hedge in " + field

        platform_urls = [src["url"] for src in record["platform_sources"]]
        assert all(url.startswith("http") for url in platform_urls), book_id + ": bad source url"
        merged_urls = list(dict.fromkeys(list(book["source_urls"]) + platform_urls))

        notes = book.get("notes", "").rstrip()
        add = record["notes_add"].strip()
        if add and add not in notes:
            notes = (notes + " " + add).strip()

        delta = dict()
        for field, value in new_values.items():
            if book.get(field) != value:
                delta[field] = dict(old=book.get(field), new=value)
                book[field] = value
        if merged_urls != book["source_urls"]:
            delta["source_urls"] = dict(old=book["source_urls"], new=merged_urls)
            book["source_urls"] = merged_urls
        if notes != book.get("notes", ""):
            delta["notes"] = dict(old=book.get("notes", ""), new=notes)
            book["notes"] = notes

        assert book["source_urls"], book_id + ": empty source_urls"
        assert all(BANNED_URL_FRAGMENT not in url for url in book["source_urls"]), book_id + ": banned ISBN URL"
        for field in FROZEN_IDENTITY:
            assert book[field] == before_by_id[book_id][field], book_id + ": frozen field changed " + field
        assert book["review_status"] == before_by_id[book_id]["review_status"], book_id + ": status changed"
        assert delta, book_id + ": nothing to change"
        changes.append(dict(id=book_id, title=book["title"], fields=delta))

    touched = set(change["id"] for change in changes)
    assert len(changes) == 5, "expected 5 touched records, got %d" % len(changes)
    for book in data["books"]:
        if book["id"] in touched:
            continue
        assert book == before_by_id[book["id"]], "unexpected change outside scope: " + book["id"]

    data["updated_at"] = TODAY
    dump(books_path, data)

    statuses = dict()
    for book in data["books"]:
        statuses[book["review_status"]] = statuses.get(book["review_status"], 0) + 1
    log = dict(
        date=TODAY,
        source="data/review/a3_platform_content.json",
        scope="A3 五本内容层复核；只改 summary/why_read/notes/source_urls，无状态与身份字段变更",
        audit_status_counts=audit["status_counts"],
        library_total=len(data["books"]),
        library_statuses=statuses,
        changed_records=len(changes),
        records=changes,
        books_sha256_before=hashlib.sha256((baseline_dir / "books.json").read_bytes()).hexdigest(),
        books_sha256_after=hashlib.sha256(books_path.read_bytes()).hexdigest(),
    )
    dump(R / "a3_platform_content_applied.json", log)
    summary = dict((k, log[k]) for k in ("library_total", "library_statuses", "changed_records", "books_sha256_after"))
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
