"""
Database manager for MySQL operations.
"""

import subprocess
import tempfile
import os
from pathlib import Path
from typing import Dict, Any, Optional, List
import pymysql
from pymysql.err import OperationalError, ProgrammingError
from utils import print_error, print_success, print_warning, print_info, get_config

class DatabaseManager:
    """Manages MySQL database operations."""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or get_config()
    
    def _get_connection_params(self) -> Dict[str, Any]:
        """Get connection parameters for MySQL."""
        params = {
            'host': self.config['host'],
            'port': self.config['port'],
            'user': self.config['user'],
            'password': self.config['password'],
            'charset': 'utf8mb4'
        }
        
        if self.config.get('socket') and self.config['socket'].strip():
            params['unix_socket'] = self.config['socket']
        
        return params
    
    def test_connection(self) -> bool:
        """Test database connection."""
        try:
            conn = pymysql.connect(**self._get_connection_params())
            conn.close()
            return True
        except OperationalError as e:
            print_error(f"Database connection failed: {e}")
            return False
    
    def database_exists(self, database: str) -> bool:
        """Check if database exists."""
        try:
            conn = pymysql.connect(**self._get_connection_params())
            cursor = conn.cursor()
            
            cursor.execute("SHOW DATABASES LIKE %s", (database,))
            result = cursor.fetchone()
            
            cursor.close()
            conn.close()
            
            return result is not None
        except OperationalError as e:
            print_error(f"Error checking database existence: {e}")
            return False
    
    def create_database(self, database: str) -> bool:
        """Create a new database."""
        try:
            conn = pymysql.connect(**self._get_connection_params())
            cursor = conn.cursor()
            
            cursor.execute(f"CREATE DATABASE `{database}`")
            conn.commit()
            
            cursor.close()
            conn.close()
            
            print_success(f"Database '{database}' created successfully")
            return True
        except ProgrammingError as e:
            print_error(f"Error creating database: {e}")
            return False
    
    def drop_database(self, database: str) -> bool:
        """Drop a database."""
        try:
            conn = pymysql.connect(**self._get_connection_params())
            cursor = conn.cursor()
            
            cursor.execute(f"DROP DATABASE `{database}`")
            conn.commit()
            
            cursor.close()
            conn.close()
            
            print_success(f"Database '{database}' dropped successfully")
            return True
        except ProgrammingError as e:
            print_error(f"Error dropping database: {e}")
            return False
    
    def create_snapshot(self, database: str, output_file: Path) -> bool:
        """Create a database snapshot using mysqldump."""
        try:
            # Check if mysqldump is available
            import shutil
            if not shutil.which('mysqldump'):
                print_error("mysqldump command not found. Please install MySQL client tools:")
                print_error("  macOS: brew install mysql-client")
                print_error("  Ubuntu/Debian: sudo apt-get install mysql-client")
                print_error("  CentOS/RHEL: sudo yum install mysql")
                return False
            
            # Build mysqldump command
            cmd = [
                'mysqldump',
                f'--host={self.config["host"]}',
                f'--port={self.config["port"]}',
                f'--protocol=TCP',
                f'--user={self.config["user"]}',
                '--single-transaction',
                '--routines',
                '--triggers',
                '--events',
                '--add-drop-database',
                '--add-drop-table',
                '--set-charset',
                '--default-character-set=utf8mb4'
            ]
            
            if self.config['password']:
                cmd.append(f'--password={self.config["password"]}')
            
            if self.config.get('socket') and self.config['socket'].strip():
                cmd.append(f'--socket={self.config["socket"]}')
            
            cmd.extend([database])
            
            # Execute mysqldump
            with open(output_file, 'w') as f:
                result = subprocess.run(
                    cmd,
                    stdout=f,
                    stderr=subprocess.PIPE,
                    text=True,
                    check=True
                )
            
            print_success(f"Snapshot created: {output_file}")
            return True
            
        except subprocess.CalledProcessError as e:
            print_error(f"mysqldump failed: {e.stderr}")
            return False
        except Exception as e:
            print_error(f"Error creating snapshot: {e}")
            return False
    
    def restore_snapshot(self, database: str, snapshot_file: Path) -> bool:
        """Restore database from snapshot."""
        try:
            # Check if mysql is available
            import shutil
            if not shutil.which('mysql'):
                print_error("mysql command not found. Please install MySQL client tools:")
                print_error("  macOS: brew install mysql-client")
                print_error("  Ubuntu/Debian: sudo apt-get install mysql-client")
                print_error("  CentOS/RHEL: sudo yum install mysql")
                return False
            
            # Build mysql command
            cmd = [
                'mysql',
                f'--host={self.config["host"]}',
                f'--port={self.config["port"]}',
                f'--protocol=TCP',
                f'--user={self.config["user"]}',
                f'--database={database}',
                '--force',  # Continue even if errors occur
                '--default-character-set=utf8mb4'
            ]
            
            if self.config['password']:
                cmd.append(f'--password={self.config["password"]}')
            
            if self.config.get('socket') and self.config['socket'].strip():
                cmd.append(f'--socket={self.config["socket"]}')
            
            # Execute mysql import
            with open(snapshot_file, 'r') as f:
                result = subprocess.run(
                    cmd,
                    stdin=f,
                    stderr=subprocess.PIPE,
                    text=True,
                    check=True
                )
            
            print_success(f"Database '{database}' restored from snapshot")
            return True
            
        except subprocess.CalledProcessError as e:
            print_error(f"mysql import failed: {e.stderr}")
            return False
        except Exception as e:
            print_error(f"Error restoring snapshot: {e}")
            return False
    
    def get_database_size(self, database: str) -> Optional[str]:
        """Get database size in human-readable format."""
        try:
            conn = pymysql.connect(**self._get_connection_params())
            cursor = conn.cursor()
            
            # Get database size
            cursor.execute("""
                SELECT 
                    ROUND(SUM(data_length + index_length) / 1024 / 1024, 2) AS size_mb
                FROM information_schema.tables 
                WHERE table_schema = %s
            """, (database,))
            
            result = cursor.fetchone()
            cursor.close()
            conn.close()
            
            if result and result[0]:
                return f"{result[0]} MB"
            return "0 MB"
            
        except Exception as e:
            print_warning(f"Could not get database size: {e}")
            return None
    
    def list_databases(self) -> List[str]:
        """List all databases."""
        try:
            conn = pymysql.connect(**self._get_connection_params())
            cursor = conn.cursor()
            
            cursor.execute("SHOW DATABASES")
            databases = [row[0] for row in cursor.fetchall()]
            
            cursor.close()
            conn.close()
            
            return databases
            
        except Exception as e:
            print_error(f"Error listing databases: {e}")
            return []
