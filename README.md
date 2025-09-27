# DocMigrator

A command-line tool for batch converting Microsoft Word documents (.doc/.docx) to Markdown format while preserving document structure and content quality.

## Features

- **Batch Processing**: Convert multiple Word documents from a folder in one command
- **Structure Preservation**: Maintains headings, tables, lists, and formatting
- **Image Handling**: Extracts and properly links images
- **Configurable**: YAML-based configuration for customization
- **Quality Validation**: Pre/post-conversion validation and error reporting
- **Multiple Formats**: Supports both .doc and .docx files

## Installation

```bash
pip install -r requirements.txt
python setup.py install
```

## Quick Start

```bash
# Basic conversion
docmigrator convert /path/to/word/documents --output /path/to/markdown/output

# With custom configuration
docmigrator convert /path/to/documents --config config.yaml

# Dry run to preview what will be converted
docmigrator convert /path/to/documents --dry-run
```

## Configuration

Create a `config.yaml` file to customize conversion settings:

```yaml
output:
  preserve_structure: true
  markdown_flavor: "github"
  image_format: "png"

conversion:
  skip_empty_paragraphs: true
  preserve_comments: false
  extract_images: true

logging:
  level: "INFO"
  file: "conversion.log"
```

## Project Structure

```
input_folder/
├── document1.docx
├── document2.doc
└── subfolder/
    └── document3.docx

output_folder/
├── document1.md
├── document2.md
├── subfolder/
│   └── document3.md
└── assets/
    ├── document1_image1.png
    └── document3_table1.png
```

## Development

```bash
# Install development dependencies
pip install -e .[dev]

# Run tests
pytest

# Format code
black src/

# Type checking
mypy src/
```

## License

MIT License