#!/usr/bin/env python3
import asyncio
import logging
import os
import sys
from pathlib import Path

from telethon import TelegramClient
from telethon.sessions import StringSession

from config import API_ID, API_HASH, PHONE_NUMBER

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Файл для хранения строки сессии
SESSION_FILE = Path("session_string.txt")

async def init_telegram():
    """Инициализация и сохранение сессии Telegram."""
    print(f"Инициализация аутентификации Telegram для номера {PHONE_NUMBER}")
    
    # Проверяем, существует ли уже сессия
    if SESSION_FILE.exists():
        with open(SESSION_FILE, "r") as f:
            session_string = f.read().strip()
            if session_string:
                print(f"Найдена существующая сессия в файле {SESSION_FILE}!")
                choice = input("Хотите использовать существующую сессию? (да/нет): ").lower()
                if choice == "да":
                    print("Использование существующей сессии.")
                    client = TelegramClient(StringSession(session_string), API_ID, API_HASH)
                    await client.connect()
                    if await client.is_user_authorized():
                        me = await client.get_me()
                        print(f"Сессия действительна! Вход выполнен как: {me.first_name} (@{me.username if me.username else 'no username'})")
                        await client.disconnect()
                        return
                    else:
                        print("Сессия недействительна, начинаем новую аутентификацию.")
    
    # Создаём новый клиент
    client = TelegramClient(StringSession(), API_ID, API_HASH)
    
    try:
        # Подключаемся
        await client.connect()
        print("Подключено к серверам Telegram!")
        
        # Проверяем, авторизованы ли мы уже
        if await client.is_user_authorized():
            print("Уже авторизован!")
        else:
            print(f"Отправка кода подтверждения на номер {PHONE_NUMBER}...")
            # Отправляем код
            await client.send_code_request(PHONE_NUMBER)
            
            # Запрашиваем код у пользователя
            code = input("Введите полученный код из Telegram: ")
            
            # Пробуем войти с кодом
            print("Вход с кодом...")
            await client.sign_in(PHONE_NUMBER, code)
            print("Успешно авторизован!")
        
        # Получаем информацию о аккаунте
        me = await client.get_me()
        print(f"Вход выполнен как: {me.first_name} (@{me.username if me.username else 'no username'})")
        
        # Сохраняем сессию
        session_string = client.session.save()
        with open(SESSION_FILE, "w") as f:
            f.write(session_string)
        print(f"Сессия сохранена в файл {SESSION_FILE}")
        
        # Отключаемся
        await client.disconnect()
        print("Отключено от Telegram. Теперь можно запустить бота.")
        
    except Exception as e:
        print(f"Произошла ошибка: {str(e)}")
        # Проверка соединения с клиентом
        try:
            if client:
                await client.disconnect()
        except:
            pass
        sys.exit(1)

if __name__ == "__main__":
    # Проверяем наличие API ключей
    if not API_ID or not API_HASH:
        print("Ошибка: API_ID и API_HASH должны быть установлены в переменных окружения!")
        sys.exit(1)
    
    # Запускаем инициализацию
    asyncio.run(init_telegram())