"""
NuroSync - AI-Powered Career Development Bot
Main entry point
"""
import os
import asyncio
import logging
from pathlib import Path
import discord
from discord.ext import commands
from dotenv import load_dotenv

# Setup logging
import os
# Create logs directory if it doesn't exist
log_dir = 'logs'
if not os.path.exists(log_dir):
    os.makedirs(log_dir)

# Then continue with your existing imports and setup
# ... rest of your bot.py code ...
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/nurosync.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Create required directories
for folder in ["logs", "data"]:
    Path(folder).mkdir(exist_ok=True)

# Load environment
load_dotenv()

class NuroSync(commands.Bot):
    """Main bot class"""
    
    def __init__(self):
        intents = discord.Intents.default()
        intents.message_content = True
        intents.members = True
        
        super().__init__(
            command_prefix="!",
            intents=intents,
            help_command=None
        )
        # Cogs to load
        self.initial_cogs = [
            'cogs.profile_cog',
            'cogs.scenario_cog',
            'cogs.development_cog',
            'cogs.chat_cog',
        ]
        
    async def setup_hook(self):
        
        try:
            from database.database import init_db
            init_db()
            logger.info("✅ Database initialized successfully")
        except Exception as e:
            logger.error(f"❌ Database initialization failed: {e}")

        """Setup hook to load cogs and sync commands"""
        for cog in self.initial_cogs:
            try:
                await self.load_extension(cog)
                logger.info(f"✅ Loaded cog: {cog}")
            except Exception as e:
                logger.error(f"❌ Failed to load cog {cog}: {e}")
        
        # Sync slash commands
        try:
            synced = await self.tree.sync()
            logger.info(f"🔄 Synced {len(synced)} slash commands")
        except Exception as e:
            logger.error(f"❌ Failed to sync commands: {e}")
    
    async def on_ready(self):
        """Called when bot is ready"""
        logger.info("=" * 50)
        logger.info(f"✅ NuroSync is ready! Logged in as {self.user}")
        logger.info(f"🆔 Bot ID: {self.user.id}")
        logger.info(f"🏰 Servers: {len(self.guilds)}")
        logger.info("=" * 50)
        
        # Set status
        await self.change_presence(
            activity=discord.Activity(
                type=discord.ActivityType.watching,
                name="careers evolve with AI"
            )
        )
        
        # Print available commands
        commands_list = [cmd.name for cmd in self.tree.get_commands()]
        logger.info(f"Available commands: {', '.join(commands_list)}")
    
    async def on_guild_join(self, guild):
        """When bot joins a new server"""
        logger.info(f"Joined new server: {guild.name} ({guild.id})")
        
        # Try to send welcome message
        try:
            if guild.system_channel and guild.system_channel.permissions_for(guild.me).send_messages:
                embed = discord.Embed(
                    title="🤖 Hello! I'm NuroSync",
                    description="I help professionals prepare for the future of work with AI.",
                    color=discord.Color.blue()
                )
                embed.add_field(
                    name="Get Started",
                    value="Use `/upload` to analyze your profile\nUse `/start_scenario` for practice challenges",
                    inline=False
                )
                await guild.system_channel.send(embed=embed)
        except Exception as e:
            logger.error(f"Failed to send welcome message: {e}")

async def main():
    """Main async entry point"""
    token = os.getenv('DISCORD_BOT_TOKEN')
    
    if not token:
        logger.error("❌ No DISCORD_BOT_TOKEN found in .env")
        print("\nPlease add your Discord bot token to the .env file:")
        print("DISCORD_BOT_TOKEN=your_token_here")
        return
    
    bot = NuroSync()
    
    try:
        logger.info("🚀 Starting NuroSync...")
        await bot.start(token)
    except KeyboardInterrupt:
        logger.info("Shutting down...")
        await bot.close()
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        await bot.close()

if __name__ == "__main__":
    asyncio.run(main())