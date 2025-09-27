#!/usr/bin/env python3
"""
Demo script for DocMigrator Phase 1.
Creates sample documents and demonstrates the conversion process.
"""

import tempfile
from pathlib import Path
import sys
import os

# Add the src directory to the Python path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from docmigrator import Config, DocumentConverter
from docmigrator.scanner import DocumentScanner
from docmigrator.reporter import ConversionReporter
from docmigrator.logger import setup_logger

try:
    from docx import Document
    from docx.shared import Inches
except ImportError:
    print("python-docx not installed. Install with: pip install python-docx")
    sys.exit(1)


def create_sample_documents(base_path: Path) -> None:
    """Create sample Word documents for demonstration."""

    print("Creating sample Word documents...")

    # Create main document
    doc1 = Document()
    doc1.add_heading('Sample Document 1', 0)
    doc1.add_heading('Introduction', level=1)
    doc1.add_paragraph('This is a sample document created for DocMigrator demonstration.')
    doc1.add_paragraph('It contains various elements that will be converted to Markdown.')

    doc1.add_heading('Features Demonstrated', level=1)
    doc1.add_paragraph('The following features are shown in this document:')

    # Add a list
    for item in ['Headings at multiple levels', 'Formatted text with bold and italic', 'Tables with data', 'Multiple paragraphs']:
        p = doc1.add_paragraph(item, style='List Bullet')

    # Add a table
    doc1.add_heading('Sample Table', level=2)
    table = doc1.add_table(rows=1, cols=3)
    table.style = 'Table Grid'
    hdr_cells = table.rows[0].cells
    hdr_cells[0].text = 'Feature'
    hdr_cells[1].text = 'Status'
    hdr_cells[2].text = 'Notes'

    # Add table data
    for i, (feature, status, notes) in enumerate([
        ('Heading Conversion', 'Complete', 'All heading levels supported'),
        ('Text Formatting', 'Complete', 'Bold and italic preserved'),
        ('Table Support', 'Complete', 'Converted to Markdown tables'),
        ('Image Extraction', 'Complete', 'Images saved to assets folder')
    ]):
        row_cells = table.add_row().cells
        row_cells[0].text = feature
        row_cells[1].text = status
        row_cells[2].text = notes

    # Add formatted text
    doc1.add_heading('Text Formatting Examples', level=2)
    p = doc1.add_paragraph('This paragraph contains ')
    p.add_run('bold text').bold = True
    p.add_run(' and ')
    p.add_run('italic text').italic = True
    p.add_run(' and ')
    p.add_run('bold italic text').bold = True
    p.runs[-1].italic = True
    p.add_run(' to demonstrate formatting preservation.')

    doc1.save(base_path / 'sample_document_1.docx')

    # Create a subdirectory with another document
    subdir = base_path / 'reports'
    subdir.mkdir(exist_ok=True)

    doc2 = Document()
    doc2.add_heading('Monthly Report', 0)
    doc2.add_heading('Executive Summary', level=1)
    doc2.add_paragraph('This is a sample monthly report document.')
    doc2.add_paragraph('It demonstrates how DocMigrator handles documents in subdirectories.')

    doc2.add_heading('Key Metrics', level=1)
    doc2.add_paragraph('The following metrics were achieved this month:')

    # Add numbered list
    for i, item in enumerate(['Documents processed: 1,247', 'Success rate: 98.5%', 'Average processing time: 2.3 seconds'], 1):
        doc2.add_paragraph(f'{i}. {item}')

    doc2.add_heading('Conclusion', level=1)
    doc2.add_paragraph('DocMigrator successfully converted all documents while preserving structure and formatting.')

    doc2.save(subdir / 'monthly_report.docx')

    # Create a simple document
    doc3 = Document()
    doc3.add_heading('Simple Document', 0)
    doc3.add_paragraph('This is a simple document with minimal content.')
    doc3.add_paragraph('It tests basic conversion functionality.')

    doc3.save(base_path / 'simple_doc.docx')

    print(f"Created 3 sample documents in {base_path}")


