#!/usr/bin/env python3
import asyncio
import logging
import os
import sys
from pathlib import Path

from telethon import TelegramClient
from telethon.sessions import StringSession

from config import API_ID, API_HASH
from handlers import setup_handlers

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Файл для хранения строки сессии
SESSION_FILE = Path("session_string.txt")

async def run_bot():
    """Запуск бота с сохраненной строкой сессии."""
    # Проверяем наличие файла сессии
    if not SESSION_FILE.exists():
        print(f"Ошибка: Файл сессии {SESSION_FILE} не найден!")
        print("Пожалуйста, создайте файл session_string.txt и вставьте в него строку сессии Telegram.")
        sys.exit(1)
    
    # Читаем строку сессии
    with open(SESSION_FILE, "r") as f:
        lines = f.readlines()
    
    # Ищем строку, которая не начинается с # (комментарий)
    session_string = ""
    for line in lines:
        line = line.strip()
        if line and not line.startswith("#"):
            session_string = line
            break
    
    # Проверяем, не пустая ли строка сессии
    if not session_string:
        print(f"Ошибка: В файле {SESSION_FILE} нет действительной строки сессии!")
        print("Пожалуйста, выполните настройку сессии с помощью команды:")
        print("python setup_session.py")
        sys.exit(1)
    
    print("Запуск Telegram userbot...")
    
    # Создаем клиент с сохраненной сессией
    client = TelegramClient(StringSession(session_string), API_ID, API_HASH)
    
    try:
        # Подключаемся
        await client.connect()
        
        # Проверяем авторизацию
        if not await client.is_user_authorized():
            print("Ошибка: Сессия недействительна! Требуется новая строка сессии.")
            print("Пожалуйста, получите новую строку сессии и обновите файл session_string.txt.")
            await client.disconnect()
            sys.exit(1)
        
        # Получаем информацию о пользователе
        me = await client.get_me()
        print(f"Userbot запущен для: {me.first_name} (@{me.username if me.username else 'no username'})")
        
        # Устанавливаем обработчики команд
        print("Настройка обработчиков команд...")
        await setup_handlers(client)
        
        print("\nUserbot успешно запущен! Доступные команды:")
        print("  /gpt - Чат с GPT AI, история сохраняется")
        print("  /prognoz - Получить прогноз погоды или предсказание")
        print("  /info - Получить информацию о пользователе")
        print("  /avatar - Получить информацию об аватаре пользователя")
        print("  /otlega - Узнать возраст аккаунта пользователя")
        print("  /perevod - Перевести текст между языками")
        print("  /prezintacia - Создать презентацию в стиле gamma")
        print("  /kaneki - Отсчет от 1000 с шагом 7")
        print("  /help - Отобразить все доступные команды")
        print("\nНажмите Ctrl+C для остановки бота.")
        
        # Держим бота запущенным
        await client.run_until_disconnected()
        
    except KeyboardInterrupt:
        print("\nОстановка бота...")
    except Exception as e:
        print(f"Произошла ошибка: {str(e)}")
    finally:
        if client and client.is_connected():
            await client.disconnect()
            print("Бот остановлен.")

if __name__ == "__main__":
    # Проверяем наличие API ключей
    if not API_ID or not API_HASH:
        print("Ошибка: API_ID и API_HASH должны быть установлены в переменных окружения!")
        sys.exit(1)
    
    # Запускаем бота
    asyncio.run(run_bot())