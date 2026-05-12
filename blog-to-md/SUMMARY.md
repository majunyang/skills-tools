# Blog to Markdown Skill Summary

## Problem Solved

You have multiple `fetch_*.py` scripts that each contain 400+ lines of duplicated code for:
- HTTP session management
- URL normalization
- HTML parsing
- Markdown conversion
- File handling

## Solution

Created a reusable `blog_to_md_core` library that extracts all common functionality, reducing each site-specific script from 400+ lines to ~50 lines.

## Files Created

### Core Library
- **`blog_to_md_core.py`** - 500+ lines of reusable functions
  - Session management with retry logic
  - URL normalization and validation
  - HTML parsing and content extraction
  - Code block detection and formatting
  - Markdown conversion with metadata
  - File handling with unique naming

### Documentation
- **`SKILL.md`** - Skill description and trigger conditions
- **`README.md`** - Usage guide and API reference
- **`MIGRATION_GUIDE.md`** - Step-by-step conversion guide
- **`SUMMARY.md`** - This file

### Examples
- **`example_usage.py`** - Basic and advanced usage examples
- **`refactor_example.py`** - Shows refactoring a site-specific fetch script

## Key Features

### 1. Reusable Functions
```python
from blog_to_md_core import (
    build_session,
    fetch_text,
    normalize_url,
    extract_article_links,
    article_html_to_markdown,
    save_markdown,
    main,
)
```

### 2. Simple Configuration
```python
BASE_URL = "https://example.com/"
ARTICLE_RE = re.compile(r"^https://example\.com/posts/\d+/$")

# CSS Selectors
ARTICLE_LINK_SELECTOR = "article h2 a[href]"
CONTENT_SELECTOR = "article .content"
TITLE_SELECTOR = "h1.title"
```

### 3. One-Line Main Function
```python
if __name__ == "__main__":
    raise SystemExit(main(
        description="Fetch Example articles",
        site_url=BASE_URL,
        output_dir=DEFAULT_OUTPUT_DIR,
        article_selector=ARTICLE_LINK_SELECTOR,
        url_pattern=ARTICLE_RE,
        content_selector=CONTENT_SELECTOR,
        title_selector=TITLE_SELECTOR,
    ))
```

## Usage

### Basic Usage
```bash
python fetch_example_to_md.py --max-articles 10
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

## Migration Path

### For Simple Scripts
1. Extract CSS selectors from original script
2. Create new script using `main()` helper
3. Test with `--max-articles 5`

### For Complex Scripts
1. Use advanced usage pattern
2. Add custom processing as needed
3. Maintain site-specific logic only

## Benefits

| Metric | Before | After | Improvement |
|--------|--------|-------|-------------|
| Lines per script | 400+ | ~50 | 87% reduction |
| Duplicated functions | 20+ | 0 | 100% deduplication |
| Bug fixes | Per-script | Centralized | N times faster |
| New site support | 400+ lines | 50 lines | 8x faster |

## Supported Sites (Examples)

The core library can handle any blog site by configuring:
- Article URL patterns
- CSS selectors for content extraction
- Metadata extraction rules

Supported site types:
- WordPress blogs
- Static site generators (Hugo, Jekyll, etc.)
- Custom blog platforms
- Documentation sites

## Dependencies

```bash
pip install requests beautifulsoup4 markdownify lxml
```

## Next Steps

1. **Test the core library** with one of your existing scripts
2. **Migrate simple scripts** first using the `main()` helper
3. **Migrate complex scripts** using advanced usage pattern
4. **Add new sites** by configuring selectors only

## Future Enhancements

Potential additions to the core library:
- Image downloading and rewriting
- RSS feed support
- Async fetching for speed
- Progress bars
- Resume capability
- Export to other formats (PDF, DOCX)
