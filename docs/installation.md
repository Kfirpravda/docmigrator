# Installation Guide

## Requirements

- Python 3.8 or higher
- Operating System: Windows, macOS, or Linux

## Installation Methods

### Method 1: Direct Installation

1. Clone or download the DocMigrator source code:
```bash
git clone https://github.com/docmigrator/docmigrator.git
cd docmigrator
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Install DocMigrator:
```bash
python setup.py install
```

### Method 2: Development Installation

For development or if you want to modify the code:

1. Clone the repository:
```bash
git clone https://github.com/docmigrator/docmigrator.git
cd docmigrator
```

2. Create a virtual environment (recommended):
```bash
python -m venv docmigrator-env
source docmigrator-env/bin/activate  # On Windows: docmigrator-env\Scripts\activate
```

3. Install in development mode:
```bash
pip install -e .
```

### Method 3: From PyPI (when available)

```bash
pip install docmigrator
```

## Verify Installation

After installation, verify that DocMigrator is working:

```bash
docmigrator --version
```

You should see output similar to:
```
docmigrator, version 1.0.0
```

## Dependencies

DocMigrator requires the following Python packages:

- **python-docx**: For reading Word documents (.docx files)
- **python-doc**: For reading legacy Word documents (.doc files)
- **Pillow**: For image processing and extraction
- **PyYAML**: For configuration file support
- **click**: For command-line interface
- **colorama**: For colored console output
- **tqdm**: For progress bars

### Installing Individual Dependencies

If you encounter issues with specific dependencies, you can install them individually:

```bash
pip install python-docx>=0.8.11
pip install python-doc>=0.1.0
pip install Pillow>=9.0.0
pip install PyYAML>=6.0
pip install click>=8.0.0
pip install colorama>=0.4.4
pip install tqdm>=4.64.0
```

## Platform-Specific Notes

### Windows

- If you encounter issues with `python-doc`, you may need to install additional dependencies for handling legacy .doc files
- Windows Defender may flag the installer - this is normal for Python packages

### macOS

- On macOS with Apple Silicon (M1/M2), ensure you're using the correct Python version
- You may need to install Xcode command line tools: `xcode-select --install`

### Linux

- On Ubuntu/Debian: `sudo apt-get install python3-dev python3-pip`
- On CentOS/RHEL: `sudo yum install python3-devel python3-pip`

## Troubleshooting

### Common Issues

1. **ImportError: No module named 'docx'**
   ```bash
   pip install python-docx
   ```

2. **Permission denied errors**
   - Use `pip install --user` to install for current user only
   - Or use a virtual environment (recommended)

3. **Legacy .doc file support issues**
   - Install additional dependencies: `pip install python-magic-bin` (Windows)
   - For Linux: `sudo apt-get install libmagic1`

4. **Image processing errors**
   - Update Pillow: `pip install --upgrade Pillow`
   - Install system image libraries if needed

### Getting Help

If you encounter installation issues:

1. Check the [GitHub Issues](https://github.com/docmigrator/docmigrator/issues)
2. Create a new issue with:
   - Your operating system and version
   - Python version (`python --version`)
   - Full error message
   - Steps to reproduce the issue

## Development Setup

For contributors and developers:

1. Fork the repository on GitHub
2. Clone your fork:
```bash
git clone https://github.com/yourusername/docmigrator.git
cd docmigrator
```

3. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

4. Install development dependencies:
```bash
pip install -e .[dev]
```

5. Run tests to verify setup:
```bash
pytest
```

### Development Dependencies

The development installation includes additional tools:

- **pytest**: For running tests
- **pytest-cov**: For test coverage
- **black**: For code formatting
- **flake8**: For code linting
- **mypy**: For type checking

## Next Steps

After successful installation, see:

- [Quick Start Guide](quickstart.md)
- [Configuration Reference](configuration.md)
- [Usage Examples](../examples/usage_examples.py)