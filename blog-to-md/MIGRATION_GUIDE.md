# Migration Guide: Converting Existing Fetch Scripts

This guide shows how to convert your existing `fetch_*.py` scripts to use the `blog_to_md_core` library.

## Before: Original Script Structure

Your existing scripts typically have this structure:

```python
# fetch_example_to_md.py (400+ lines)
import requests
from bs4 import BeautifulSoup
from markdownify import markdownify as to_markdown
# ... many imports

BASE_URL = "https://example.com/"
ARTICLE_RE = re.compile(r"^https://example\.com/posts/\d+/$")

def build_session(): ...  # 30 lines
def normalize_url(): ...  # 10 lines
def is_article_url(): ...  # 3 lines
def extract_article_links(): ...  # 20 lines
def extract_next_page_url(): ...  # 15 lines
def collapse_blank_lines(): ...  # 5 lines
def get_text(): ...  # 4 lines
def detect_code_language(): ...  # 30 lines
def render_fenced_code_block(): ...  # 5 lines
def promote_pre_code_blocks(): ...  # 15 lines
def cleanup_article_body(): ...  # 20 lines
def article_html_to_markdown(): ...  # 50 lines
def clean_filename(): ...  # 8 lines
def build_output_filename(): ...  # 5 lines
def fetch_text(): ...  # 25 lines
def extract_metadata_from_markdown(): ...  # 15 lines
def save_markdown(): ...  # 15 lines
def crawl_article_urls(): ...  # 30 lines
def fetch_articles_to_markdown(): ...  # 60 lines
def main(): ...  # 30 lines

if __name__ == "__main__":
    raise SystemExit(main())
```

## After: Using Core Library

```python
# fetch_example_to_md.py (50 lines)
import re
from pathlib import Path
from blog_to_md_core import main

BASE_URL = "https://example.com/"
ARTICLE_RE = re.compile(r"^https://example\.com/posts/\d+/$")
DEFAULT_OUTPUT_DIR = Path(__file__).resolve().parent / "example_markdown"

# CSS Selectors
ARTICLE_LINK_SELECTOR = "article h2 a[href]"
NEXT_PAGE_SELECTOR = "a.next[href]"
CONTENT_SELECTOR = "article .content"
TITLE_SELECTOR = "h1.title"
DATE_SELECTOR = ".date"
AUTHOR_SELECTOR = ".author"

if __name__ == "__main__":
    raise SystemExit(main(
        description="Fetch Example articles and convert them to Markdown.",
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

## Step-by-Step Migration

### Step 1: Identify Site-Specific Configuration

From your original script, extract:

1. **BASE_URL** - The website's base URL
2. **ARTICLE_RE** - Regex pattern for article URLs
3. **DEFAULT_OUTPUT_DIR** - Output directory path
4. **CSS Selectors** - For extracting links and content

### Step 2: Map CSS Selectors

Find these selectors in your original script:

| Original Variable | Core Library Parameter | Example |
|-------------------|------------------------|---------|
| `extract_article_links()` selector | `article_selector` | `"article .entry-title a[href]"` |
| `extract_next_page_url()` selector | `next_page_selector` | `"a.next[href]"` |
| Content container | `content_selector` | `"article .entry-content"` |
| Title element | `title_selector` | `"h1.entry-title"` |
| Date element | `date_selector` | `".posted-on"` |
| Author element | `author_selector` | `".byline"` |
| Category element | `category_selector` | `"a[rel~=category]"` |

### Step 3: Create New Script

```python
import re
from pathlib import Path
from blog_to_md_core import main

# 1. Site configuration
BASE_URL = "https://your-site.com/"
ARTICLE_RE = re.compile(r"^https://your-site\.com/posts/\d+/$")
DEFAULT_OUTPUT_DIR = Path(__file__).resolve().parent / "your_site_markdown"

# 2. CSS Selectors (extract from original script)
ARTICLE_LINK_SELECTOR = "your-article-link-selector"
NEXT_PAGE_SELECTOR = "your-next-page-selector"
CONTENT_SELECTOR = "your-content-selector"
TITLE_SELECTOR = "your-title-selector"
DATE_SELECTOR = "your-date-selector"
AUTHOR_SELECTOR = "your-author-selector"
CATEGORY_SELECTOR = "your-category-selector"  # Optional

