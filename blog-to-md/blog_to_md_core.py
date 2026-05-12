"""
Blog to Markdown Core Library

Reusable functions for fetching blog articles and converting them to Markdown.
"""

from __future__ import annotations

import argparse
import json
import re
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Iterable
from urllib.parse import urljoin, urlparse, urlunparse

import requests
from bs4 import BeautifulSoup, Tag
from markdownify import markdownify as to_markdown
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

# Constants
SCRIPT_DIR = Path(__file__).resolve().parent
CODE_PLACEHOLDER_PREFIX = "CODEBLOCKPLACEHOLDER"


@dataclass
class ArticleRecord:
    """Record for a fetched article."""
    title: str
    date_text: str
    author_text: str
    url: str
    output_path: str


def parse_args(description: str, argv: Iterable[str] | None = None) -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument(
        "--site-url",
        default="",
        help="Entry page for the crawler.",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=None,
        help="Directory for generated Markdown files.",
    )
    parser.add_argument(
        "--max-articles",
        type=int,
        default=10,
        help="Maximum number of articles to fetch. Use 0 or a negative value for no limit.",
    )
    parser.add_argument(
        "--delay",
        type=float,
        default=0.5,
        help="Delay in seconds between requests.",
    )
    parser.add_argument(
        "--timeout",
        type=int,
        default=20,
        help="Request timeout in seconds.",
    )
    return parser.parse_args(list(argv) if argv is not None else None)


def build_session(
    user_agent: str = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/132.0.0.0 Safari/537.36",
    accept_language: str = "zh-CN,zh;q=0.9,en;q=0.8",
    trust_env: bool = True,
    cookie: str = "",
) -> requests.Session:
    """Create HTTP session with retry logic and browser-like headers."""
    session = requests.Session()
    session.trust_env = trust_env

    headers = {
        "User-Agent": user_agent,
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": accept_language,
    }
    if cookie:
        headers["Cookie"] = cookie

    session.headers.update(headers)

    retry = Retry(
        total=3,
        connect=3,
        read=3,
        status=3,
        backoff_factor=1,
        status_forcelist=[408, 429, 500, 502, 503, 504],
        allowed_methods=["GET"],
    )
    adapter = HTTPAdapter(max_retries=retry)
    session.mount("http://", adapter)
    session.mount("https://", adapter)

    return session


def normalize_url(url: str, base_url: str) -> str:
    """Normalize relative URL to absolute."""
    absolute = urljoin(base_url, url.strip())
    parsed = urlparse(absolute)
    path = parsed.path or "/"
    if path != "/" and "." not in Path(path).name and not path.endswith("/"):
        path = f"{path}/"
    return urlunparse((parsed.scheme, parsed.netloc, path, "", "", ""))


def is_article_url(url: str, pattern: re.Pattern) -> bool:
    """Check if URL matches article pattern."""
    return bool(pattern.match(url))


def extract_article_links(
    html: str,
    page_url: str,
    selector: str,
    url_pattern: re.Pattern,
    base_url: str = "",
) -> list[str]:
    """Extract article links using CSS selector."""
    soup = BeautifulSoup(html, "lxml")
    links: list[str] = []
    seen: set[str] = set()

    for anchor in soup.select(selector):
        href = anchor.get("href")
        if not href:
            continue

        normalized = normalize_url(href, page_url)
        if not is_article_url(normalized, url_pattern) or normalized in seen:
            continue

        seen.add(normalized)
        links.append(normalized)

    return links


def extract_next_page_url(
    html: str,
    page_url: str,
    selector: str,
) -> str | None:
    """Find pagination next page URL."""
    soup = BeautifulSoup(html, "lxml")
    node = soup.select_one(selector)
    if node is None:
        return None

    href = node.get("href")
    if not href:
        return None

    next_url = normalize_url(href, page_url)
    return next_url if next_url != normalize_url(page_url) else None


def collapse_blank_lines(text: str) -> str:
    """Remove excessive blank lines."""
    text = text.replace("\r\n", "\n")
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip() + "\n"


def get_text(node: Tag | None) -> str:
    """Extract clean text from HTML node."""
    if node is None:
        return ""
    return " ".join(node.get_text(" ", strip=True).split())


