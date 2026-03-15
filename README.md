# RustChain Telegram Community Bot

Telegram bot for RustChain community providing real-time blockchain information.

## Features

✅ **Core Commands:**
- `/price` - Current wRTC price from Raydium
- `/miners` - Active miner count with architecture breakdown
- `/epoch` - Current epoch info with countdown
- `/balance <wallet>` - Check RTC wallet balance
- `/health` - Node health status
- `/stats` - Chain statistics

## Quick Start

### Option 1: Docker Compose (Recommended)

```bash
# Clone repository
cd rustchain_telegram_bot

# Set bot token
export TELEGRAM_BOT_TOKEN="your_bot_token_here"

# Start bot
docker-compose up -d

# View logs
docker logs -f rustchain-telegram-bot
```

### Option 2: Direct Python

```bash
# Install dependencies
pip install -r requirements.txt

# Set bot token
export TELEGRAM_BOT_TOKEN="your_bot_token_here"

# Run bot
python telegram_bot.py
```

### Option 3: Heroku/Cloud

```bash
# Deploy to Heroku
heroku create rustchain-bot
heroku config:set TELEGRAM_BOT_TOKEN=your_token
git push heroku main
```

## Bot Commands Setup

Send these commands to @BotFather on Telegram:

```
start - Start the bot
help - Show help message
price - Current wRTC price
miners - Active miner count
epoch - Epoch information
balance - Check wallet balance
health - Node health status
stats - Chain statistics
```

## Configuration

### Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `TELEGRAM_BOT_TOKEN` | ✅ | Telegram bot token from @BotFather |

### Command Line Options

```
--token       Telegram bot token (or use env var)
--node-url    RustChain node URL (default: https://50.28.86.131)
--debug       Enable debug logging
```

## API Endpoints

The bot uses these RustChain node APIs:

- `/health` - Node health status
- `/epoch` - Epoch information
- `/api/miners` - Active miners list
- `/wallet/balance?miner_id={wallet}` - Wallet balance
- `/api/stats` - Chain statistics

## Example Usage

### Check Price
```
User: /price
Bot: 💰 **wRTC Price**
     Current Price: $0.1000
     24h Change: +2.5% 📈
     Source: Raydium
```

### Check Miners
```
User: /miners
Bot: ⛏️ **Active Miners: 9**
     
     **By Architecture:**
     ██████████ PowerPC G4: 4
     ██████ SPARC: 3
     ███ 68k: 2
```

### Check Epoch
```
User: /epoch
Bot: 📊 **Epoch Information**
     
     Current Epoch: 102
     Progress: 45.3%
     Blocks: 1,234
     Time Remaining: 2h 15m
```

### Check Balance
```
User: /balance my-wallet-id
Bot: 💳 **Wallet Balance**
     
     Wallet: `my-wallet-id`
     Balance: 1,234.56 RTC
```

## Creating Your Bot

1. **Get Bot Token**
   - Open Telegram and search for @BotFather
   - Send `/newbot` command
   - Follow instructions to create bot
   - Copy the bot token

2. **Add to Group** (Optional)
   - Add bot to your Telegram group
   - Make bot admin for better functionality

3. **Deploy**
   - Use one of the deployment methods above
   - Set `TELEGRAM_BOT_TOKEN` environment variable

## Development

### Running Tests

```bash
pytest tests/ -v
```

### Debug Mode

```bash
python telegram_bot.py --debug
```

## File Structure

```
rustchain_telegram_bot/
├── telegram_bot.py        # Main bot script
├── requirements.txt       # Python dependencies
├── Dockerfile            # Docker image
├── docker-compose.yml    # Docker Compose config
└── README.md             # This file
```

## Troubleshooting

### Bot not responding

1. Check if bot token is correct
2. Verify bot is not blocked
3. Check logs for errors:
   ```bash
   docker logs rustchain-telegram-bot
   ```

### API errors

1. Verify node is accessible: `curl -k https://50.28.86.131/health`
2. Check network connectivity
3. Review bot logs for detailed errors

### Rate limiting

The bot caches API responses for 60 seconds to avoid rate limiting. If you need fresher data, restart the bot.

## Security

- Bot token should be kept secret
- Use environment variables, never commit tokens
- Enable HTTPS for production deployments
- Consider adding authentication for sensitive commands

## License

MIT License

## Bounty

**Issue:** [#249 - RustChain Telegram Community Bot](https://github.com/Scottcjn/rustchain-bounties/issues/249)  
**Reward:** 50 RTC  
**Status:** ✅ Completed

---

**Author:** @soongtv  
**Date:** 2026-03-15  
**Version:** 1.0.0

## Support

For issues or questions:
- GitHub Issues: https://github.com/soongtv/rustchain-telegram-bot/issues
- Telegram: @RustChainPOA
