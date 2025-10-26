#!/bin/bash
# Setup script for Jira Scraper

echo "=========================================="
echo "Apache Jira Scraper - Setup"
echo "=========================================="

# Check Python version
echo "Checking Python version..."
python_version=$(python3 --version 2>&1 | grep -oP '\d+\.\d+')
required_version="3.8"

if [ "$(printf '%s\n' "$required_version" "$python_version" | sort -V | head -n1)" != "$required_version" ]; then
    echo "❌ Error: Python 3.8+ is required. Found: $python_version"
    exit 1
fi
echo "✓ Python version OK: $(python3 --version)"

# Check pip
echo "Checking pip..."
if ! command -v pip3 &> /dev/null; then
    echo "❌ Error: pip3 not found"
    exit 1
fi
echo "✓ pip3 found"

# Install dependencies
echo ""
echo "Installing dependencies..."
pip3 install -r requirements.txt

if [ $? -eq 0 ]; then
    echo "✓ Dependencies installed successfully"
else
    echo "❌ Error installing dependencies"
    exit 1
fi

# Create directories
echo ""
echo "Creating directories..."
python3 -c "import config" 2>/dev/null
echo "✓ Directories created"

# Test API connectivity
echo ""
echo "Testing Apache Jira API connectivity..."
response=$(curl -s -o /dev/null -w "%{http_code}" "https://issues.apache.org/jira/rest/api/2/serverInfo")

if [ "$response" -eq 200 ]; then
    echo "✓ API connectivity OK"
else
    echo "⚠ Warning: Could not connect to Jira API (HTTP $response)"
fi

echo ""
echo "=========================================="
echo "Setup complete! You can now run:"
echo "  python3 main.py"
echo "=========================================="

