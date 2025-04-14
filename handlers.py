import asyncio
import re
from typing import Dict, List, Optional, Union

from telethon import TelegramClient, events
from telethon.tl.types import User, MessageEntityMention
from deep_translator import GoogleTranslator

from config import COMMANDS, COMMANDS_PREFIX
from utils import (
    add_message_to_conversation,
    get_conversation_path,
    load_conversation,
    get_user_info,
    get_avatar_info,
)
from gpt_utils import chat_with_gpt, generate_weather_forecast, generate_presentation


async def setup_handlers(client: TelegramClient) -> None:
    """Set up all command handlers for the userbot."""
    
    @client.on(events.NewMessage(outgoing=True, pattern=f"\\{COMMANDS_PREFIX}help"))
    async def help_handler(event):
        """Handler for the help command - displays all available commands."""
        help_text = "**Available Commands:**\n\n"
        for cmd, desc in COMMANDS.items():
            help_text += f"**{COMMANDS_PREFIX}{cmd}** - {desc}\n"
        
        await event.edit(help_text)
        return
    
    @client.on(events.NewMessage(outgoing=True, pattern=f"\\{COMMANDS_PREFIX}gpt(?:\s+(.*))?"))
    async def gpt_handler(event):
        """Handler for the GPT command - interact with ChatGPT."""
        # Get chat ID for conversation tracking
        chat_id = event.chat_id
        
        # Check if there's a query in the command
        match = re.match(f"\\{COMMANDS_PREFIX}gpt(?:\s+(.*))?", event.text)
        query = match.group(1) if match and match.group(1) else None
        
        if not query:
            # If no query, provide instructions
            await event.edit("Please provide a message to send to GPT. Example: `/gpt Tell me about quantum physics`")
            return
        
        # Show "typing" indication
        await event.edit("Processing your request...")
        
        # Load conversation history
        conversation = load_conversation(chat_id)
        if not conversation:
            # Initialize with a system message if this is the first message
            conversation = [{"role": "system", "content": "You are a helpful assistant answering questions via a Telegram userbot."}]
        
        # Add the user's message to the conversation
        conversation = add_message_to_conversation(chat_id, "user", query)
        
        # Get response from GPT
        response = await chat_with_gpt(conversation)
        
        # Add the assistant's response to the conversation
        add_message_to_conversation(chat_id, "assistant", response)
        
        # Update the message with the response
        await event.edit(response)
    
    @client.on(events.NewMessage(outgoing=True, pattern=f"\\{COMMANDS_PREFIX}prognoz(?:\s+(.*))?"))
    async def prognoz_handler(event):
        """Handler for the prognoz command - get weather forecasts or predictions."""
        match = re.match(f"\\{COMMANDS_PREFIX}prognoz(?:\s+(.*))?", event.text)
        location = match.group(1) if match and match.group(1) else None
        
        if not location:
            await event.edit("Please specify a location. Example: `/prognoz Moscow`")
            return
        
        await event.edit(f"Getting forecast for {location}...")
        
        forecast = await generate_weather_forecast(location)
        await event.edit(forecast)
    
    @client.on(events.NewMessage(outgoing=True, pattern=f"\\{COMMANDS_PREFIX}info(?:\s+(.*))?"))
    async def info_handler(event):
        """Handler for the info command - get information about a user."""
        # Check if we're replying to a message
        replied_to = await event.get_reply_message()
        user = None
        
        if replied_to:
            # Get info about the user who sent the replied message
            user = await event.client.get_entity(replied_to.sender_id)
        else:
            # Try to extract a mentioned user
            match = re.match(f"\\{COMMANDS_PREFIX}info(?:\s+(.*))?", event.text)
            username = match.group(1) if match and match.group(1) else None
            
            if username:
                try:
                    # Try to interpret as a username
                    user = await event.client.get_entity(username.strip())
                except:
                    pass
            
            # If no user found, use entities to find mentions
            if not user and event.entities:
                for entity in event.entities:
                    if isinstance(entity, MessageEntityMention):
                        try:
                            username = event.text[entity.offset:entity.offset + entity.length]
                            user = await event.client.get_entity(username)
                            break
                        except:
                            pass
        
        if not user:
            await event.edit("Please reply to a message or mention a user to get information.")
            return
        
        # Get user information
        user_info = await get_user_info(user)
        
        # Format the information
        info_text = f"**User Information**\n\n"
        info_text += f"**ID:** `{user_info['id']}`\n"
        info_text += f"**First Name:** {user_info['first_name']}\n"
        
        if user_info['last_name']:
            info_text += f"**Last Name:** {user_info['last_name']}\n"
        
        if user_info['username']:
            info_text += f"**Username:** @{user_info['username']}\n"
        
        if user_info['phone']:
            info_text += f"**Phone:** {user_info['phone']}\n"
        
        info_text += f"**Bot:** {'Yes' if user_info['is_bot'] else 'No'}\n"
        info_text += f"**Verified:** {'Yes' if user_info['is_verified'] else 'No'}\n"
        info_text += f"**Restricted:** {'Yes' if user_info['is_restricted'] else 'No'}\n"
        info_text += f"**Premium:** {'Yes' if user_info['is_premium'] else 'No'}\n"
        
        if user_info['lang_code']:
            info_text += f"**Language Code:** {user_info['lang_code']}\n"
        
        info_text += f"**Account Created:** {user_info['date_created']}\n"
        info_text += f"**Account Age:** {user_info['account_age']}\n"
        
        await event.edit(info_text)
    
    @client.on(events.NewMessage(outgoing=True, pattern=f"\\{COMMANDS_PREFIX}avatar(?:\s+(.*))?"))
    async def avatar_handler(event):
        """Handler for the avatar command - get information about a user's avatar."""
        # Check if we're replying to a message
        replied_to = await event.get_reply_message()
        user_id = None
        
        if replied_to:
            # Get info about the user who sent the replied message
            user_id = replied_to.sender_id
        else:
            # Try to extract a mentioned user
            match = re.match(f"\\{COMMANDS_PREFIX}avatar(?:\s+(.*))?", event.text)
            username = match.group(1) if match and match.group(1) else None
            
            if username:
                try:
                    # Try to interpret as a username
                    user = await event.client.get_entity(username.strip())
                    user_id = user.id
                except:
                    pass
            
            # If no user found, use entities to find mentions
            if not user_id and event.entities:
                for entity in event.entities:
                    if isinstance(entity, MessageEntityMention):
                        try:
                            username = event.text[entity.offset:entity.offset + entity.length]
                            user = await event.client.get_entity(username)
                            user_id = user.id
                            break
                        except:
                            pass
        
        if not user_id:
            await event.edit("Please reply to a message or mention a user to get avatar information.")
            return
        
        await event.edit("Retrieving avatar information...")
        
        # Get avatar information
        avatar_info = await get_avatar_info(event.client, user_id)
        
        # Format the information
        info_text = f"**Avatar Information**\n\n"
        info_text += f"**Status:** {avatar_info['status']}\n"
        
        if avatar_info['status'] == "Avatar found":
            info_text += f"**Total Photos:** {avatar_info['photo_count']}\n"
            info_text += f"**Upload Date:** {avatar_info['date_uploaded']}\n"
            info_text += f"**Dimensions:** {avatar_info['width']}x{avatar_info['height']}\n"
            info_text += f"**File Size:** {avatar_info['file_size']} bytes\n"
            info_text += f"**Has Video:** {'Yes' if avatar_info['has_video'] else 'No'}\n"
        
        await event.edit(info_text)
    
    @client.on(events.NewMessage(outgoing=True, pattern=f"\\{COMMANDS_PREFIX}otlega(?:\s+(.*))?"))
    async def otlega_handler(event):
        """Handler for the otlega command - check how old a user's account is."""
        # Check if we're replying to a message
        replied_to = await event.get_reply_message()
        user = None
        
        if replied_to:
            # Get info about the user who sent the replied message
            user = await event.client.get_entity(replied_to.sender_id)
        else:
            # Try to extract a mentioned user
            match = re.match(f"\\{COMMANDS_PREFIX}otlega(?:\s+(.*))?", event.text)
            username = match.group(1) if match and match.group(1) else None
            
            if username:
                try:
                    # Try to interpret as a username
                    user = await event.client.get_entity(username.strip())
                except:
                    pass
            
            # If no user found, use entities to find mentions
            if not user and event.entities:
                for entity in event.entities:
                    if isinstance(entity, MessageEntityMention):
                        try:
                            username = event.text[entity.offset:entity.offset + entity.length]
                            user = await event.client.get_entity(username)
                            break
                        except:
                            pass
        
        if not user:
            await event.edit("Please reply to a message or mention a user to check account age.")
            return
        
        # Get user information
        user_info = await get_user_info(user)
        
        # Format the information
        info_text = f"**Account Age Information**\n\n"
        info_text += f"**User:** {user_info['first_name']}"
        if user_info['last_name']:
            info_text += f" {user_info['last_name']}"
        if user_info['username']:
            info_text += f" (@{user_info['username']})"
        info_text += f"\n**Account Created:** {user_info['date_created']}\n"
        info_text += f"**Account Age:** {user_info['account_age']}\n"
        
        await event.edit(info_text)
    
    @client.on(events.NewMessage(outgoing=True, pattern=f"\\{COMMANDS_PREFIX}perevod(?:\s+(.*))?"))
    async def perevod_handler(event):
        """Handler for the perevod command - translate text between languages."""
        match = re.match(f"\\{COMMANDS_PREFIX}perevod(?:\s+([a-z{{2}}]+)\s+([a-z{{2}}]+)\s+(.+))?", event.text, re.DOTALL)
        
        if not match or not match.group(3):
            # Check if replying to a message
            replied_to = await event.get_reply_message()
            if replied_to and match and match.group(1) and match.group(2):
                source_lang = match.group(1)
                target_lang = match.group(2)
                text = replied_to.text
            else:
                await event.edit("Please use format: `/perevod [source_lang] [target_lang] [text]`\nExample: `/perevod en ru Hello world`")
                return
        else:
            source_lang = match.group(1)
            target_lang = match.group(2)
            text = match.group(3)
        
        await event.edit(f"Translating from {source_lang} to {target_lang}...")
        
        try:
            # Using deep-translator's GoogleTranslator
            translator = GoogleTranslator(source=source_lang, target=target_lang)
            translation = translator.translate(text)
            
            result = f"**Original ({source_lang}):**\n{text}\n\n**Translation ({target_lang}):**\n{translation}"
            await event.edit(result)
        except Exception as e:
            await event.edit(f"Translation error: {str(e)}")
    
    @client.on(events.NewMessage(outgoing=True, pattern=f"\\{COMMANDS_PREFIX}prezintacia(?:\s+(.*))?"))
    async def prezintacia_handler(event):
        """Handler for the prezintacia command - create a presentation outline."""
        match = re.match(f"\\{COMMANDS_PREFIX}prezintacia(?:\s+(.*))?", event.text, re.DOTALL)
        topic = match.group(1) if match and match.group(1) else None
        
        if not topic:
            await event.edit("Please provide a topic for the presentation. Example: `/prezintacia Climate Change`")
            return
        
        await event.edit(f"Generating presentation outline for: {topic}...")
        
        presentation = await generate_presentation(topic)
        await event.edit(presentation)
    
    @client.on(events.NewMessage(outgoing=True, pattern=f"\\{COMMANDS_PREFIX}kaneki"))
    async def kaneki_handler(event):
        """Handler for the kaneki command - counts down from 1000, subtracting 7 each time."""
        await event.delete()  # Delete the command message
        
        current = 1000
        while current >= -1:
            next_val = current - 7
            message = f"{current} - 7 = {next_val}"
            msg = await event.client.send_message(event.chat_id, message)
            current = next_val
            
            # Add a small delay to avoid flooding
            await asyncio.sleep(1.5)
            
            if current < -1:
                break
