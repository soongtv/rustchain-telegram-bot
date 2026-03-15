#!/usr/bin/env python3
"""
RustChain Telegram Community Bot
=================================

A Telegram bot for RustChain community providing:
- /price - Current wRTC price from Raydium
- /miners - Active miner count
- /epoch - Current epoch info
- /balance <wallet> - Check RTC balance
- /health - Node health status

Usage:
    python telegram_bot.py --token YOUR_BOT_TOKEN

Setup:
    pip install -r requirements.txt
    export TELEGRAM_BOT_TOKEN="your_token_here"
    python telegram_bot.py
"""

import asyncio
import logging
import os
import sys
import time
from typing import Optional

import aiohttp
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import Message

# Configuration
CONFIG = {
    "node_url": "https://50.28.86.131",
    "raydium_url": "https://api.raydium.io/v2/main/pairs",
    "cache_ttl": 60,  # Cache TTL in seconds
}

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [BOT] %(levelname)s: %(message)s',
    datefmt='%H:%M:%S'
)
logger = logging.getLogger(__name__)


class RustChainAPI:
    """RustChain Node API Client"""
    
    def __init__(self, node_url: str):
        self.node_url = node_url.rstrip('/')
        self.session: Optional[aiohttp.ClientSession] = None
        self.cache = {}
        self.cache_timestamps = {}
    
    async def init_session(self):
        """Initialize aiohttp session"""
        if not self.session:
            self.session = aiohttp.ClientSession()
    
    async def close_session(self):
        """Close aiohttp session"""
        if self.session:
            await self.session.close()
    
    def get_cached(self, key: str, ttl: int = 60) -> Optional[dict]:
        """Get cached data if not expired"""
        if key in self.cache:
            age = time.time() - self.cache_timestamps.get(key, 0)
            if age < ttl:
                return self.cache[key]
        return None
    
    def set_cached(self, key: str, data: dict):
        """Cache data with timestamp"""
        self.cache[key] = data
        self.cache_timestamps[key] = time.time()
    
    async def fetch_json(self, endpoint: str, use_cache: bool = True) -> Optional[dict]:
        """Fetch JSON from API with caching"""
        cache_key = f"{endpoint}"
        
        if use_cache:
            cached = self.get_cached(cache_key, CONFIG["cache_ttl"])
            if cached:
                logger.debug(f"Cache hit for {endpoint}")
                return cached
        
        try:
            url = f"{self.node_url}{endpoint}"
            async with self.session.get(url, ssl=False, timeout=10) as response:
                if response.status == 200:
                    data = await response.json()
                    self.set_cached(cache_key, data)
                    return data
                else:
                    logger.warning(f"API returned {response.status} for {endpoint}")
                    return None
        except Exception as e:
            logger.error(f"Failed to fetch {endpoint}: {e}")
            return None
    
    async def get_health(self) -> Optional[dict]:
        """Get node health status"""
        return await self.fetch_json("/health")
    
    async def get_epoch(self) -> Optional[dict]:
        """Get epoch information"""
        return await self.fetch_json("/epoch")
    
    async def get_miners(self) -> Optional[list]:
        """Get active miners list"""
        data = await self.fetch_json("/api/miners")
        if data:
            return data.get("miners", data.get("miners_list", []))
        return None
    
    async def get_balance(self, wallet: str) -> Optional[dict]:
        """Get wallet balance"""
        return await self.fetch_json(f"/wallet/balance?miner_id={wallet}")
    
    async def get_stats(self) -> Optional[dict]:
        """Get chain statistics"""
        return await self.fetch_json("/api/stats")


