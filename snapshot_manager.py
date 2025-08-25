"""
Snapshot manager for handling database snapshots.
"""

import json
import glob
from pathlib import Path
from typing import Dict, Any, List, Optional
from datetime import datetime
from db_manager import DatabaseManager
from utils import (
    ensure_snapshot_dir, create_snapshot_metadata, save_metadata,
    load_metadata, list_snapshots_table, print_error, print_success,
    print_warning, print_info, confirm_destructive_action, get_config
)

class SnapshotManager:
    """Manages database snapshots."""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or get_config()
        self.db_manager = DatabaseManager(config)
    
    def create_snapshot(self, database: str, tag: str) -> bool:
        """Create a new database snapshot."""
        try:
            # Check if database exists
            if not self.db_manager.database_exists(database):
                print_error(f"Database '{database}' does not exist")
                return False
            
            # Ensure snapshot directory exists
            snapshot_dir = ensure_snapshot_dir(database, self.config)
            snapshot_file = snapshot_dir / f"{tag}.sql"
            
            # Check if snapshot already exists
            if snapshot_file.exists():
                if not confirm_destructive_action("overwrite", f"snapshot '{tag}'"):
                    return False
            
            # Create snapshot
            if not self.db_manager.create_snapshot(database, snapshot_file):
                return False
            
            # Create and save metadata
            metadata = create_snapshot_metadata(tag, snapshot_file)
            save_metadata(database, tag, metadata, self.config)
            
            print_success(f"Snapshot '{tag}' created successfully for database '{database}'")
            return True
            
        except Exception as e:
            print_error(f"Error creating snapshot: {e}")
            return False
    
    def restore_snapshot(self, database: str, tag: str) -> bool:
        """Restore database from snapshot."""
        try:
            # Check if snapshot exists
            snapshot_dir = ensure_snapshot_dir(database, self.config)
            snapshot_file = snapshot_dir / f"{tag}.sql"
            
            if not snapshot_file.exists():
                print_error(f"Snapshot '{tag}' not found for database '{database}'")
                return False
            

            
            # Drop database if it exists
            if self.db_manager.database_exists(database):
                if not self.db_manager.drop_database(database):
                    return False
            
            # Create new database
            if not self.db_manager.create_database(database):
                return False
            
            # Restore from snapshot
            if not self.db_manager.restore_snapshot(database, snapshot_file):
                return False
            
            print_success(f"Database '{database}' restored from snapshot '{tag}'")
            return True
            
        except Exception as e:
            print_error(f"Error restoring snapshot: {e}")
            return False
    
    def list_snapshots(self, database: str) -> List[Dict[str, Any]]:
        """List all snapshots for a database."""
        try:
            snapshot_dir = ensure_snapshot_dir(database, self.config)
            snapshots = []
            
            # Find all metadata files
            metadata_files = glob.glob(str(snapshot_dir / "*.json"))
            
            for metadata_file in metadata_files:
                try:
                    with open(metadata_file, 'r') as f:
                        metadata = json.load(f)
                    
                    # Check if corresponding SQL file exists
                    sql_file = snapshot_dir / f"{metadata['tag']}.sql"
                    if sql_file.exists():
                        snapshots.append(metadata)
                    else:
                        # Clean up orphaned metadata
                        Path(metadata_file).unlink()
                        
                except (json.JSONDecodeError, IOError):
                    continue
            
            # Sort by creation date (newest first)
            snapshots.sort(key=lambda x: x['created_at'], reverse=True)
            
            return snapshots
            
        except Exception as e:
            print_error(f"Error listing snapshots: {e}")
            return []
    
    def delete_snapshot(self, database: str, tag: str) -> bool:
        """Delete a snapshot."""
        try:
            snapshot_dir = ensure_snapshot_dir(database, self.config)
            snapshot_file = snapshot_dir / f"{tag}.sql"
            metadata_file = snapshot_dir / f"{tag}.json"
            
            if not snapshot_file.exists():
                print_error(f"Snapshot '{tag}' not found for database '{database}'")
                return False
            
            # Confirm deletion
            if not confirm_destructive_action("delete", f"snapshot '{tag}'"):
                return False
            
            # Delete files
            snapshot_file.unlink()
            if metadata_file.exists():
                metadata_file.unlink()
            
            print_success(f"Snapshot '{tag}' deleted successfully")
            return True
            
        except Exception as e:
            print_error(f"Error deleting snapshot: {e}")
            return False
    
    def get_snapshot_info(self, database: str, tag: str) -> Optional[Dict[str, Any]]:
        """Get detailed information about a snapshot."""
        try:
            snapshot_dir = ensure_snapshot_dir(database, self.config)
            snapshot_file = snapshot_dir / f"{tag}.sql"
            metadata = load_metadata(database, tag, self.config)
            
            if not snapshot_file.exists() or not metadata:
                return None
            
            # Add additional info
            info = metadata.copy()
            info['file_path'] = str(snapshot_file)
            info['file_exists'] = snapshot_file.exists()
            
            return info
            
        except Exception as e:
            print_error(f"Error getting snapshot info: {e}")
            return None
    
    def cleanup_orphaned_files(self, database: str) -> int:
        """Clean up orphaned metadata files."""
        try:
            snapshot_dir = ensure_snapshot_dir(database, self.config)
            cleaned_count = 0
            
            # Find orphaned metadata files
            metadata_files = glob.glob(str(snapshot_dir / "*.json"))
            
            for metadata_file in metadata_files:
                try:
                    with open(metadata_file, 'r') as f:
                        metadata = json.load(f)
                    
                    sql_file = snapshot_dir / f"{metadata['tag']}.sql"
                    if not sql_file.exists():
                        Path(metadata_file).unlink()
                        cleaned_count += 1
                        
                except (json.JSONDecodeError, IOError):
                    # Delete corrupted metadata files
                    Path(metadata_file).unlink()
                    cleaned_count += 1
            
            if cleaned_count > 0:
                print_info(f"Cleaned up {cleaned_count} orphaned metadata files")
            
            return cleaned_count
            
        except Exception as e:
            print_error(f"Error cleaning up orphaned files: {e}")
            return 0
    
    def get_snapshot_stats(self, database: str) -> Dict[str, Any]:
        """Get statistics about snapshots for a database."""
        try:
            snapshots = self.list_snapshots(database)
            snapshot_dir = ensure_snapshot_dir(database, self.config)
            
            total_size = sum(s['size_bytes'] for s in snapshots)
            total_count = len(snapshots)
            
            return {
                'database': database,
                'total_snapshots': total_count,
                'total_size_bytes': total_size,
                'total_size_human': self._format_size(total_size),
                'snapshot_dir': str(snapshot_dir),
                'oldest_snapshot': snapshots[-1]['created_at'] if snapshots else None,
                'newest_snapshot': snapshots[0]['created_at'] if snapshots else None
            }
            
        except Exception as e:
            print_error(f"Error getting snapshot stats: {e}")
            return {}
    
    def _format_size(self, size_bytes: int) -> str:
        """Format size in human-readable format."""
        if size_bytes == 0:
            return "0 B"
        
        size_names = ["B", "KB", "MB", "GB"]
        i = 0
        while size_bytes >= 1024 and i < len(size_names) - 1:
            size_bytes /= 1024.0
            i += 1
        
        return f"{size_bytes:.1f} {size_names[i]}"
