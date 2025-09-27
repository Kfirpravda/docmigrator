"""
Document scanner for discovering Word documents in directories.
"""

import logging
from pathlib import Path
from typing import List, Set

from .config import Config


class DocumentScanner:
    """Scans directories for Word documents."""

    SUPPORTED_EXTENSIONS = {'.doc', '.docx'}

    def __init__(self, config: Config):
        """Initialize the document scanner.

        Args:
            config: Configuration object containing scanner settings
        """
        self.config = config
        self.logger = logging.getLogger(__name__)

    def scan_directory(self, directory: Path, recursive: bool = True) -> List[Path]:
        """Scan a directory for Word documents.

        Args:
            directory: Directory path to scan
            recursive: Whether to scan subdirectories recursively

        Returns:
            List of paths to Word documents found

        Raises:
            ValueError: If directory doesn't exist or isn't a directory
        """
        if not directory.exists():
            raise ValueError(f"Directory does not exist: {directory}")

        if not directory.is_dir():
            raise ValueError(f"Path is not a directory: {directory}")

        documents = []
        self.logger.info(f"Scanning directory: {directory} (recursive={recursive})")

        try:
            if recursive:
                # Use rglob for recursive scanning
                pattern = "**/*"
                for file_path in directory.rglob(pattern):
                    if self._is_word_document(file_path):
                        documents.append(file_path)
            else:
                # Use glob for non-recursive scanning
                for file_path in directory.iterdir():
                    if file_path.is_file() and self._is_word_document(file_path):
                        documents.append(file_path)

            # Sort documents for consistent ordering
            documents.sort()

            self.logger.info(f"Found {len(documents)} Word documents")
            return documents

        except PermissionError as e:
            self.logger.error(f"Permission denied while scanning directory: {e}")
            raise
        except Exception as e:
            self.logger.error(f"Error scanning directory {directory}: {e}")
            raise

    def _is_word_document(self, file_path: Path) -> bool:
        """Check if a file is a Word document.

        Args:
            file_path: Path to the file to check

        Returns:
            True if the file is a Word document, False otherwise
        """
        if not file_path.is_file():
            return False

        # Check file extension
        if file_path.suffix.lower() not in self.SUPPORTED_EXTENSIONS:
            return False

        # Skip temporary files and hidden files
        if file_path.name.startswith(('.', '~')):
            return False

        # Skip files that are too small (likely corrupted)
        try:
            if file_path.stat().st_size < 100:  # 100 bytes minimum
                self.logger.debug(f"Skipping file that's too small: {file_path}")
                return False
        except OSError:
            return False

        return True

    def get_document_info(self, document_path: Path) -> dict:
        """Get information about a Word document.

        Args:
            document_path: Path to the Word document

        Returns:
            Dictionary containing document information
        """
        try:
            stat = document_path.stat()
            return {
                'path': document_path,
                'name': document_path.name,
                'size': stat.st_size,
                'modified': stat.st_mtime,
                'extension': document_path.suffix.lower(),
                'is_docx': document_path.suffix.lower() == '.docx',
                'is_doc': document_path.suffix.lower() == '.doc'
            }
        except OSError as e:
            self.logger.error(f"Error getting info for {document_path}: {e}")
            return {
                'path': document_path,
                'name': document_path.name,
                'error': str(e)
            }

    def validate_documents(self, documents: List[Path]) -> List[Path]:
        """Validate that documents can be processed.

        Args:
            documents: List of document paths to validate

        Returns:
            List of valid document paths
        """
        valid_documents = []

        for doc_path in documents:
            try:
                # Basic file validation
                if not doc_path.exists():
                    self.logger.warning(f"Document no longer exists: {doc_path}")
                    continue

                if not doc_path.is_file():
                    self.logger.warning(f"Path is not a file: {doc_path}")
                    continue

                # Check if file is readable
                try:
                    with open(doc_path, 'rb') as f:
                        f.read(100)  # Try to read first 100 bytes
                except PermissionError:
                    self.logger.warning(f"No read permission for: {doc_path}")
                    continue
                except Exception as e:
                    self.logger.warning(f"Cannot read file {doc_path}: {e}")
                    continue

                valid_documents.append(doc_path)

            except Exception as e:
                self.logger.error(f"Error validating {doc_path}: {e}")
                continue

        self.logger.info(f"Validated {len(valid_documents)}/{len(documents)} documents")
        return valid_documents

    def get_output_path(self, input_path: Path, input_base: Path, output_base: Path) -> Path:
        """Calculate the output path for a converted document.

        Args:
            input_path: Path to the input document
            input_base: Base input directory
            output_base: Base output directory

        Returns:
            Path where the converted document should be saved
        """
        # Get relative path from input base
        try:
            relative_path = input_path.relative_to(input_base)
        except ValueError:
            # If input_path is not relative to input_base, use just the filename
            relative_path = Path(input_path.name)

        # Change extension to .md and join with output base
        output_path = output_base / relative_path.with_suffix('.md')

        return output_path