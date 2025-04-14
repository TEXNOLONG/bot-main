import asyncio
import logging
import os
import sys
import threading
import time
from pathlib import Path

from flask import Flask, render_template_string, request, redirect, url_for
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

# Создаем Flask приложение
app = Flask(__name__)

# Глобальные переменные для хранения состояния
auth_state = {
    "code_request_sent": False,
    "waiting_for_code": False,
    "client": None,
    "phone_code_hash": None,
    "error": None,
    "success": False,
    "logs": []
}

def add_log(message):
    """Добавляет сообщение в лог."""
    timestamp = time.strftime("%H:%M:%S")
    auth_state["logs"].append(f"[{timestamp}] {message}")
    print(f"[{timestamp}] {message}")

@app.route('/')
def index():
    """Главная страница для авторизации."""
    return render_template_string("""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Telegram Authentication</title>
        <meta http-equiv="refresh" content="5">
        <style>
            body { 
                font-family: Arial, sans-serif; 
                max-width: 800px; 
                margin: 0 auto; 
                padding: 20px;
                background-color: #f5f5f5;
            }
            .card {
                background-color: white;
                border-radius: 8px;
                padding: 20px;
                box-shadow: 0 2px 4px rgba(0,0,0,0.1);
                margin-bottom: 20px;
            }
            h1 { color: #333; }
            .form-group {
                margin-bottom: 15px;
            }
            .form-group label {
                display: block;
                margin-bottom: 5px;
                font-weight: bold;
            }
            .form-control {
                width: 100%;
                padding: 8px;
                border: 1px solid #ccc;
                border-radius: 4px;
                font-size: 16px;
                box-sizing: border-box;
            }
            .btn {
                padding: 10px 15px;
                background-color: #4CAF50;
                color: white;
                border: none;
                border-radius: 4px;
                cursor: pointer;
                font-size: 16px;
            }
            .btn:hover {
                background-color: #45a049;
            }
            .alert {
                padding: 10px;
                border-radius: 4px;
                margin-bottom: 20px;
            }
            .alert-danger {
                background-color: #f8d7da;
                border-color: #f5c6cb;
                color: #721c24;
            }
            .alert-success {
                background-color: #d4edda;
                border-color: #c3e6cb;
                color: #155724;
            }
            .logs {
                background-color: #222;
                color: #eee;
                padding: 10px;
                border-radius: 4px;
                font-family: monospace;
                max-height: 200px;
                overflow-y: auto;
            }
        </style>
    </head>
    <body>
        <div class="card">
            <h1>Telegram Authentication</h1>
            
            {% if auth_state.error %}
            <div class="alert alert-danger">
                {{ auth_state.error }}
            </div>
            {% endif %}
            
            {% if auth_state.success %}
            <div class="alert alert-success">
                Авторизация прошла успешно! Строка сессии сохранена в файл. 
                <a href="/">Перезагрузить страницу</a>
            </div>
            {% endif %}
            
            {% if auth_state.waiting_for_code %}
            <form action="/submit-code" method="post">
                <div class="form-group">
                    <label for="code">Введите код из Telegram:</label>
                    <input type="text" id="code" name="code" class="form-control" required>
                </div>
                <button type="submit" class="btn">Отправить код</button>
            </form>
            {% else %}
            <form action="/request-code" method="post">
                <button type="submit" class="btn" {% if auth_state.code_request_sent %}disabled{% endif %}>
                    {% if auth_state.code_request_sent %}Код отправлен{% else %}Запросить код{% endif %}
                </button>
            </form>
            {% endif %}
            
            <h2>Журнал событий:</h2>
            <div class="logs">
                {% for log in auth_state.logs %}
                    {{ log }}<br>
                {% endfor %}
            </div>
        </div>
    </body>
    </html>
    """, auth_state=auth_state)

@app.route('/request-code', methods=['POST'])
def request_code():
    """Запрос кода подтверждения."""
    if auth_state["code_request_sent"]:
        return redirect(url_for('index'))
    
    def code_sent():
        add_log("Код отправлен на ваш Telegram!")
        auth_state["waiting_for_code"] = True
    
    def start_telegram_auth():
        try:
            add_log("Инициализация Telegram клиента...")
            client = TelegramClient(StringSession(), API_ID, API_HASH)
            auth_state["client"] = client
            
            async def request_telegram_code():
                try:
                    await client.connect()
                    add_log(f"Запрос кода подтверждения для номера {PHONE_NUMBER}...")
                    auth_state["code_request_sent"] = True
                    
                    # Это запросит код подтверждения
                    await client.send_code_request(PHONE_NUMBER)
                    code_sent()
                except Exception as e:
                    auth_state["error"] = f"Ошибка при запросе кода: {str(e)}"
                    add_log(f"Ошибка: {str(e)}")
                    auth_state["code_request_sent"] = False
            
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            loop.run_until_complete(request_telegram_code())
        except Exception as e:
            auth_state["error"] = f"Ошибка: {str(e)}"
            add_log(f"Ошибка: {str(e)}")
    
    # Запускаем в отдельном потоке
    auth_thread = threading.Thread(target=start_telegram_auth)
    auth_thread.daemon = True
    auth_thread.start()
    
    return redirect(url_for('index'))

@app.route('/submit-code', methods=['POST'])
def submit_code():
    """Отправка кода подтверждения."""
    code = request.form.get('code')
    if not code:
        auth_state["error"] = "Код не может быть пустым"
        return redirect(url_for('index'))
    
    def process_code():
        try:
            client = auth_state["client"]
            
            async def sign_in_with_code():
                try:
                    add_log(f"Попытка входа с кодом: {code}")
                    
                    # Вход с кодом
                    await client.sign_in(PHONE_NUMBER, code)
                    
                    # Сохраняем строку сессии
                    session_string = client.session.save()
                    with open(SESSION_FILE, "w") as f:
                        f.write(session_string)
                    
                    add_log(f"Сессия успешно сохранена в {SESSION_FILE}")
                    auth_state["success"] = True
                    
                    # Получаем информацию о текущем пользователе
                    me = await client.get_me()
                    add_log(f"Вход выполнен как: {me.first_name} (@{me.username if me.username else 'no username'})")
                    
                    # Отключаемся
                    await client.disconnect()
                    add_log("Авторизация завершена. Теперь можно запустить бота.")
                except Exception as e:
                    auth_state["error"] = f"Ошибка при входе: {str(e)}"
                    add_log(f"Ошибка: {str(e)}")
            
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            loop.run_until_complete(sign_in_with_code())
        except Exception as e:
            auth_state["error"] = f"Ошибка: {str(e)}"
            add_log(f"Ошибка: {str(e)}")
    
    # Запускаем в отдельном потоке
    auth_thread = threading.Thread(target=process_code)
    auth_thread.daemon = True
    auth_thread.start()
    
    return redirect(url_for('index'))

if __name__ == "__main__":
    # Проверяем наличие API ключей
    if not API_ID or not API_HASH:
        print("Ошибка: API_ID и API_HASH должны быть установлены в переменных окружения!")
        sys.exit(1)
    
    add_log(f"Запуск сервера авторизации для Telegram на порту 5000...")
    app.run(host='0.0.0.0', port=5000, debug=True)