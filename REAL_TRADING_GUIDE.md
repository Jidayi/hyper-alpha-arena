# 🚀 Hyperliquid Real Trading Setup Guide

## ⚠️ **CRITICAL WARNINGS**

1. **START WITH TESTNET** - Always test with fake money first!
2. **START SMALL** - Use $50-200 maximum for first real trades
3. **PRIVATE KEY SECURITY** - Your private key = full control of funds
4. **NO GUARANTEES** - You can lose money! Trade at your own risk
5. **PAPER TRADING FIRST** - Test strategies for days/weeks before going live

---

## 📋 **Prerequisites**

- [ ] Hyperliquid account with funds (USDC)
- [ ] MetaMask or compatible wallet
- [ ] Private key from your wallet
- [ ] Basic understanding of crypto trading
- [ ] Risk capital only (money you can afford to lose)

---

## 🔧 **Step 1: Run Setup Script**

```bash
cd /home/user/hyper-alpha-arena
./setup_real_trading.sh
```

This will:
- Install required dependencies (`eth-account`, `web3`)
- Run database migration (add trading mode fields)
- Create `.env` configuration file
- Update `.gitignore` for security

---

## 🔑 **Step 2: Get Your Hyperliquid Private Key**

### **From MetaMask:**

1. Open MetaMask
2. Click three dots menu (⋮)
3. Select "Account Details"
4. Click "Export Private Key"
5. Enter MetaMask password
6. Copy private key (starts with `0x...`)

### **Security Notes:**

⚠️ **NEVER share your private key with anyone!**
⚠️ **Anyone with your private key can steal ALL your funds!**
⚠️ **Don't paste it in public channels, Discord, etc.**

---

## ⚙️ **Step 3: Configure Environment**

Edit the `.env` file in the project root:

```bash
nano .env
# or
vim .env
```

### **Configuration:**

```env
# Your wallet's private key
HYPERLIQUID_PRIVATE_KEY=0x1234567890abcdef...  # ← PASTE YOUR KEY HERE

# Start with testnet (fake money)
HYPERLIQUID_TESTNET=true  # ← Keep TRUE for testing!

# Trading mode
TRADING_MODE=paper  # ← Start with 'paper', change to 'real' later

# Safety limits
MAX_POSITION_SIZE_PERCENT=0.20  # Max 20% per trade
DAILY_TRADE_LIMIT=50            # Max 50 trades/day
DAILY_LOSS_LIMIT=100            # Stop if lose $100/day
```

---

## 💰 **Step 4: Fund Your Account**

### **For Testnet (Recommended First):**

Hyperliquid testnet gives you free test USDC automatically!

1. Go to https://app.hyperliquid-testnet.xyz/
2. Connect your wallet
3. You'll receive test USDC (free)

### **For Mainnet (Real Money):**

1. Go to https://app.hyperliquid.xyz/
2. Click "Bridge" or "Deposit"
3. Transfer USDC from Arbitrum network
4. **Start with $50-200 maximum!**

---

## 🎯 **Step 5: Configure Trader in UI**

### **Start the app:**

```bash
./start_arena.sh
```

### **In Browser (http://localhost:8802):**

1. **Go to "AI Trader Management"**

2. **Create/Edit Trader:**
   ```
   Trader Name: GPT Testnet Trader
   Model: gpt-3.5-turbo (cheaper for testing)
   Base URL: https://api.openai.com/v1
   API Key: sk-...  (your OpenAI key)

   Trading Mode: Real  ← Enable real trading
   Use Testnet: Yes    ← Start with testnet!

   Private Key: 0x...  ← Your Hyperliquid key
   ```

3. **Set Strategy:**
   ```
   Trigger Mode: Interval
   Interval: 1800 seconds (30 minutes)

   Daily Trade Limit: 10
   Daily Loss Limit: $50

   ☑ Strategy Enabled
   ☑ Auto Trading Enabled
   ```

---

