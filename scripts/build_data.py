#!/usr/bin/env python3
"""Validate data/books.json and generate the no-build browser bundle data/books.js."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data" / "books.json"
TARGET = ROOT / "data" / "books.js"
DEFAULT_TARGET = TARGET
REQUIRED = {
    "id", "title", "author", "age_min", "age_max", "categories", "tags",
    "summary", "why_read", "reading_tip", "minutes", "difficulty", "cover_url",
    "isbn", "publisher", "published_year", "source_type", "source_urls", "review_status", "featured", "added_at",
}
AGE_BANDS = {(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6)}


def valid_isbn13(value: str) -> bool:
    if len(value) != 13 or not value.isdigit():
        return False
    checksum = sum((1 if index % 2 == 0 else 3) * int(digit) for index, digit in enumerate(value))
    return checksum % 10 == 0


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

    seen_ids: set[str] = set()
    seen_isbns: dict[str, str] = {}
    seen_titles: dict[tuple[str, str], str] = {}
    for index, book in enumerate(books):
        where = f"books[{index}]"
        if not isinstance(book, dict):
            fail(f"{where}: must be an object")
        missing = REQUIRED - book.keys()
        if missing:
            fail(f"{where} missing fields: {', '.join(sorted(missing))}")
        if not isinstance(book["id"], str) or not book["id"] or book["id"] != book["id"].strip():
            fail(f"{where}: id must be a non-empty trimmed string")
        if book["review_status"] not in ("approved", "pending", "rejected", "archived"):
            fail(f"{where}: unknown review_status")
        if not isinstance(book["isbn"], str):
            fail(f"{where}: isbn must be a string")
        if not isinstance(book["featured"], bool):
            fail(f"{where}: featured must be a boolean")
        if not isinstance(book["cover_url"], str):
            fail(f"{where}: cover_url must be a string")
        if book["id"] in seen_ids:
            fail(f"{where}: duplicate id (all statuses): {book['id']}")
        seen_ids.add(book["id"])
        isbn = book["isbn"]
        if isbn and not valid_isbn13(isbn):
            fail(f"{where}: invalid ISBN-13 checksum: {isbn}")
        for field in ("title", "author", "illustrator", "translator", "publisher", "original_title"):
            if field in book and (not isinstance(book[field], str) or book[field] != book[field].strip()):
                fail(f"{where}: {field} must be a trimmed string")
        if not isinstance(book["published_year"], int) or isinstance(book["published_year"], bool):
            fail(f"{where}: published_year must be an integer")
        if not isinstance(book["source_type"], str) or not book["source_type"]:
            fail(f"{where}: source_type is required")
        for field in ("categories", "tags", "source_urls"):
            if not isinstance(book[field], list) or not all(isinstance(item, str) for item in book[field]):
                fail(f"{where}: {field} must be a string list")
        for url in book["source_urls"]:
            from urllib.parse import urlsplit
            parts = urlsplit(url)
            if url != url.strip() or parts.scheme not in ("http", "https") or not parts.netloc:
                fail(f"{where}: source_urls must contain absolute HTTP(S) URLs")
        if "source_note" in book:
            if not isinstance(book["source_note"], str) or not book["source_note"].strip():
                fail(f"{where}: source_note must be a non-empty string")
        if "content_sources" in book:
            if not isinstance(book["content_sources"], list) or not all(isinstance(item, str) for item in book["content_sources"]):
                fail(f"{where}: content_sources must be a string list")
            for url in book["content_sources"]:
                parts = urlsplit(url)
                if url != url.strip() or parts.scheme not in ("http", "https") or not parts.netloc:
                    fail(f"{where}: content_sources must contain absolute HTTP(S) URLs")
        if book["review_status"] != "approved":
            continue
        if not isinstance(book["age_min"], int) or isinstance(book["age_min"], bool) or not isinstance(book["age_max"], int) or isinstance(book["age_max"], bool):
            fail(f"{where}: age_min/age_max must be integers")
        if (book["age_min"], book["age_max"]) not in AGE_BANDS:
            fail(f"{where}: age range must be exactly one of 0-1, 1-2, 2-3, 3-4, 4-5, 5-6")
        if not book["source_urls"] and not book.get("source_note"):
            fail(f"{where}: approved books need a source_url or a source_note")
        title_key = (book["title"].strip(), book["author"].strip())
        if title_key in seen_titles:
            fail(f"{where}: duplicate title+author with {seen_titles[title_key]}")
        seen_titles[title_key] = book["id"]
        if isbn:
            if isbn in seen_isbns:
                fail(f"{where}: duplicate ISBN with {seen_isbns[isbn]}")
            seen_isbns[isbn] = book["id"]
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
        if not isinstance(book["cover_url"], str):
            fail(f"{where}: cover_url must be a string")
        if not isinstance(book["featured"], bool):
            fail(f"{where}: featured must be a boolean")
        if book["cover_url"] and not (book["cover_url"].startswith(("https://", "http://", "assets/"))):
            fail(f"{where}: cover_url must be empty, an HTTP(S) URL, or an assets/ path")

    payload = json.dumps([book for book in books if book.get("review_status") == "approved"], ensure_ascii=False, separators=(",", ":"))
    TARGET.write_text("window.LITTLE_SHELF_BOOKS = " + payload + ";\n", encoding="utf-8")
    approved = sum(book.get("review_status") == "approved" for book in books)
    print(f"OK: {approved} approved books; wrote {TARGET.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
