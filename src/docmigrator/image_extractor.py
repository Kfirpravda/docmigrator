"""
Image extraction and processing for DocMigrator.
"""

import logging
from pathlib import Path
from typing import List, Tuple, Optional
import hashlib
import uuid

try:
    from PIL import Image
    from PIL.ExifTags import TAGS
except ImportError:
    raise ImportError("Pillow is required. Install with: pip install Pillow")

from .config import Config


class ImageExtractor:
    """Extracts and processes images from Word documents."""

    def __init__(self, config: Config):
        """Initialize the image extractor.

        Args:
            config: Configuration object containing image settings
        """
        self.config = config
        self.logger = logging.getLogger(__name__)
        self.extracted_images = {}  # Track extracted images to avoid duplicates

    def extract_image(self, image_data: bytes, document_name: str,
                     assets_path: Path, image_index: int = 0) -> Optional[Path]:
        """Extract and save an image from Word document data.

        Args:
            image_data: Raw image data bytes
            document_name: Name of the source document
            assets_path: Path to assets directory
            image_index: Index of the image in the document

        Returns:
            Path to the saved image file, or None if extraction failed
        """
        try:
            # Create a hash of the image data to detect duplicates
            image_hash = hashlib.md5(image_data).hexdigest()

            # Check if we've already extracted this image
            if image_hash in self.extracted_images:
                self.logger.debug(f"Duplicate image detected, reusing: {self.extracted_images[image_hash]}")
                return self.extracted_images[image_hash]

            # Ensure assets directory exists
            assets_path.mkdir(parents=True, exist_ok=True)

            # Determine image format
            image_format = self._detect_image_format(image_data)
            if not image_format:
                self.logger.warning("Could not detect image format")
                return None

            # Generate filename
            base_name = Path(document_name).stem
            extension = self._get_target_extension(image_format)
            filename = f"{base_name}_image_{image_index:03d}.{extension}"
            image_path = assets_path / filename

            # Ensure unique filename
            counter = 1
            while image_path.exists():
                filename = f"{base_name}_image_{image_index:03d}_{counter}.{extension}"
                image_path = assets_path / filename
                counter += 1

            # Process and save the image
            processed_image_data = self._process_image(image_data)
            if processed_image_data:
                with open(image_path, 'wb') as f:
                    f.write(processed_image_data)

                # Validate the saved image
                if self._validate_image(image_path):
                    self.extracted_images[image_hash] = image_path
                    self.logger.info(f"Extracted image: {image_path}")
                    return image_path
                else:
                    self.logger.warning(f"Saved image failed validation: {image_path}")
                    image_path.unlink(missing_ok=True)
                    return None

        except Exception as e:
            self.logger.error(f"Failed to extract image: {e}")
            return None

    def _detect_image_format(self, image_data: bytes) -> Optional[str]:
        """Detect the format of image data.

        Args:
            image_data: Raw image data bytes

        Returns:
            Image format string (e.g., 'PNG', 'JPEG') or None
        """
        # Check magic bytes for common formats
        if image_data.startswith(b'\x89PNG\r\n\x1a\n'):
            return 'PNG'
        elif image_data.startswith(b'\xff\xd8\xff'):
            return 'JPEG'
        elif image_data.startswith(b'GIF87a') or image_data.startswith(b'GIF89a'):
            return 'GIF'
        elif image_data.startswith(b'RIFF') and b'WEBP' in image_data[:12]:
            return 'WEBP'
        elif image_data.startswith(b'BM'):
            return 'BMP'

        # Try to detect using PIL
        try:
            from io import BytesIO
            with Image.open(BytesIO(image_data)) as img:
                return img.format
        except Exception:
            return None

    def _get_target_extension(self, source_format: str) -> str:
        """Get the target file extension based on configuration.

        Args:
            source_format: Source image format

        Returns:
            Target file extension
        """
        target_format = self.config.output.image_format.upper()

        # Map formats to extensions
        format_map = {
            'PNG': 'png',
            'JPEG': 'jpg',
            'JPG': 'jpg',
            'GIF': 'gif',
            'WEBP': 'webp',
            'BMP': 'png'  # Convert BMP to PNG
        }

        return format_map.get(target_format, 'png')

    def _process_image(self, image_data: bytes) -> Optional[bytes]:
        """Process image data according to configuration settings.

        Args:
            image_data: Raw image data bytes

        Returns:
            Processed image data bytes or None if processing failed
        """
        try:
            from io import BytesIO

            # Open the image
            with Image.open(BytesIO(image_data)) as img:
                # Convert to RGB if necessary (for formats that don't support transparency)
                target_format = self.config.output.image_format.upper()
                if target_format in ['JPEG', 'JPG'] and img.mode in ['RGBA', 'LA', 'P']:
                    # Create white background for transparent images
                    background = Image.new('RGB', img.size, (255, 255, 255))
                    if img.mode == 'P':
                        img = img.convert('RGBA')
                    background.paste(img, mask=img.split()[-1] if img.mode == 'RGBA' else None)
                    img = background

                # Save to target format
                output_buffer = BytesIO()
                save_format = target_format if target_format != 'JPG' else 'JPEG'

                # Set quality for JPEG
                save_kwargs = {}
                if save_format == 'JPEG':
                    save_kwargs['quality'] = 90
                    save_kwargs['optimize'] = True

                img.save(output_buffer, format=save_format, **save_kwargs)
                return output_buffer.getvalue()

        except Exception as e:
            self.logger.error(f"Failed to process image: {e}")
            return image_data  # Return original data if processing fails

    def _validate_image(self, image_path: Path) -> bool:
        """Validate that a saved image file is valid.

        Args:
            image_path: Path to the image file

        Returns:
            True if image is valid, False otherwise
        """
        if not self.config.validation.verify_images:
            return True

        try:
            with Image.open(image_path) as img:
                # Try to load the image data
                img.verify()
                return True
        except Exception as e:
            self.logger.warning(f"Image validation failed for {image_path}: {e}")
            return False

    def generate_markdown_link(self, image_path: Path, assets_base: Path,
                              alt_text: str = "") -> str:
        """Generate a Markdown image link.

        Args:
            image_path: Path to the image file
            assets_base: Base path for assets
            alt_text: Alt text for the image

        Returns:
            Markdown image link string
        """
        try:
            # Calculate relative path from the markdown file to the image
            rel_path = image_path.relative_to(assets_base.parent)

            # Use forward slashes for web compatibility
            link_path = str(rel_path).replace('\\', '/')

            # Clean up alt text
            if not alt_text:
                alt_text = image_path.stem.replace('_', ' ').title()

            # Escape special characters in alt text
            alt_text = alt_text.replace('[', '\\[').replace(']', '\\]')

            return f"![{alt_text}]({link_path})"

        except Exception as e:
            self.logger.error(f"Failed to generate markdown link for {image_path}: {e}")
            return f"![Image]({image_path.name})"

    def get_image_info(self, image_path: Path) -> dict:
        """Get information about an extracted image.

        Args:
            image_path: Path to the image file

        Returns:
            Dictionary containing image information
        """
        try:
            with Image.open(image_path) as img:
                info = {
                    'path': str(image_path),
                    'format': img.format,
                    'mode': img.mode,
                    'size': img.size,
                    'width': img.width,
                    'height': img.height,
                    'file_size': image_path.stat().st_size
                }

                # Add EXIF data if available
                if hasattr(img, '_getexif') and img._getexif():
                    exif_data = {}
                    for tag_id, value in img._getexif().items():
                        tag = TAGS.get(tag_id, tag_id)
                        exif_data[tag] = value
                    info['exif'] = exif_data

                return info

        except Exception as e:
            self.logger.error(f"Failed to get image info for {image_path}: {e}")
            return {'path': str(image_path), 'error': str(e)}

    def cleanup_assets(self, assets_path: Path, keep_files: List[Path]) -> None:
        """Clean up unused asset files.

        Args:
            assets_path: Path to assets directory
            keep_files: List of file paths to keep
        """
        if not assets_path.exists():
            return

        keep_names = {f.name for f in keep_files}

        try:
            for file_path in assets_path.iterdir():
                if file_path.is_file() and file_path.name not in keep_names:
                    self.logger.debug(f"Removing unused asset: {file_path}")
                    file_path.unlink()

        except Exception as e:
            self.logger.error(f"Failed to cleanup assets: {e}")

    def get_extraction_stats(self) -> dict:
        """Get statistics about image extraction.

        Returns:
            Dictionary containing extraction statistics
        """
        return {
            'total_extracted': len(self.extracted_images),
            'unique_images': len(set(self.extracted_images.values())),
            'duplicates_avoided': len(self.extracted_images) - len(set(self.extracted_images.values()))
        }