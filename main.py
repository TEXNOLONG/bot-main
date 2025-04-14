import asyncio
import logging
import os
import sys
from flask import Flask, render_template_string

from userbot import main as userbot_main

# Создаем минимальное Flask приложение для поддержки workflow
app = Flask(__name__)

@app.route('/')
def index():
    html = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Telegram Userbot</title>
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
            h2 { color: #555; }
            .cmd { 
                font-family: monospace; 
                background-color: #eee;
                padding: 2px 4px;
                border-radius: 3px;
            }
            .status {
                padding: 10px;
                border-radius: 4px;
                background-color: #e6f7ff;
                border-left: 4px solid #1890ff;
                margin: 10px 0;
            }
        </style>
    </head>
    <body>
        <div class="card">
            <h1>Telegram Userbot</h1>
            <div class="status">
                <p>Telegram userbot запущен в фоновом режиме. Проверьте вашего Telegram клиента для использования команд.</p>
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

# Запуск userbot в отдельном потоке
def start_userbot():
    asyncio.run(userbot_main())

if __name__ == "__main__":
    # Set up logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Запускаем userbot в отдельном потоке
    import threading
    userbot_thread = threading.Thread(target=start_userbot, daemon=True)
    userbot_thread.start()
    
    # Запускаем Flask приложение
    app.run(host='0.0.0.0', port=5000)
