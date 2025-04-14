import json
import os
from typing import Dict, List, Optional

from openai import OpenAI
from config import OPENAI_API_KEY
from utils import truncate_conversation

# Initialize OpenAI client
client = OpenAI(api_key=OPENAI_API_KEY)

# the newest OpenAI model is "gpt-4o" which was released May 13, 2024.
# do not change this unless explicitly requested by the user
GPT_MODEL = "gpt-4o"


async def chat_with_gpt(
    messages: List[Dict[str, str]], 
    temperature: float = 0.7,
    max_tokens: int = 1000
) -> str:
    """
    Send a conversation to the GPT model and get a response.
    
    Args:
        messages: A list of message dictionaries with 'role' and 'content'
        temperature: Controls randomness. Higher values mean more creative responses
        max_tokens: Maximum length of the response
        
    Returns:
        The model's response text
    """
    if not OPENAI_API_KEY:
        return "Error: OpenAI API key is not set. Please set the OPENAI_API_KEY environment variable."
    
    try:
        # Truncate conversation if it's too long
        truncated_messages = truncate_conversation(messages)
        
        response = client.chat.completions.create(
            model=GPT_MODEL,
            messages=truncated_messages,
            temperature=temperature,
            max_tokens=max_tokens
        )
        
        return response.choices[0].message.content
    except Exception as e:
        return f"Error communicating with OpenAI: {str(e)}"


async def generate_weather_forecast(location: str) -> str:
    """Generate a weather forecast for the given location using GPT."""
    messages = [
        {"role": "system", "content": "You are a helpful weather forecaster. Generate a detailed and informative weather forecast for the location provided."},
        {"role": "user", "content": f"Please provide a weather forecast for {location}."}
    ]
    
    return await chat_with_gpt(messages)


async def generate_presentation(topic: str) -> str:
    """Generate a presentation outline in a format similar to 'gamma' style."""
    messages = [
        {"role": "system", "content": "You are a presentation generation assistant. Create a well-structured presentation outline on the given topic with 5-7 slides, including an intro and conclusion. Format each slide with a title, key points, and suggested visuals/examples. Make it engaging, informative, and visually oriented like those created with AI presentation tools."},
        {"role": "user", "content": f"Please generate a presentation on the topic: {topic}"}
    ]
    
    return await chat_with_gpt(messages, temperature=0.8, max_tokens=1500)
