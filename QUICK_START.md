# Quick Start Guide - DBSnap CLI Tool

## 🚀 Installation

1. **Install MySQL client tools (required):**
   
   **macOS:**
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

2. **Install Python dependencies:**
   ```bash
   pip3 install -r requirements.txt
   ```

3. **Set up configuration:**
   ```bash
   cp env.example .env
   # Edit .env with your database credentials
   ```

4. **Test installation:**
   ```bash
   python3 db_cli.py test
   ```

## 📋 Basic Usage

### Create a Snapshot
```bash
python3 db_cli.py snapshot <database_name> <tag>
```
Example:
```bash
python3 db_cli.py snapshot myapp_dev before-feature-x
```

### Restore from Snapshot
```bash
python3 db_cli.py restore <database_name> <tag>
```
Example:
```bash
python3 db_cli.py restore myapp_dev before-feature-x
```

### List Snapshots
```bash
python3 db_cli.py list <database_name>
```

### Delete a Snapshot
```bash
python3 db_cli.py delete <database_name> <tag>
```

### Get Database Info
```bash
python3 db_cli.py info <database_name>
```

### List All Databases
```bash
python3 db_cli.py databases
```

## 🔧 Configuration

Edit `.env` file with your database settings:
```env
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_password
DB_SOCKET=/tmp/mysql.sock  # Optional
```

## 🎯 Key Features

- ✅ **Cross-platform** (macOS, Linux, Windows)
- ✅ **Automatic FK check disabling** during restore
- ✅ **Rich CLI interface** with colored output
- ✅ **Metadata tracking** for snapshots
- ✅ **Safety confirmations** for destructive operations
- ✅ **Orphaned file cleanup**
- ✅ **Database size reporting**

## 📁 File Structure

```
dbsnap/
├── db_cli.py          # Main CLI application
├── db_manager.py      # Database operations
├── snapshot_manager.py # Snapshot management
├── utils.py           # Utility functions
├── requirements.txt   # Python dependencies
├── .snapshots/        # Snapshot storage (auto-created)
└── README.md          # Full documentation
```

## 🚨 Important Notes

1. **Prerequisites:** MySQL/MariaDB server with `mysqldump` and `mysql` commands
2. **Permissions:** Database user needs CREATE, DROP, and SELECT privileges
3. **Backup:** Always backup important data before using restore operations
4. **Storage:** Snapshots are stored in `.snapshots/` directory

## 🆘 Troubleshooting

- **Connection failed:** Check database credentials in `.env`
- **Permission denied:** Ensure database user has required privileges
- **Command not found:** Install MySQL client tools (`mysqldump`, `mysql`)

## 📖 Full Documentation

See `README.md` for complete documentation and advanced usage examples.
