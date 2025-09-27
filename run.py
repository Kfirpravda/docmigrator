#!/usr/bin/env python3
"""
Simple runner script for DocMigrator.
"""

import sys
from pathlib import Path

# Add src directory to Python path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

# Now import and run the CLI
from docmigrator.cli import main

if __name__ == '__main__':
    main()