def detect_code_language(code_text: str) -> str:
    """Detect programming language from code content."""
    stripped = code_text.strip()
    lowered = stripped.lower()

    # SQL markers
    sql_markers = (
        "sql>",
        "select ",
        "from dual",
        "create or replace",
        "create table",
        "alter session",
        "merge into",
        "insert into",
        "update ",
        "delete from",
        "desc ",
        "exec ",
        "begin",
        "declare",
        "explain plan",
        "dbms_",
    )
    if any(marker in lowered for marker in sql_markers):
        return "sql"

    # Bash markers
    bash_markers = (
        "$ ",
        "#!/bin/bash",
        "#!/bin/sh",
        "ls ",
        "cd ",
        "cat ",
        "grep ",
        "sed ",
        "awk ",
        "curl ",
        "chmod ",
        "mkdir ",
        "export ",
        "tar ",
        "rm ",
        "yum ",
        "rpm ",
        "echo ",
    )
    if any(marker in lowered for marker in bash_markers):
        return "bash"

    # Check for shell prompts
    lines = [line.strip() for line in stripped.splitlines() if line.strip()]
    if lines and all(line.startswith(("$", "#")) for line in lines[:2]):
        return "bash"

    return ""


def render_fenced_code_block(code_text: str) -> str:
    """Create fenced code block with language tag."""
    language = detect_code_language(code_text)
    fence = f"```{language}" if language else "```"
    return f"{fence}\n{code_text.strip()}\n```"


def promote_pre_code_blocks(root: Tag, soup: BeautifulSoup) -> dict[str, str]:
    """Replace pre/code blocks with placeholders for better Markdown conversion."""
    replacements: dict[str, str] = {}
    counter = 1

    for pre in list(root.select("pre")):
        code_text = pre.get_text("\n")
        placeholder = f"{CODE_PLACEHOLDER_PREFIX}{counter}END"
        counter += 1
        replacements[placeholder] = render_fenced_code_block(code_text)
        pre.replace_with(soup.new_string(placeholder))

    return replacements


def absolutize_embedded_urls(container: Tag, page_url: str) -> None:
    """Convert relative URLs in embedded content to absolute."""
    for node in container.select("[href]"):
        href = node.get("href")
        if href:
            node["href"] = urljoin(page_url, href)

    for node in container.select("[src]"):
        src = node.get("src")
        if src:
            node["src"] = urljoin(page_url, src)


def cleanup_article_body(
    container: Tag,
    page_url: str,
    remove_selectors: str = "script, style, noscript, form",
) -> Tag:
    """Clean up article body by removing unwanted elements and processing code blocks."""
    working = BeautifulSoup(str(container), "lxml")
    root = working.body or working

    # Remove unwanted elements
    for node in root.select(remove_selectors):
        node.decompose()

    # Process code blocks
    replacements = promote_pre_code_blocks(root, working)
    root["_code_replacements"] = json.dumps(replacements, ensure_ascii=False)

    # Make URLs absolute
    absolutize_embedded_urls(root, page_url)

    return root


def article_html_to_markdown(
    html: str,
    article_url: str,
    content_selector: str = "article",
    title_selector: str = "h1",
    date_selector: str = ".date",
    author_selector: str = ".author",
    category_selector: str = "",
    default_author: str = "",
    remove_selectors: str = "script, style, noscript, form",
) -> str:
    """Convert article HTML to Markdown with metadata."""
    soup = BeautifulSoup(html, "lxml")

    # Find main content
    content = soup.select_one(content_selector)
    if content is None:
        raise ValueError(f"Content not found with selector: {content_selector}")

    # Extract metadata
    title = get_text(soup.select_one(title_selector)) or get_text(soup.select_one("title"))
    date_text = get_text(soup.select_one(date_selector))
    author_text = get_text(soup.select_one(author_selector)) or default_author
    category_text = get_text(soup.select_one(category_selector)) if category_selector else ""

    # Clean up content
    cleaned_content = cleanup_article_body(content, article_url, remove_selectors)
    replacements = json.loads(cleaned_content.get("_code_replacements", "{}"))
    if "_code_replacements" in cleaned_content.attrs:
        del cleaned_content["_code_replacements"]

    # Convert to Markdown
    body_markdown = to_markdown(
        str(cleaned_content),
        heading_style="ATX",
        bullets="-",
        strip=["body"],
    ).strip()

    # Replace code block placeholders
    for placeholder, fenced in replacements.items():
        body_markdown = body_markdown.replace(placeholder, fenced)

    # Build final Markdown
    parts: list[str] = [f"# {title}"]
    if date_text:
        parts.append(f"- Date: {date_text}")
    if author_text:
        parts.append(f"- Author: {author_text}")
    if category_text:
        parts.append(f"- Category: {category_text}")
    parts.append(f"- Source: {article_url}")
    parts.append("")
    parts.append(body_markdown)

    return collapse_blank_lines("\n".join(parts))


