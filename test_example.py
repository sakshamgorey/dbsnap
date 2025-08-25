#!/usr/bin/env python3
"""
Test script to demonstrate DBSnap functionality.
This script creates a sample database and shows how to use the CLI tool.
"""

import subprocess
import sys
import time
from pathlib import Path

def run_command(cmd, description):
    """Run a command and print the result."""
    print(f"\n{'='*60}")
    print(f"Running: {description}")
    print(f"Command: {' '.join(cmd)}")
    print('='*60)
    
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        print("STDOUT:")
        print(result.stdout)
        if result.stderr:
            print("STDERR:")
            print(result.stderr)
        return True
    except subprocess.CalledProcessError as e:
        print(f"Error: {e}")
        print("STDOUT:")
        print(e.stdout)
        print("STDERR:")
        print(e.stderr)
        return False

def main():
    """Main test function."""
    print("DBSnap CLI Tool - Test Example")
    print("This script demonstrates the basic functionality of the CLI tool.")
    print("\nPrerequisites:")
    print("- MySQL/MariaDB server running")
    print("- mysqldump and mysql commands available")
    print("- Python dependencies installed")
    
    # Test database connection
    print("\n1. Testing database connection...")
    if not run_command(['python', 'db_cli.py', 'test'], "Test database connection"):
        print("❌ Database connection failed. Please check your MySQL setup.")
        return
    
    # List databases
    print("\n2. Listing available databases...")
    run_command(['python', 'db_cli.py', 'databases'], "List databases")
    
    # Create a test database (you'll need to do this manually in MySQL)
    print("\n3. Note: You'll need to create a test database manually.")
    print("   Example: CREATE DATABASE test_db;")
    
    # Example commands (commented out as they require a real database)
    print("\n4. Example commands (uncomment to test with a real database):")
    print("""
    # Create a snapshot
    # python db_cli.py snapshot test_db before-feature-x
    
    # List snapshots
    # python db_cli.py list test_db
    
    # Restore from snapshot
    # python db_cli.py restore test_db before-feature-x
    
    # Delete a snapshot
    # python db_cli.py delete test_db before-feature-x
    
    # Get database info
    # python db_cli.py info test_db
    """)
    
    print("\n✅ Test script completed!")
    print("\nTo use the tool with your own database:")
    print("1. Set up your database credentials in env.example")
    print("2. Create a database to work with")
    print("3. Run the commands above with your database name")

if __name__ == '__main__':
    main()
