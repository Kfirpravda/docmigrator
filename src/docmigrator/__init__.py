"""
DocMigrator: Batch convert Microsoft Word documents to Markdown format.

A Python tool for converting Word documents (.doc/.docx) to Markdown while
preserving document structure and content quality.
"""

__version__ = "1.0.0"
__author__ = "DocMigrator Team"
__email__ = "team@docmigrator.com"

from .converter import DocumentConverter
from .config import Config

__all__ = ["DocumentConverter", "Config"]