## 🧪 **Step 6: Test on Testnet**

### **Testing Checklist:**

- [ ] Testnet mode enabled (`HYPERLIQUID_TESTNET=true`)
- [ ] Trading mode set to `real`
- [ ] Trader configured with testnet private key
- [ ] Small position sizes (test with $10-50 equivalent)
- [ ] Monitor System Logs page for activity
- [ ] Verify orders appear on Hyperliquid testnet UI
- [ ] Check positions are created correctly
- [ ] Test for 24-48 hours

### **What to Watch:**

1. **System Logs** - See AI decisions and order execution
2. **Hyperliquid Testnet UI** - Verify orders actually placed
3. **Positions** - Confirm they match dashboard
4. **Balance Changes** - Ensure accurate tracking

### **Common Issues:**

**"No valid private key"**
- Check `.env` file has correct key
- Key should start with `0x`
- Restart app after editing `.env`

**"Failed to place order"**
- Check testnet is funded (free test USDC)
- Verify wallet address matches Hyperliquid account
- Check Hyperliquid API status

---

## 🚨 **Step 7: Switch to Mainnet (Real Money)**

⚠️ **ONLY after successful testnet trading for 48+ hours!**

### **Pre-Flight Checklist:**

- [ ] Tested on testnet for 48+ hours
- [ ] No critical errors in logs
- [ ] Strategy is profitable (or acceptable)
- [ ] Understand the risks
- [ ] Using money you can afford to lose
- [ ] Safety limits configured

### **Configuration Changes:**

```bash
# Edit .env file
nano .env
```

```env
# Switch to mainnet
HYPERLIQUID_TESTNET=false  # ← FALSE for real money!

# Keep trading mode as real
TRADING_MODE=real

# LOWER the limits for safety!
DAILY_TRADE_LIMIT=10       # ← Start conservative
DAILY_LOSS_LIMIT=50        # ← Small loss limit
```

### **Start Small:**

1. Fund mainnet wallet with **$50-200 only**
2. Set position size to 10-20% max
3. Monitor closely for first day
4. Gradually increase if profitable

---

## 📊 **Monitoring Your Trading**

### **Dashboard Metrics:**

- **Current Cash** - Available USDC balance
- **Positions** - Open perpetual futures positions
- **P&L** - Profit/Loss tracking
- **Orders** - Pending and filled orders

### **System Logs:**

Watch for:
```
✅ AI decision: BUY BTC at $95,000
✅ Safety checks passed
✅ Real order executed: order_id_123
✅ Position opened: 0.01 BTC
```

### **Hyperliquid UI:**

Cross-reference with https://app.hyperliquid.xyz/
- Positions should match
- Balance should match
- Order history visible

---

## 🛑 **Emergency: Stop Trading**

### **Method 1: Stop App**
```bash
./start_arena.sh stop
```

### **Method 2: Disable Auto-Trading**
- Go to "AI Trader Management"
- Toggle "Auto Trading" OFF

### **Method 3: Close All Positions**
- Go to Hyperliquid UI
- Manually close all positions
- Withdraw funds to safety

---

## 💰 **Cost Breakdown**

### **Per Trade Costs:**

**Trading Fees (Hyperliquid):**
- Maker: 0.00% (FREE!)
- Taker: 0.025%

**AI API Costs:**
- GPT-3.5-turbo: ~$0.002 per decision
- GPT-4: ~$0.03 per decision

**Funding Rates:**
- Perpetual futures: ~0.01% every 8 hours
- Daily: ~$3 per $10,000 position

### **Example Daily Cost:**

```
Capital: $500
Trades: 10 per day
AI Model: GPT-3.5-turbo

Trading fees: $500 × 10 × 0.025% = $1.25
AI costs: 10 × $0.002 = $0.02
Funding (if holding): ~$0.15

Total: ~$1.42/day (~$42/month)
```

---

## ⚙️ **Safety Features Built-In**

### **Automatic Limits:**

