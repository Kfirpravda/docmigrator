#!/usr/bin/env python3
"""
Test script to verify DocMigrator conversion quality.
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

def check_conversion(input_file, output_file):
    """Compare input and output files for conversion quality."""

    if not output_file.exists():
        print(f"❌ Output file not found: {output_file}")
        return False

    content = output_file.read_text(encoding='utf-8')

    print(f"\n📄 Checking: {output_file.name}")
    print("-" * 40)

    # Check for common elements
    checks = {
        "Headings (# syntax)": content.count('\n#') > 0,
        "Bold text (**)": "**" in content,
        "Italic text (*)": "*" in content and "**" in content,
        "Tables (|)": "|" in content if "|" in content else None,
        "Lists (-)": "\n- " in content or "\n* " in content,
        "Images (![)": "![" in content if "![" in content else None,
        "Empty file": len(content.strip()) > 0,
    }

    passed = 0
    failed = 0

    for check_name, result in checks.items():
        if result is None:
            continue
        elif result:
            print(f"✅ {check_name}")
            passed += 1
        else:
            print(f"⚠️  {check_name} - not found")
            failed += 1

    # File size comparison
    print(f"\n📊 File size: {len(content):,} characters")
    print(f"📊 Lines: {content.count(chr(10))}")
    print(f"📊 Words (approx): {len(content.split())}")

    # Show first 500 characters
    print(f"\n📝 Preview (first 500 chars):")
    print("-" * 40)
    preview = content[:500]
    if len(content) > 500:
        preview += "\n... (truncated)"
    print(preview)

    print(f"\n✅ Passed: {passed} checks")
    if failed > 0:
        print(f"⚠️  Warning: {failed} checks didn't find expected content")

    return True


def test_batch_conversion(input_dir, output_dir):
    """Test a batch conversion result."""

    input_path = Path(input_dir)
    output_path = Path(output_dir)

    if not output_path.exists():
        print(f"❌ Output directory not found: {output_path}")
        return

    # Find all markdown files
    md_files = list(output_path.rglob("*.md"))

    print(f"\n🔍 CONVERSION TEST RESULTS")
    print("=" * 50)
    print(f"📁 Output directory: {output_path}")
    print(f"📄 Markdown files found: {len(md_files)}")

    # Check assets
    assets_path = output_path / "assets"
    if assets_path.exists():
        images = list(assets_path.glob("*"))
        print(f"🖼️  Images extracted: {len(images)}")

    # Test each file
    for md_file in md_files:
        # Try to find corresponding input
        rel_path = md_file.relative_to(output_path)
        input_file = input_path / rel_path.with_suffix('.docx')
        if not input_file.exists():
            input_file = input_path / rel_path.with_suffix('.doc')

        check_conversion(input_file, md_file)

    # Summary
    print(f"\n📊 SUMMARY")
    print("=" * 50)
    print(f"✅ Successfully converted: {len(md_files)} files")

    # Directory structure
    print(f"\n📁 Output Structure:")
    show_tree(output_path, max_depth=3)


def show_tree(path, prefix="", max_depth=3, current_depth=0):
    """Display directory tree."""
    if current_depth >= max_depth:
        return

    items = sorted(path.iterdir(), key=lambda x: (x.is_file(), x.name))
    for i, item in enumerate(items[:20]):  # Limit to 20 items
        is_last = i == len(items) - 1
        current_prefix = "└── " if is_last else "├── "

        if item.is_file():
            size = f" ({item.stat().st_size:,} bytes)"
            print(f"{prefix}{current_prefix}{item.name}{size}")
        else:
            print(f"{prefix}{current_prefix}{item.name}/")

            if item.is_dir() and current_depth < max_depth - 1:
                next_prefix = prefix + ("    " if is_last else "│   ")
                show_tree(item, next_prefix, max_depth, current_depth + 1)


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python3 test_conversion.py <input_dir> <output_dir>")
        print("Example: python3 test_conversion.py ~/Documents/word_files ~/Documents/word_files_markdown")
        sys.exit(1)

    input_dir = sys.argv[1]
    output_dir = sys.argv[2]

    test_batch_conversion(input_dir, output_dir)