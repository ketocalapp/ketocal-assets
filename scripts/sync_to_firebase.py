#!/usr/bin/env python3
"""Script to sync assets to Firebase Storage."""

import sys
import logging
from pathlib import Path

import click
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.panel import Panel
from rich.table import Table

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from config import get_config
from firebase_sync import FirebaseStorageSync


console = Console()


def setup_logging(debug: bool = False) -> None:
    """Setup logging configuration."""
    level = logging.DEBUG if debug else logging.INFO
    logging.basicConfig(
        level=level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('firebase_sync.log'),
            logging.StreamHandler()
        ]
    )


@click.command()
@click.option('--credentials', '-c', 
              help='Path to Firebase service account credentials JSON')
@click.option('--force', '-f', is_flag=True, 
              help='Force update existing files')
@click.option('--dry-run', '-n', is_flag=True, 
              help='Show what would be synced without actually uploading')
@click.option('--debug', '-d', is_flag=True, 
              help='Enable debug logging')
@click.option('--asset-type', '-t', 
              type=click.Choice(['recipes', 'images', 'videos', 'icons', 'data', 'all']),
              default='all',
              help='Specific asset type to sync')
def main(credentials: str, force: bool, dry_run: bool, debug: bool, asset_type: str):
    """Sync KetoCal assets to Firebase Storage.
    
    This script uploads all generated assets to Firebase Storage bucket
    for use in the Hebrew keto mobile application.
    """
    setup_logging(debug)
    config = get_config()
    
    # Display header
    console.print(Panel.fit(
        "[bold blue]KetoCal Assets - Firebase Sync[/bold blue]\n"
        "[dim]Syncing Hebrew keto app assets to Firebase Storage[/dim]",
        border_style="blue"
    ))
    
    try:
        # Validate configuration
        if not config.validate_firebase_credentials():
            creds_path = credentials or config.firebase_credentials_path
            console.print(f"[red]❌ Firebase credentials not found at: {creds_path}[/red]")
            console.print(f"[yellow]💡 Download your service account key and save it as '{creds_path}'[/yellow]")
            sys.exit(1)
        
        # Initialize Firebase sync
        console.print(f"[green]✅ Firebase credentials found[/green]")
        firebase_sync = FirebaseStorageSync(credentials)
        
        # Display configuration
        config_table = Table(title="Configuration")
        config_table.add_column("Setting", style="cyan")
        config_table.add_column("Value", style="magenta")
        
        config_table.add_row("Firebase Project", config.firebase_project_id)
        config_table.add_row("Storage Bucket", config.firebase_storage_bucket)
        config_table.add_row("Upload Path", config.assets_upload_path)
        config_table.add_row("Assets Directory", str(config.assets_base_path))
        config_table.add_row("Force Update", "Yes" if force else "No")
        config_table.add_row("Dry Run", "Yes" if dry_run else "No")
        
        console.print(config_table)
        console.print()
        
        if dry_run:
            console.print("[yellow]🔍 DRY RUN MODE - No files will be uploaded[/yellow]")
            # In a real implementation, you'd scan directories and show what would be uploaded
            console.print("[dim]This would upload all assets to Firebase Storage[/dim]")
            return
        
        # Perform sync
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console
        ) as progress:
            task = progress.add_task("Syncing assets to Firebase...", total=None)
            
            if asset_type == 'all':
                results = firebase_sync.sync_assets(force_update=force)
            else:
                # Sync specific asset type
                asset_dir = getattr(config, f"assets_{asset_type}_path")
                patterns = {
                    'recipes': ['*.json'],
                    'images': ['*.jpg', '*.jpeg', '*.png', '*.webp'],
                    'videos': ['*.mp4', '*.webm', '*.mov'],
                    'icons': ['*.png', '*.svg'],
                    'data': ['*.csv', '*.json', '*.txt']
                }
                
                results = firebase_sync.upload_directory(
                    asset_dir,
                    f"{config.assets_upload_path}/{asset_type}",
                    patterns.get(asset_type, ['*'])
                )
                results = {asset_type: results, "overall_success": results["success"]}
            
            progress.update(task, completed=True)
        
        # Display results
        console.print()
        if results["overall_success"]:
            console.print("[green]✅ Sync completed successfully![/green]")
        else:
            console.print("[red]❌ Sync completed with errors[/red]")
        
        # Results table
        results_table = Table(title="Sync Results")
        results_table.add_column("Asset Type", style="cyan")
        results_table.add_column("Uploaded", style="green")
        results_table.add_column("Failed", style="red")
        results_table.add_column("Skipped", style="yellow")
        results_table.add_column("Size", style="blue")
        
        for asset_name in ["recipes", "images", "videos", "icons", "data"]:
            if results.get(asset_name):
                stats = results[asset_name]["stats"]
                size_mb = stats["total_size"] / (1024 * 1024)
                results_table.add_row(
                    asset_name.title(),
                    str(stats["uploaded"]),
                    str(stats["failed"]),
                    str(stats["skipped"]),
                    f"{size_mb:.2f} MB"
                )
        
        console.print(results_table)
        
        # Show errors if any
        if not results["overall_success"]:
            console.print("\n[red]Errors encountered:[/red]")
            for asset_name, asset_result in results.items():
                if isinstance(asset_result, dict) and asset_result.get("stats", {}).get("errors"):
                    for error in asset_result["stats"]["errors"]:
                        console.print(f"  • {error}")
        
        # Show public URLs for verification
        console.print(f"\n[dim]Assets are available at:[/dim]")
        console.print(f"[link]https://storage.googleapis.com/{config.firebase_storage_bucket}/{config.assets_upload_path}/[/link]")
        
    except KeyboardInterrupt:
        console.print("\n[yellow]Sync cancelled by user[/yellow]")
        sys.exit(1)
    except Exception as e:
        console.print(f"\n[red]❌ Error: {e}[/red]")
        if debug:
            console.print_exception()
        sys.exit(1)


if __name__ == "__main__":
    main()