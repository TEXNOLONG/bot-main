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

class CodeInputFromFile:
    """Класс для получения кода из файла"""
    def __init__(self, file_path="auth_code.txt"):
        self.file_path = file_path

    def __call__(self):
        # Ожидаем появления файла с кодом
        print(f"Ожидание файла с кодом: {self.file_path}")
        print(f"Пожалуйста, создайте файл {self.file_path} с кодом.")
        
        # Проверяем наличие файла
        while not os.path.exists(self.file_path):
            print(".", end="", flush=True)
            asyncio.sleep(1)
        
        # Читаем код из файла
        with open(self.file_path, "r") as f:
            code = f.read().strip()
        
        # Удаляем файл после прочтения
        try:
            os.remove(self.file_path)
        except:
            pass
        
        return code

async def generate_session():
    """Генерация и сохранение сессии Telegram."""
    print(f"Инициализация сессии Telegram для номера {PHONE_NUMBER}")
    
    # Создаём клиент
    client = TelegramClient(StringSession(), API_ID, API_HASH)
    
    try:
        # Настраиваем считывание кода из файла
        code_callback = CodeInputFromFile()
        
        # Подключаемся с использованием кода из файла
        await client.connect()
        print("Подключено к серверам Telegram!")
        
        # Запрашиваем код подтверждения
        print(f"Отправка запроса кода на номер {PHONE_NUMBER}...")
        await client.send_code_request(PHONE_NUMBER)
        
        print("Telegram отправил код подтверждения на ваш номер.")
        print("Создайте файл auth_code.txt и введите в него код из Telegram.")
        print("После создания файла с кодом, скрипт продолжит выполнение автоматически.")
        
        # Ждем создания файла и считываем код
        code = code_callback()
        print(f"Получен код: {code}")
        
        # Входим с кодом
        print("Выполняем вход с полученным кодом...")
        await client.sign_in(PHONE_NUMBER, code)
        
        # Сохраняем строку сессии
        session_string = client.session.save()
        with open(SESSION_FILE, "w") as f:
            f.write(session_string)
        print(f"Сессия успешно сохранена в файл {SESSION_FILE}")
        
        # Получаем информацию о текущем пользователе
        me = await client.get_me()
        print(f"Вход выполнен как: {me.first_name} (@{me.username if me.username else 'no username'})")
        
        # Отключаемся
        await client.disconnect()
        print("Отключено от Telegram. Теперь можно запустить бота.")
        
    except Exception as e:
        print(f"Произошла ошибка: {str(e)}")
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
    
    # Запускаем генерацию сессии
    asyncio.run(generate_session())