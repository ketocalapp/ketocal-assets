"""Icon generation utilities for KetoCal Assets."""

from pathlib import Path
from typing import List, Dict, Any, Tuple, Optional
import logging

from PIL import Image, ImageDraw, ImageFont
import numpy as np

from ..config import get_config


class IconGenerator:
    """Generator for app icons and UI elements."""
    
    def __init__(self):
        """Initialize the icon generator."""
        self.config = get_config()
        self.logger = logging.getLogger(__name__)
        self.output_dir = self.config.assets_icons_path
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Standard icon sizes for mobile apps
        self.icon_sizes = [24, 32, 48, 64, 96, 128, 192, 256, 512]
        
        # Color scheme based on the keto app theme
        self.color_scheme = {
            "primary": "#4CAF50",      # Green - primary color
            "secondary": "#FF9800",    # Orange - secondary
            "accent": "#2196F3",       # Blue - accent
            "background": "#FFFFFF",   # White background
            "text": "#212121",         # Dark text
            "text_secondary": "#757575",  # Gray text
            "error": "#F44336",        # Red for errors
            "success": "#4CAF50",      # Green for success
            "warning": "#FF9800",      # Orange for warnings
        }
    
    def create_category_icon(
        self, 
        category_name: str, 
        icon_text: str, 
        color: str = None,
        sizes: List[int] = None
    ) -> Dict[str, List[Path]]:
        """Create category icons in multiple sizes."""
        if sizes is None:
            sizes = self.icon_sizes
        
        if color is None:
            color = self.color_scheme["primary"]
        
        results = {"success": [], "failed": []}
        
        for size in sizes:
            try:
                # Create icon
                icon_path = self.output_dir / f"category_{category_name.lower()}_{size}px.png"
                
                # Create circular icon with text
                img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
                draw = ImageDraw.Draw(img)
                
                # Draw circle background
                margin = size // 8
                circle_bounds = [margin, margin, size - margin, size - margin]
                draw.ellipse(circle_bounds, fill=color)
                
                # Add text
                font_size = size // 3
                try:
                    # Try to use a better font if available
                    font = ImageFont.truetype("Arial.ttf", font_size)
                except:
                    font = ImageFont.load_default()
                
                # Calculate text position (centered)
                bbox = draw.textbbox((0, 0), icon_text, font=font)
                text_width = bbox[2] - bbox[0]
                text_height = bbox[3] - bbox[1]
                x = (size - text_width) // 2
                y = (size - text_height) // 2
                
                draw.text((x, y), icon_text, fill="white", font=font)
                
                # Save icon
                img.save(icon_path, "PNG")
                results["success"].append(icon_path)
                self.logger.info(f"Created category icon: {icon_path.name}")
                
            except Exception as e:
                self.logger.error(f"Failed to create {size}px icon for {category_name}: {e}")
                results["failed"].append(f"{category_name}_{size}px")
        
        return results
    
    def create_nutrition_icons(self) -> Dict[str, Any]:
        """Create icons for nutrition macros (carbs, protein, fat, calories)."""
        nutrition_icons = {
            "carbs": {"text": "C", "color": "#FF9800"},      # Orange
            "protein": {"text": "P", "color": "#2196F3"},    # Blue  
            "fat": {"text": "F", "color": "#9C27B0"},        # Purple
            "calories": {"text": "⚡", "color": "#F44336"},   # Red
            "water": {"text": "💧", "color": "#00BCD4"},     # Cyan
        }
        
        results = {"created": [], "failed": []}
        
        for nutrition_type, config in nutrition_icons.items():
            icon_results = self.create_category_icon(
                f"nutrition_{nutrition_type}",
                config["text"],
                config["color"]
            )
            results["created"].extend(icon_results["success"])
            results["failed"].extend(icon_results["failed"])
        
        return results
    
    def create_ui_icons(self) -> Dict[str, Any]:
        """Create common UI icons for the app."""
        ui_icons = [
            {"name": "home", "symbol": "🏠", "color": self.color_scheme["primary"]},
            {"name": "recipes", "symbol": "🍽️", "color": self.color_scheme["secondary"]},
            {"name": "favorites", "symbol": "❤️", "color": self.color_scheme["error"]},
            {"name": "settings", "symbol": "⚙️", "color": self.color_scheme["text"]},
            {"name": "search", "symbol": "🔍", "color": self.color_scheme["accent"]},
            {"name": "add", "symbol": "+", "color": self.color_scheme["success"]},
            {"name": "delete", "symbol": "🗑️", "color": self.color_scheme["error"]},
            {"name": "edit", "symbol": "✏️", "color": self.color_scheme["accent"]},
        ]
        
        results = {"created": [], "failed": []}
        
        for icon_config in ui_icons:
            icon_results = self.create_category_icon(
                f"ui_{icon_config['name']}",
                icon_config["symbol"],
                icon_config["color"],
                sizes=[24, 32, 48, 64]  # Smaller sizes for UI icons
            )
            results["created"].extend(icon_results["success"])
            results["failed"].extend(icon_results["failed"])
        
        return results
    
    def create_recipe_category_icons(self) -> Dict[str, Any]:
        """Create icons for Hebrew recipe categories."""
        categories = [
            {"name": "בשר", "text": "🥩", "color": "#D32F2F"},        # Meat - Red
            {"name": "דגים", "text": "🐟", "color": "#1976D2"},       # Fish - Blue
            {"name": "ביצים", "text": "🥚", "color": "#F57C00"},      # Eggs - Orange
            {"name": "ירקות", "text": "🥬", "color": "#388E3C"},      # Vegetables - Green
            {"name": "חלבי", "text": "🧀", "color": "#FBC02D"},       # Dairy - Yellow
            {"name": "קינוחים", "text": "🍰", "color": "#E91E63"},    # Desserts - Pink
            {"name": "משקאות", "text": "🥤", "color": "#00BCD4"},     # Drinks - Cyan
            {"name": "חטיפים", "text": "🥜", "color": "#795548"},     # Snacks - Brown
        ]
        
        results = {"created": [], "failed": []}
        
        for category in categories:
            # Create filename-safe name
            safe_name = category["name"].replace(" ", "_")
            
            icon_results = self.create_category_icon(
                safe_name,
                category["text"],
                category["color"]
            )
            results["created"].extend(icon_results["success"])
            results["failed"].extend(icon_results["failed"])
        
        return results
    
    def resize_existing_icon(
        self, 
        input_path: Path, 
        output_sizes: List[int] = None
    ) -> Dict[str, List[Path]]:
        """Resize an existing icon to multiple sizes."""
        if output_sizes is None:
            output_sizes = self.icon_sizes
        
        results = {"success": [], "failed": []}
        
        try:
            with Image.open(input_path) as img:
                # Convert to RGBA if not already
                if img.mode != 'RGBA':
                    img = img.convert('RGBA')
                
                base_name = input_path.stem
                
                for size in output_sizes:
                    try:
                        # Resize with high quality
                        resized = img.resize((size, size), Image.Resampling.LANCZOS)
                        
                        # Output path
                        output_path = self.output_dir / f"{base_name}_{size}px.png"
                        
                        # Save
                        resized.save(output_path, "PNG", optimize=True)
                        results["success"].append(output_path)
                        
                    except Exception as e:
                        self.logger.error(f"Failed to resize {input_path.name} to {size}px: {e}")
                        results["failed"].append(f"{base_name}_{size}px")
        
        except Exception as e:
            self.logger.error(f"Failed to load icon {input_path}: {e}")
            results["failed"].append(str(input_path))
        
        return results
    
    def create_app_launcher_icons(self, base_icon_path: Path) -> Dict[str, Any]:
        """Create app launcher icons in all required sizes for mobile apps."""
        # Standard mobile app icon sizes
        mobile_sizes = {
            "android": [36, 48, 72, 96, 144, 192, 512],
            "ios": [29, 40, 58, 60, 80, 87, 120, 152, 167, 180, 1024],
            "web": [16, 32, 96, 192, 512]
        }
        
        results = {"android": [], "ios": [], "web": [], "failed": []}
        
        for platform, sizes in mobile_sizes.items():
            platform_results = self.resize_existing_icon(base_icon_path, sizes)
            
            # Move files to platform-specific directories
            platform_dir = self.output_dir / platform
            platform_dir.mkdir(exist_ok=True)
            
            for icon_path in platform_results["success"]:
                new_path = platform_dir / icon_path.name
                icon_path.rename(new_path)
                results[platform].append(new_path)
            
            results["failed"].extend(platform_results["failed"])
        
        return results
    
    def generate_all_icons(self) -> Dict[str, Any]:
        """Generate all necessary icons for the app."""
        results = {
            "nutrition_icons": self.create_nutrition_icons(),
            "ui_icons": self.create_ui_icons(),
            "category_icons": self.create_recipe_category_icons(),
            "total_created": 0,
            "total_failed": 0
        }
        
        # Count totals
        for category in ["nutrition_icons", "ui_icons", "category_icons"]:
            results["total_created"] += len(results[category]["created"])
            results["total_failed"] += len(results[category]["failed"])
        
        return results
    
    def create_icon_index(self) -> Dict[str, Any]:
        """Create an index of all available icons."""
        icon_index = {
            "version": "1.0",
            "total_icons": 0,
            "categories": {},
            "icons": []
        }
        
        # Scan icon directory
        for icon_file in self.output_dir.rglob("*.png"):
            icon_info = {
                "filename": icon_file.name,
                "path": str(icon_file.relative_to(self.output_dir)),
                "size": None,
                "category": None
            }
            
            # Extract size from filename
            if "_" in icon_file.stem:
                parts = icon_file.stem.split("_")
                for part in parts:
                    if part.endswith("px"):
                        try:
                            icon_info["size"] = int(part[:-2])
                        except ValueError:
                            pass
                
                # Extract category
                if len(parts) > 1:
                    icon_info["category"] = parts[0]
            
            icon_index["icons"].append(icon_info)
            
            # Group by category
            category = icon_info["category"] or "uncategorized"
            if category not in icon_index["categories"]:
                icon_index["categories"][category] = []
            icon_index["categories"][category].append(icon_info)
        
        icon_index["total_icons"] = len(icon_index["icons"])
        
        # Save index
        import json
        index_path = self.output_dir / "icons_index.json"
        with open(index_path, 'w', encoding='utf-8') as f:
            json.dump(icon_index, f, ensure_ascii=False, indent=2)
        
        return icon_index