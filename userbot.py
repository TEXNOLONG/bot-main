import asyncio
import logging
import os
import sys
from pathlib import Path

from telethon import TelegramClient, events
from telethon.sessions import StringSession

from config import API_ID, API_HASH, PHONE_NUMBER, SESSION_NAME
from handlers import setup_handlers

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Файл для хранения строки сессии
SESSION_FILE = Path("session_string.txt")


class UserBot:
    def __init__(self):
        """Initialize the userbot."""
        # Check if API credentials are set
        if not API_ID or not API_HASH:
            logger.error("API_ID and API_HASH must be set in environment variables!")
            sys.exit(1)
        
        # Проверяем наличие сохраненной строки сессии
        session_string = ""
        if SESSION_FILE.exists():
            try:
                with open(SESSION_FILE, "r") as f:
                    session_string = f.read().strip()
                logger.info("Loaded session string from file")
            except Exception as e:
                logger.error(f"Failed to load session string: {e}")
        
        # Create Telethon client с сохраненной сессией или новой
        if session_string:
            self.client = TelegramClient(StringSession(session_string), API_ID, API_HASH)
            logger.info("UserBot initialized with saved session")
        else:
            self.client = TelegramClient(StringSession(), API_ID, API_HASH)
            logger.info("UserBot initialized with new session")
    
    async def start(self):
        """Start the userbot and set up command handlers."""
        logger.info("Starting userbot...")
        
        # Connect to Telegram
        await self.client.start(phone=PHONE_NUMBER)
        logger.info("Connected to Telegram")
        
        # Сохраняем строку сессии после успешного входа
        session_string = self.client.session.save()
        try:
            with open(SESSION_FILE, "w") as f:
                f.write(session_string)
            logger.info("Saved session string to file")
        except Exception as e:
            logger.error(f"Failed to save session string: {e}")
        
        # Setup command handlers
        await setup_handlers(self.client)
        logger.info("Command handlers set up")
        
        # Print some account info
        me = await self.client.get_me()
        logger.info(f"Logged in as: {me.first_name} (@{me.username if me.username else 'no username'})")
        
        # Keep the client running
        await self.client.run_until_disconnected()
    
    async def stop(self):
        """Stop the userbot."""
        logger.info("Stopping userbot...")
        await self.client.disconnect()
        logger.info("Userbot stopped")


async def main():
    """Main function to start the userbot."""
    userbot = UserBot()
    try:
        await userbot.start()
    except KeyboardInterrupt:
        logger.info("Received keyboard interrupt")
        await userbot.stop()
    except Exception as e:
        logger.error(f"Error in userbot: {e}")
        await userbot.stop()
