#!/bin/bash
# Setup script for Hyperliquid real trading

echo "======================================"
echo "Hyper Alpha Arena - Real Trading Setup"
echo "======================================"
echo ""

cd "$(dirname "$0")/backend"

# Check if virtual environment exists
if [ ! -d ".venv" ]; then
    echo "❌ Virtual environment not found. Please run ./start_arena.sh first"
    exit 1
fi

echo "Step 1: Installing additional dependencies..."
.venv/bin/pip install eth-account web3 --quiet

echo "✅ Dependencies installed"
echo ""

echo "Step 2: Running database migration..."
.venv/bin/python migrations/add_hyperliquid_fields.py

echo ""
echo "Step 3: Creating environment file..."

if [ ! -f "../.env" ]; then
    cat > ../.env << 'EOF'
# Hyperliquid Trading Configuration
#
# IMPORTANT: Keep this file secure! Never commit to git!
# Add .env to .gitignore

# Your Hyperliquid private key (0x...)
# Get this from your MetaMask or wallet
HYPERLIQUID_PRIVATE_KEY=your-private-key-here

# Use testnet for testing (recommended!)
# true = testnet (fake money), false = mainnet (real money)
HYPERLIQUID_TESTNET=true

# Trading mode: 'paper' or 'real'
# Start with 'paper' to test, then switch to 'real'
TRADING_MODE=paper

# Safety limits
MAX_POSITION_SIZE_PERCENT=0.20  # Max 20% of capital per trade
DAILY_TRADE_LIMIT=50  # Max 50 trades per day
DAILY_LOSS_LIMIT=100  # Stop if lose $100 in a day

EOF
    echo "✅ Created .env file"
    echo "⚠️  EDIT .env and add your Hyperliquid private key!"
else
    echo "ℹ️  .env file already exists, skipping..."
fi

echo ""
echo "Step 4: Updating .gitignore..."
if ! grep -q ".env" ../.gitignore 2>/dev/null; then
    echo ".env" >> ../.gitignore
    echo "✅ Added .env to .gitignore"
else
    echo "✅ .env already in .gitignore"
fi

echo ""
echo "======================================"
echo "✅ Setup Complete!"
echo "======================================"
echo ""
echo "Next steps:"
echo "1. Edit .env file and add your Hyperliquid private key"
echo "2. Start with HYPERLIQUID_TESTNET=true (testnet)"
echo "3. Set TRADING_MODE=real to enable real trading"
echo "4. Configure your trader in the web UI"
echo ""
echo "📖 See REAL_TRADING_GUIDE.md for detailed instructions"
echo ""
