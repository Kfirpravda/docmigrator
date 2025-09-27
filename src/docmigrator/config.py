"""
Configuration management for DocMigrator.
"""

import yaml
from pathlib import Path
from dataclasses import dataclass, asdict
from typing import Optional, Dict, Any


@dataclass
class OutputConfig:
    """Configuration for output formatting and structure."""
    preserve_structure: bool = True
    markdown_flavor: str = "github"  # github, commonmark, pandoc
    image_format: str = "png"
    assets_folder: str = "assets"
    filename_template: str = "{name}"  # {name}, {name}_{timestamp}


@dataclass
class ConversionConfig:
    """Configuration for document conversion behavior."""
    skip_empty_paragraphs: bool = True
    preserve_comments: bool = False
    extract_images: bool = True
    preserve_track_changes: bool = False
    convert_equations: bool = True
    table_format: str = "markdown"  # markdown, html
    max_heading_level: int = 6


@dataclass
class LoggingConfig:
    """Configuration for logging behavior."""
    level: str = "INFO"  # DEBUG, INFO, WARNING, ERROR
    file: Optional[str] = None
    console_output: bool = True
    include_timestamps: bool = True


@dataclass
class ValidationConfig:
    """Configuration for validation and quality checks."""
    validate_structure: bool = True
    check_links: bool = False
    verify_images: bool = True
    max_file_size_mb: int = 50


class Config:
    """Main configuration class for DocMigrator."""

    def __init__(self,
                 output: Optional[OutputConfig] = None,
                 conversion: Optional[ConversionConfig] = None,
                 logging: Optional[LoggingConfig] = None,
                 validation: Optional[ValidationConfig] = None):
        """Initialize configuration with optional custom settings.

        Args:
            output: Output configuration settings
            conversion: Conversion behavior settings
            logging: Logging configuration settings
            validation: Validation configuration settings
        """
        self.output = output or OutputConfig()
        self.conversion = conversion or ConversionConfig()
        self.logging = logging or LoggingConfig()
        self.validation = validation or ValidationConfig()

    @classmethod
    def default(cls) -> 'Config':
        """Create a configuration object with default settings.

        Returns:
            Config object with default settings
        """
        return cls()

    @classmethod
    def from_file(cls, config_path: Path) -> 'Config':
        """Load configuration from a YAML file.

        Args:
            config_path: Path to the configuration file

        Returns:
            Config object loaded from file

        Raises:
            FileNotFoundError: If config file doesn't exist
            yaml.YAMLError: If config file is invalid YAML
            ValueError: If config contains invalid values
        """
        if not config_path.exists():
            raise FileNotFoundError(f"Configuration file not found: {config_path}")

        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                data = yaml.safe_load(f)

            if not data:
                data = {}

            # Create config objects from loaded data
            output_config = OutputConfig(**data.get('output', {}))
            conversion_config = ConversionConfig(**data.get('conversion', {}))
            logging_config = LoggingConfig(**data.get('logging', {}))
            validation_config = ValidationConfig(**data.get('validation', {}))

            return cls(
                output=output_config,
                conversion=conversion_config,
                logging=logging_config,
                validation=validation_config
            )

        except yaml.YAMLError as e:
            raise yaml.YAMLError(f"Invalid YAML in config file {config_path}: {e}")
        except TypeError as e:
            raise ValueError(f"Invalid configuration values in {config_path}: {e}")

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Config':
        """Create configuration from a dictionary.

        Args:
            data: Dictionary containing configuration data

        Returns:
            Config object created from dictionary
        """
        output_config = OutputConfig(**data.get('output', {}))
        conversion_config = ConversionConfig(**data.get('conversion', {}))
        logging_config = LoggingConfig(**data.get('logging', {}))
        validation_config = ValidationConfig(**data.get('validation', {}))

        return cls(
            output=output_config,
            conversion=conversion_config,
            logging=logging_config,
            validation=validation_config
        )

    def to_dict(self) -> Dict[str, Any]:
        """Convert configuration to a dictionary.

        Returns:
            Dictionary representation of the configuration
        """
        return {
            'output': asdict(self.output),
            'conversion': asdict(self.conversion),
            'logging': asdict(self.logging),
            'validation': asdict(self.validation)
        }

    def save_to_file(self, config_path: Path) -> None:
        """Save configuration to a YAML file.

        Args:
            config_path: Path where to save the configuration file
        """
        config_data = self.to_dict()

        with open(config_path, 'w', encoding='utf-8') as f:
            yaml.dump(config_data, f, default_flow_style=False, indent=2, sort_keys=True)

    def validate(self) -> None:
        """Validate configuration settings.

        Raises:
            ValueError: If any configuration values are invalid
        """
        # Validate markdown flavor
        valid_flavors = {'github', 'commonmark', 'pandoc'}
        if self.output.markdown_flavor not in valid_flavors:
            raise ValueError(f"Invalid markdown flavor: {self.output.markdown_flavor}. "
                           f"Must be one of: {', '.join(valid_flavors)}")

        # Validate image format
        valid_formats = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
        if self.output.image_format not in valid_formats:
            raise ValueError(f"Invalid image format: {self.output.image_format}. "
                           f"Must be one of: {', '.join(valid_formats)}")

        # Validate logging level
        valid_levels = {'DEBUG', 'INFO', 'WARNING', 'ERROR'}
        if self.logging.level not in valid_levels:
            raise ValueError(f"Invalid logging level: {self.logging.level}. "
                           f"Must be one of: {', '.join(valid_levels)}")

        # Validate heading level
        if not 1 <= self.conversion.max_heading_level <= 6:
            raise ValueError(f"Invalid max heading level: {self.conversion.max_heading_level}. "
                           f"Must be between 1 and 6")

        # Validate table format
        valid_table_formats = {'markdown', 'html'}
        if self.conversion.table_format not in valid_table_formats:
            raise ValueError(f"Invalid table format: {self.conversion.table_format}. "
                           f"Must be one of: {', '.join(valid_table_formats)}")

        # Validate file size limit
        if self.validation.max_file_size_mb <= 0:
            raise ValueError(f"Invalid max file size: {self.validation.max_file_size_mb}. "
                           f"Must be greater than 0")

    def get_assets_path(self, output_base: Path) -> Path:
        """Get the full path to the assets directory.

        Args:
            output_base: Base output directory

        Returns:
            Path to the assets directory
        """
        return output_base / self.output.assets_folder

    def __str__(self) -> str:
        """String representation of the configuration."""
        return f"Config(flavor={self.output.markdown_flavor}, " \
               f"extract_images={self.conversion.extract_images}, " \
               f"log_level={self.logging.level})"