# Telegram Userbot

A Python-based Telegram userbot with multiple commands including GPT integration, translation, and information retrieval.

## Features

- `/gpt` - Chat with GPT AI with conversation history preserved
- `/prognoz` - Get weather forecasts or other predictions
- `/info` - Get information about a user
- `/avatar` - Get information about a user's avatar
- `/otlega` - Check how old a user's account is
- `/perevod` - Translate text between languages (e.g. `/perevod en ru Hello`)
- `/prezintacia` - Create a presentation outline similar to "gamma" style
- `/kaneki` - Start a countdown from 1000, subtracting 7 each time
- `/help` - Display all available commands

## Setup

1. Set the following environment variables:
   - `TELEGRAM_API_ID` - Your Telegram API ID
   - `TELEGRAM_API_HASH` - Your Telegram API Hash
   - `PHONE_NUMBER` - Your phone number (defaults to +79301240739)
   - `OPENAI_API_KEY` - Your OpenAI API key for GPT functionality

2. Install the required dependencies:
   ```
   pip install telethon openai deep-translator
   ```

3. Run the userbot:
   ```
   python main.py
   ```

## Usage

After starting the userbot, you can use any of the commands listed above in your Telegram chats. Simply type the command and provide any required parameters.

## Notes

- This userbot uses your Telegram account, so be careful with usage.
- The first time you run the bot, you'll need to authenticate with a code sent to your Telegram.
- Conversation history with GPT is stored locally in the `conversations` directory.
