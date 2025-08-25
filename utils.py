"""
Utility functions for the database snapshot CLI tool.
"""

import os
import re
import json
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional
from dotenv import load_dotenv
import click
from rich.console import Console
from rich.table import Table

# Load environment variables
load_dotenv()

console = Console()

def get_config() -> Dict[str, Any]:
    """Get database configuration from environment variables."""
    return {
        'host': os.getenv('DB_HOST', 'localhost'),
        'port': int(os.getenv('DB_PORT', 3306)),
        'user': os.getenv('DB_USER', 'root'),
        'password': os.getenv('DB_PASSWORD', ''),
        'socket': os.getenv('DB_SOCKET'),
        'snapshot_dir': os.getenv('SNAPSHOT_DIR', '.snapshots')
    }

def validate_database_name(database: str) -> bool:
    """Validate database name format."""
    if not database:
        return False
    
    # MySQL database name rules - allow hyphens, underscores, letters, and numbers
    # Database names can start with letter or underscore, then contain letters, numbers, hyphens, underscores
    pattern = r'^[a-zA-Z_][a-zA-Z0-9_-]*$'
    return bool(re.match(pattern, database))

def validate_tag(tag: str) -> bool:
    """Validate snapshot tag format."""
    if not tag:
        return False
    
    # Allow alphanumeric, hyphens, underscores, and dots
    pattern = r'^[a-zA-Z0-9._-]+$'
    return bool(re.match(pattern, tag))

def ensure_snapshot_dir(database: str, config: Dict[str, Any]) -> Path:
    """Ensure snapshot directory exists for the database."""
    snapshot_dir = Path(config['snapshot_dir']) / database
    snapshot_dir.mkdir(parents=True, exist_ok=True)
    return snapshot_dir

def format_file_size(size_bytes: int) -> str:
    """Format file size in human-readable format."""
    if size_bytes == 0:
        return "0 B"
    
    size_names = ["B", "KB", "MB", "GB"]
    i = 0
    while size_bytes >= 1024 and i < len(size_names) - 1:
        size_bytes /= 1024.0
        i += 1
    
    return f"{size_bytes:.1f} {size_names[i]}"

def confirm_destructive_action(action: str, target: str) -> bool:
    """Ask for confirmation before destructive actions."""
    message = f"[bold red]Warning:[/bold red] This will {action} '{target}'. Are you sure? [y/N]: "
    return click.confirm(message, default=False)

def print_success(message: str):
    """Print a success message."""
    console.print(f"[bold green]✓[/bold green] {message}")

def print_error(message: str):
    """Print an error message."""
    console.print(f"[bold red]✗[/bold red] {message}")

def print_warning(message: str):
    """Print a warning message."""
    console.print(f"[bold yellow]⚠[/bold yellow] {message}")

def print_info(message: str):
    """Print an info message."""
    console.print(f"[bold blue]ℹ[/bold blue] {message}")

def create_snapshot_metadata(tag: str, file_path: Path) -> Dict[str, Any]:
    """Create metadata for a snapshot."""
    stat = file_path.stat()
    return {
        'tag': tag,
        'filename': file_path.name,
        'created_at': datetime.now().isoformat(),
        'size_bytes': stat.st_size,
        'size_human': format_file_size(stat.st_size)
    }

def save_metadata(database: str, tag: str, metadata: Dict[str, Any], config: Dict[str, Any]):
    """Save snapshot metadata to a JSON file."""
    snapshot_dir = ensure_snapshot_dir(database, config)
    metadata_file = snapshot_dir / f"{tag}.json"
    
    with open(metadata_file, 'w') as f:
        json.dump(metadata, f, indent=2)

def load_metadata(database: str, tag: str, config: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """Load snapshot metadata from JSON file."""
    snapshot_dir = ensure_snapshot_dir(database, config)
    metadata_file = snapshot_dir / f"{tag}.json"
    
    if not metadata_file.exists():
        return None
    
    try:
        with open(metadata_file, 'r') as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        return None

def list_snapshots_table(snapshots: list) -> Table:
    """Create a rich table for displaying snapshots."""
    table = Table(title="Database Snapshots")
    table.add_column("Tag", style="cyan", no_wrap=True)
    table.add_column("Created", style="magenta")
    table.add_column("Size", style="green")
    table.add_column("Filename", style="dim")
    
    for snapshot in snapshots:
        table.add_row(
            snapshot['tag'],
            snapshot['created_at'],
            snapshot['size_human'],
            snapshot['filename']
        )
    
    return table
