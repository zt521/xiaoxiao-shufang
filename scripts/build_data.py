#!/usr/bin/env python3
"""Validate data/books.json and generate the no-build browser bundle data/books.js."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data" / "books.json"
TARGET = ROOT / "data" / "books.js"
REQUIRED = {
    "id", "title", "author", "age_min", "age_max", "categories", "tags",
    "summary", "why_read", "reading_tip", "minutes", "difficulty", "cover_url",
    "isbn", "source_type", "source_urls", "review_status", "featured", "added_at",
}


def fail(message: str) -> None:
    print(f"ERROR: {message}", file=sys.stderr)
    raise SystemExit(1)


def main() -> None:
    data = json.loads(SOURCE.read_text(encoding="utf-8"))
    if data.get("schema_version") != 1:
        fail("schema_version must be 1")
    books = data.get("books")
    if not isinstance(books, list) or not books:
        fail("books must be a non-empty list")

    seen: set[str] = set()
    for index, book in enumerate(books):
        where = f"books[{index}]"
        missing = REQUIRED - book.keys()
        if missing:
            fail(f"{where} missing fields: {', '.join(sorted(missing))}")
        if book["review_status"] != "approved":
            continue
        if book["id"] in seen:
            fail(f"duplicate approved id: {book['id']}")
        seen.add(book["id"])
        if not isinstance(book["age_min"], int) or not isinstance(book["age_max"], int):
            fail(f"{where}: age_min/age_max must be integers")
        if not (0 <= book["age_min"] <= book["age_max"] <= 6):
            fail(f"{where}: invalid age range")
        if not book["title"] or not book["author"]:
            fail(f"{where}: title and author are required")
        if not isinstance(book["categories"], list) or not book["categories"]:
            fail(f"{where}: categories must be a non-empty list")
        if not isinstance(book["source_urls"], list):
            fail(f"{where}: source_urls must be a list")
        if not isinstance(book["minutes"], int) or book["minutes"] <= 0:
            fail(f"{where}: minutes must be a positive integer")
        for field in ("summary", "why_read", "reading_tip"):
            if not isinstance(book[field], str) or len(book[field].strip()) < 10:
                fail(f"{where}: {field} needs meaningful text")
        isbn = book["isbn"]
        if isbn and (len(isbn) != 13 or not isbn.isdigit()):
            fail(f"{where}: ISBN must be empty or 13 digits")

    payload = json.dumps([book for book in books if book.get("review_status") == "approved"], ensure_ascii=False, separators=(",", ":"))
    TARGET.write_text("window.LITTLE_SHELF_BOOKS = " + payload + ";\n", encoding="utf-8")
    approved = sum(book.get("review_status") == "approved" for book in books)
    print(f"OK: {approved} approved books; wrote {TARGET.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
