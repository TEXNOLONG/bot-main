#!/usr/bin/env python3
import os
import sys

from telethon import TelegramClient
from telethon.sessions import StringSession

def generate_session():
    """Генерация и печать строки сессии Telegram."""
    # Получаем API_ID и API_HASH
    api_id = int(os.getenv("TELEGRAM_API_ID", "0"))
    api_hash = os.getenv("TELEGRAM_API_HASH", "")
    phone = os.getenv("PHONE_NUMBER", "+79301240739")
    
    # Проверка наличия ключей
    if not api_id or not api_hash:
        print("API_ID и API_HASH должны быть установлены в переменных окружения!")
        sys.exit(1)
    
    # Создаем клиент
    with TelegramClient(StringSession(), api_id, api_hash) as client:
        # Запрашиваем код и выполняем вход
        client.start(phone=phone)
        
        # Печатаем строку сессии
        print("\nВот ваша строка сессии, скопируйте её и сохраните в надежном месте:\n")
        print(client.session.save())
        print("\nЭта строка дает полный доступ к вашему Telegram аккаунту.")
        print("Можно сохранить её в файл session_string.txt для использования ботом.")

if __name__ == "__main__":
    generate_session()