def clean_filename(value: str) -> str:
    """Sanitize filename for filesystem."""
    cleaned = value.replace("/", "_").replace("\\", "_")
    cleaned = re.sub(r'[<>:"|?*]+', "", cleaned)
    cleaned = re.sub(r"\s+", "_", cleaned.strip())
    cleaned = re.sub(r"_+", "_", cleaned)
    return cleaned.strip("._") or "article"


def build_output_filename(title: str, category: str = "") -> str:
    """Build output filename from title and optional category."""
    if category:
        return f"{clean_filename(category)}_{clean_filename(title)}.md"
    return f"{clean_filename(title)}.md"


def fetch_text(session: requests.Session, url: str, timeout: int) -> str:
    """Fetch URL content with retry mechanism."""
    last_error: Exception | None = None

    for attempt in range(3):
        try:
            response = session.get(url, timeout=timeout)

            # Handle rate limiting
            if response.status_code == 429:
                retry_after = response.headers.get("Retry-After", "").strip()
                try:
                    wait_seconds = float(retry_after)
                except ValueError:
                    wait_seconds = 15.0 * (attempt + 1)

                if attempt >= 2:
                    response.raise_for_status()

                time.sleep(wait_seconds)
                continue

            response.raise_for_status()
            response.encoding = response.apparent_encoding or response.encoding or "utf-8"
            return response.text

        except requests.RequestException as exc:
            last_error = exc
            if attempt >= 2:
                break
            time.sleep(1 + attempt)

    if last_error is not None:
        raise last_error
    raise RuntimeError(f"failed to fetch {url}")


def extract_metadata_from_markdown(markdown: str) -> dict[str, str]:
    """Extract metadata from Markdown header."""
    metadata = {"title": "", "date": "", "author": "", "category": ""}

    for line in markdown.splitlines():
        if line.startswith("# ") and not metadata["title"]:
            metadata["title"] = line.removeprefix("# ").strip()
        elif line.startswith("- Date: "):
            metadata["date"] = line.removeprefix("- Date: ").strip()
        elif line.startswith("- Author: "):
            metadata["author"] = line.removeprefix("- Author: ").strip()
        elif line.startswith("- Category: "):
            metadata["category"] = line.removeprefix("- Category: ").strip()

    return metadata


def save_markdown(output_dir: Path, markdown: str, category: str = "") -> Path:
    """Save Markdown file with unique filename."""
    metadata = extract_metadata_from_markdown(markdown)
    title = metadata["title"] or "article"
    base_path = output_dir / build_output_filename(title, category)

    # Ensure unique filename
    output_path = base_path
    suffix = 2
    while output_path.exists():
        output_path = base_path.with_name(f"{base_path.stem}_{suffix}{base_path.suffix}")
        suffix += 1

    output_path.write_text(markdown, encoding="utf-8")
    return output_path


def crawl_article_urls(
    session: requests.Session,
    start_url: str,
    timeout: int,
    delay: float,
    max_articles: int,
    article_selector: str,
    url_pattern: re.Pattern,
    next_page_selector: str = "",
    base_url: str = "",
) -> list[str]:
    """Crawl article list pages to collect article URLs."""
    article_urls: list[str] = []
    seen_articles: set[str] = set()
    seen_pages: set[str] = set()
    next_page: str | None = normalize_url(start_url, base_url or start_url)

    while next_page and next_page not in seen_pages:
        seen_pages.add(next_page)
        html = fetch_text(session, next_page, timeout)

        for article_url in extract_article_links(
            html, next_page, article_selector, url_pattern, base_url
        ):
            if article_url in seen_articles:
                continue
            seen_articles.add(article_url)
            article_urls.append(article_url)

            if 0 < max_articles <= len(article_urls):
                return article_urls

        if next_page_selector:
            next_page = extract_next_page_url(html, next_page, next_page_selector)
        else:
            next_page = None

        if next_page and delay:
            time.sleep(delay)

    return article_urls


