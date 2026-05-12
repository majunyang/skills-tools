---
name: blog-to-md
description: Fetch blog articles from websites and convert them to Markdown files. Use this skill when the user wants to: download blog posts, save articles offline, crawl website content, convert HTML to Markdown, fetch web pages, grab blog entries, scrape articles, or批量下载博客文章。Trigger words: fetch, download, crawl, scrape, blog, articles, Markdown, 博客, 文章, 下载, 抓取, 爬取
---

## TL;DR

**What**: Convert blog articles to Markdown files for offline reading
**When**: User wants to download/save/scrape blog content
**How**: 
1. Install deps: `pip install requests beautifulsoup4 markdownify lxml`
2. Create script with CSS selectors
3. Run: `python fetch_blog.py --max-articles 10`

**Quick Decision Tree**:
```
Want to download blog articles?
├─ Know CSS selectors? → Use main() helper
├─ Need images? → Use advanced usage
└─ Need authentication? → Add cookies to build_session()
```

# Blog to Markdown Converter

This skill provides a reusable framework for fetching blog articles from websites and converting them to Markdown format.

## Workflow

### Step 1: Analyze Target Website
1. Open website in browser
2. Right-click → Inspect to find CSS selectors
3. Identify:
   - Article list links (usually in `article`, `.post`, or `h2 a`)
   - Content container (usually `.entry-content`, `.post-content`, or `article`)
   - Pagination (usually `.next`, `.pagination a`)
   - Metadata (title, date, author)

### Step 2: Create Site-Specific Script
1. Copy template from `example_usage.py`
2. Update CSS selectors based on Step 1
3. Test with `--max-articles 1`

### Step 3: Run and Monitor
1. Execute script with desired parameters
2. Check `manifest.json` for results
3. Verify Markdown files in output directory

## Overview

The skill consists of two main components:
1. **Core Library** (`blog_to_md_core.py`) - Reusable functions for common operations
2. **Site-Specific Scripts** - Customized scripts for each blog site

## Core Library Functions

The `blog_to_md_core.py` module provides these common functions:

### Session Management
- `build_session()` - Create HTTP session with retry logic and browser-like headers
- `fetch_text(session, url, timeout)` - Fetch URL content with retry mechanism

### URL Processing
- `normalize_url(url, base_url)` - Normalize relative URLs to absolute
- `is_article_url(url, pattern)` - Check if URL matches article pattern

### HTML Processing
- `extract_article_links(html, page_url, selector)` - Extract article links using CSS selector
- `extract_next_page_url(html, page_url, selector)` - Find pagination next page
- `get_text(node)` - Extract clean text from HTML node
- `collapse_blank_lines(text)` - Remove excessive blank lines

### Code Block Handling
- `detect_code_language(code_text)` - Detect programming language (SQL, Bash, etc.)
- `render_fenced_code_block(code_text)` - Create fenced code blocks with language tags

### File Operations
- `clean_filename(value)` - Sanitize filename for filesystem
- `save_markdown(output_dir, markdown)` - Save Markdown with unique filename
- `extract_metadata_from_markdown(markdown)` - Extract title, date, author from Markdown

### Main Workflow
- `crawl_article_urls(session, start_url, timeout, delay, max_articles)` - Crawl article list pages
- `fetch_articles_to_markdown(site_url, output_dir, max_articles, delay, timeout)` - Main conversion function

## Creating Site-Specific Scripts

To create a new blog converter, follow these steps:

### Step 1: Analyze Target Website
Before creating the script, analyze the target website:
1. Open the website in browser
2. Inspect article list page to find CSS selectors for links
3. Inspect an article page to find content selectors
4. Check if there's pagination

### Step 2: Confirm Configuration with User
**CHECKPOINT**: Before proceeding, confirm with user:
- Target website URL
- Expected article count
- Any special requirements (images, code blocks, etc.)

### Step 3: Create Script
Create a Python script that imports from the core library and defines site-specific configurations:

```python
from blog_to_md_core import *

# Site configuration
BASE_URL = "https://example.com/"
ARTICLE_RE = re.compile(r"^https://example\.com/posts/\d+/$")
DEFAULT_OUTPUT_DIR = SCRIPT_DIR / "example_markdown"

# Site-specific CSS selectors
ARTICLE_LINK_SELECTOR = "article h2 a[href]"
NEXT_PAGE_SELECTOR = "a.next[href]"
CONTENT_SELECTOR = "article .entry-content"
TITLE_SELECTOR = "h1.entry-title"
DATE_SELECTOR = ".posted-on"
AUTHOR_SELECTOR = ".byline"
```

## Usage Examples

