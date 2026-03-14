#!/bin/bash

# Quick setup script for the new memory system

echo "🚀 Sentri Memory System Upgrade"
echo "================================"
echo ""

# Check Python version
echo "Checking Python version..."
python3 --version || { echo "❌ Python 3 not found"; exit 1; }
echo "✓ Python OK"
echo ""

# Install dependencies
echo "Installing dependencies..."
echo "This will download ~90MB for the embedding model (one-time)"
read -p "Continue? (y/n) " -n 1 -r
echo ""

if [[ $REPLY =~ ^[Yy]$ ]]; then
    pip install sentence-transformers chromadb cryptography || {
        echo "❌ Installation failed"
        exit 1
    }
    echo "✓ Dependencies installed"
else
    echo "Skipping installation"
fi

echo ""

# Run tests
echo "Running tests..."
python3 test_memory_system.py || {
    echo "❌ Tests failed"
    exit 1
}

echo ""

# Offer to migrate
if [ -f "brain/memory.json" ]; then
    echo "Found existing memories"
    read -p "Migrate to new system? (y/n) " -n 1 -r
    echo ""
    
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        cd brain
        python3 migrate_to_embeddings.py || {
            echo "❌ Migration failed"
            exit 1
        }
        cd ..
        echo "✓ Migration complete"
    fi
fi

echo ""
echo "================================"
echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "1. Launch Sentri: python main.py"
echo "2. Try semantic queries like:"
echo "   - 'What do you remember about me?'"
echo "   - 'What are my preferences?'"
echo ""
echo "See UPGRADE_GUIDE.md for more info"
