#!/usr/bin/env python3
"""
Test script for blog_to_md_core library.

Run this to verify the core library works correctly.
"""

from __future__ import annotations

import re
import tempfile
from pathlib import Path

# Test imports
try:
    from blog_to_md_core import (
        ArticleRecord,
        build_session,
        clean_filename,
        collapse_blank_lines,
        crawl_article_urls,
        detect_code_language,
        extract_article_links,
        extract_metadata_from_markdown,
        fetch_text,
        get_text,
        is_article_url,
        main,
        normalize_url,
        render_fenced_code_block,
        save_markdown,
    )
    print("[OK] All imports successful")
except ImportError as e:
    print(f"[FAIL] Import failed: {e}")
    print("Make sure blog_to_md_core.py is in the same directory")
    exit(1)


def test_normalize_url():
    """Test URL normalization."""
    print("\nTesting normalize_url...")

    # Test relative URL
    result = normalize_url("/posts/123/", "https://example.com")
    assert result == "https://example.com/posts/123/", f"Expected https://example.com/posts/123/, got {result}"

    # Test absolute URL (note: normalize_url adds trailing slash for paths without extension)
    result = normalize_url("https://other.com/page", "https://example.com")
    assert result == "https://other.com/page/", f"Expected https://other.com/page/, got {result}"

    # Test trailing slash
    result = normalize_url("/posts/123", "https://example.com")
    assert result == "https://example.com/posts/123/", f"Expected https://example.com/posts/123/, got {result}"

    print("[OK] normalize_url tests passed")


def test_is_article_url():
    """Test article URL matching."""
    print("\nTesting is_article_url...")

    pattern = re.compile(r"^https://example\.com/posts/\d+/$")

    # Test matching URL
    assert is_article_url("https://example.com/posts/123/", pattern) == True

    # Test non-matching URL
    assert is_article_url("https://example.com/about/", pattern) == False
    assert is_article_url("https://other.com/posts/123/", pattern) == False

    print("[OK] is_article_url tests passed")


def test_collapse_blank_lines():
    """Test blank line collapsing."""
    print("\nTesting collapse_blank_lines...")

    # Test multiple blank lines
    result = collapse_blank_lines("line1\n\n\n\nline2")
    assert result == "line1\n\nline2\n", f"Expected 'line1\\n\\nline2\\n', got {repr(result)}"

    # Test Windows line endings
    result = collapse_blank_lines("line1\r\n\r\nline2")
    assert result == "line1\n\nline2\n", f"Expected 'line1\\n\\nline2\\n', got {repr(result)}"

    print("[OK] collapse_blank_lines tests passed")


def test_get_text():
    """Test text extraction."""
    print("\nTesting get_text...")

    from bs4 import BeautifulSoup

    # Test with HTML
    html = "<p>Hello <b>World</b></p>"
    soup = BeautifulSoup(html, "lxml")
    result = get_text(soup.find("p"))
    assert result == "Hello World", f"Expected 'Hello World', got {repr(result)}"

    # Test with None
    result = get_text(None)
    assert result == "", f"Expected '', got {repr(result)}"

    print("[OK] get_text tests passed")


def test_detect_code_language():
    """Test code language detection."""
    print("\nTesting detect_code_language...")

    # Test SQL
    sql_code = "SELECT * FROM users WHERE id = 1;"
    assert detect_code_language(sql_code) == "sql"

    # Test Bash
    bash_code = "$ ls -la /tmp"
    assert detect_code_language(bash_code) == "bash"

    # Test unknown
    unknown_code = "Hello World"
    assert detect_code_language(unknown_code) == ""

    print("[OK] detect_code_language tests passed")


def test_render_fenced_code_block():
    """Test code block rendering."""
    print("\nTesting render_fenced_code_block...")

    # Test SQL code
    sql_code = "SELECT * FROM users;"
    result = render_fenced_code_block(sql_code)
    assert result == "```sql\nSELECT * FROM users;\n```", f"Unexpected result: {repr(result)}"

    # Test unknown code
    unknown_code = "Hello World"
    result = render_fenced_code_block(unknown_code)
    assert result == "```\nHello World\n```", f"Unexpected result: {repr(result)}"

    print("[OK] render_fenced_code_block tests passed")


def test_clean_filename():
    """Test filename cleaning."""
    print("\nTesting clean_filename...")

    # Test basic cleaning
    assert clean_filename("Hello World") == "Hello_World"
    assert clean_filename("file/name") == "file_name"
    assert clean_filename('file<>:"|?*name') == "filename"

    # Test empty result
    assert clean_filename("") == "article"
    assert clean_filename("...") == "article"

    print("[OK] clean_filename tests passed")


def test_extract_metadata_from_markdown():
    """Test metadata extraction."""
    print("\nTesting extract_metadata_from_markdown...")

    markdown = """# Test Title

- Date: 2024-01-15
- Author: Test Author
- Category: Test Category
- Source: https://example.com/posts/123/

Content here...
"""

    metadata = extract_metadata_from_markdown(markdown)
    assert metadata["title"] == "Test Title", f"Expected 'Test Title', got {metadata['title']}"
    assert metadata["date"] == "2024-01-15", f"Expected '2024-01-15', got {metadata['date']}"
    assert metadata["author"] == "Test Author", f"Expected 'Test Author', got {metadata['author']}"
    assert metadata["category"] == "Test Category", f"Expected 'Test Category', got {metadata['category']}"

    print("[OK] extract_metadata_from_markdown tests passed")


def test_save_markdown():
    """Test Markdown saving."""
    print("\nTesting save_markdown...")

    markdown = """# Test Article

- Date: 2024-01-15
- Author: Test Author

Test content.
"""

    with tempfile.TemporaryDirectory() as tmpdir:
        output_dir = Path(tmpdir)
        path = save_markdown(output_dir, markdown)

        # Check file exists
        assert path.exists(), f"File not created: {path}"

        # Check content
        content = path.read_text(encoding="utf-8")
        assert "# Test Article" in content
        assert "Test content." in content

        # Check unique naming
        path2 = save_markdown(output_dir, markdown)
        assert path2 != path, "Duplicate filename not handled"
        assert path2.exists(), f"Second file not created: {path2}"

    print("[OK] save_markdown tests passed")


def test_build_session():
    """Test session building."""
    print("\nTesting build_session...")

    session = build_session()
    assert session is not None
    assert "User-Agent" in session.headers
    assert "Accept" in session.headers

    print("[OK] build_session tests passed")


def run_all_tests():
    """Run all tests."""
    print("=" * 50)
    print("Blog to Markdown Core Library Tests")
    print("=" * 50)

    tests = [
        test_normalize_url,
        test_is_article_url,
        test_collapse_blank_lines,
        test_get_text,
        test_detect_code_language,
        test_render_fenced_code_block,
        test_clean_filename,
        test_extract_metadata_from_markdown,
        test_save_markdown,
        test_build_session,
    ]

    passed = 0
    failed = 0

    for test in tests:
        try:
            test()
            passed += 1
        except AssertionError as e:
            print(f"[FAIL] {test.__name__} failed: {e}")
            failed += 1
        except Exception as e:
            print(f"[FAIL] {test.__name__} error: {e}")
            failed += 1

    print("\n" + "=" * 50)
    print(f"Results: {passed} passed, {failed} failed")
    print("=" * 50)

    return 0 if failed == 0 else 1


if __name__ == "__main__":
    exit(run_all_tests())
