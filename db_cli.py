#!/usr/bin/env python3
"""
Database Snapshot Management CLI Tool

A powerful CLI tool for managing SQL database states during development.
"""

import sys
import click
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich import print as rprint

from db_manager import DatabaseManager
from snapshot_manager import SnapshotManager
from utils import (
    get_config, validate_database_name, validate_tag,
    print_error, print_success, print_warning, print_info,
    list_snapshots_table
)

console = Console()

@click.group()
@click.version_option(version="1.0.0")
@click.option('--host', envvar='DB_HOST', default='localhost', help='Database host')
@click.option('--port', envvar='DB_PORT', default=3306, type=int, help='Database port')
@click.option('--user', envvar='DB_USER', default='root', help='Database user')
@click.option('--password', envvar='DB_PASSWORD', help='Database password')
@click.option('--socket', envvar='DB_SOCKET', help='MySQL socket path')
@click.pass_context
def cli(ctx, host, port, user, password, socket):
    """Database Snapshot Management CLI Tool
    
    Manage database snapshots for development workflows.
    """
    # Store configuration in context
    ctx.ensure_object(dict)
    ctx.obj['config'] = {
        'host': host,
        'port': port,
        'user': user,
        'password': password,
        'socket': socket,
        'snapshot_dir': '.snapshots'
    }

@cli.command()
@click.argument('database')
@click.argument('tag')
@click.pass_context
def snapshot(ctx, database, tag):
    """Create a snapshot of a database.
    
    DATABASE: Name of the database to snapshot
    TAG: Label for the snapshot (e.g., 'before-feature-x')
    """
    config = ctx.obj['config']
    
    # Validate inputs
    if not validate_database_name(database):
        print_error("Invalid database name")
        sys.exit(1)
    
    if not validate_tag(tag):
        print_error("Invalid tag name. Use only letters, numbers, dots, hyphens, and underscores")
        sys.exit(1)
    
    # Test database connection
    db_manager = DatabaseManager(config)
    if not db_manager.test_connection():
        print_error("Cannot connect to database. Check your configuration.")
        sys.exit(1)
    
    # Create snapshot
    snapshot_manager = SnapshotManager(config)
    if snapshot_manager.create_snapshot(database, tag):
        print_success(f"Snapshot '{tag}' created successfully")
    else:
        sys.exit(1)

@cli.command()
@click.argument('database')
@click.argument('tag')
@click.pass_context
def restore(ctx, database, tag):
    """Restore a database from a snapshot.
    
    DATABASE: Name of the database to restore
    TAG: Label of the snapshot to restore from
    """
    config = ctx.obj['config']
    
    # Validate inputs
    if not validate_database_name(database):
        print_error("Invalid database name")
        sys.exit(1)
    
    if not validate_tag(tag):
        print_error("Invalid tag name")
        sys.exit(1)
    
    # Test database connection
    db_manager = DatabaseManager(config)
    if not db_manager.test_connection():
        print_error("Cannot connect to database. Check your configuration.")
        sys.exit(1)
    
    # Restore snapshot
    snapshot_manager = SnapshotManager(config)
    if snapshot_manager.restore_snapshot(database, tag):
        print_success(f"Database '{database}' restored from snapshot '{tag}'")
    else:
        sys.exit(1)

@cli.command()
@click.argument('database')
@click.pass_context
def list(ctx, database):
    """List all snapshots for a database.
    
    DATABASE: Name of the database
    """
    config = ctx.obj['config']
    
    # Validate inputs
    if not validate_database_name(database):
        print_error("Invalid database name")
        sys.exit(1)
    
    # Test database connection
    db_manager = DatabaseManager(config)
    if not db_manager.test_connection():
        print_error("Cannot connect to database. Check your configuration.")
        sys.exit(1)
    
    # List snapshots
    snapshot_manager = SnapshotManager(config)
    snapshots = snapshot_manager.list_snapshots(database)
    
    if not snapshots:
        print_info(f"No snapshots found for database '{database}'")
        return
    
    # Display snapshots in a table
    table = list_snapshots_table(snapshots)
    console.print(table)
    
    # Show summary
    total_size = sum(s['size_bytes'] for s in snapshots)
    print_info(f"Total snapshots: {len(snapshots)}, Total size: {snapshot_manager._format_size(total_size)}")

