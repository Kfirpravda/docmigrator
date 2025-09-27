"""
Core document conversion engine for DocMigrator.
Converts Microsoft Word documents to Markdown format.
"""

import time
import logging
from pathlib import Path
from typing import Optional, Dict, Any, List, Tuple
import re

try:
    from docx import Document
    from docx.shared import Inches
    from docx.enum.text import WD_PARAGRAPH_ALIGNMENT
    from docx.oxml.ns import qn
except ImportError:
    raise ImportError("python-docx is required. Install with: pip install python-docx")

from PIL import Image

from .config import Config
from .reporter import ConversionResult
from .image_extractor import ImageExtractor


class DocumentConverter:
    """Converts Word documents to Markdown format with structure preservation."""

    def __init__(self, config: Config):
        """Initialize the document converter.

        Args:
            config: Configuration object containing conversion settings
        """
        self.config = config
        self.logger = logging.getLogger(__name__)
        self.image_extractor = ImageExtractor(config)

    def convert_document(self, input_path: Path, output_path: Path,
                        assets_base: Path) -> ConversionResult:
        """Convert a single Word document to Markdown.

        Args:
            input_path: Path to the input Word document
            output_path: Path where to save the Markdown output
            assets_base: Base path for assets (images, etc.)

        Returns:
            ConversionResult object with conversion details
        """
        start_time = time.time()

        try:
            self.logger.info(f"Converting {input_path} to {output_path}")

            # Get input file size
            input_size = input_path.stat().st_size

            # Validate file size
            max_size_bytes = self.config.validation.max_file_size_mb * 1024 * 1024
            if input_size > max_size_bytes:
                raise ValueError(f"File size ({input_size:,} bytes) exceeds maximum "
                               f"allowed size ({max_size_bytes:,} bytes)")

            # Load the Word document
            try:
                doc = Document(input_path)
            except Exception as e:
                raise ValueError(f"Cannot open Word document: {e}")

            # Perform conversion
            markdown_content, conversion_stats = self._convert_document_content(
                doc, input_path, assets_base
            )

            # Save the Markdown file
            output_path.parent.mkdir(parents=True, exist_ok=True)
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(markdown_content)

            # Get output file size
            output_size = output_path.stat().st_size
            processing_time = time.time() - start_time

            # Create conversion result
            result = ConversionResult(
                input_path=input_path,
                output_path=output_path,
                success=True,
                processing_time=processing_time,
                file_size_input=input_size,
                file_size_output=output_size,
                images_extracted=conversion_stats.get('images_extracted', 0),
                tables_converted=conversion_stats.get('tables_converted', 0),
                headings_preserved=conversion_stats.get('headings_preserved', 0)
            )

            self.logger.info(f"Successfully converted {input_path} in {processing_time:.2f}s")
            return result

        except Exception as e:
            processing_time = time.time() - start_time
            error_message = str(e)

            self.logger.error(f"Failed to convert {input_path}: {error_message}")

            return ConversionResult(
                input_path=input_path,
                output_path=output_path,
                success=False,
                processing_time=processing_time,
                file_size_input=input_path.stat().st_size if input_path.exists() else 0,
                error_message=error_message
            )

    def _convert_document_content(self, doc: Document, input_path: Path,
                                 assets_base: Path) -> Tuple[str, Dict[str, Any]]:
        """Convert the content of a Word document to Markdown.

        Args:
            doc: Loaded Word document
            input_path: Path to the original document
            assets_base: Base path for assets

        Returns:
            Tuple of (markdown_content, conversion_stats)
        """
        markdown_lines = []
        stats = {
            'headings_preserved': 0,
            'tables_converted': 0,
            'images_extracted': 0,
            'lists_converted': 0,
            'paragraphs_processed': 0
        }

        # Process document elements
        for element in doc.element.body:
            if element.tag.endswith('p'):  # Paragraph
                paragraph = None
                for p in doc.paragraphs:
                    if p._element == element:
                        paragraph = p
                        break

                if paragraph:
                    md_line = self._convert_paragraph(paragraph, input_path, assets_base, stats)
                    if md_line or not self.config.conversion.skip_empty_paragraphs:
                        markdown_lines.append(md_line)
                    stats['paragraphs_processed'] += 1

            elif element.tag.endswith('tbl'):  # Table
                table = None
                for t in doc.tables:
                    if t._element == element:
                        table = t
                        break

                if table:
                    md_table = self._convert_table(table)
                    if md_table:
                        markdown_lines.extend(md_table)
                        stats['tables_converted'] += 1

        # Clean up the markdown content
        markdown_content = self._post_process_markdown('\n'.join(markdown_lines))

        return markdown_content, stats

    def _convert_paragraph(self, paragraph, input_path: Path, assets_base: Path,
                          stats: Dict[str, Any]) -> str:
        """Convert a Word paragraph to Markdown.

        Args:
            paragraph: Word paragraph object
            input_path: Path to the original document
            assets_base: Base path for assets
            stats: Statistics dictionary to update

        Returns:
            Markdown formatted string
        """
        # Check if paragraph is a heading
        if paragraph.style.name.startswith('Heading'):
            heading_level = self._extract_heading_level(paragraph.style.name)
            if heading_level <= self.config.conversion.max_heading_level:
                text = self._extract_paragraph_text(paragraph)
                if text.strip():
                    stats['headings_preserved'] += 1
                    return '#' * heading_level + ' ' + text.strip()

        # Check for list items
        if paragraph._element.pPr is not None:
            numPr = paragraph._element.pPr.find(qn('w:numPr'))
            if numPr is not None:
                text = self._extract_paragraph_text(paragraph)
                if text.strip():
                    stats['lists_converted'] += 1
                    return self._format_list_item(paragraph, text.strip())

        # Regular paragraph
        text = self._extract_paragraph_text(paragraph)

        # Handle images within paragraphs
        if self.config.conversion.extract_images:
            text, image_count = self._extract_images_from_paragraph(
                paragraph, input_path, assets_base, text
            )
            stats['images_extracted'] += image_count

        return text

    def _extract_paragraph_text(self, paragraph) -> str:
        """Extract formatted text from a paragraph.

        Args:
            paragraph: Word paragraph object

        Returns:
            Markdown formatted text
        """
        text_parts = []

        for run in paragraph.runs:
            text = run.text

            if not text:
                continue

            # Apply formatting
            if run.bold and run.italic:
                text = f"***{text}***"
            elif run.bold:
                text = f"**{text}**"
            elif run.italic:
                text = f"*{text}*"

            # Handle code formatting (monospace)
            if run.font.name and 'mono' in run.font.name.lower():
                text = f"`{text}`"

            text_parts.append(text)

        return ''.join(text_parts)

    def _extract_heading_level(self, style_name: str) -> int:
        """Extract heading level from style name.

        Args:
            style_name: Word style name (e.g., 'Heading 1', 'Heading 2')

        Returns:
            Heading level (1-6)
        """
        # Extract number from style name
        import re
        match = re.search(r'\d+', style_name)
        if match:
            level = int(match.group())
            return min(level, 6)  # Cap at level 6
        return 1

    def _format_list_item(self, paragraph, text: str) -> str:
        """Format a list item appropriately.

        Args:
            paragraph: Word paragraph object
            text: Text content

        Returns:
            Formatted list item
        """
        # Simple implementation - could be enhanced to detect ordered vs unordered
        # For now, we'll use unordered lists
        return f"- {text}"

    def _convert_table(self, table) -> List[str]:
        """Convert a Word table to Markdown format.

        Args:
            table: Word table object

        Returns:
            List of Markdown table lines
        """
        if self.config.conversion.table_format == 'html':
            return self._convert_table_to_html(table)
        else:
            return self._convert_table_to_markdown(table)

    def _convert_table_to_markdown(self, table) -> List[str]:
        """Convert table to Markdown table format.

        Args:
            table: Word table object

        Returns:
            List of Markdown table lines
        """
        if not table.rows:
            return []

        markdown_lines = []

        # Process header row
        header_cells = []
        for cell in table.rows[0].cells:
            cell_text = self._extract_cell_text(cell)
            header_cells.append(cell_text)

        if header_cells:
            markdown_lines.append('| ' + ' | '.join(header_cells) + ' |')
            markdown_lines.append('|' + '---|' * len(header_cells))

        # Process data rows
        for row in table.rows[1:]:
            row_cells = []
            for cell in row.cells:
                cell_text = self._extract_cell_text(cell)
                row_cells.append(cell_text)

            if row_cells:
                markdown_lines.append('| ' + ' | '.join(row_cells) + ' |')

        return markdown_lines + ['']  # Add empty line after table

    def _convert_table_to_html(self, table) -> List[str]:
        """Convert table to HTML format.

        Args:
            table: Word table object

        Returns:
            List of HTML table lines
        """
        if not table.rows:
            return []

        html_lines = ['<table>']

        # Header row
        if table.rows:
            html_lines.append('<thead><tr>')
            for cell in table.rows[0].cells:
                cell_text = self._extract_cell_text(cell)
                html_lines.append(f'<th>{cell_text}</th>')
            html_lines.append('</tr></thead>')

        # Data rows
        if len(table.rows) > 1:
            html_lines.append('<tbody>')
            for row in table.rows[1:]:
                html_lines.append('<tr>')
                for cell in row.cells:
                    cell_text = self._extract_cell_text(cell)
                    html_lines.append(f'<td>{cell_text}</td>')
                html_lines.append('</tr>')
            html_lines.append('</tbody>')

        html_lines.append('</table>')
        html_lines.append('')  # Add empty line after table

        return html_lines

    def _extract_cell_text(self, cell) -> str:
        """Extract text from a table cell.

        Args:
            cell: Word table cell object

        Returns:
            Cell text content
        """
        text_parts = []
        for paragraph in cell.paragraphs:
            para_text = self._extract_paragraph_text(paragraph)
            if para_text.strip():
                text_parts.append(para_text.strip())

        return ' '.join(text_parts).replace('|', '\\|')  # Escape pipe characters

    def _extract_images_from_paragraph(self, paragraph, input_path: Path,
                                     assets_base: Path, text: str) -> Tuple[str, int]:
        """Extract images from a paragraph and update text with image links.

        Args:
            paragraph: Word paragraph object
            input_path: Path to the original document
            assets_base: Base path for assets
            text: Current paragraph text

        Returns:
            Tuple of (updated_text, image_count)
        """
        image_count = 0

        # This is a simplified implementation
        # A full implementation would need to process the paragraph's XML
        # to find image relationships and extract them

        # For now, we'll add placeholder functionality
        # Real implementation would use paragraph._element to find images

        return text, image_count

    def _post_process_markdown(self, content: str) -> str:
        """Clean up and post-process the generated Markdown.

        Args:
            content: Raw Markdown content

        Returns:
            Cleaned Markdown content
        """
        # Remove excessive blank lines
        content = re.sub(r'\n{3,}', '\n\n', content)

        # Clean up whitespace
        lines = []
        for line in content.split('\n'):
            cleaned_line = line.rstrip()
            lines.append(cleaned_line)

        # Ensure document ends with a single newline
        content = '\n'.join(lines).strip() + '\n'

        return content