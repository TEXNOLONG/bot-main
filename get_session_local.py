
"""
Этот скрипт предназначен для запуска на вашем локальном компьютере,
чтобы получить строку сессии Telegram.

Инструкция:
1. Установите библиотеку Telethon: pip install telethon
2. Вставьте ваши API_ID и API_HASH из my.telegram.org
3. Запустите скрипт: python get_session_local.py
4. Введите только код подтверждения из Telegram
"""

from telethon.sync import TelegramClient
from telethon.sessions import StringSession

# ======= ИЗМЕНИТЬ ЭТИ ЗНАЧЕНИЯ! =======
# Вставьте сюда ваш API_ID (целое число)
API_ID = 11111111  # Замените на ваш API_ID

# Вставьте сюда ваш API_HASH (строка)
API_HASH = 'aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa'  # Замените на ваш API_HASH

# Ваш номер телефона (с кодом страны)
PHONE_NUMBER = '+79301240739'

# Ваш пароль двухфакторной аутентификации (если есть)
PASSWORD = 'your_2fa_password_here'  # Замените на ваш пароль

# Создаем файл password.txt если его нет
if not Path('password.txt').exists():
    with open('password.txt', 'w') as f:
        f.write('your_password_here')  # Замените на ваш пароль
# ======================================

# Функция для получения строки сессии
def get_session_string():
    # Создаем клиент
    with TelegramClient(StringSession(), API_ID, API_HASH) as client:
        # Подключаемся и проходим авторизацию
        print(f"Подключение к Telegram для номера {PHONE_NUMBER}...")
        
        try:
            # Читаем пароль из файла
            with open('password.txt', 'r') as f:
                password = f.read().strip()
            
            client.start(phone=lambda: PHONE_NUMBER, password=lambda: password)
            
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
        except Exception as e:
            print(f"Произошла ошибка: {str(e)}")
            return None

if __name__ == "__main__":
    # Проверяем, что API_ID и API_HASH изменены
    if API_ID == 11111111 or API_HASH == 'aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa':
        print("ОШИБКА: Вы не изменили API_ID и/или API_HASH в скрипте!")
        print("Получите их на сайте https://my.telegram.org/, раздел 'API development tools'")
        print("и вставьте в скрипт.")
    else:
        # Получаем строку сессии
        get_session_string()
