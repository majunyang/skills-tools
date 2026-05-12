#!/usr/bin/env python3
"""
Example: How to use blog_to_md_core to create a site-specific blog fetcher.

This example shows how to create a fetcher for a hypothetical blog site.
"""

from __future__ import annotations

import re
from pathlib import Path

from blog_to_md_core import (
    ArticleRecord,
    build_session,
    crawl_article_urls,
    fetch_articles_to_markdown,
    fetch_text,
    main,
    normalize_url,
    save_markdown,
)

# Site-specific configuration
BASE_URL = "https://example-blog.com/"
ARTICLE_RE = re.compile(r"^https://example-blog\.com/posts/\d+/$")
SCRIPT_DIR = Path(__file__).resolve().parent
DEFAULT_OUTPUT_DIR = SCRIPT_DIR / "example_blog_markdown"

# CSS Selectors for this specific site
ARTICLE_LINK_SELECTOR = "article h2 a[href]"
NEXT_PAGE_SELECTOR = "a.next-page[href]"
CONTENT_SELECTOR = "article .post-content"
TITLE_SELECTOR = "h1.post-title"
DATE_SELECTOR = ".post-date"
AUTHOR_SELECTOR = ".post-author"
CATEGORY_SELECTOR = ".post-category"


def example_main(argv=None) -> int:
    """Example main function showing how to use the core library."""

    # Method 1: Using the main() helper function
    return main(
        description="Fetch Example Blog articles and convert them to Markdown.",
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
        default_author="Example Author",
        argv=argv,
    )


def example_advanced(argv=None) -> int:
    """Example showing more advanced usage with custom processing."""

    from blog_to_md_core import (
        article_html_to_markdown,
        extract_metadata_from_markdown,
        write_manifest,
    )
    import argparse
    import json
    import time

    # Parse arguments
    parser = argparse.ArgumentParser(
        description="Advanced example: Fetch with custom processing."
    )
    parser.add_argument("--site-url", default=BASE_URL)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    parser.add_argument("--max-articles", type=int, default=10)
    args = parser.parse_args(argv)

    # Setup
    output_dir = args.output_dir.resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    session = build_session()

    # Crawl URLs
    article_urls = crawl_article_urls(
        session=session,
        start_url=args.site_url,
        timeout=20,
        delay=0.5,
        max_articles=args.max_articles,
        article_selector=ARTICLE_LINK_SELECTOR,
        url_pattern=ARTICLE_RE,
        next_page_selector=NEXT_PAGE_SELECTOR,
    )

    # Process each article
    records = []
    failures = []

    for index, article_url in enumerate(article_urls, start=1):
        try:
            # Fetch HTML
            html = fetch_text(session, article_url, timeout=20)

            # Convert to Markdown with custom selectors
            markdown = article_html_to_markdown(
                html=html,
                article_url=article_url,
                content_selector=CONTENT_SELECTOR,
                title_selector=TITLE_SELECTOR,
                date_selector=DATE_SELECTOR,
                author_selector=AUTHOR_SELECTOR,
                category_selector=CATEGORY_SELECTOR,
                default_author="Example Author",
            )

            # Custom post-processing (example: add custom header)
            markdown = f"---\nsource: {article_url}\n---\n\n{markdown}"

            # Save
            output_path = save_markdown(output_dir, markdown)
            metadata = extract_metadata_from_markdown(markdown)

            records.append(
                ArticleRecord(
                    title=metadata["title"],
                    date_text=metadata["date"],
                    author_text=metadata["author"],
                    url=article_url,
                    output_path=str(output_path.relative_to(output_dir)).replace("\\", "/"),
                )
            )
            print(f"[{index:03}] {metadata['title']} -> {output_path.name}")

        except Exception as exc:
            failures.append({"url": article_url, "error": str(exc)})
            print(f"[ERR] {article_url}: {exc}")

    # Write manifest
    write_manifest(output_dir, args.site_url, records, failures)

    # Print summary
    print(
        json.dumps(
            {
                "article_count": len(records),
                "failures": len(failures),
                "output_dir": str(output_dir),
            },
            ensure_ascii=False,
        )
    )

    return 0 if not failures else 1


if __name__ == "__main__":
    raise SystemExit(example_main())
