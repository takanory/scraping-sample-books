"""Generate book list and detail pages (MyST Markdown) from books.csv."""

import csv
import math
import re
from datetime import date
from pathlib import Path

from sphinx.application import Sphinx

CSV_NAME = "books.csv"
OUTPUT_DIR = "books"
PER_PAGE = 21
MISSING = "-"

_MD_SPECIAL = re.compile(r"([\\`*_\[\]{}<>#|!~])")


def escape(text: str) -> str:
    """Escape Markdown special characters so CSV text renders literally."""
    return _MD_SPECIAL.sub(r"\\\1", text)


def load_books(csv_path: Path) -> list[dict[str, str]]:
    """Load books from CSV, assign a slug to each, and sort by release date (newest first)."""
    with csv_path.open(encoding="utf-8", newline="") as f:
        books = []
        for row_no, row in enumerate(csv.DictReader(f), start=1):
            row = {k: (v or "").strip() for k, v in row.items()}
            row["slug"] = row["ISBN"] or f"book-{row_no}"
            books.append(row)
    # reverse=True keeps CSV order for books with the same release date
    books.sort(key=lambda b: b["発売日"], reverse=True)
    return books


def format_price(value: str) -> str:
    """Format a price as e.g. "3,520円"."""
    return f"{int(value):,}円" if value else MISSING


def format_release_date(value: str) -> str:
    """Format an ISO date as e.g. "2026年3月16日 発売"."""
    if not value:
        return MISSING
    d = date.fromisoformat(value)
    return f"{d.year}年{d.month}月{d.day}日 発売"


def format_pages(value: str) -> str:
    """Format a page count as e.g. "592ページ"."""
    return f"{value}ページ" if value else MISSING


def or_missing(value: str) -> str:
    """Return the escaped value, or the missing-value marker if empty."""
    return escape(value) if value else MISSING


def render_detail(book: dict[str, str], page_no: int) -> str:
    """Render the detail page Markdown for a book listed on the given page."""
    title = escape(book["タイトル"])
    url = book["書籍URL"]
    fields = [
        ("book-author", "著者", f"[{or_missing(book['著者'])}]"),
        ("book-price", "価格", f"[{format_price(book['価格'])}]"),
        ("book-release-date", "発売日", f"[{or_missing(book['発売日'])}]"),
        ("book-format", "判型", f"[{or_missing(book['判型'])}]"),
        ("book-pages", "ページ数", f"[{format_pages(book['ページ数'])}]"),
        ("book-isbn", "ISBN", f"[{or_missing(book['ISBN'])}]"),
        ("book-url", "書籍URL", f"[{url}]({url})" if url else f"[{MISSING}]"),
    ]
    lines = [
        "---",
        "orphan: true",
        "---",
        "",
        f"# {title}",
        "",
        f":::{{image}} {book['画像URL']}",
        f":alt: {book['タイトル']}",
        ":class: book-image",
        ":::",
        "",
        ":::{div} book-detail",
        "",
    ]
    # Each value is a span/link with a class so it can be scraped without the <dt> label
    for cls, label, value in fields:
        lines += [label, f": {value}{{.{cls}}}", ""]
    lines += [
        ":::",
        "",
        f"[書籍一覧に戻る](../page{page_no}.md){{.back-to-list}}",
        "",
    ]
    return "\n".join(lines)


def render_pagination(page_no: int, total_pages: int) -> list[str]:
    """Render the pager (prev / page numbers / next) as Markdown lines."""
    items = []
    if page_no > 1:
        items.append(f"[« 前へ](page{page_no - 1}.md){{.page-prev}}")
    for n in range(1, total_pages + 1):
        if n == page_no:
            items.append(f"[{n}]{{.page-current}}")
        else:
            items.append(f"[{n}](page{n}.md){{.page-link}}")
    if page_no < total_pages:
        items.append(f"[次へ »](page{page_no + 1}.md){{.page-next}}")
    return [":::{div} pagination", " ".join(items), ":::"]


def render_list(books: list[dict[str, str]], page_no: int, total_pages: int) -> str:
    """Render a list page Markdown with a card grid and the pager."""
    lines = [
        f"# 書籍一覧 ({page_no}/{total_pages})",
        "",
        "::::::{grid} 1 2 3 3",
        ":gutter: 3",
        "",
    ]
    for book in books:
        title = escape(book["タイトル"])
        lines += [
            f":::::{{grid-item-card}} {title}",
            f":img-top: {book['画像URL']}",
            f":img-alt: {book['タイトル']}",
            f":link: detail/{book['slug']}",
            ":link-type: doc",
            ":class-card: book-card",
            ":class-title: book-title",
            "",
            "::::{div} book-price",
            format_price(book["価格"]),
            "::::",
            "",
            "::::{div} book-release-date",
            format_release_date(book["発売日"]),
            "::::",
            ":::::",
            "",
        ]
    lines += ["::::::", ""]
    lines += render_pagination(page_no, total_pages)
    lines.append("")
    return "\n".join(lines)


def write_if_changed(path: Path, content: str) -> None:
    """Write only when content differs, so incremental builds skip unchanged pages."""
    if path.exists() and path.read_text(encoding="utf-8") == content:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def generate(app: Sphinx) -> None:
    """Generate list and detail pages under the books/ directory and remove stale ones."""
    srcdir = Path(app.srcdir)
    out_dir = srcdir / OUTPUT_DIR
    books = load_books(srcdir / CSV_NAME)
    total_pages = max(1, math.ceil(len(books) / PER_PAGE))

    outputs: dict[Path, str] = {}
    for page_no in range(1, total_pages + 1):
        page_books = books[(page_no - 1) * PER_PAGE : page_no * PER_PAGE]
        outputs[out_dir / f"page{page_no}.md"] = render_list(
            page_books, page_no, total_pages
        )
        for book in page_books:
            outputs[out_dir / "detail" / f"{book['slug']}.md"] = render_detail(
                book, page_no
            )

    for path, content in outputs.items():
        write_if_changed(path, content)

    if out_dir.exists():
        for stale in out_dir.rglob("*.md"):
            if stale not in outputs:
                stale.unlink()


def setup(app: Sphinx) -> dict:
    """Register the page generator as a Sphinx extension."""
    app.connect("builder-inited", generate)
    return {"parallel_read_safe": True, "parallel_write_safe": True}