def demonstrate_conversion():
    """Demonstrate the DocMigrator conversion process."""

    print("="*60)
    print("DocMigrator Phase 1 Demonstration")
    print("="*60)

    with tempfile.TemporaryDirectory() as temp_dir:
        temp_path = Path(temp_dir)
        input_path = temp_path / 'input_documents'
        output_path = temp_path / 'converted_markdown'

        # Create input directory
        input_path.mkdir()

        # Create sample documents
        create_sample_documents(input_path)

        print(f"\nInput directory: {input_path}")
        print(f"Output directory: {output_path}")

        # Load configuration
        config = Config.default()

        # Set up logging
        logger = setup_logger(config, verbose=True)

        # Initialize components
        scanner = DocumentScanner(config)
        converter = DocumentConverter(config)
        reporter = ConversionReporter()

        try:
            # Scan for documents
            print(f"\n📁 Scanning for Word documents...")
            documents = scanner.scan_directory(input_path, recursive=True)

            if not documents:
                print("❌ No Word documents found.")
                return

            print(f"✅ Found {len(documents)} Word document(s):")
            for doc_path in documents:
                file_size = doc_path.stat().st_size
                print(f"   📄 {doc_path.relative_to(input_path)} ({file_size:,} bytes)")

            # Create output directory
            output_path.mkdir(parents=True, exist_ok=True)
            assets_path = config.get_assets_path(output_path)

            # Convert documents
            print(f"\n🔄 Converting documents...")

            for i, doc_path in enumerate(documents, 1):
                try:
                    print(f"\n[{i}/{len(documents)}] Processing: {doc_path.name}")

                    # Calculate output path preserving directory structure
                    rel_path = doc_path.relative_to(input_path)
                    md_output_path = output_path / rel_path.with_suffix('.md')

                    # Ensure output directory exists
                    md_output_path.parent.mkdir(parents=True, exist_ok=True)

                    # Convert document
                    result = converter.convert_document(doc_path, md_output_path, assets_path)
                    reporter.add_result(result)

                    if result.success:
                        print(f"   ✅ Success! Time: {result.processing_time:.2f}s")
                        print(f"   📄 Output: {md_output_path.relative_to(output_path)}")
                        if result.images_extracted > 0:
                            print(f"   🖼️  Images extracted: {result.images_extracted}")
                        if result.tables_converted > 0:
                            print(f"   📊 Tables converted: {result.tables_converted}")
                        if result.headings_preserved > 0:
                            print(f"   📑 Headings preserved: {result.headings_preserved}")
                    else:
                        print(f"   ❌ Failed: {result.error_message}")

                except Exception as e:
                    print(f"   ❌ Error: {e}")
                    reporter.add_error(doc_path, str(e))

            # Display summary
            print(f"\n📊 CONVERSION RESULTS")
            print("="*40)
            reporter.print_summary()

            # Show output structure
            print(f"\n📁 OUTPUT STRUCTURE")
            print("="*40)
            print(f"Output directory: {output_path}")

            def show_tree(path, prefix="", max_depth=3, current_depth=0):
                if current_depth >= max_depth:
                    return

                items = sorted(path.iterdir(), key=lambda x: (x.is_file(), x.name))
                for i, item in enumerate(items):
                    is_last = i == len(items) - 1
                    current_prefix = "└── " if is_last else "├── "
                    print(f"{prefix}{current_prefix}{item.name}")

                    if item.is_dir() and current_depth < max_depth - 1:
                        next_prefix = prefix + ("    " if is_last else "│   ")
                        show_tree(item, next_prefix, max_depth, current_depth + 1)

            show_tree(output_path)

            # Show sample content
            print(f"\n📄 SAMPLE CONVERTED CONTENT")
            print("="*40)

            first_md_file = None
            for md_file in output_path.rglob("*.md"):
                first_md_file = md_file
                break

            if first_md_file:
                print(f"Content of {first_md_file.name}:")
                print("-" * 30)
                content = first_md_file.read_text(encoding='utf-8')
                # Show first 20 lines
                lines = content.split('\n')[:20]
                for line in lines:
                    print(line)
                if len(content.split('\n')) > 20:
                    print("... (truncated)")

            print(f"\n✅ Demonstration completed successfully!")
            print(f"📁 Temporary files created in: {temp_path}")
            print("📝 Note: Files will be automatically cleaned up when demo exits.")

        except KeyboardInterrupt:
            print("\n❌ Demonstration interrupted by user.")
        except Exception as e:
            print(f"\n❌ Error during demonstration: {e}")


if __name__ == "__main__":
    demonstrate_conversion()