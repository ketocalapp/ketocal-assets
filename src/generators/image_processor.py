"""Image processing and optimization for KetoCal Assets."""

import os
from pathlib import Path
from typing import Tuple, Optional, List, Dict, Any
import logging

import cv2
import numpy as np
from PIL import Image, ImageEnhance, ImageFilter
from PIL.ExifTags import TAGS

from ..config import get_config


class ImageProcessor:
    """Image processing and optimization utility."""
    
    def __init__(self):
        """Initialize the image processor."""
        self.config = get_config()
        self.logger = logging.getLogger(__name__)
        
        # Ensure output directories exist
        self.images_dir = self.config.assets_images_path
        self.icons_dir = self.config.assets_icons_path
        self.images_dir.mkdir(parents=True, exist_ok=True)
        self.icons_dir.mkdir(parents=True, exist_ok=True)
    
    def get_image_info(self, image_path: Path) -> Dict[str, Any]:
        """Get comprehensive information about an image."""
        try:
            with Image.open(image_path) as img:
                info = {
                    "filename": image_path.name,
                    "format": img.format,
                    "mode": img.mode,
                    "size": img.size,
                    "width": img.width,
                    "height": img.height,
                    "file_size": image_path.stat().st_size,
                    "has_transparency": img.mode in ('RGBA', 'LA') or 'transparency' in img.info
                }
                
                # Extract EXIF data if available
                if hasattr(img, '_getexif') and img._getexif():
                    exif = img._getexif()
                    if exif:
                        info["exif"] = {
                            TAGS.get(tag, tag): value 
                            for tag, value in exif.items() 
                            if tag in TAGS
                        }
                
                return info
                
        except Exception as e:
            self.logger.error(f"Error getting image info for {image_path}: {e}")
            return {"error": str(e)}
    
    def resize_image(
        self, 
        input_path: Path, 
        output_path: Path, 
        max_width: Optional[int] = None, 
        max_height: Optional[int] = None,
        maintain_aspect_ratio: bool = True
    ) -> bool:
        """Resize an image while maintaining quality."""
        try:
            max_width = max_width or self.config.image_max_width
            max_height = max_height or self.config.image_max_height
            
            with Image.open(input_path) as img:
                original_width, original_height = img.size
                
                # Calculate new dimensions
                if maintain_aspect_ratio:
                    # Calculate ratios
                    width_ratio = max_width / original_width
                    height_ratio = max_height / original_height
                    ratio = min(width_ratio, height_ratio, 1.0)  # Don't upscale
                    
                    new_width = int(original_width * ratio)
                    new_height = int(original_height * ratio)
                else:
                    new_width = min(max_width, original_width)
                    new_height = min(max_height, original_height)
                
                # Only resize if necessary
                if new_width < original_width or new_height < original_height:
                    # Use high-quality resampling
                    resized_img = img.resize(
                        (new_width, new_height), 
                        Image.Resampling.LANCZOS
                    )
                    
                    # Save with optimization
                    save_kwargs = {"optimize": True}
                    if img.format == "JPEG":
                        save_kwargs["quality"] = self.config.image_quality
                    
                    resized_img.save(output_path, **save_kwargs)
                    self.logger.info(f"Resized {input_path.name}: {original_width}x{original_height} -> {new_width}x{new_height}")
                else:
                    # Copy original if no resize needed
                    img.save(output_path, optimize=True)
                    self.logger.info(f"Copied {input_path.name} without resizing")
                
                return True
                
        except Exception as e:
            self.logger.error(f"Error resizing image {input_path}: {e}")
            return False
    
    def convert_to_webp(
        self, 
        input_path: Path, 
        output_path: Optional[Path] = None,
        quality: Optional[int] = None
    ) -> Optional[Path]:
        """Convert image to WebP format for better compression."""
        try:
            if output_path is None:
                output_path = input_path.with_suffix('.webp')
            
            quality = quality or self.config.webp_quality
            
            with Image.open(input_path) as img:
                # Convert to RGB if necessary (WebP doesn't support all modes)
                if img.mode not in ('RGB', 'RGBA'):
                    if img.mode == 'P' and 'transparency' in img.info:
                        img = img.convert('RGBA')
                    else:
                        img = img.convert('RGB')
                
                # Save as WebP
                img.save(
                    output_path,
                    'WebP',
                    quality=quality,
                    optimize=True,
                    method=6  # Best compression method
                )
                
                self.logger.info(f"Converted {input_path.name} to WebP: {output_path.name}")
                return output_path
                
        except Exception as e:
            self.logger.error(f"Error converting {input_path} to WebP: {e}")
            return None
    
    def optimize_for_mobile(self, input_path: Path, output_path: Path) -> bool:
        """Optimize image specifically for mobile app usage."""
        try:
            with Image.open(input_path) as img:
                # Get original dimensions
                original_width, original_height = img.size
                
                # Mobile-optimized dimensions (various standard sizes)
                mobile_sizes = [
                    (1920, 1080),  # Full HD
                    (1280, 720),   # HD
                    (800, 600),    # Tablet
                    (480, 320),    # Small mobile
                ]
                
                # Choose appropriate size based on original
                target_width, target_height = mobile_sizes[0]
                for width, height in mobile_sizes:
                    if original_width <= width * 1.2 and original_height <= height * 1.2:
                        target_width, target_height = width, height
                        break
                
                # Resize if needed
                if original_width > target_width or original_height > target_height:
                    ratio = min(target_width / original_width, target_height / original_height)
                    new_width = int(original_width * ratio)
                    new_height = int(original_height * ratio)
                    
                    img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
                
                # Enhance for mobile viewing
                if img.mode == 'RGB':
                    # Slight sharpening for mobile screens
                    enhancer = ImageEnhance.Sharpness(img)
                    img = enhancer.enhance(1.1)
                    
                    # Slight contrast boost
                    enhancer = ImageEnhance.Contrast(img)
                    img = enhancer.enhance(1.05)
                
                # Save optimized
                save_kwargs = {"optimize": True}
                if output_path.suffix.lower() in ['.jpg', '.jpeg']:
                    save_kwargs["quality"] = 85
                    save_kwargs["progressive"] = True
                
                img.save(output_path, **save_kwargs)
                self.logger.info(f"Optimized {input_path.name} for mobile: {output_path.name}")
                return True
                
        except Exception as e:
            self.logger.error(f"Error optimizing {input_path} for mobile: {e}")
            return False
    
    def create_thumbnail(
        self, 
        input_path: Path, 
        output_path: Path, 
        size: Tuple[int, int] = (300, 300)
    ) -> bool:
        """Create a thumbnail version of an image."""
        try:
            with Image.open(input_path) as img:
                # Create thumbnail maintaining aspect ratio
                img.thumbnail(size, Image.Resampling.LANCZOS)
                
                # Create a new image with the exact size (pad with white if needed)
                thumbnail = Image.new('RGB', size, (255, 255, 255))
                
                # Calculate position to center the image
                x = (size[0] - img.width) // 2
                y = (size[1] - img.height) // 2
                
                thumbnail.paste(img, (x, y))
                
                # Save thumbnail
                thumbnail.save(output_path, "JPEG", quality=80, optimize=True)
                self.logger.info(f"Created thumbnail for {input_path.name}: {size}")
                return True
                
        except Exception as e:
            self.logger.error(f"Error creating thumbnail for {input_path}: {e}")
            return False
    
    def batch_process_images(
        self, 
        input_dir: Path, 
        output_dir: Optional[Path] = None,
        operations: List[str] = None
    ) -> Dict[str, Any]:
        """Batch process multiple images."""
        if output_dir is None:
            output_dir = self.images_dir
        
        if operations is None:
            operations = ['resize', 'optimize', 'webp']
        
        output_dir.mkdir(parents=True, exist_ok=True)
        
        results = {
            "processed": 0,
            "failed": 0,
            "files": [],
            "errors": []
        }
        
        # Supported image extensions
        image_extensions = {'.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.gif'}
        
        for image_path in input_dir.iterdir():
            if image_path.suffix.lower() in image_extensions:
                try:
                    base_name = image_path.stem
                    
                    # Resize and optimize
                    if 'resize' in operations or 'optimize' in operations:
                        optimized_path = output_dir / f"{base_name}_optimized{image_path.suffix}"
                        if self.optimize_for_mobile(image_path, optimized_path):
                            results["files"].append(str(optimized_path))
                    
                    # Create WebP version
                    if 'webp' in operations:
                        webp_path = output_dir / f"{base_name}.webp"
                        webp_result = self.convert_to_webp(image_path, webp_path)
                        if webp_result:
                            results["files"].append(str(webp_result))
                    
                    # Create thumbnail
                    if 'thumbnail' in operations:
                        thumb_path = output_dir / f"{base_name}_thumb.jpg"
                        if self.create_thumbnail(image_path, thumb_path):
                            results["files"].append(str(thumb_path))
                    
                    results["processed"] += 1
                    self.logger.info(f"Successfully processed {image_path.name}")
                    
                except Exception as e:
                    results["failed"] += 1
                    error_msg = f"Failed to process {image_path.name}: {e}"
                    results["errors"].append(error_msg)
                    self.logger.error(error_msg)
        
        return results
    
    def validate_image_quality(self, image_path: Path) -> Dict[str, Any]:
        """Validate image quality and provide recommendations."""
        try:
            info = self.get_image_info(image_path)
            
            validation = {
                "is_valid": True,
                "recommendations": [],
                "quality_score": 100,
                "info": info
            }
            
            if "error" in info:
                validation["is_valid"] = False
                validation["quality_score"] = 0
                return validation
            
            width, height = info["size"]
            file_size_mb = info["file_size"] / (1024 * 1024)
            
            # Check dimensions
            if width > 2000 or height > 2000:
                validation["recommendations"].append("Image is very large, consider resizing")
                validation["quality_score"] -= 10
            
            # Check file size
            if file_size_mb > 5:
                validation["recommendations"].append("File size is large, consider compression")
                validation["quality_score"] -= 15
            
            # Check format
            if info["format"] not in ["JPEG", "PNG", "WebP"]:
                validation["recommendations"].append("Consider converting to JPEG, PNG, or WebP")
                validation["quality_score"] -= 20
            
            # Check aspect ratio for mobile
            aspect_ratio = width / height
            if aspect_ratio < 0.5 or aspect_ratio > 2.0:
                validation["recommendations"].append("Unusual aspect ratio for mobile display")
                validation["quality_score"] -= 5
            
            return validation
            
        except Exception as e:
            return {
                "is_valid": False,
                "error": str(e),
                "quality_score": 0,
                "recommendations": ["Unable to validate image"]
            }