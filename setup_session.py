#!/usr/bin/env python3
"""
Этот скрипт позволяет настроить строку сессии для Telegram UserBot.
При запуске в локальной среде он запрашивает код подтверждения интерактивно.
При запуске в Replit (или другой среде без интерактивного ввода), он проверяет файл auth_code.txt.
"""
import asyncio
import logging
import os
import sys
import time
from pathlib import Path

from telethon import TelegramClient, errors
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
# Файл для кода подтверждения
AUTH_CODE_FILE = Path("auth_code.txt")
# Файл для пароля (для двухфакторной аутентификации)
PASSWORD_FILE = Path("password.txt")

# Функция для получения кода из файла или stdin
def get_code():
    if AUTH_CODE_FILE.exists():
        # Если файл существует, читаем код из него
        with open(AUTH_CODE_FILE, "r") as f:
            code = f.read().strip()
        # Удаляем файл после чтения
        AUTH_CODE_FILE.unlink()
        print(f"Получен код из файла: {code}")
        return code
    else:
        # Пробуем получить код через стандартный ввод
        try:
            code = input("Введите код из Telegram: ")
            return code
        except EOFError:
            print("\nНе удалось получить код через стандартный ввод")
            print("Создайте файл auth_code.txt с кодом подтверждения из Telegram")
            print("Ожидаю создания файла...")
            # Ждем появления файла
            while not AUTH_CODE_FILE.exists():
                time.sleep(1)
                print(".", end="", flush=True)
            # Читаем код из файла
            with open(AUTH_CODE_FILE, "r") as f:
                code = f.read().strip()
            # Удаляем файл после чтения
            AUTH_CODE_FILE.unlink()
            print(f"\nПолучен код из файла: {code}")
            return code

async def setup_session():
    """Настройка и сохранение сессии Telegram."""
    print(f"Настройка сессии Telegram для номера {PHONE_NUMBER}")
    
    # Создаём клиент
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
            
            print("Telegram отправил код подтверждения на ваш номер.")
            print("Для продолжения нужно ввести код.")
            print("Вы можете:\n1. Ввести код прямо здесь в консоли")
            print("2. Или создать файл auth_code.txt и записать туда код")
            
            # Получаем код
            code = get_code()
            
            # Пробуем войти с кодом
            print("Вход с кодом...")
            try:
                await client.sign_in(PHONE_NUMBER, code)
                print("Успешная авторизация!")
            except errors.SessionPasswordNeededError:
                print("Требуется пароль (двухфакторная аутентификация)")
                
                # Сначала проверяем файл с паролем
                if PASSWORD_FILE.exists():
                    with open(PASSWORD_FILE, "r") as f:
                        password = f.read().strip()
                    # Удаляем файл после чтения
                    PASSWORD_FILE.unlink()
                    print("Получен пароль из файла")
                else:
                    # Если файла нет, пробуем запросить пароль через консоль
                    try:
                        import getpass
                        password = getpass.getpass("Введите ваш пароль от Telegram: ")
                    except (EOFError, ImportError):
                        print("\nНе удалось получить пароль через стандартный ввод")
                        print("Создайте файл password.txt и запишите туда ваш пароль от Telegram")
                        print("Ожидаю создания файла...")
                        
                        # Ждем появления файла
                        while not PASSWORD_FILE.exists():
                            time.sleep(1)
                            print(".", end="", flush=True)
                        
                        # Читаем пароль из файла
                        with open(PASSWORD_FILE, "r") as f:
                            password = f.read().strip()
                        # Удаляем файл после чтения
                        PASSWORD_FILE.unlink()
                        print("\nПолучен пароль из файла")
                
                # Входим с паролем
                print("Вход с паролем...")
                await client.sign_in(password=password)
                print("Успешная авторизация!")
        
        # Получаем информацию о пользователе
        me = await client.get_me()
        print(f"Вход выполнен как: {me.first_name} (@{me.username if me.username else 'no username'})")
        
        # Сохраняем строку сессии
        session_string = client.session.save()
        with open(SESSION_FILE, "w") as f:
            f.write(session_string)
        print(f"Строка сессии сохранена в файл {SESSION_FILE}")
        print("Теперь вы можете запустить userbot с помощью команды: python run_bot.py")
        
        # Отключаемся
        await client.disconnect()
        print("Отключено от Telegram.")
        
    except Exception as e:
        print(f"Произошла ошибка: {str(e)}")
        try:
            if client and client.is_connected():
                await client.disconnect()
        except:
            pass
        sys.exit(1)

if __name__ == "__main__":
    # Проверяем наличие API ключей
    if not API_ID or not API_HASH:
        print("Ошибка: API_ID и API_HASH должны быть установлены в переменных окружения!")
        sys.exit(1)
    
    # Запускаем настройку сессии
    asyncio.run(setup_session())