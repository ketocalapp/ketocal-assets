#!/usr/bin/env python3
"""Script to validate KetoCal assets."""

import sys
import json
import logging
from pathlib import Path
from typing import Dict, Any, List

import click
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.panel import Panel
from rich.table import Table
from rich.tree import Tree

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from config import get_config
from utils.validation import validate_recipe_data, validate_image_file, validate_video_file
from utils.hebrew_utils import HebrewTextProcessor
from generators import ImageProcessor


console = Console()


def setup_logging(debug: bool = False) -> None:
    """Setup logging configuration."""
    level = logging.DEBUG if debug else logging.INFO
    logging.basicConfig(
        level=level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )


class AssetValidator:
    """Validator for KetoCal assets."""
    
    def __init__(self):
        self.config = get_config()
        self.hebrew_processor = HebrewTextProcessor()
        self.image_processor = ImageProcessor()
        self.validation_results = {
            "recipes": {"valid": 0, "invalid": 0, "issues": []},
            "images": {"valid": 0, "invalid": 0, "issues": []},
            "videos": {"valid": 0, "invalid": 0, "issues": []},
            "icons": {"valid": 0, "invalid": 0, "issues": []},
            "hebrew_content": {"valid": 0, "invalid": 0, "issues": []},
        }
    
    def validate_recipe_files(self) -> Dict[str, Any]:
        """Validate all recipe JSON files."""
        recipes_dir = self.config.assets_recipes_path
        results = {"valid": 0, "invalid": 0, "issues": [], "recipes": []}
        
        if not recipes_dir.exists():
            results["issues"].append("Recipes directory not found")
            return results
        
        for recipe_file in recipes_dir.glob("*.json"):
            try:
                with open(recipe_file, 'r', encoding='utf-8') as f:
                    recipe_data = json.load(f)
                
                # Validate recipe structure
                validated_recipe = validate_recipe_data(recipe_data)
                
                # Validate Hebrew content
                hebrew_issues = self.validate_hebrew_content(recipe_data)
                
                recipe_result = {
                    "file": recipe_file.name,
                    "valid": True,
                    "hebrew_issues": hebrew_issues,
                    "keto_friendly": validated_recipe.nutrition.is_keto_friendly
                }
                
                if hebrew_issues:
                    recipe_result["valid"] = False
                    results["issues"].extend([f"{recipe_file.name}: {issue}" for issue in hebrew_issues])
                
                results["recipes"].append(recipe_result)
                
                if recipe_result["valid"]:
                    results["valid"] += 1
                else:
                    results["invalid"] += 1
                    
            except Exception as e:
                error_msg = f"Failed to validate {recipe_file.name}: {e}"
                results["issues"].append(error_msg)
                results["invalid"] += 1
                results["recipes"].append({
                    "file": recipe_file.name,
                    "valid": False,
                    "error": str(e)
                })
        
        return results
    
    def validate_hebrew_content(self, data: Dict[str, Any]) -> List[str]:
        """Validate Hebrew content in data."""
        issues = []
        
        # Check text fields for Hebrew content issues
        text_fields = ['name', 'category', 'ingredients', 'instructions']
        
        for field in text_fields:
            if field in data and data[field]:
                if isinstance(data[field], str):
                    field_issues = self.hebrew_processor.validate_hebrew_content(data[field])
                    issues.extend([f"{field}: {issue}" for issue in field_issues])
                elif isinstance(data[field], list):
                    for i, item in enumerate(data[field]):
                        if isinstance(item, str):
                            item_issues = self.hebrew_processor.validate_hebrew_content(item)
                            issues.extend([f"{field}[{i}]: {issue}" for issue in item_issues])
        
        return issues
    
    def validate_image_files(self) -> Dict[str, Any]:
        """Validate all image files."""
        images_dir = self.config.assets_images_path
        results = {"valid": 0, "invalid": 0, "issues": [], "images": []}
        
        if not images_dir.exists():
            results["issues"].append("Images directory not found")
            return results
        
        image_extensions = {'.jpg', '.jpeg', '.png', '.webp', '.gif'}
        
        for image_file in images_dir.iterdir():
            if image_file.suffix.lower() in image_extensions:
                try:
                    # Validate file extension
                    if not validate_image_file(str(image_file)):
                        results["issues"].append(f"{image_file.name}: Invalid image extension")
                        results["invalid"] += 1
                        continue
                    
                    # Validate image quality and properties
                    quality_result = self.image_processor.validate_image_quality(image_file)
                    
                    image_result = {
                        "file": image_file.name,
                        "valid": quality_result["is_valid"],
                        "quality_score": quality_result["quality_score"],
                        "recommendations": quality_result["recommendations"],
                        "size": quality_result["info"].get("size", "Unknown")
                    }
                    
                    if quality_result["recommendations"]:
                        results["issues"].extend([
                            f"{image_file.name}: {rec}" for rec in quality_result["recommendations"]
                        ])
                    
                    results["images"].append(image_result)
                    
                    if image_result["valid"]:
                        results["valid"] += 1
                    else:
                        results["invalid"] += 1
                        
                except Exception as e:
                    error_msg = f"Failed to validate {image_file.name}: {e}"
                    results["issues"].append(error_msg)
                    results["invalid"] += 1
        
        return results
    
    def validate_icon_files(self) -> Dict[str, Any]:
        """Validate icon files."""
        icons_dir = self.config.assets_icons_path
        results = {"valid": 0, "invalid": 0, "issues": [], "icons": []}
        
        if not icons_dir.exists():
            results["issues"].append("Icons directory not found")
            return results
        
        expected_sizes = [24, 32, 48, 64, 96, 128]
        icon_files = list(icons_dir.glob("*.png"))
        
        # Check for required icon sizes
        size_coverage = {size: False for size in expected_sizes}
        
        for icon_file in icon_files:
            try:
                # Extract size from filename
                size = None
                if "_" in icon_file.stem:
                    parts = icon_file.stem.split("_")
                    for part in parts:
                        if part.endswith("px"):
                            try:
                                size = int(part[:-2])
                                break
                            except ValueError:
                                pass
                
                if size in expected_sizes:
                    size_coverage[size] = True
                
                # Validate image
                quality_result = self.image_processor.validate_image_quality(icon_file)
                
                icon_result = {
                    "file": icon_file.name,
                    "size": size,
                    "valid": quality_result["is_valid"],
                    "square": self._is_square_image(icon_file)
                }
                
                results["icons"].append(icon_result)
                
                if icon_result["valid"] and icon_result["square"]:
                    results["valid"] += 1
                else:
                    results["invalid"] += 1
                    if not icon_result["square"]:
                        results["issues"].append(f"{icon_file.name}: Icon should be square")
                        
            except Exception as e:
                error_msg = f"Failed to validate {icon_file.name}: {e}"
                results["issues"].append(error_msg)
                results["invalid"] += 1
        
        # Check size coverage
        missing_sizes = [size for size, covered in size_coverage.items() if not covered]
        if missing_sizes:
            results["issues"].append(f"Missing icon sizes: {missing_sizes}")
        
        return results
    
    def _is_square_image(self, image_path: Path) -> bool:
        """Check if image is square."""
        try:
            info = self.image_processor.get_image_info(image_path)
            if "size" in info:
                width, height = info["size"]
                return width == height
            return False
        except:
            return False
    
    def validate_directory_structure(self) -> Dict[str, Any]:
        """Validate asset directory structure."""
        results = {"valid": True, "issues": []}
        
        required_dirs = [
            self.config.assets_base_path,
            self.config.assets_recipes_path,
            self.config.assets_images_path,
            self.config.assets_videos_path,
            self.config.assets_icons_path,
            self.config.assets_data_path,
        ]
        
        for directory in required_dirs:
            if not directory.exists():
                results["issues"].append(f"Missing directory: {directory}")
                results["valid"] = False
        
        return results
    
    def run_full_validation(self) -> Dict[str, Any]:
        """Run full validation of all assets."""
        # Validate directory structure
        structure_result = self.validate_directory_structure()
        
        # Validate each asset type
        recipe_results = self.validate_recipe_files()
        image_results = self.validate_image_files()
        icon_results = self.validate_icon_files()
        
        # Compile overall results
        total_valid = (recipe_results["valid"] + image_results["valid"] + 
                      icon_results["valid"])
        total_invalid = (recipe_results["invalid"] + image_results["invalid"] + 
                        icon_results["invalid"])
        
        all_issues = (structure_result["issues"] + recipe_results["issues"] + 
                     image_results["issues"] + icon_results["issues"])
        
        return {
            "overall_valid": structure_result["valid"] and len(all_issues) == 0,
            "total_assets": total_valid + total_invalid,
            "valid_assets": total_valid,
            "invalid_assets": total_invalid,
            "total_issues": len(all_issues),
            "structure": structure_result,
            "recipes": recipe_results,
            "images": image_results,
            "icons": icon_results,
            "all_issues": all_issues
        }