1. **Position Size Limit** - Max 30% of capital per trade
2. **Daily Trade Limit** - Stops after X trades
3. **Daily Loss Limit** - Stops if losing $X in a day
4. **Real-time Checks** - Before every order

### **How to Adjust:**

Edit your trader settings in UI:
```
Daily Trade Limit: 20
Daily Loss Limit: $100
Max Position Size: 20%
```

---

## 🐛 **Troubleshooting**

### **"Private key invalid"**
```bash
# Check .env format
cat .env | grep HYPERLIQUID_PRIVATE_KEY

# Should be:
HYPERLIQUID_PRIVATE_KEY=0xYOURKEYHERE

# No spaces, no quotes (unless part of key)
```

### **"Order execution failed"**
- Check Hyperliquid balance (need USDC)
- Verify network (testnet vs mainnet)
- Check Hyperliquid API status
- Review system logs for specific error

### **"Balance not updating"**
- Restart app to resync
- Check Hyperliquid UI for true balance
- Database may be out of sync

### **"Too many trades"**
- Hit daily limit (safety feature)
- Increase limit or wait until tomorrow (resets at midnight UTC)

---

## 📈 **Best Practices**

### **Risk Management:**

1. **Start tiny** - $50-100 for first week
2. **Never risk more than 2-5%** per trade
3. **Set stop losses** (daily loss limit)
4. **Close positions daily** to avoid funding fees
5. **Monitor constantly** first few days

### **Strategy Tips:**

1. **Longer intervals** - Start with 30+ min between trades
2. **Use GPT-3.5** - Cheaper, almost as good
3. **Test on testnet** - Minimum 1 week
4. **Paper trade first** - Verify strategy works
5. **Track performance** - Keep spreadsheet of results

### **Security:**

1. **Never commit `.env`** to git
2. **Use separate wallet** for trading (not your main wallet)
3. **Limit funding** - Only what you need
4. **Regular backups** - Database and configs
5. **Monitor activity** - Daily checks

---

## ✅ **Quick Start Checklist**

### **Phase 1: Testnet Testing**

- [ ] Run `./setup_real_trading.sh`
- [ ] Add private key to `.env`
- [ ] Set `HYPERLIQUID_TESTNET=true`
- [ ] Set `TRADING_MODE=real`
- [ ] Get testnet USDC (free)
- [ ] Configure trader in UI
- [ ] Enable auto-trading
- [ ] Monitor for 48+ hours
- [ ] Verify orders on Hyperliquid testnet

### **Phase 2: Mainnet (Real Money)**

- [ ] Testnet successful for 48+ hours
- [ ] Understand all risks
- [ ] Fund mainnet with $50-200 only
- [ ] Set `HYPERLIQUID_TESTNET=false`
- [ ] Lower safety limits
- [ ] Enable real trading
- [ ] Monitor continuously first day
- [ ] Gradually increase capital if profitable

---

## 📞 **Support & Resources**

### **Documentation:**

- Hyperliquid Docs: https://hyperliquid.gitbook.io/
- CCXT Docs: https://docs.ccxt.com/
- This Project: README.md

### **Community:**

- Hyperliquid Discord: https://discord.gg/hyperliquid
- GitHub Issues: Report bugs/problems

### **Emergency:**

If something goes wrong:
1. Stop the app immediately
2. Go to Hyperliquid UI
3. Close all positions manually
4. Withdraw funds to safety
5. Debug before restarting

---

## ⚖️ **Disclaimer**

**THIS SOFTWARE IS PROVIDED "AS IS" WITHOUT WARRANTY OF ANY KIND.**

- Trading crypto is risky - you can lose money
- This is experimental software - bugs may exist
- No guarantees of profit - past performance ≠ future results
- You are responsible for your own trades
- The developers are not liable for any losses
- Use at your own risk!

**TRADE RESPONSIBLY. START SMALL. TEST THOROUGHLY.**

---

*Good luck and trade safely! 🚀*
