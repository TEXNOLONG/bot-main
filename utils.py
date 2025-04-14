import json
import os
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Union

import telethon
from telethon.tl.types import User, UserProfilePhoto
from config import CONVERSATIONS_DIR


def get_conversation_path(chat_id: int) -> Path:
    """Get the path to the conversation file for a specific chat ID."""
    return CONVERSATIONS_DIR / f"conversation_{chat_id}.json"


def load_conversation(chat_id: int) -> List[Dict[str, str]]:
    """Load the conversation history for a specific chat ID."""
    conversation_path = get_conversation_path(chat_id)
    if not conversation_path.exists():
        return []
    
    try:
        with open(conversation_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except json.JSONDecodeError:
        # If the file is corrupted, return an empty conversation
        return []


def save_conversation(chat_id: int, conversation: List[Dict[str, str]]) -> None:
    """Save the conversation history for a specific chat ID."""
    conversation_path = get_conversation_path(chat_id)
    with open(conversation_path, "w", encoding="utf-8") as f:
        json.dump(conversation, f, ensure_ascii=False, indent=2)


def add_message_to_conversation(
    chat_id: int, role: str, content: str
) -> List[Dict[str, str]]:
    """Add a message to the conversation history and return the updated conversation."""
    conversation = load_conversation(chat_id)
    conversation.append({"role": role, "content": content})
    save_conversation(chat_id, conversation)
    return conversation


def truncate_conversation(conversation: List[Dict[str, str]], max_tokens: int = 4000) -> List[Dict[str, str]]:
    """Truncate a conversation to stay under the token limit."""
    # Simple approximation: 1 token ≈ 4 characters
    total_chars = sum(len(msg["content"]) for msg in conversation)
    
    # If under limit, return as is
    if total_chars <= max_tokens * 4:
        return conversation
    
    # Keep system messages and truncate from the oldest user/assistant messages
    system_messages = [msg for msg in conversation if msg["role"] == "system"]
    other_messages = [msg for msg in conversation if msg["role"] != "system"]
    
    truncated_conversation = system_messages.copy()
    
    # Add messages from newest to oldest until we approach the limit
    # Always keep at least the most recent 3 messages if possible
    remaining_chars = max_tokens * 4 - sum(len(msg["content"]) for msg in system_messages)
    
    # Always include the latest few messages
    min_messages_to_keep = min(3, len(other_messages))
    guaranteed_messages = other_messages[-min_messages_to_keep:]
    optional_messages = other_messages[:-min_messages_to_keep]
    
    # Calculate chars for guaranteed messages
    guaranteed_chars = sum(len(msg["content"]) for msg in guaranteed_messages)
    
    # Add optional messages from newest to oldest
    for msg in reversed(optional_messages):
        msg_chars = len(msg["content"])
        if remaining_chars - guaranteed_chars - msg_chars > 0:
            truncated_conversation.append(msg)
            remaining_chars -= msg_chars
        else:
            break
    
    # Add guaranteed messages
    truncated_conversation.extend(guaranteed_messages)
    
    # Sort by original order
    # This is a simplification - in a real implementation you might want to 
    # maintain conversation order more precisely
    return sorted(truncated_conversation, 
                 key=lambda x: 0 if x["role"] == "system" else conversation.index(x))


async def get_user_info(user: User) -> Dict[str, Union[str, int]]:
    """Extract user information from a Telethon User object."""
    return {
        "id": user.id,
        "first_name": user.first_name,
        "last_name": user.last_name if user.last_name else "",
        "username": user.username if user.username else "",
        "phone": user.phone if hasattr(user, "phone") and user.phone else "",
        "is_bot": user.bot if hasattr(user, "bot") else False,
        "is_verified": user.verified if hasattr(user, "verified") else False,
        "is_restricted": user.restricted if hasattr(user, "restricted") else False,
        "is_premium": user.premium if hasattr(user, "premium") else False,
        "lang_code": user.lang_code if hasattr(user, "lang_code") and user.lang_code else "",
        "date_created": format_timestamp(user.date) if hasattr(user, "date") and user.date else "Unknown",
        "account_age": calculate_account_age(user.date) if hasattr(user, "date") and user.date else "Unknown"
    }


async def get_avatar_info(client: telethon.TelegramClient, user_id: int) -> Dict[str, Union[str, int]]:
    """Get information about a user's avatar."""
    try:
        photos = await client.get_profile_photos(user_id)
        if not photos:
            return {"status": "No avatar found"}
        
        latest_photo = photos[0]
        return {
            "status": "Avatar found",
            "photo_count": len(photos),
            "id": latest_photo.id,
            "date_uploaded": format_timestamp(latest_photo.date),
            "width": latest_photo.sizes[-1].w,
            "height": latest_photo.sizes[-1].h,
            "file_size": latest_photo.sizes[-1].size,
            "has_video": latest_photo.video_sizes is not None
        }
    except Exception as e:
        return {"status": f"Error retrieving avatar: {str(e)}"}


def format_timestamp(timestamp) -> str:
    """Format a timestamp into a readable date string."""
    if hasattr(timestamp, 'strftime'):
        return timestamp.strftime("%Y-%m-%d %H:%M:%S")
    return str(timestamp)


def calculate_account_age(date) -> str:
    """Calculate the age of an account from its creation date."""
    if not date:
        return "Unknown"
    
    now = datetime.now()
    delta = now - date
    
    years = delta.days // 365
    months = (delta.days % 365) // 30
    days = (delta.days % 365) % 30
    
    if years > 0:
        return f"{years} years, {months} months, {days} days"
    elif months > 0:
        return f"{months} months, {days} days"
    else:
        return f"{days} days"
