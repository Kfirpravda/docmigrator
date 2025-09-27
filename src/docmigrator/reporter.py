"""
Conversion reporting and summary system for DocMigrator.
"""

import time
from pathlib import Path
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from datetime import datetime

import click


@dataclass
class ConversionResult:
    """Result of a single document conversion."""
    input_path: Path
    output_path: Path
    success: bool
    processing_time: float
    file_size_input: int
    file_size_output: Optional[int] = None
    images_extracted: int = 0
    tables_converted: int = 0
    headings_preserved: int = 0
    error_message: Optional[str] = None
    warnings: List[str] = None

    def __post_init__(self):
        if self.warnings is None:
            self.warnings = []


class ConversionReporter:
    """Manages conversion reporting and summary generation."""

    def __init__(self):
        """Initialize the conversion reporter."""
        self.results: List[ConversionResult] = []
        self.errors: List[tuple] = []  # (path, error_message)
        self.start_time = time.time()

    def add_result(self, result: ConversionResult) -> None:
        """Add a conversion result.

        Args:
            result: ConversionResult object containing conversion details
        """
        self.results.append(result)

    def add_error(self, input_path: Path, error_message: str) -> None:
        """Add a conversion error.

        Args:
            input_path: Path to the document that failed
            error_message: Error description
        """
        self.errors.append((input_path, error_message))

    def get_summary_stats(self) -> Dict[str, Any]:
        """Get summary statistics for all conversions.

        Returns:
            Dictionary containing conversion statistics
        """
        total_conversions = len(self.results)
        successful_conversions = sum(1 for r in self.results if r.success)
        total_errors = len(self.errors) + sum(1 for r in self.results if not r.success)

        total_input_size = sum(r.file_size_input for r in self.results)
        total_output_size = sum(r.file_size_output or 0 for r in self.results if r.file_size_output)

        total_images = sum(r.images_extracted for r in self.results)
        total_tables = sum(r.tables_converted for r in self.results)
        total_headings = sum(r.headings_preserved for r in self.results)

        total_processing_time = sum(r.processing_time for r in self.results)
        elapsed_time = time.time() - self.start_time

        success_rate = (successful_conversions / max(total_conversions, 1)) * 100

        return {
            'total_conversions': total_conversions,
            'successful_conversions': successful_conversions,
            'failed_conversions': total_conversions - successful_conversions,
            'total_errors': total_errors,
            'success_rate': success_rate,
            'total_input_size': total_input_size,
            'total_output_size': total_output_size,
            'total_images_extracted': total_images,
            'total_tables_converted': total_tables,
            'total_headings_preserved': total_headings,
            'total_processing_time': total_processing_time,
            'elapsed_time': elapsed_time,
            'avg_processing_time': total_processing_time / max(total_conversions, 1)
        }

    def print_summary(self) -> None:
        """Print a comprehensive conversion summary to the console."""
        stats = self.get_summary_stats()

        click.echo("\n" + "="*60)
        click.echo("CONVERSION SUMMARY")
        click.echo("="*60)

        # Overall statistics
        click.echo(f"📊 Overall Statistics:")
        click.echo(f"   Total documents processed: {stats['total_conversions']}")
        click.echo(f"   Successful conversions: {stats['successful_conversions']}")
        click.echo(f"   Failed conversions: {stats['failed_conversions']}")
        click.echo(f"   Success rate: {stats['success_rate']:.1f}%")

        # Performance metrics
        click.echo(f"\n⏱️  Performance:")
        click.echo(f"   Total processing time: {stats['total_processing_time']:.2f}s")
        click.echo(f"   Elapsed time: {stats['elapsed_time']:.2f}s")
        click.echo(f"   Average time per document: {stats['avg_processing_time']:.2f}s")

        # Content statistics
        if stats['total_conversions'] > 0:
            click.echo(f"\n📄 Content Statistics:")
            click.echo(f"   Images extracted: {stats['total_images_extracted']}")
            click.echo(f"   Tables converted: {stats['total_tables_converted']}")
            click.echo(f"   Headings preserved: {stats['total_headings_preserved']}")

        # File size information
        if stats['total_input_size'] > 0:
            input_size_mb = stats['total_input_size'] / (1024 * 1024)
            output_size_mb = stats['total_output_size'] / (1024 * 1024)
            click.echo(f"\n💾 File Sizes:")
            click.echo(f"   Total input size: {input_size_mb:.2f} MB")
            click.echo(f"   Total output size: {output_size_mb:.2f} MB")

        # Error details
        if stats['total_errors'] > 0:
            click.echo(f"\n❌ Errors ({stats['total_errors']} total):")

            # Show failed conversions
            failed_results = [r for r in self.results if not r.success]
            for result in failed_results[:5]:  # Show first 5 failures
                click.echo(f"   {result.input_path}: {result.error_message}")

            # Show other errors
            for path, error in self.errors[:5]:  # Show first 5 other errors
                click.echo(f"   {path}: {error}")

            if stats['total_errors'] > 10:
                click.echo(f"   ... and {stats['total_errors'] - 10} more errors")

        # Warnings summary
        warning_count = sum(len(r.warnings) for r in self.results)
        if warning_count > 0:
            click.echo(f"\n⚠️  Warnings: {warning_count} total")

        click.echo("\n" + "="*60)

    def print_detailed_report(self) -> None:
        """Print a detailed report of all conversions."""
        click.echo("\n" + "="*60)
        click.echo("DETAILED CONVERSION REPORT")
        click.echo("="*60)

        for i, result in enumerate(self.results, 1):
            status = "✅ SUCCESS" if result.success else "❌ FAILED"
            click.echo(f"\n[{i:3d}] {status}")
            click.echo(f"      Input:  {result.input_path}")
            click.echo(f"      Output: {result.output_path}")
            click.echo(f"      Time:   {result.processing_time:.2f}s")

            if result.success:
                click.echo(f"      Size:   {result.file_size_input:,} → "
                          f"{result.file_size_output or 0:,} bytes")
                if result.images_extracted > 0:
                    click.echo(f"      Images: {result.images_extracted}")
                if result.tables_converted > 0:
                    click.echo(f"      Tables: {result.tables_converted}")
                if result.headings_preserved > 0:
                    click.echo(f"      Headings: {result.headings_preserved}")
            else:
                click.echo(f"      Error:  {result.error_message}")

            if result.warnings:
                for warning in result.warnings:
                    click.echo(f"      Warning: {warning}")

    def export_to_file(self, output_path: Path, format: str = 'json') -> None:
        """Export conversion report to a file.

        Args:
            output_path: Path where to save the report
            format: Export format ('json', 'csv', 'txt')
        """
        stats = self.get_summary_stats()

        if format.lower() == 'json':
            self._export_json(output_path, stats)
        elif format.lower() == 'csv':
            self._export_csv(output_path)
        elif format.lower() == 'txt':
            self._export_text(output_path, stats)
        else:
            raise ValueError(f"Unsupported export format: {format}")

    def _export_json(self, output_path: Path, stats: Dict[str, Any]) -> None:
        """Export report as JSON."""
        import json

        report_data = {
            'timestamp': datetime.now().isoformat(),
            'summary': stats,
            'results': [
                {
                    'input_path': str(r.input_path),
                    'output_path': str(r.output_path),
                    'success': r.success,
                    'processing_time': r.processing_time,
                    'file_size_input': r.file_size_input,
                    'file_size_output': r.file_size_output,
                    'images_extracted': r.images_extracted,
                    'tables_converted': r.tables_converted,
                    'headings_preserved': r.headings_preserved,
                    'error_message': r.error_message,
                    'warnings': r.warnings
                } for r in self.results
            ],
            'errors': [
                {'path': str(path), 'error': error}
                for path, error in self.errors
            ]
        }

        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(report_data, f, indent=2, ensure_ascii=False)

    def _export_csv(self, output_path: Path) -> None:
        """Export report as CSV."""
        import csv

        with open(output_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)

            # Header
            writer.writerow([
                'Input Path', 'Output Path', 'Success', 'Processing Time (s)',
                'Input Size (bytes)', 'Output Size (bytes)', 'Images Extracted',
                'Tables Converted', 'Headings Preserved', 'Error Message', 'Warnings'
            ])

            # Data rows
            for result in self.results:
                writer.writerow([
                    str(result.input_path),
                    str(result.output_path),
                    result.success,
                    f"{result.processing_time:.2f}",
                    result.file_size_input,
                    result.file_size_output or '',
                    result.images_extracted,
                    result.tables_converted,
                    result.headings_preserved,
                    result.error_message or '',
                    '; '.join(result.warnings) if result.warnings else ''
                ])

    def _export_text(self, output_path: Path, stats: Dict[str, Any]) -> None:
        """Export report as plain text."""
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write("DocMigrator Conversion Report\n")
            f.write("=" * 40 + "\n\n")
            f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")

            # Summary
            f.write("Summary:\n")
            f.write(f"  Total documents processed: {stats['total_conversions']}\n")
            f.write(f"  Successful conversions: {stats['successful_conversions']}\n")
            f.write(f"  Failed conversions: {stats['failed_conversions']}\n")
            f.write(f"  Success rate: {stats['success_rate']:.1f}%\n")
            f.write(f"  Total processing time: {stats['total_processing_time']:.2f}s\n\n")

            # Individual results
            f.write("Individual Results:\n")
            f.write("-" * 20 + "\n")
            for i, result in enumerate(self.results, 1):
                status = "SUCCESS" if result.success else "FAILED"
                f.write(f"{i:3d}. {status} - {result.input_path}\n")
                if not result.success and result.error_message:
                    f.write(f"     Error: {result.error_message}\n")
                f.write(f"     Time: {result.processing_time:.2f}s\n\n")