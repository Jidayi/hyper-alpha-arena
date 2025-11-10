# Hyper Alpha Arena - Custom Setup

## Installation Completed
- Date: November 1, 2025
- Platform: macOS (Darwin 24.6.0)
- Python: 3.11
- Node: 20-alpine

## Configuration
- Backend: FastAPI running on port 8802
- Frontend: React + Vite built and deployed
- Database: SQLite (local)
- Market Data: Hyperliquid via CCXT

## API Integration
- Deepseek API configured
- Base URL: https://api.deepseek.com
- Model: deepseek-chat

## Trading Setup
- Mode: Paper Trading (simulated)
- Real-time market data from Hyperliquid
- Supported coins: BTC, ETH, SOL, DOGE, XRP, BNB
- Initial capital: $10,000 (simulated)

## Running the Platform
```bash
# Start the platform
./start_arena.sh

# Access the UI
open http://localhost:8802

# View logs
tail -f arena.log

# Stop the platform
./start_arena.sh stop
```

## Next Steps
1. Add credits to Deepseek API account
2. Create AI traders in the UI
3. Configure trading strategies
4. Monitor performance
