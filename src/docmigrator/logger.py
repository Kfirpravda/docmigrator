"""
Logging system for DocMigrator.
"""

import logging
import sys
from pathlib import Path
from typing import Optional

from .config import Config


def setup_logger(config: Config, verbose: bool = False) -> logging.Logger:
    """Set up logging configuration based on config and verbose flag.

    Args:
        config: Configuration object containing logging settings
        verbose: Override log level to DEBUG if True

    Returns:
        Configured logger instance
    """
    # Determine log level
    if verbose:
        log_level = logging.DEBUG
    else:
        level_map = {
            'DEBUG': logging.DEBUG,
            'INFO': logging.INFO,
            'WARNING': logging.WARNING,
            'ERROR': logging.ERROR
        }
        log_level = level_map.get(config.logging.level, logging.INFO)

    # Create logger
    logger = logging.getLogger('docmigrator')
    logger.setLevel(log_level)

    # Clear existing handlers
    logger.handlers.clear()

    # Create formatter
    if config.logging.include_timestamps:
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
    else:
        formatter = logging.Formatter('%(name)s - %(levelname)s - %(message)s')

    # Console handler
    if config.logging.console_output:
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(log_level)
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)

    # File handler
    if config.logging.file:
        try:
            file_path = Path(config.logging.file)
            file_path.parent.mkdir(parents=True, exist_ok=True)

            file_handler = logging.FileHandler(file_path, mode='a', encoding='utf-8')
            file_handler.setLevel(log_level)
            file_handler.setFormatter(formatter)
            logger.addHandler(file_handler)

        except Exception as e:
            # If file logging fails, log to console
            logger.warning(f"Failed to set up file logging: {e}")

    # Prevent propagation to root logger
    logger.propagate = False

    return logger


class ConversionLogger:
    """Specialized logger for conversion operations."""

    def __init__(self, logger: logging.Logger):
        """Initialize conversion logger.

        Args:
            logger: Base logger instance
        """
        self.logger = logger
        self.conversion_count = 0
        self.error_count = 0
        self.warning_count = 0

    def log_conversion_start(self, input_path: Path, output_path: Path) -> None:
        """Log the start of a document conversion.

        Args:
            input_path: Path to input document
            output_path: Path to output document
        """
        self.logger.info(f"Starting conversion: {input_path} -> {output_path}")
        self.conversion_count += 1

    def log_conversion_success(self, input_path: Path, output_path: Path,
                              processing_time: float) -> None:
        """Log successful document conversion.

        Args:
            input_path: Path to input document
            output_path: Path to output document
            processing_time: Time taken for conversion in seconds
        """
        self.logger.info(f"Converted successfully: {input_path} "
                        f"({processing_time:.2f}s)")

    def log_conversion_error(self, input_path: Path, error: Exception) -> None:
        """Log conversion error.

        Args:
            input_path: Path to input document that failed
            error: Exception that occurred
        """
        self.logger.error(f"Conversion failed: {input_path} - {error}")
        self.error_count += 1

    def log_conversion_warning(self, input_path: Path, message: str) -> None:
        """Log conversion warning.

        Args:
            input_path: Path to input document
            message: Warning message
        """
        self.logger.warning(f"Conversion warning for {input_path}: {message}")
        self.warning_count += 1

    def log_image_extraction(self, image_path: Path, output_path: Path) -> None:
        """Log image extraction.

        Args:
            image_path: Path where image was saved
            output_path: Original output document path
        """
        self.logger.debug(f"Extracted image: {image_path} from {output_path}")

    def log_structure_preservation(self, element_type: str, count: int) -> None:
        """Log structure preservation details.

        Args:
            element_type: Type of element preserved (heading, table, list, etc.)
            count: Number of elements preserved
        """
        if count > 0:
            self.logger.debug(f"Preserved {count} {element_type}(s)")

    def log_validation_result(self, input_path: Path, is_valid: bool,
                             validation_errors: Optional[list] = None) -> None:
        """Log document validation results.

        Args:
            input_path: Path to validated document
            is_valid: Whether validation passed
            validation_errors: List of validation errors if any
        """
        if is_valid:
            self.logger.debug(f"Validation passed: {input_path}")
        else:
            error_msg = ", ".join(validation_errors) if validation_errors else "Unknown errors"
            self.logger.warning(f"Validation failed for {input_path}: {error_msg}")

    def get_summary(self) -> dict:
        """Get logging summary statistics.

        Returns:
            Dictionary with conversion statistics
        """
        return {
            'total_conversions': self.conversion_count,
            'errors': self.error_count,
            'warnings': self.warning_count,
            'success_rate': (self.conversion_count - self.error_count) / max(self.conversion_count, 1) * 100
        }

    def log_summary(self) -> None:
        """Log conversion summary."""
        summary = self.get_summary()
        self.logger.info(f"Conversion Summary: {summary['total_conversions']} total, "
                        f"{summary['errors']} errors, {summary['warnings']} warnings, "
                        f"{summary['success_rate']:.1f}% success rate")


def get_logger(name: str) -> logging.Logger:
    """Get a logger instance for a specific module.

    Args:
        name: Logger name (typically __name__)

    Returns:
        Logger instance
    """
    return logging.getLogger(f'docmigrator.{name}')


class LogCapture:
    """Context manager for capturing log messages during testing."""

    def __init__(self, logger_name: str = 'docmigrator'):
        """Initialize log capture.

        Args:
            logger_name: Name of logger to capture
        """
        self.logger_name = logger_name
        self.handler = None
        self.messages = []

    def __enter__(self):
        """Enter context and start capturing logs."""
        self.messages.clear()
        logger = logging.getLogger(self.logger_name)

        class ListHandler(logging.Handler):
            def __init__(self, message_list):
                super().__init__()
                self.message_list = message_list

            def emit(self, record):
                self.message_list.append(self.format(record))

        self.handler = ListHandler(self.messages)
        logger.addHandler(self.handler)
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Exit context and stop capturing logs."""
        if self.handler:
            logger = logging.getLogger(self.logger_name)
            logger.removeHandler(self.handler)

    def get_messages(self, level: str = None) -> list:
        """Get captured log messages.

        Args:
            level: Filter by log level (DEBUG, INFO, WARNING, ERROR)

        Returns:
            List of captured log messages
        """
        if level:
            level_prefix = f"{level} -"
            return [msg for msg in self.messages if level_prefix in msg]
        return self.messages.copy()