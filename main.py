import asyncio
import logging
import os
import sys
import threading
import time
from flask import Flask, render_template_string

from userbot import main as userbot_main, UserBot

# Создаем минимальное Flask приложение для поддержки workflow
app = Flask(__name__)

# Глобальная переменная для хранения информации о состоянии бота
bot_status = {
    "is_running": False,
    "session_saved": False,
    "last_update": time.time(),
    "log_messages": []
}

# Функция для добавления лог-сообщений
def add_log(message):
    bot_status["log_messages"].append(f"[{time.strftime('%H:%M:%S')}] {message}")
    if len(bot_status["log_messages"]) > 20:
        bot_status["log_messages"] = bot_status["log_messages"][-20:]
    bot_status["last_update"] = time.time()

@app.route('/')
def index():
    status_message = "Не запущен"
    status_color = "#e74c3c"
    
    if bot_status["is_running"]:
        status_message = "Работает"
        status_color = "#2ecc71"
    
    if bot_status["session_saved"]:
        session_info = "Сессия сохранена. При перезапуске бота, вам не потребуется вводить код подтверждения."
    else:
        session_info = "Сессия не сохранена. При первом запуске вам потребуется подтвердить вход с кодом из Telegram."
    
    logs = "<br>".join(bot_status["log_messages"])
    
    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Telegram Userbot</title>
        <meta http-equiv="refresh" content="10">
        <style>
            body {{ 
                font-family: Arial, sans-serif; 
                max-width: 800px; 
                margin: 0 auto; 
                padding: 20px;
                background-color: #f5f5f5;
            }}
            .card {{
                background-color: white;
                border-radius: 8px;
                padding: 20px;
                box-shadow: 0 2px 4px rgba(0,0,0,0.1);
                margin-bottom: 20px;
            }}
            h1 {{ color: #333; }}
            h2 {{ color: #555; }}
            .cmd {{ 
                font-family: monospace; 
                background-color: #eee;
                padding: 2px 4px;
                border-radius: 3px;
            }}
            .status-indicator {{
                display: inline-block;
                width: 10px;
                height: 10px;
                border-radius: 50%;
                background-color: {status_color};
                margin-right: 5px;
            }}
            .status {{
                padding: 10px;
                border-radius: 4px;
                background-color: #e6f7ff;
                border-left: 4px solid #1890ff;
                margin: 10px 0;
            }}
            .logs {{
                background-color: #222;
                color: #eee;
                padding: 10px;
                border-radius: 4px;
                font-family: monospace;
                max-height: 200px;
                overflow-y: auto;
            }}
        </style>
    </head>
    <body>
        <div class="card">
            <h1>Telegram Userbot</h1>
            <div class="status">
                <p><span class="status-indicator"></span> Статус бота: <strong>{status_message}</strong></p>
                <p>{session_info}</p>
            </div>
            
            <h2>Журнал событий:</h2>
            <div class="logs">
                {logs}
            </div>
            
            <h2>Доступные команды:</h2>
            <ul>
                <li><span class="cmd">/gpt</span> - Чат с GPT AI, история сохраняется</li>
                <li><span class="cmd">/prognoz</span> - Получить прогноз погоды</li>
                <li><span class="cmd">/info</span> - Получить информацию о пользователе</li>
                <li><span class="cmd">/avatar</span> - Получить информацию об аватаре пользователя</li>
                <li><span class="cmd">/otlega</span> - Узнать возраст аккаунта пользователя</li>
                <li><span class="cmd">/perevod</span> - Перевести текст между языками</li>
                <li><span class="cmd">/prezintacia</span> - Создать презентацию в стиле gamma</li>
                <li><span class="cmd">/kaneki</span> - Отсчет от 1000 с шагом 7</li>
                <li><span class="cmd">/help</span> - Отобразить все доступные команды</li>
            </ul>
        </div>
    </body>
    </html>
    """
    return render_template_string(html)

# Модифицированная функция запуска userbot
async def run_userbot():
    try:
        add_log("Инициализация Userbot...")
        userbot = UserBot()
        bot_status["is_running"] = True
        add_log("Userbot запущен. Подключение к Telegram...")
        
        # Проверяем, есть ли сохраненная сессия
        if os.path.exists("session_string.txt"):
            with open("session_string.txt", "r") as f:
                if f.read().strip():
                    bot_status["session_saved"] = True
                    add_log("Найдена сохраненная сессия.")

        await userbot.start()
        # Если мы дошли до этой точки, значит сессия сохранена
        bot_status["session_saved"] = True
        add_log("Сессия успешно сохранена.")
        
    except Exception as e:
        add_log(f"Ошибка в работе бота: {str(e)}")
        bot_status["is_running"] = False
        raise e

# Запуск userbot в отдельном потоке
def start_userbot():
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        loop.run_until_complete(run_userbot())
    except Exception as e:
        print(f"Error in userbot: {e}")

if __name__ == "__main__":
    # Set up logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Запускаем userbot в отдельном потоке
    bot_thread = threading.Thread(target=start_userbot, daemon=True)
    bot_thread.start()
    add_log("Запущен поток Telegram userbot")
    
    # Запускаем Flask приложение
    app.run(host='0.0.0.0', port=5000)