def write_manifest(
    output_dir: Path,
    site_url: str,
    records: list[ArticleRecord],
    failures: list[dict[str, str]],
) -> None:
    """Write manifest file with fetch results."""
    manifest = {
        "site_url": site_url,
        "fetched_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "article_count": len(records),
        "articles": [record.__dict__ for record in records],
        "failures": failures,
    }
    (output_dir / "manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )


def fetch_articles_to_markdown(
    site_url: str,
    output_dir: Path,
    max_articles: int,
    delay: float,
    timeout: int,
    article_selector: str,
    url_pattern: re.Pattern,
    next_page_selector: str = "",
    base_url: str = "",
    content_selector: str = "article",
    title_selector: str = "h1",
    date_selector: str = ".date",
    author_selector: str = ".author",
    category_selector: str = "",
    default_author: str = "",
    remove_selectors: str = "script, style, noscript, form",
) -> dict[str, object]:
    """Main function to fetch articles and convert to Markdown."""
    output_dir.mkdir(parents=True, exist_ok=True)
    session = build_session()
    records: list[ArticleRecord] = []
    failures: list[dict[str, str]] = []

    # Crawl article URLs
    article_urls = crawl_article_urls(
        session=session,
        start_url=site_url,
        timeout=timeout,
        delay=delay,
        max_articles=max_articles,
        article_selector=article_selector,
        url_pattern=url_pattern,
        next_page_selector=next_page_selector,
        base_url=base_url,
    )

    # Fetch and convert each article
    for index, article_url in enumerate(article_urls, start=1):
        try:
            html = fetch_text(session, article_url, timeout)
            markdown = article_html_to_markdown(
                html=html,
                article_url=article_url,
                content_selector=content_selector,
                title_selector=title_selector,
                date_selector=date_selector,
                author_selector=author_selector,
                category_selector=category_selector,
                default_author=default_author,
                remove_selectors=remove_selectors,
            )
            output_path = save_markdown(output_dir, markdown)
            metadata = extract_metadata_from_markdown(markdown)

            records.append(
                ArticleRecord(
                    title=metadata["title"],
                    date_text=metadata["date"],
                    author_text=metadata["author"] or default_author,
                    url=article_url,
                    output_path=str(output_path.relative_to(output_dir)).replace("\\", "/"),
                )
            )
            print(f"[{index:03}] {metadata['title']} -> {output_path.name}")

        except Exception as exc:  # noqa: BLE001
            failures.append({"url": article_url, "error": str(exc)})
            print(f"[ERR] {article_url}: {exc}")

        if delay and index < len(article_urls):
            time.sleep(delay)

    # Write manifest
    write_manifest(output_dir, site_url, records, failures)

    return {
        "site_url": site_url,
        "fetched_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "article_count": len(records),
        "articles": [record.__dict__ for record in records],
        "failures": failures,
    }


def main(
    description: str,
    site_url: str,
    output_dir: Path,
    article_selector: str,
    url_pattern: re.Pattern,
    next_page_selector: str = "",
    base_url: str = "",
    content_selector: str = "article",
    title_selector: str = "h1",
    date_selector: str = ".date",
    author_selector: str = ".author",
    category_selector: str = "",
    default_author: str = "",
    remove_selectors: str = "script, style, noscript, form",
    argv: Iterable[str] | None = None,
) -> int:
    """Main entry point for blog-to-md scripts."""
    args = parse_args(description, argv)

    # Use provided defaults if not specified
    site_url = args.site_url or site_url
    output_dir = (args.output_dir or output_dir).resolve()
    max_articles = 0 if args.max_articles <= 0 else args.max_articles

    manifest = fetch_articles_to_markdown(
        site_url=site_url,
        output_dir=output_dir,
        max_articles=max_articles,
        delay=max(args.delay, 0.0),
        timeout=max(args.timeout, 1),
        article_selector=article_selector,
        url_pattern=url_pattern,
        next_page_selector=next_page_selector,
        base_url=base_url,
        content_selector=content_selector,
        title_selector=title_selector,
        date_selector=date_selector,
        author_selector=author_selector,
        category_selector=category_selector,
        default_author=default_author,
        remove_selectors=remove_selectors,
    )

    print(
        json.dumps(
            {
                "article_count": manifest["article_count"],
                "failures": len(manifest["failures"]),
                "output_dir": str(output_dir),
            },
            ensure_ascii=False,
        )
    )

    return 0 if not manifest["failures"] else 1