# 3. Main function
if __name__ == "__main__":
    raise SystemExit(main(
        description="Fetch YourSite articles and convert them to Markdown.",
        site_url=BASE_URL,
        output_dir=DEFAULT_OUTPUT_DIR,
        article_selector=ARTICLE_LINK_SELECTOR,
        url_pattern=ARTICLE_RE,
        next_page_selector=NEXT_PAGE_SELECTOR,
        content_selector=CONTENT_SELECTOR,
        title_selector=TITLE_SELECTOR,
        date_selector=DATE_SELECTOR,
        author_selector=AUTHOR_SELECTOR,
        category_selector=CATEGORY_SELECTOR,  # Optional
        default_author="Default Author",  # Optional
    ))
```

## Handling Special Cases

### 1. Custom Content Cleanup

If your original script has custom cleanup logic:

```python
# Original
def cleanup_article_body(container, page_url):
    # Custom removal logic
    for node in root.select(".custom-ad, .sidebar"):
        node.decompose()
    # ...
```

Use the `remove_selectors` parameter:

```python
from blog_to_md_core import main

main(
    # ... other parameters
    remove_selectors="script, style, noscript, form, .custom-ad, .sidebar",
)
```

### 2. Custom Metadata Extraction

If your script extracts metadata differently:

```python
# Use advanced usage instead of main()
from blog_to_md_core import (
    build_session,
    crawl_article_urls,
    article_html_to_markdown,
    save_markdown,
    write_manifest,
)

def custom_main():
    session = build_session()
    # ... custom logic
```

### 3. Image Downloading

If your script downloads images:

```python
# Use advanced usage with custom processing
from blog_to_md_core import (
    build_session,
    crawl_article_urls,
    fetch_text,
    article_html_to_markdown,
)

def download_images(html, output_dir):
    # Custom image download logic
    pass

def custom_main():
    # ... fetch and process
```

### 4. Verification Handling (CAPTCHAs)

If your script handles verification:

```python
# Use advanced usage with custom session
from blog_to_md_core import build_session

session = build_session(
    cookie="your-session-cookie",
    trust_env=False,
)
```

## Example: Converting fetch_myblog_to_md.py

### Original (400 lines)

```python
# Many functions duplicated across scripts
def build_session(): ...
def normalize_url(): ...
# ... 20+ functions
```

### Converted (50 lines)

```python
import re
from pathlib import Path
from blog_to_md_core import main

BASE_URL = "https://myblog.example.com/"
ARTICLE_RE = re.compile(r"^https://myblog\.example\.com/\d{4}/\d{2}/\d{2}/[^/]+/$")
DEFAULT_OUTPUT_DIR = Path(__file__).resolve().parent / "myblog_markdown"

ARTICLE_LINK_SELECTOR = "article .entry-title a[href]"
NEXT_PAGE_SELECTOR = "a.next.page-numbers[href]"
CONTENT_SELECTOR = "article .entry-content"
TITLE_SELECTOR = "h1.entry-title"
DATE_SELECTOR = ".posted-on"
AUTHOR_SELECTOR = ".byline"
CATEGORY_SELECTOR = "a[rel~=category]"

if __name__ == "__main__":
    raise SystemExit(main(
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
    ))
```

## Benefits of Migration

1. **Code Reduction**: 400+ lines → 50 lines (87% reduction)
2. **Consistency**: All scripts use same reliable functions
3. **Maintainability**: Bug fixes in core apply to all scripts
4. **Testing**: Core library can be tested independently
5. **Documentation**: Single source of truth for behavior

## Testing Your Migration

After migration, test with:

```bash
# Test with small limit
python fetch_yoursite_to_md.py --max-articles 5

# Check output
ls yoursite_markdown/
cat yoursite_markdown/manifest.json
```

Verify:
- Articles are fetched correctly
- Metadata is extracted properly
- Code blocks are formatted well
- Images are handled (if applicable)
- Manifest file is generated
