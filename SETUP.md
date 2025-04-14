# Инструкция по настройке Telegram UserBot

## 1. Получите API ключи для Telegram

1. Перейдите на сайт https://my.telegram.org/
2. Войдите в свой аккаунт Telegram
3. Перейдите в раздел "API development tools"
4. Создайте новое приложение (заполните все поля)
5. Вы получите `api_id` и `api_hash`. Сохраните эти значения.

## 2. Настройте API ключи в переменных окружения

В Replit добавьте следующие секреты в разделе "Secrets":

```
TELEGRAM_API_ID = <ваш api_id из шага 1>
TELEGRAM_API_HASH = <ваш api_hash из шага 1>
PHONE_NUMBER = <ваш номер телефона, например +79301240739>
OPENAI_API_KEY = <ваш ключ API OpenAI>
```

## 3. Получите строку сессии Telegram

Поскольку в Replit нет возможности интерактивного ввода в консоль, вам нужно получить строку сессии на другом устройстве:

### Вариант 1: Использование Python на вашем компьютере

1. Установите необходимые библиотеки: `pip install telethon`
2. Создайте файл `session.py` со следующим кодом:

```python
from telethon.sync import TelegramClient
from telethon.sessions import StringSession

# Замените на ваши данные из шага 1
api_id = YOUR_API_ID
api_hash = "YOUR_API_HASH"

with TelegramClient(StringSession(), api_id, api_hash) as client:
    print("Пожалуйста, войдите в свой аккаунт Telegram")
    client.start()
    print("\n\nВот ваша строка сессии:\n")
    print(client.session.save())
    print("\nПожалуйста, сохраните её в безопасном месте и никому не показывайте!\n")
```

3. Запустите скрипт: `python session.py`
4. Следуйте инструкциям для входа в аккаунт Telegram
5. Скопируйте полученную строку сессии

### Вариант 2: Использование Telegram Bot Creator (если у вас нет доступа к Python)

1. Найдите бот @BotFather в Telegram
2. Отправьте ему команду `/newbot`
3. Следуйте инструкциям для создания нового бота
4. После создания бота вы получите токен. Сохраните его.
5. Используйте этот токен вместо строки сессии, изменив код для работы с ботом вместо аккаунта пользователя.

## 4. Вставьте строку сессии в файл `session_string.txt`

1. Откройте файл `session_string.txt` в Replit
2. Удалите весь текст и вставьте вашу строку сессии, полученную в шаге 3
3. Сохраните файл

## 5. Запустите бота

```
python run_bot.py
```

Теперь ваш Telegram UserBot должен быть запущен и готов к использованию!