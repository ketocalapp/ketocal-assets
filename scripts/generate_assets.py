#!/usr/bin/env python3
"""Script to generate all KetoCal assets."""

import sys
import logging
from pathlib import Path

import click
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TaskProgressColumn
from rich.panel import Panel
from rich.table import Table

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from config import get_config
from generators import RecipeGenerator, ImageProcessor, IconGenerator


console = Console()


def setup_logging(debug: bool = False) -> None:
    """Setup logging configuration."""
    level = logging.DEBUG if debug else logging.INFO
    logging.basicConfig(
        level=level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('asset_generation.log'),
            logging.StreamHandler()
        ]
    )


@click.command()
@click.option('--type', '-t', 'asset_types',
              multiple=True,
              type=click.Choice(['recipes', 'icons', 'images', 'all']),
              default=['all'],
              help='Asset types to generate (can specify multiple)')
@click.option('--samples', '-s', is_flag=True,
              help='Generate sample data for testing')
@click.option('--force', '-f', is_flag=True,
              help='Overwrite existing assets')
@click.option('--debug', '-d', is_flag=True,
              help='Enable debug logging')
@click.option('--output-dir', '-o',
              type=click.Path(exists=False),
              help='Custom output directory (default: ./assets)')
def main(asset_types, samples: bool, force: bool, debug: bool, output_dir: str):
    """Generate KetoCal assets for the Hebrew keto app.
    
    This script generates various types of assets including Hebrew recipes,
    icons, and processes images for the mobile application.
    """
    setup_logging(debug)
    config = get_config()
    
    # Override output directory if specified
    if output_dir:
        config.assets_base_path = Path(output_dir)
    
    # Ensure directories exist
    config.ensure_directories()
    
    # Display header
    console.print(Panel.fit(
        "[bold green]KetoCal Assets Generator[/bold green]\n"
        "[dim]Generating assets for Hebrew keto mobile app[/dim]",
        border_style="green"
    ))
    
    # Determine what to generate
    if 'all' in asset_types:
        asset_types = ['recipes', 'icons', 'images']
    
    console.print(f"[cyan]Generating: {', '.join(asset_types)}[/cyan]")
    console.print(f"[cyan]Output directory: {config.assets_base_path}[/cyan]")
    console.print(f"[cyan]Sample data: {'Yes' if samples else 'No'}[/cyan]")
    console.print()
    
    results = {}
    
    try:
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            TaskProgressColumn(),
            console=console
        ) as progress:
            
            # Generate recipes
            if 'recipes' in asset_types:
                task = progress.add_task("Generating Hebrew recipes...", total=100)
                
                recipe_generator = RecipeGenerator()
                
                if samples:
                    # Generate sample recipes
                    progress.update(task, advance=30)
                    recipe_results = recipe_generator.generate_all_sample_assets()
                    progress.update(task, advance=70)
                    
                    results['recipes'] = recipe_results
                    console.print(f"[green]✅ Generated {recipe_results['recipes_generated']} sample recipes[/green]")
                else:
                    # In a real scenario, you might load recipe data from external sources
                    console.print("[yellow]⚠️  No recipe data source specified. Use --samples for sample data.[/yellow]")
                    results['recipes'] = {"recipes_generated": 0, "message": "No data source"}
                
                progress.update(task, completed=100)
            
            # Generate icons
            if 'icons' in asset_types:
                task = progress.add_task("Generating app icons...", total=100)
                
                icon_generator = IconGenerator()
                
                progress.update(task, advance=25)
                icon_results = icon_generator.generate_all_icons()
                progress.update(task, advance=50)
                
                # Create icon index
                icon_index = icon_generator.create_icon_index()
                progress.update(task, advance=25)
                
                results['icons'] = {
                    **icon_results,
                    "index_created": True,
                    "total_icons_in_index": icon_index["total_icons"]
                }
                
                console.print(f"[green]✅ Generated {icon_results['total_created']} icons[/green]")
                progress.update(task, completed=100)
            
            # Process images
            if 'images' in asset_types:
                task = progress.add_task("Processing images...", total=100)
                
                image_processor = ImageProcessor()
                
                # Look for images to process
                images_dir = config.assets_images_path
                input_images = list(images_dir.glob('*'))
                
                if input_images:
                    progress.update(task, advance=20)
                    
                    # Process existing images
                    image_results = image_processor.batch_process_images(
                        images_dir,
                        operations=['optimize', 'webp', 'thumbnail']
                    )
                    progress.update(task, advance=80)
                    
                    results['images'] = image_results
                    console.print(f"[green]✅ Processed {image_results['processed']} images[/green]")
                else:
                    console.print("[yellow]⚠️  No images found to process[/yellow]")
                    results['images'] = {"processed": 0, "message": "No images found"}
                
                progress.update(task, completed=100)
    
    except KeyboardInterrupt:
        console.print("\n[yellow]Generation cancelled by user[/yellow]")
        sys.exit(1)
    except Exception as e:
        console.print(f"\n[red]❌ Error during generation: {e}[/red]")
        if debug:
            console.print_exception()
        sys.exit(1)
    
    # Display results summary
    console.print()
    console.print(Panel.fit("[bold green]Generation Complete![/bold green]", border_style="green"))
    
    # Results table
    results_table = Table(title="Generation Results")
    results_table.add_column("Asset Type", style="cyan")
    results_table.add_column("Generated", style="green")
    results_table.add_column("Status", style="magenta")
    
    for asset_type, result in results.items():
        if asset_type == 'recipes':
            count = result.get('recipes_generated', 0)
            status = "Success" if count > 0 else result.get('message', 'No data')
        elif asset_type == 'icons':
            count = result.get('total_created', 0)
            status = "Success" if count > 0 else "Failed"
        elif asset_type == 'images':
            count = result.get('processed', 0)
            status = "Success" if count > 0 else result.get('message', 'No images')
        else:
            count = 0
            status = "Unknown"
        
        results_table.add_row(asset_type.title(), str(count), status)
    
    console.print(results_table)
    
    # Show file locations
    console.print(f"\n[dim]Assets generated in:[/dim] {config.assets_base_path}")
    
    # Show next steps
    console.print(f"\n[cyan]Next steps:[/cyan]")
    console.print(f"  1. Review generated assets in {config.assets_base_path}")
    console.print(f"  2. Add your own images to {config.assets_images_path}")
    console.print(f"  3. Run sync script to upload to Firebase:")
    console.print(f"     [bold]python scripts/sync_to_firebase.py[/bold]")


if __name__ == "__main__":
    main()