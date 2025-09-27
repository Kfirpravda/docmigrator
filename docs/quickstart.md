# Quick Start Guide

This guide will help you get started with DocMigrator in just a few minutes.

## Basic Usage

### Convert a Single Folder

The simplest way to use DocMigrator is to convert all Word documents in a folder:

```bash
docmigrator convert /path/to/word/documents
```

This will:
- Scan `/path/to/word/documents` for .doc and .docx files
- Create a new directory `/path/to/word/documents_markdown`
- Convert all documents to Markdown format
- Extract images to an `assets` folder

### Specify Output Directory

To control where the converted files are saved:

```bash
docmigrator convert /path/to/documents --output /path/to/markdown/output
```

### Preview Before Converting

To see what files would be converted without actually converting them:

```bash
docmigrator convert /path/to/documents --dry-run
```

Example output:
```
Found 15 Word document(s)

--- DRY RUN MODE ---
Would convert: /docs/report1.docx -> /output/report1.md
Would convert: /docs/meeting_notes.doc -> /output/meeting_notes.md
Would convert: /docs/specs/requirements.docx -> /output/specs/requirements.md
...
```

## Common Use Cases

### 1. Convert Documents with Custom Configuration

Create a configuration file first:

```bash
docmigrator init-config
```

This creates `docmigrator_config.yaml` in the current directory. Edit it to your preferences, then:

```bash
docmigrator convert /path/to/documents --config docmigrator_config.yaml
```

### 2. Convert Only Root Directory (No Subdirectories)

```bash
docmigrator convert /path/to/documents --no-recursive
```

### 3. Enable Verbose Output

For detailed information about the conversion process:

```bash
docmigrator convert /path/to/documents --verbose
```

### 4. Scan Without Converting

To see what documents are in a directory:

```bash
docmigrator scan /path/to/documents
```

Example output:
```
Found 8 Word document(s):
  /docs/report.docx (45,231 bytes)
  /docs/manual.doc (123,456 bytes)
  /docs/notes.docx (8,901 bytes)
  ...
```

## Understanding the Output

### Directory Structure

DocMigrator preserves the directory structure of your input folder:

**Input:**
```
documents/
├── report.docx
├── meeting_notes.doc
└── projects/
    ├── project_a.docx
    └── images/
        └── diagram.docx
```

**Output:**
```
documents_markdown/
├── report.md
├── meeting_notes.md
├── projects/
│   ├── project_a.md
│   └── images/
│       └── diagram.md
└── assets/
    ├── report_image_001.png
    ├── project_a_image_001.png
    └── project_a_table_001.png
```

### Conversion Summary

After conversion, you'll see a summary like this:

```
============================================================
CONVERSION SUMMARY
============================================================
📊 Overall Statistics:
   Total documents processed: 15
   Successful conversions: 14
   Failed conversions: 1
   Success rate: 93.3%

⏱️  Performance:
   Total processing time: 12.45s
   Elapsed time: 13.02s
   Average time per document: 0.89s

📄 Content Statistics:
   Images extracted: 23
   Tables converted: 8
   Headings preserved: 156

💾 File Sizes:
   Total input size: 2.34 MB
   Total output size: 1.89 MB

❌ Errors (1 total):
   /docs/corrupted.docx: Cannot open Word document: Bad zip file
============================================================
```

## Configuration Basics

### Default Settings

DocMigrator works well with default settings, but you can customize:

- **Markdown Flavor**: GitHub, CommonMark, or Pandoc
- **Image Format**: PNG, JPEG, GIF, or WebP
- **Table Format**: Markdown tables or HTML tables
- **Structure Preservation**: Headings, lists, formatting

### Quick Configuration

Create a basic config file:

```yaml
# docmigrator_config.yaml
output:
  markdown_flavor: "github"
  image_format: "png"
  preserve_structure: true

conversion:
  extract_images: true
  skip_empty_paragraphs: true
  table_format: "markdown"

logging:
  level: "INFO"
  console_output: true
```

## File Format Support

### Supported Input Formats

- `.docx` - Modern Word documents (recommended)
- `.doc` - Legacy Word documents (limited support)

### Output Format

- `.md` - Markdown files
- Images extracted to separate files in `assets/` folder

### What Gets Converted

✅ **Supported:**
- Headings (H1-H6)
- Paragraphs with basic formatting (bold, italic)
- Tables
- Lists (bulleted and numbered)
- Images (extracted and linked)

⚠️ **Partial Support:**
- Complex formatting (converted to basic Markdown)
- Comments (optional, off by default)
- Track changes (optional, off by default)

❌ **Not Supported in Phase 1:**
- Embedded objects (charts, equations)
- Complex layouts (columns, text boxes)
- Macros and VBA code
- Password-protected documents

## Next Steps

- [Configuration Reference](configuration.md) - Detailed configuration options
- [Usage Examples](../examples/usage_examples.py) - Code examples and advanced usage
- [Installation Guide](installation.md) - Detailed installation instructions

## Getting Help

If you encounter issues:

1. Use `--verbose` flag for detailed output
2. Check the [Troubleshooting Guide](troubleshooting.md)
3. Review [GitHub Issues](https://github.com/docmigrator/docmigrator/issues)
4. Create a new issue with sample files and error messages