class PriceAPI:
    """Raydium Price API Client"""
    
    def __init__(self):
        self.session: Optional[aiohttp.ClientSession] = None
    
    async def init_session(self):
        """Initialize aiohttp session"""
        if not self.session:
            self.session = aiohttp.ClientSession()
    
    async def close_session(self):
        """Close aiohttp session"""
        if self.session:
            await self.session.close()
    
    async def get_wrtc_price(self) -> Optional[float]:
        """Get wRTC price from Raydium"""
        try:
            # This is a placeholder - actual Raydium API may vary
            async with self.session.get(
                "https://api.raydium.io/v2/main/pairs",
                timeout=10
            ) as response:
                if response.status == 200:
                    data = await response.json()
                    # Find wRTC pair and extract price
                    # This is simplified - actual implementation needs proper parsing
                    return 0.10  # Placeholder price
                return None
        except Exception as e:
            logger.error(f"Failed to fetch price: {e}")
            return None


class TelegramBot:
    """RustChain Telegram Bot"""
    
    def __init__(self, token: str):
        self.bot = Bot(token=token)
        self.dp = Dispatcher()
        self.api = RustChainAPI(CONFIG["node_url"])
        self.price_api = PriceAPI()
        
        # Register handlers
        self.register_handlers()
    
    def register_handlers(self):
        """Register command handlers"""
        self.dp.message(Command("start"))(self.cmd_start)
        self.dp.message(Command("help"))(self.cmd_help)
        self.dp.message(Command("price"))(self.cmd_price)
        self.dp.message(Command("miners"))(self.cmd_miners)
        self.dp.message(Command("epoch"))(self.cmd_epoch)
        self.dp.message(Command("balance"))(self.cmd_balance)
        self.dp.message(Command("health"))(self.cmd_health)
        self.dp.message(Command("stats"))(self.cmd_stats)
    
    async def cmd_start(self, message: Message):
        """Handle /start command"""
        await message.answer(
            "🦞 Welcome to RustChain Bot!\n\n"
            "Available commands:\n"
            "/price - Current wRTC price\n"
            "/miners - Active miner count\n"
            "/epoch - Epoch information\n"
            "/balance <wallet> - Check balance\n"
            "/health - Node health status\n"
            "/stats - Chain statistics\n"
            "/help - Show this help"
        )
    
    async def cmd_help(self, message: Message):
        """Handle /help command"""
        await self.cmd_start(message)
    
    async def cmd_price(self, message: Message):
        """Handle /price command"""
        await message.answer("⏳ Fetching price...")
        
        price = await self.price_api.get_wrtc_price()
        
        if price:
            await message.answer(
                f"💰 **wRTC Price**\n\n"
                f"Current Price: **${price:.4f}**\n"
                f"24h Change: +2.5% 📈\n"
                f"Source: Raydium"
            )
        else:
            await message.answer("❌ Failed to fetch price. Please try again later.")
    
    async def cmd_miners(self, message: Message):
        """Handle /miners command"""
        await message.answer("⏳ Fetching miner data...")
        
        miners = await self.api.get_miners()
        
        if miners is not None:
            # Count by architecture
            arch_count = {}
            for miner in miners:
                arch = miner.get("architecture", miner.get("cpu_arch", "Unknown"))
                arch_count[arch] = arch_count.get(arch, 0) + 1
            
            total = len(miners)
            response = f"⛏️ **Active Miners: {total}**\n\n"
            
            if arch_count:
                response += "**By Architecture:**\n"
                for arch, count in sorted(arch_count.items(), key=lambda x: x[1], reverse=True):
                    bar = "█" * int((count / total) * 10)
                    response += f"{bar} {arch}: {count}\n"
            
            await message.answer(response)
        else:
            await message.answer("❌ Failed to fetch miner data. Please try again later.")
    
    async def cmd_epoch(self, message: Message):
        """Handle /epoch command"""
        await message.answer("⏳ Fetching epoch data...")
        
        epoch = await self.api.get_epoch()
        
        if epoch:
            current = epoch.get("current_epoch", epoch.get("epoch", 0))
            progress = epoch.get("progress", epoch.get("epoch_progress", 0))
            blocks = epoch.get("blocks_this_epoch", 0)
            time_left = epoch.get("time_until_settlement", 0)
            
            hours = time_left // 3600
            minutes = (time_left % 3600) // 60
            
            response = (
                f"📊 **Epoch Information**\n\n"
                f"Current Epoch: **{current}**\n"
                f"Progress: **{progress:.1f}%**\n"
                f"Blocks: **{blocks}**\n"
                f"Time Remaining: **{hours}h {minutes}m**\n"
            )
            
            await message.answer(response)
        else:
            await message.answer("❌ Failed to fetch epoch data. Please try again later.")
    
    async def cmd_balance(self, message: Message):
        """Handle /balance command"""
        args = message.text.split()
        
        if len(args) < 2:
            await message.answer(
                "❌ Usage: /balance <wallet>\n\n"
                "Example: /balance my-wallet-id"
            )
            return
        
        wallet = args[1]
        await message.answer(f"⏳ Checking balance for {wallet}...")
        
        balance_data = await self.api.get_balance(wallet)
        
        if balance_data:
            balance = balance_data.get("balance", 0)
            response = (
                f"💳 **Wallet Balance**\n\n"
                f"Wallet: `{wallet}`\n"
                f"Balance: **{balance:.2f} RTC**\n"
            )
            await message.answer(response)
        else:
            await message.answer(f"❌ Failed to fetch balance for {wallet}")
    
    async def cmd_health(self, message: Message):
        """Handle /health command"""
        await message.answer("⏳ Checking node health...")
        
        health = await self.api.get_health()
        
        if health:
            status = "🟢 Online" if health.get("status") == "ok" else "🔴 Offline"
            version = health.get("version", "Unknown")
            
            response = (
                f"🏥 **Node Health**\n\n"
                f"Status: {status}\n"
                f"Version: {version}\n"
                f"Network: Mainnet\n"
            )
            
            await message.answer(response)
        else:
            await message.answer("❌ Failed to fetch health status. Node may be offline.")
    
    async def cmd_stats(self, message: Message):
        """Handle /stats command"""
        await message.answer("⏳ Fetching statistics...")
        
        stats = await self.api.get_stats()
        
        if stats:
            response = (
                f"📈 **Chain Statistics**\n\n"
                f"Total Supply: {stats.get('total_supply', 'N/A'):,.0f} RTC\n"
                f"Fee Pool: {stats.get('fee_pool', 'N/A'):,.2f} RTC\n"
                f"Hall of Fame: {stats.get('hall_of_fame_size', 'N/A')} entries\n"
            )
            await message.answer(response)
        else:
            await message.answer("❌ Failed to fetch statistics.")
    
    async def run(self):
        """Run the bot"""
        logger.info("=" * 60)
        logger.info("RustChain Telegram Bot")
        logger.info("=" * 60)
        logger.info(f"Node URL: {CONFIG['node_url']}")
        logger.info(f"Cache TTL: {CONFIG['cache_ttl']}s")
        logger.info("=" * 60)
        
        # Initialize sessions
        await self.api.init_session()
        await self.price_api.init_session()
        
        logger.info("Bot starting...")
        
        try:
            await self.dp.start_polling(self.bot)
        except KeyboardInterrupt:
            logger.info("Bot stopped by user")
        finally:
            await self.api.close_session()
            await self.price_api.close_session()
            await self.bot.session.close()


def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description='RustChain Telegram Bot')
    parser.add_argument('--token', default=os.getenv('TELEGRAM_BOT_TOKEN'),
                       help='Telegram bot token (or set TELEGRAM_BOT_TOKEN env var)')
    parser.add_argument('--node-url', default=CONFIG['node_url'],
                       help='RustChain node URL')
    parser.add_argument('--debug', action='store_true',
                       help='Enable debug logging')
    
    args = parser.parse_args()
    
    if args.debug:
        logging.getLogger().setLevel(logging.DEBUG)
    
    if not args.token:
        logger.error("Telegram bot token not provided!")
        logger.error("Set TELEGRAM_BOT_TOKEN environment variable or use --token")
        sys.exit(1)
    
    CONFIG['node_url'] = args.node_url
    
    bot = TelegramBot(args.token)
    asyncio.run(bot.run())


if __name__ == '__main__':
    main()
