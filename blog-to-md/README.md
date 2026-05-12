# Blog to Markdown Skill

This skill provides a reusable framework for fetching blog articles from websites and converting them to Markdown format.

## Files

- `SKILL.md` - Skill documentation and usage guide
- `blog_to_md_core.py` - Core library with reusable functions
- `example_usage.py` - Example showing how to use the core library

## Quick Start

### 1. Install Dependencies

```bash
pip install requests beautifulsoup4 markdownify lxml
```

### 2. Create Your Site-Specific Script

Create a new Python file (e.g., `fetch_myblog_to_md.py`) with:

```python
import re
from pathlib import Path
from blog_to_md_core import main

# Site configuration
BASE_URL = "https://myblog.com/"
ARTICLE_RE = re.compile(r"^https://myblog\.com/posts/\d+/$")
DEFAULT_OUTPUT_DIR = Path(__file__).resolve().parent / "myblog_markdown"

# CSS Selectors
ARTICLE_LINK_SELECTOR = "article h2 a[href]"
NEXT_PAGE_SELECTOR = "a.next[href]"
CONTENT_SELECTOR = "article .content"
TITLE_SELECTOR = "h1.title"
DATE_SELECTOR = ".date"
AUTHOR_SELECTOR = ".author"

if __name__ == "__main__":
    raise SystemExit(main(
        description="Fetch MyBlog articles and convert them to Markdown.",
        site_url=BASE_URL,
        output_dir=DEFAULT_OUTPUT_DIR,
        article_selector=ARTICLE_LINK_SELECTOR,
        url_pattern=ARTICLE_RE,
        next_page_selector=NEXT_PAGE_SELECTOR,
        content_selector=CONTENT_SELECTOR,
        title_selector=TITLE_SELECTOR,
        date_selector=DATE_SELECTOR,
        author_selector=AUTHOR_SELECTOR,
    ))
```

### 3. Run Your Script

```bash
python fetch_myblog_to_md.py --max-articles 20
```

## Core Library Functions

The `blog_to_md_core.py` module provides:

### Session Management
- `build_session()` - Create HTTP session with retry logic
- `fetch_text(session, url, timeout)` - Fetch URL content

### URL Processing
- `normalize_url(url, base_url)` - Normalize relative URLs
- `is_article_url(url, pattern)` - Check URL pattern

### HTML Processing
- `extract_article_links(html, page_url, selector)` - Extract links
- `extract_next_page_url(html, page_url, selector)` - Find pagination
- `get_text(node)` - Extract clean text
- `cleanup_article_body(container, page_url)` - Clean HTML

### Code Block Handling
- `detect_code_language(code_text)` - Detect language
- `render_fenced_code_block(code_text)` - Create code blocks

### File Operations
- `clean_filename(value)` - Sanitize filenames
- `save_markdown(output_dir, markdown)` - Save with unique name
- `extract_metadata_from_markdown(markdown)` - Extract metadata

### Main Workflow
- `crawl_article_urls(...)` - Crawl article lists
- `fetch_articles_to_markdown(...)` - Main conversion
- `main(...)` - Entry point helper

## Output Format

Each article is saved as:

```markdown
# Article Title

- Date: 2024-01-15
- Author: Author Name
- Category: Category Name
- Source: https://myblog.com/posts/123/

Article content in Markdown format...
```

## Customization

Site-specific scripts can customize:
1. CSS Selectors for link/content extraction
2. Metadata extraction (title, date, author, category)
3. Content cleanup (remove unwanted elements)
4. Code block handling
5. Image processing
6. Verification handling (CAPTCHAs)

## Examples

See `example_usage.py` for complete examples showing:
- Basic usage with `main()` helper
- Advanced usage with custom processing

## Error Handling

The core library includes:
- Automatic retry with exponential backoff
- Rate limiting with configurable delays
- Graceful error handling
- Manifest file generation for tracking
