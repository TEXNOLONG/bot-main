import os
from pathlib import Path

# API Keys
API_ID = int(os.getenv("TELEGRAM_API_ID", "0"))
API_HASH = os.getenv("TELEGRAM_API_HASH", "")
PHONE_NUMBER = os.getenv("PHONE_NUMBER", "+79301240739")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")

# Configuration
SESSION_NAME = "userbot_session"
CONVERSATIONS_DIR = Path("conversations")
COMMANDS_PREFIX = "/"

# Command list with descriptions
COMMANDS = {
    "gpt": "Chat with GPT AI, conversation history is preserved",
    "prognoz": "Get weather forecast or other predictions",
    "info": "Get information about a user",
    "avatar": "Get information about a user's avatar",
    "otlega": "Check how old a user's account is",
    "perevod": "Translate text between languages (e.g. /perevod en ru Hello)",
    "prezintacia": "Create a presentation similar to gamma style",
    "kaneki": "Start a countdown from 1000, subtracting 7 each time",
    "help": "Display all available commands"
}

# Create conversations directory if it doesn't exist
CONVERSATIONS_DIR.mkdir(exist_ok=True)
