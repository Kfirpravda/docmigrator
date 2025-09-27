#!/usr/bin/env python3
"""
Command-line interface for DocMigrator.
"""

import sys
import click
from pathlib import Path
from typing import Optional

from .converter import DocumentConverter
from .config import Config
from .scanner import DocumentScanner
from .logger import setup_logger
from .reporter import ConversionReporter


@click.group()
@click.version_option()
def cli():
    """DocMigrator: Batch convert Microsoft Word documents to Markdown format."""
    pass


@cli.command()
@click.argument('input_path', type=click.Path(exists=True, path_type=Path))
@click.option('--output', '-o', type=click.Path(path_type=Path),
              help='Output directory (default: input_path + "_markdown")')
@click.option('--config', '-c', type=click.Path(exists=True, path_type=Path),
              help='Configuration file path')
@click.option('--dry-run', is_flag=True,
              help='Preview what will be converted without performing conversion')
@click.option('--recursive/--no-recursive', default=True,
              help='Scan subdirectories recursively')
@click.option('--verbose', '-v', is_flag=True, help='Enable verbose output')
def convert(input_path: Path, output: Optional[Path], config: Optional[Path],
           dry_run: bool, recursive: bool, verbose: bool):
    """Convert Word documents in INPUT_PATH to Markdown format."""

    # Set up default output path if not provided
    if output is None:
        output = input_path.parent / f"{input_path.name}_markdown"

    # Load configuration
    try:
        if config:
            config_obj = Config.from_file(config)
        else:
            config_obj = Config.default()
    except Exception as e:
        click.echo(f"Error loading configuration: {e}", err=True)
        sys.exit(1)

    # Set up logging
    logger = setup_logger(config_obj, verbose)

    # Initialize components
    scanner = DocumentScanner(config_obj)
    converter = DocumentConverter(config_obj)
    reporter = ConversionReporter()

    try:
        # Scan for documents
        click.echo(f"Scanning for Word documents in: {input_path}")
        documents = scanner.scan_directory(input_path, recursive=recursive)

        if not documents:
            click.echo("No Word documents found in the specified directory.")
            return

        click.echo(f"Found {len(documents)} Word document(s)")

        if dry_run:
            click.echo("\n--- DRY RUN MODE ---")
            for doc_path in documents:
                rel_path = doc_path.relative_to(input_path)
                output_path = output / rel_path.with_suffix('.md')
                click.echo(f"Would convert: {doc_path} -> {output_path}")
            return

        # Perform conversion
        click.echo(f"\nConverting documents to: {output}")
        output.mkdir(parents=True, exist_ok=True)

        with click.progressbar(documents, label='Converting documents') as docs:
            for doc_path in docs:
                try:
                    # Calculate output path preserving directory structure
                    rel_path = doc_path.relative_to(input_path)
                    output_path = output / rel_path.with_suffix('.md')

                    # Ensure output directory exists
                    output_path.parent.mkdir(parents=True, exist_ok=True)

                    # Convert document
                    result = converter.convert_document(doc_path, output_path, output)
                    reporter.add_result(result)

                except Exception as e:
                    logger.error(f"Failed to convert {doc_path}: {e}")
                    reporter.add_error(doc_path, str(e))

        # Display summary
        reporter.print_summary()

    except KeyboardInterrupt:
        click.echo("\nConversion interrupted by user.", err=True)
        sys.exit(1)
    except Exception as e:
        click.echo(f"Error during conversion: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.argument('input_path', type=click.Path(exists=True, path_type=Path))
@click.option('--recursive/--no-recursive', default=True,
              help='Scan subdirectories recursively')
def scan(input_path: Path, recursive: bool):
    """Scan directory for Word documents without converting."""

    config_obj = Config.default()
    scanner = DocumentScanner(config_obj)

    click.echo(f"Scanning for Word documents in: {input_path}")
    documents = scanner.scan_directory(input_path, recursive=recursive)

    if not documents:
        click.echo("No Word documents found.")
        return

    click.echo(f"\nFound {len(documents)} Word document(s):")
    for doc_path in documents:
        file_size = doc_path.stat().st_size
        size_str = f"{file_size:,} bytes"
        click.echo(f"  {doc_path} ({size_str})")


@cli.command()
def init_config():
    """Create a default configuration file in the current directory."""

    config_path = Path("docmigrator_config.yaml")

    if config_path.exists():
        if not click.confirm(f"{config_path} already exists. Overwrite?"):
            return

    config_obj = Config.default()
    config_obj.save_to_file(config_path)

    click.echo(f"Created configuration file: {config_path}")
    click.echo("Edit this file to customize conversion settings.")


def main():
    """Entry point for the command-line interface."""
    cli()


if __name__ == '__main__':
    main()