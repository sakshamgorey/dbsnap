#!/bin/bash

# DBSnap CLI Tool Installation Script

echo "🚀 Installing DBSnap CLI Tool..."

# Check if Python 3 is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is required but not installed."
    echo "Please install Python 3.7 or higher and try again."
    exit 1
fi

# Check Python version
python_version=$(python3 -c 'import sys; print(".".join(map(str, sys.version_info[:2])))')
required_version="3.7"

if [ "$(printf '%s\n' "$required_version" "$python_version" | sort -V | head -n1)" != "$required_version" ]; then
    echo "❌ Python 3.7 or higher is required. Current version: $python_version"
    exit 1
fi

echo "✅ Python $python_version found"

# Install dependencies
echo "📦 Installing Python dependencies..."
if ! python3 -m pip install -r requirements.txt; then
    echo "❌ Failed to install dependencies"
    exit 1
fi

# Make CLI script executable
chmod +x db_cli.py

# Create .snapshots directory
mkdir -p .snapshots

# Copy environment example
if [ ! -f .env ]; then
    cp env.example .env
    echo "📝 Created .env file from template"
    echo "   Please edit .env with your database credentials"
fi

echo ""
echo "✅ Installation completed successfully!"
echo ""
echo "📋 Next steps:"
echo "1. Edit .env file with your database credentials"
echo "2. Test the installation: python3 db_cli.py test"
echo "3. Run the example: python3 test_example.py"
echo ""
echo "📖 Usage examples:"
echo "   python3 db_cli.py snapshot mydb before-feature-x"
echo "   python3 db_cli.py restore mydb before-feature-x"
echo "   python3 db_cli.py list mydb"
echo ""
echo "🎉 Happy database snapshotting!"
