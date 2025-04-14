"""
Этот скрипт предназначен для запуска на вашем локальном компьютере,
чтобы получить строку сессии Telegram.

Инструкция:
1. Установите библиотеку Telethon: pip install telethon
2. Вставьте ваши API_ID и API_HASH из my.telegram.org
3. Запустите скрипт: python get_session_local.py
4. Скопируйте полученную строку сессии и вставьте ее в файл session_string.txt в Replit
"""

from telethon.sync import TelegramClient
from telethon.sessions import StringSession

# ======= ИЗМЕНИТЬ ЭТИ ЗНАЧЕНИЯ! =======
# Вставьте сюда ваш API_ID (целое число)
API_ID = 11111111  # Замените на ваш API_ID

# Вставьте сюда ваш API_HASH (строка)
API_HASH = 'aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa'  # Замените на ваш API_HASH

# Ваш номер телефона (с кодом страны)
PHONE_NUMBER = '+79301240739'  # Если нужно, замените на ваш номер
# ======================================

# Функция для получения строки сессии
def get_session_string():
    # Создаем клиент
    with TelegramClient(StringSession(), API_ID, API_HASH) as client:
        # Подключаемся и проходим авторизацию
        print(f"Подключение к Telegram для номера {PHONE_NUMBER}...")
        client.start(phone=PHONE_NUMBER)
        
        # Получаем информацию о себе
        me = client.get_me()
        print(f"Успешно авторизован как: {me.first_name} (@{me.username if me.username else 'нет юзернейма'})")
        
        # Получаем строку сессии
        session_string = client.session.save()
        print("\n" + "=" * 50)
        print("СТРОКА СЕССИИ (скопируйте ее и вставьте в файл session_string.txt в Replit):")
        print(session_string)
        print("=" * 50 + "\n")
        print("ВНИМАНИЕ: Не передавайте эту строку никому, она дает полный доступ к вашему аккаунту!")
        
        return session_string

if __name__ == "__main__":
    # Проверяем, что API_ID и API_HASH изменены
    if API_ID == 11111111 or API_HASH == 'aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa':
        print("ОШИБКА: Вы не изменили API_ID и/или API_HASH в скрипте!")
        print("Получите их на сайте https://my.telegram.org/, раздел 'API development tools'")
        print("и вставьте в скрипт.")
    else:
        # Получаем строку сессии
        get_session_string()