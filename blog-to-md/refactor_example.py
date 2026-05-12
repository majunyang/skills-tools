#!/usr/bin/env python3
"""
Example: How to refactor existing fetch scripts to use blog_to_md_core.

This shows how to convert a site-specific fetch script to use the core library.
"""

from __future__ import annotations

import re
from pathlib import Path

from blog_to_md_core import main

# Site configuration (example for a WordPress blog)
BASE_URL = "https://myblog.example.com/"
ARTICLE_RE = re.compile(r"^https://myblog\.example\.com/\d{4}/\d{2}/\d{2}/[^/]+/$")
SCRIPT_DIR = Path(__file__).resolve().parent
DEFAULT_OUTPUT_DIR = SCRIPT_DIR / "myblog_markdown"

# CSS Selectors (example for WordPress)
ARTICLE_LINK_SELECTOR = "article h2 a[href]"
NEXT_PAGE_SELECTOR = "a.next[href]"
CONTENT_SELECTOR = "article .entry-content"
TITLE_SELECTOR = "h1.entry-title"
DATE_SELECTOR = ".post-date"
AUTHOR_SELECTOR = ".post-author"
CATEGORY_SELECTOR = ".post-category"


def refactored_main(argv=None) -> int:
    """
    Refactored version using core library.

    This replaces ~400 lines of code with ~50 lines by using the shared
    functionality in blog_to_md_core.py.
    """
    return main(
        description="Fetch ANBOB articles and convert them to Markdown.",
        site_url=BASE_URL,
        output_dir=DEFAULT_OUTPUT_DIR,
        article_selector=ARTICLE_LINK_SELECTOR,
        url_pattern=ARTICLE_RE,
        next_page_selector=NEXT_PAGE_SELECTOR,
        content_selector=CONTENT_SELECTOR,
        title_selector=TITLE_SELECTOR,
        date_selector=DATE_SELECTOR,
        author_selector=AUTHOR_SELECTOR,
        category_selector=CATEGORY_SELECTOR,
        argv=argv,
    )


if __name__ == "__main__":
    raise SystemExit(refactored_main())
