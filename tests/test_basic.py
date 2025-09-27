#!/usr/bin/env python3
"""
Basic tests for DocMigrator functionality.
"""

import pytest
from pathlib import Path
import tempfile
import shutil

from docmigrator import Config, DocumentConverter
from docmigrator.scanner import DocumentScanner
from docmigrator.reporter import ConversionReporter


class TestConfig:
    """Tests for configuration management."""

    def test_default_config(self):
        """Test default configuration creation."""
        config = Config.default()

        assert config.output.preserve_structure is True
        assert config.output.markdown_flavor == "github"
        assert config.conversion.extract_images is True
        assert config.logging.level == "INFO"

    def test_config_validation(self):
        """Test configuration validation."""
        config = Config.default()

        # Valid config should not raise
        config.validate()

        # Invalid markdown flavor should raise
        config.output.markdown_flavor = "invalid"
        with pytest.raises(ValueError, match="Invalid markdown flavor"):
            config.validate()

    def test_config_from_dict(self):
        """Test creating config from dictionary."""
        data = {
            'output': {
                'markdown_flavor': 'commonmark',
                'image_format': 'jpg'
            },
            'logging': {
                'level': 'DEBUG'
            }
        }

        config = Config.from_dict(data)
        assert config.output.markdown_flavor == 'commonmark'
        assert config.output.image_format == 'jpg'
        assert config.logging.level == 'DEBUG'

    def test_config_save_load(self):
        """Test saving and loading configuration."""
        with tempfile.TemporaryDirectory() as temp_dir:
            config_path = Path(temp_dir) / "test_config.yaml"

            # Create and save config
            original_config = Config.default()
            original_config.output.markdown_flavor = 'pandoc'
            original_config.save_to_file(config_path)

            # Load config
            loaded_config = Config.from_file(config_path)
            assert loaded_config.output.markdown_flavor == 'pandoc'


class TestDocumentScanner:
    """Tests for document scanning functionality."""

    def test_scanner_initialization(self):
        """Test scanner initialization."""
        config = Config.default()
        scanner = DocumentScanner(config)
        assert scanner.config == config

    def test_is_word_document(self):
        """Test Word document detection."""
        config = Config.default()
        scanner = DocumentScanner(config)

        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)

            # Create test files
            (temp_path / "test.docx").write_bytes(b"fake docx content" * 10)
            (temp_path / "test.doc").write_bytes(b"fake doc content" * 10)
            (temp_path / "test.txt").write_text("not a word doc")
            (temp_path / ".hidden.docx").write_bytes(b"hidden file")
            (temp_path / "~temp.docx").write_bytes(b"temp file")

            # Test detection
            assert scanner._is_word_document(temp_path / "test.docx") is True
            assert scanner._is_word_document(temp_path / "test.doc") is True
            assert scanner._is_word_document(temp_path / "test.txt") is False
            assert scanner._is_word_document(temp_path / ".hidden.docx") is False
            assert scanner._is_word_document(temp_path / "~temp.docx") is False

    def test_scan_directory(self):
        """Test directory scanning."""
        config = Config.default()
        scanner = DocumentScanner(config)

        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)

            # Create directory structure
            (temp_path / "subdir").mkdir()

            # Create test files
            (temp_path / "doc1.docx").write_bytes(b"fake content" * 10)
            (temp_path / "doc2.doc").write_bytes(b"fake content" * 10)
            (temp_path / "not_doc.txt").write_text("text file")
            (temp_path / "subdir" / "doc3.docx").write_bytes(b"fake content" * 10)

            # Test recursive scanning
            documents = scanner.scan_directory(temp_path, recursive=True)
            assert len(documents) == 3

            # Test non-recursive scanning
            documents = scanner.scan_directory(temp_path, recursive=False)
            assert len(documents) == 2

    def test_get_output_path(self):
        """Test output path calculation."""
        config = Config.default()
        scanner = DocumentScanner(config)

        input_path = Path("/docs/subdir/test.docx")
        input_base = Path("/docs")
        output_base = Path("/output")

        output_path = scanner.get_output_path(input_path, input_base, output_base)
        expected = Path("/output/subdir/test.md")

        assert output_path == expected


class TestConversionReporter:
    """Tests for conversion reporting."""

    def test_reporter_initialization(self):
        """Test reporter initialization."""
        reporter = ConversionReporter()
        assert len(reporter.results) == 0
        assert len(reporter.errors) == 0

    def test_add_result(self):
        """Test adding conversion results."""
        from docmigrator.reporter import ConversionResult

        reporter = ConversionReporter()

        result = ConversionResult(
            input_path=Path("test.docx"),
            output_path=Path("test.md"),
            success=True,
            processing_time=1.5,
            file_size_input=1000,
            file_size_output=800
        )

        reporter.add_result(result)
        assert len(reporter.results) == 1
        assert reporter.results[0] == result

    def test_add_error(self):
        """Test adding conversion errors."""
        reporter = ConversionReporter()

        reporter.add_error(Path("failed.docx"), "Test error message")
        assert len(reporter.errors) == 1
        assert reporter.errors[0] == (Path("failed.docx"), "Test error message")

    def test_summary_stats(self):
        """Test summary statistics calculation."""
        from docmigrator.reporter import ConversionResult

        reporter = ConversionReporter()

        # Add successful result
        success_result = ConversionResult(
            input_path=Path("success.docx"),
            output_path=Path("success.md"),
            success=True,
            processing_time=1.0,
            file_size_input=1000,
            file_size_output=800,
            images_extracted=2,
            tables_converted=1
        )
        reporter.add_result(success_result)

        # Add failed result
        failed_result = ConversionResult(
            input_path=Path("failed.docx"),
            output_path=Path("failed.md"),
            success=False,
            processing_time=0.5,
            file_size_input=500,
            error_message="Test error"
        )
        reporter.add_result(failed_result)

        # Add external error
        reporter.add_error(Path("other.docx"), "Other error")

        stats = reporter.get_summary_stats()

        assert stats['total_conversions'] == 2
        assert stats['successful_conversions'] == 1
        assert stats['failed_conversions'] == 1
        assert stats['total_errors'] == 2  # 1 failed conversion + 1 external error
        assert stats['success_rate'] == 50.0
        assert stats['total_images_extracted'] == 2
        assert stats['total_tables_converted'] == 1


class TestDocumentConverter:
    """Tests for document conversion."""

    def test_converter_initialization(self):
        """Test converter initialization."""
        config = Config.default()
        converter = DocumentConverter(config)
        assert converter.config == config

    # Note: Testing actual conversion requires mock Word documents
    # which would make the tests more complex. For Phase 1, we focus
    # on testing the structure and basic functionality.


if __name__ == "__main__":
    pytest.main([__file__])