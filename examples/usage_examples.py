#!/usr/bin/env python3
"""
Usage examples for DocMigrator.
"""

from pathlib import Path
from docmigrator import DocumentConverter, Config


def basic_conversion_example():
    """Example of basic document conversion."""

    # Load default configuration
    config = Config.default()

    # Create converter
    converter = DocumentConverter(config)

    # Convert a single document
    input_path = Path("documents/sample.docx")
    output_path = Path("output/sample.md")
    assets_path = Path("output/assets")

    result = converter.convert_document(input_path, output_path, assets_path)

    if result.success:
        print(f"Successfully converted {input_path} to {output_path}")
        print(f"Processing time: {result.processing_time:.2f}s")
        print(f"Images extracted: {result.images_extracted}")
    else:
        print(f"Conversion failed: {result.error_message}")


def custom_config_example():
    """Example using custom configuration."""

    # Create custom configuration
    config = Config.from_dict({
        'output': {
            'markdown_flavor': 'github',
            'image_format': 'png',
            'preserve_structure': True
        },
        'conversion': {
            'extract_images': True,
            'table_format': 'markdown',
            'skip_empty_paragraphs': True
        },
        'logging': {
            'level': 'DEBUG',
            'console_output': True
        }
    })

    # Save configuration for reuse
    config.save_to_file(Path("my_config.yaml"))

    print("Custom configuration created and saved")


def batch_conversion_example():
    """Example of batch conversion using the scanner."""

    from docmigrator.scanner import DocumentScanner
    from docmigrator.reporter import ConversionReporter

    # Load configuration
    config = Config.default()

    # Initialize components
    scanner = DocumentScanner(config)
    converter = DocumentConverter(config)
    reporter = ConversionReporter()

    # Scan for documents
    input_dir = Path("documents")
    documents = scanner.scan_directory(input_dir, recursive=True)

    print(f"Found {len(documents)} documents to convert")

    # Convert each document
    output_dir = Path("output")
    assets_dir = output_dir / "assets"

    for doc_path in documents:
        # Calculate output path
        rel_path = doc_path.relative_to(input_dir)
        output_path = output_dir / rel_path.with_suffix('.md')

        # Convert document
        result = converter.convert_document(doc_path, output_path, assets_dir)
        reporter.add_result(result)

        if result.success:
            print(f"✓ {doc_path}")
        else:
            print(f"✗ {doc_path}: {result.error_message}")

    # Print summary
    reporter.print_summary()


def validation_example():
    """Example of document validation."""

    from docmigrator.scanner import DocumentScanner

    config = Config.default()
    scanner = DocumentScanner(config)

    # Scan and validate documents
    input_dir = Path("documents")
    documents = scanner.scan_directory(input_dir)
    valid_documents = scanner.validate_documents(documents)

    print(f"Found {len(documents)} documents")
    print(f"Valid documents: {len(valid_documents)}")

    # Show document information
    for doc_path in valid_documents:
        info = scanner.get_document_info(doc_path)
        print(f"- {info['name']}: {info['size']:,} bytes, {info['extension']}")


def logging_example():
    """Example of logging configuration."""

    from docmigrator.logger import setup_logger, ConversionLogger

    # Configure logging
    config = Config.from_dict({
        'logging': {
            'level': 'INFO',
            'file': 'conversion.log',
            'console_output': True,
            'include_timestamps': True
        }
    })

    # Set up logger
    logger = setup_logger(config, verbose=False)
    conversion_logger = ConversionLogger(logger)

    # Log some conversion events
    input_path = Path("test.docx")
    output_path = Path("test.md")

    conversion_logger.log_conversion_start(input_path, output_path)
    conversion_logger.log_conversion_success(input_path, output_path, 1.23)
    conversion_logger.log_structure_preservation("headings", 5)
    conversion_logger.log_structure_preservation("tables", 2)

    # Print summary
    conversion_logger.log_summary()


def cli_equivalent_example():
    """Example showing how to replicate CLI functionality in code."""

    from docmigrator.scanner import DocumentScanner
    from docmigrator.reporter import ConversionReporter
    from docmigrator.logger import setup_logger

    # This is equivalent to:
    # docmigrator convert /path/to/docs --output /path/to/output --config config.yaml

    input_path = Path("documents")
    output_path = Path("output_markdown")
    config_path = Path("config.yaml")

    # Load configuration
    if config_path.exists():
        config = Config.from_file(config_path)
    else:
        config = Config.default()

    # Set up logging
    logger = setup_logger(config, verbose=True)

    # Initialize components
    scanner = DocumentScanner(config)
    converter = DocumentConverter(config)
    reporter = ConversionReporter()

    try:
        # Scan for documents
        print(f"Scanning for Word documents in: {input_path}")
        documents = scanner.scan_directory(input_path, recursive=True)

        if not documents:
            print("No Word documents found.")
            return

        print(f"Found {len(documents)} Word document(s)")

        # Create output directory
        output_path.mkdir(parents=True, exist_ok=True)
        assets_path = config.get_assets_path(output_path)

        # Convert documents
        print(f"Converting documents to: {output_path}")

        for doc_path in documents:
            try:
                # Calculate output path preserving directory structure
                rel_path = doc_path.relative_to(input_path)
                md_output_path = output_path / rel_path.with_suffix('.md')

                # Ensure output directory exists
                md_output_path.parent.mkdir(parents=True, exist_ok=True)

                # Convert document
                result = converter.convert_document(doc_path, md_output_path, assets_path)
                reporter.add_result(result)

                if result.success:
                    print(f"✓ Converted: {doc_path}")
                else:
                    print(f"✗ Failed: {doc_path} - {result.error_message}")

            except Exception as e:
                print(f"✗ Error: {doc_path} - {e}")
                reporter.add_error(doc_path, str(e))

        # Display summary
        reporter.print_summary()

    except Exception as e:
        print(f"Error during conversion: {e}")


if __name__ == "__main__":
    print("DocMigrator Usage Examples")
    print("=" * 30)

    print("\n1. Basic conversion example:")
    try:
        basic_conversion_example()
    except Exception as e:
        print(f"Example failed: {e}")

    print("\n2. Custom configuration example:")
    try:
        custom_config_example()
    except Exception as e:
        print(f"Example failed: {e}")

    print("\n3. Logging example:")
    try:
        logging_example()
    except Exception as e:
        print(f"Example failed: {e}")

    print("\nAll examples completed!")