### Quick Start (5 minutes)
```bash
# 1. Install dependencies
pip install requests beautifulsoup4 markdownify lxml

# 2. Create script (example for a WordPress blog)
cat > fetch_myblog_to_md.py << 'EOF'
import re
from pathlib import Path
from blog_to_md_core import main

BASE_URL = "https://myblog.example.com/"
ARTICLE_RE = re.compile(r"^https://myblog\.example\.com/\d{4}/\d{2}/\d{2}/[^/]+/$")
DEFAULT_OUTPUT_DIR = Path(__file__).resolve().parent / "myblog_markdown"

if __name__ == "__main__":
    raise SystemExit(main(
        description="Fetch MyBlog articles",
        site_url=BASE_URL,
        output_dir=DEFAULT_OUTPUT_DIR,
        article_selector="article h2 a[href]",
        url_pattern=ARTICLE_RE,
        content_selector="article .entry-content",
        title_selector="h1.entry-title",
        date_selector=".post-date",
        author_selector=".post-author",
    ))
EOF

# 3. Run
python fetch_myblog_to_md.py --max-articles 10
```

### Pre-Execution Checklist
Before running the script, verify:
- [ ] Target website is accessible
- [ ] CSS selectors are correct (test with browser dev tools)
- [ ] Output directory has enough space
- [ ] Network connection is stable

### Basic Usage
```bash
python fetch_example_to_md.py --site-url https://example.com/blog/ --max-articles 10
```

### Advanced Options
```bash
python fetch_example_to_md.py \
  --site-url https://example.com/blog/ \
  --output-dir ./my_markdown \
  --max-articles 50 \
  --delay 1.0 \
  --timeout 30
```

### Command-Line Parameters
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--site-url` | string | (required) | Entry page URL for crawling |
| `--output-dir` | path | ./output | Directory for Markdown files |
| `--max-articles` | int | 10 | Max articles to fetch (0=all) |
| `--delay` | float | 0.5 | Delay between requests (seconds) |
| `--timeout` | int | 20 | Request timeout (seconds) |

## Output Format

Each article is saved as a Markdown file with this structure:

```markdown
# Article Title

- Date: 2024-01-15
- Author: Author Name
- Category: Category Name
- Source: https://example.com/posts/123/

Article content in Markdown format...
```

## Dependencies

### Python Packages
```bash
pip install requests beautifulsoup4 markdownify lxml
```

### File Structure
```
blog-to-md/
├── SKILL.md              # This documentation
├── blog_to_md_core.py    # Core library (import this)
├── example_usage.py      # Example scripts
├── test_core.py          # Test suite
├── MIGRATION_GUIDE.md    # How to migrate existing scripts
└── README.md             # Quick reference
```

### Import Path
When creating your script, ensure `blog_to_md_core.py` is in the same directory or Python path:
```python
# Option 1: Same directory
from blog_to_md_core import main

# Option 2: Add to path
import sys
sys.path.insert(0, "/path/to/blog-to-md")
from blog_to_md_core import main
```

## Error Handling

The core library includes:
- Automatic retry with exponential backoff
- Rate limiting with configurable delays
- Graceful error handling with detailed error messages
- Manifest file generation for tracking progress

### Error Recovery Checkpoints
When encountering errors:
1. **Network errors**: Check internet connection, increase timeout
2. **403/401 errors**: Website may require authentication or cookies
3. **Empty content**: Verify CSS selectors are correct
4. **Rate limiting**: Increase delay between requests

**CHECKPOINT**: If errors persist after 3 retries, ask user:
- Should we continue with remaining articles?
- Should we adjust parameters (timeout, delay)?
- Should we skip this website?

## Customization Points

Site-specific scripts can override:
1. **CSS Selectors** - For extracting links and content
2. **Metadata Extraction** - How to find title, date, author
3. **Content Cleanup** - Remove unwanted elements
4. **Code Block Handling** - Special processing for code blocks
5. **Image Handling** - Download and rewrite image URLs
6. **Verification Handling** - Bypass CAPTCHAs or security checks

## Fallback Strategies

### When CSS Selectors Fail
If `extract_article_links()` returns empty list:
1. Try broader selector: `a[href]` and filter by URL pattern
2. Check if website uses JavaScript rendering (may need Playwright)
3. Ask user to manually inspect and provide correct selectors

### When Content Extraction Fails
If `article_html_to_markdown()` raises ValueError:
1. Try alternative content selectors: `.post`, `.entry`, `main`
2. Check if content is in iframe (need special handling)
3. Fall back to extracting all text from body

### When Network Requests Fail
If `fetch_text()` fails after retries:
1. Check if website blocks automated access
2. Try with different User-Agent
3. Ask user for cookies or authentication
4. Skip article and continue with next

### When Rate Limited (429)
If receiving 429 status codes:
1. Increase delay between requests (default 0.5s → 2s)
2. Respect Retry-After header if present
3. Reduce max_articles to avoid hitting limits
