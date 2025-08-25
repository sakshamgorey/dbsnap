# DBSnap - Database Snapshot Management CLI

A powerful CLI tool for managing SQL database states during development. Create, restore, and manage database snapshots with ease.

## Features

- **Snapshot Creation**: Create snapshots of database states with custom tags
- **Snapshot Restoration**: Restore databases to previous states with automatic FK check disabling
- **Snapshot Management**: List, delete, and manage existing snapshots
- **Cross-platform**: Works on macOS, Linux, and Windows
- **MySQL/MariaDB Support**: Currently supports MySQL/MariaDB (PostgreSQL support planned)

## Installation

1. Clone this repository:
```bash
git clone <repository-url>
cd dbsnap
```

2. Install MySQL client tools (required for mysqldump and mysql commands):
   
   **macOS (using Homebrew):**
   ```bash
   brew install mysql-client
   # Add to PATH: echo 'export PATH="/opt/homebrew/bin:$PATH"' >> ~/.zshrc
   ```
   
   **Ubuntu/Debian:**
   ```bash
   sudo apt-get install mysql-client
   ```
   
   **CentOS/RHEL:**
   ```bash
   sudo yum install mysql
   ```

3. Install Python dependencies:
```bash
pip install -r requirements.txt
```

4. Set up environment variables (optional):
```bash
cp .env.example .env
# Edit .env with your database credentials
```

## Usage

### Basic Commands

```bash
# Create a snapshot
python db_cli.py snapshot <database_name> <tag>

# Restore from a snapshot
python db_cli.py restore <database_name> <tag>

# List all snapshots for a database
python db_cli.py list <database_name>

# Delete a snapshot
python db_cli.py delete <database_name> <tag>
```

### Examples

```bash
# Create a snapshot before implementing a new feature
python db_cli.py snapshot myapp_dev before-feature-x

# Restore to the snapshot
python db_cli.py restore myapp_dev before-feature-x

# List all snapshots
python db_cli.py list myapp_dev

# Delete an old snapshot
python db_cli.py delete myapp_dev old-snapshot
```

### Configuration

The tool can be configured using environment variables or command-line options:

- `DB_HOST`: Database host (default: localhost)
- `DB_PORT`: Database port (default: 3306)
- `DB_USER`: Database username (default: root)
- `DB_PASSWORD`: Database password
- `DB_SOCKET`: MySQL socket path (optional)

## File Structure

```
dbsnap/
├── db_cli.py          # Main CLI application
├── db_manager.py      # Database operations
├── snapshot_manager.py # Snapshot management
├── utils.py           # Utility functions
├── requirements.txt   # Python dependencies
├── .snapshots/        # Snapshot storage directory
└── README.md          # This file
```

## How It Works

1. **Snapshots**: Stored as SQL dump files in `.snapshots/<database>/` directory
2. **Metadata**: Each snapshot includes metadata (tag, timestamp, size)
3. **Restoration**: Automatically disables foreign key checks during import
4. **Safety**: Confirms destructive operations before execution

## Contributing

Feel free to submit issues and enhancement requests! Thanks!