@cli.command()
@click.argument('database')
@click.argument('tag')
@click.pass_context
def delete(ctx, database, tag):
    """Delete a snapshot.
    
    DATABASE: Name of the database
    TAG: Label of the snapshot to delete
    """
    config = ctx.obj['config']
    
    # Validate inputs
    if not validate_database_name(database):
        print_error("Invalid database name")
        sys.exit(1)
    
    if not validate_tag(tag):
        print_error("Invalid tag name")
        sys.exit(1)
    
    # Delete snapshot
    snapshot_manager = SnapshotManager(config)
    if snapshot_manager.delete_snapshot(database, tag):
        print_success(f"Snapshot '{tag}' deleted successfully")
    else:
        sys.exit(1)

@cli.command()
@click.argument('database')
@click.pass_context
def info(ctx, database):
    """Show detailed information about a database and its snapshots.
    
    DATABASE: Name of the database
    """
    config = ctx.obj['config']
    
    # Validate inputs
    if not validate_database_name(database):
        print_error("Invalid database name")
        sys.exit(1)
    
    # Test database connection
    db_manager = DatabaseManager(config)
    if not db_manager.test_connection():
        print_error("Cannot connect to database. Check your configuration.")
        sys.exit(1)
    
    # Get database info
    exists = db_manager.database_exists(database)
    size = db_manager.get_database_size(database) if exists else None
    
    # Get snapshot stats
    snapshot_manager = SnapshotManager(config)
    stats = snapshot_manager.get_snapshot_stats(database)
    
    # Display information
    info_table = Table(title=f"Database Information: {database}")
    info_table.add_column("Property", style="cyan")
    info_table.add_column("Value", style="white")
    
    info_table.add_row("Exists", "Yes" if exists else "No")
    if exists and size:
        info_table.add_row("Size", size)
    info_table.add_row("Total Snapshots", str(stats.get('total_snapshots', 0)))
    info_table.add_row("Snapshots Size", stats.get('total_size_human', '0 B'))
    info_table.add_row("Snapshot Directory", stats.get('snapshot_dir', 'N/A'))
    
    if stats.get('newest_snapshot'):
        info_table.add_row("Newest Snapshot", stats['newest_snapshot'])
    if stats.get('oldest_snapshot'):
        info_table.add_row("Oldest Snapshot", stats['oldest_snapshot'])
    
    console.print(info_table)

@cli.command()
@click.argument('database')
@click.pass_context
def cleanup(ctx, database):
    """Clean up orphaned metadata files for a database.
    
    DATABASE: Name of the database
    """
    config = ctx.obj['config']
    
    # Validate inputs
    if not validate_database_name(database):
        print_error("Invalid database name")
        sys.exit(1)
    
    # Clean up orphaned files
    snapshot_manager = SnapshotManager(config)
    cleaned_count = snapshot_manager.cleanup_orphaned_files(database)
    
    if cleaned_count == 0:
        print_info("No orphaned files found")
    else:
        print_success(f"Cleaned up {cleaned_count} orphaned files")

@cli.command()
@click.pass_context
def databases(ctx):
    """List all available databases."""
    config = ctx.obj['config']
    
    # Test database connection
    db_manager = DatabaseManager(config)
    if not db_manager.test_connection():
        print_error("Cannot connect to database. Check your configuration.")
        sys.exit(1)
    
    # List databases
    databases = db_manager.list_databases()
    
    if not databases:
        print_info("No databases found")
        return
    
    # Display databases
    db_table = Table(title="Available Databases")
    db_table.add_column("Database", style="cyan")
    db_table.add_column("Size", style="green")
    
    for db in databases:
        size = db_manager.get_database_size(db)
        db_table.add_row(db, size or "N/A")
    
    console.print(db_table)

@cli.command()
@click.pass_context
def test(ctx):
    """Test database connection."""
    config = ctx.obj['config']
    
    db_manager = DatabaseManager(config)
    if db_manager.test_connection():
        print_success("Database connection successful")
    else:
        print_error("Database connection failed")
        sys.exit(1)

def main():
    """Main entry point."""
    try:
        cli()
    except KeyboardInterrupt:
        print_error("\nOperation cancelled by user")
        sys.exit(1)
    except Exception as e:
        print_error(f"Unexpected error: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()
