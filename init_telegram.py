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
    print("Инициализация сессии Telegram...")
    
    # Создаём клиент
    client = TelegramClient(StringSession(), API_ID, API_HASH)
    
    # Подключаемся и проходим авторизацию
    await client.start(phone=PHONE_NUMBER)
    print("Успешно подключились к Telegram!")
    
    # Получаем и сохраняем строку сессии
    session_string = client.session.save()
    with open(SESSION_FILE, "w") as f:
        f.write(session_string)
    print(f"Сессия сохранена в файл {SESSION_FILE}")
    
    # Получаем информацию о текущем пользователе
    me = await client.get_me()
    print(f"Вход выполнен как: {me.first_name} (@{me.username if me.username else 'no username'})")
    
    # Отключаемся
    await client.disconnect()
    print("Отключено от Telegram. Теперь можно запустить бота.")

if __name__ == "__main__":
    # Проверяем наличие API ключей
    if not API_ID or not API_HASH:
        print("Ошибка: API_ID и API_HASH должны быть установлены в переменных окружения!")
        sys.exit(1)
    
    # Запускаем инициализацию
    asyncio.run(init_telegram())