@click.command()
@click.option('--type', '-t', 'asset_types',
              multiple=True,
              type=click.Choice(['recipes', 'images', 'icons', 'structure', 'all']),
              default=['all'],
              help='Asset types to validate')
@click.option('--detailed', '-d', is_flag=True,
              help='Show detailed validation results')
@click.option('--fix-issues', '-f', is_flag=True,
              help='Attempt to automatically fix common issues')
@click.option('--output-report', '-o',
              type=click.Path(),
              help='Save validation report to file')
@click.option('--debug', is_flag=True,
              help='Enable debug logging')
def main(asset_types, detailed: bool, fix_issues: bool, output_report: str, debug: bool):
    """Validate KetoCal assets for quality and compliance.
    
    This script validates all assets including Hebrew content,
    image quality, icon standards, and file structure.
    """
    setup_logging(debug)
    
    # Display header
    console.print(Panel.fit(
        "[bold yellow]KetoCal Assets Validator[/bold yellow]\n"
        "[dim]Validating Hebrew keto app assets[/dim]",
        border_style="yellow"
    ))
    
    validator = AssetValidator()
    
    # Determine what to validate
    if 'all' in asset_types:
        asset_types = ['structure', 'recipes', 'images', 'icons']
    
    console.print(f"[cyan]Validating: {', '.join(asset_types)}[/cyan]")
    console.print()
    
    try:
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console
        ) as progress:
            task = progress.add_task("Running validation...", total=None)
            
            if len(asset_types) == 4:  # All types
                results = validator.run_full_validation()
            else:
                # Validate specific types
                results = {"overall_valid": True, "all_issues": []}
                
                if 'structure' in asset_types:
                    results["structure"] = validator.validate_directory_structure()
                if 'recipes' in asset_types:
                    results["recipes"] = validator.validate_recipe_files()
                if 'images' in asset_types:
                    results["images"] = validator.validate_image_files()
                if 'icons' in asset_types:
                    results["icons"] = validator.validate_icon_files()
            
            progress.update(task, completed=True)
        
        # Display results
        console.print()
        if results["overall_valid"]:
            console.print("[green]✅ All validations passed![/green]")
        else:
            console.print("[red]❌ Validation issues found[/red]")
        
        # Summary table
        if "total_assets" in results:
            summary_table = Table(title="Validation Summary")
            summary_table.add_column("Metric", style="cyan")
            summary_table.add_column("Value", style="magenta")
            
            summary_table.add_row("Total Assets", str(results["total_assets"]))
            summary_table.add_row("Valid Assets", str(results["valid_assets"]))
            summary_table.add_row("Invalid Assets", str(results["invalid_assets"]))
            summary_table.add_row("Total Issues", str(results["total_issues"]))
            
            console.print(summary_table)
        
        # Detailed results
        if detailed:
            console.print("\n[bold]Detailed Results:[/bold]")
            
            for asset_type in ["structure", "recipes", "images", "icons"]:
                if asset_type in results:
                    asset_results = results[asset_type]
                    
                    tree = Tree(f"[bold]{asset_type.title()}[/bold]")
                    
                    if asset_type == "structure":
                        if asset_results["valid"]:
                            tree.add("[green]✅ Directory structure valid[/green]")
                        else:
                            for issue in asset_results["issues"]:
                                tree.add(f"[red]❌ {issue}[/red]")
                    else:
                        tree.add(f"Valid: {asset_results.get('valid', 0)}")
                        tree.add(f"Invalid: {asset_results.get('invalid', 0)}")
                        
                        if asset_results.get("issues"):
                            issues_branch = tree.add("Issues:")
                            for issue in asset_results["issues"][:5]:  # Show first 5
                                issues_branch.add(f"[red]{issue}[/red]")
                            if len(asset_results["issues"]) > 5:
                                issues_branch.add(f"[dim]... and {len(asset_results['issues']) - 5} more[/dim]")
                    
                    console.print(tree)
        
        # Show all issues
        if results.get("all_issues"):
            console.print(f"\n[red]Issues found ({len(results['all_issues'])}):[/red]")
            for issue in results["all_issues"][:10]:  # Show first 10
                console.print(f"  • {issue}")
            if len(results["all_issues"]) > 10:
                console.print(f"  [dim]... and {len(results['all_issues']) - 10} more issues[/dim]")
        
        # Save report if requested
        if output_report:
            with open(output_report, 'w', encoding='utf-8') as f:
                json.dump(results, f, ensure_ascii=False, indent=2, default=str)
            console.print(f"\n[green]📄 Validation report saved to: {output_report}[/green]")
        
        # Exit with appropriate code
        sys.exit(0 if results["overall_valid"] else 1)
        
    except KeyboardInterrupt:
        console.print("\n[yellow]Validation cancelled by user[/yellow]")
        sys.exit(1)
    except Exception as e:
        console.print(f"\n[red]❌ Validation error: {e}[/red]")
        if debug:
            console.print_exception()
        sys.exit(1)


if __name__ == "__main__":
    main()