import os
import time
import random
import threading
import requests
from flask import Flask
from selenium import webdriver
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.by import By

app = Flask(__name__)

# Ссылка на комнату (можешь менять прямо здесь)
TARGET_URL = "https://miniblox.io/?join=RYCLEQ"

# Попытка взять токен из скрытых настроек Render. Если его там нет, возьмет этот тестовый:
SESSION_TOKEN = os.environ.get('MY_SECRET_TOKEN', '46311300124c527869f156691a2c0c9b')

RENDER_EXTERNAL_URL = os.environ.get('RENDER_EXTERNAL_URL', 'http://localhost:5000')

def anti_sleep():
    """Не дает Render отключить бота за неактивность"""
    while True:
        time.sleep(600) # 10 минут
        try:
            requests.get(RENDER_EXTERNAL_URL)
        except Exception:
            pass

def bot_loop():
    """Основной цикл работы бота"""
    print("Инициализация браузера Chrome...")
    
    options = webdriver.ChromeOptions()
    options.binary_location = "/usr/bin/google-chrome" # Путь к Chrome на Render
    options.add_argument('--headless')  # Запуск в фоновом режиме (без экрана)
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    options.add_argument('--disable-gpu')
    options.add_argument('--window-size=1280,800')
    
    driver = webdriver.Chrome(options=options)
    
    try:
        print("Шаг 1: Открываем сайт для загрузки куки и localStorage...")
        driver.get("https://miniblox.io/")
        time.sleep(7)
        
        print("Шаг 2: Вшиваем токен авторизации сессии...")
        js_script = f'localStorage.session_v1 = "{SESSION_TOKEN}";'
        driver.execute_script(js_script)
        time.sleep(3)
        
        print(f"Шаг 3: Переходим в нужную комнату: {TARGET_URL}")
        driver.get(TARGET_URL)
        time.sleep(15) # Ждем загрузки карты 15 секунд
        
        print("Шаг 4: Успешный вход! Начинаю прожимать кнопки WASD и прыгать.")
        keys = ['w', 's', 'd', 'a', 'space']

        while True:
            # Находим страницу, чтобы слать клавиши напрямую в игру
            body = driver.find_element(By.TAG_NAME, 'body')
            
            for key in keys:
                if key == 'space':
                    print("Действие -> Прыжок")
                    body.send_keys(Keys.SPACE)
                else:
                    print(f"Действие -> Кнопка {key.upper()}")
                    body.send_keys(key)
                
                # Случайная пауза между нажатиями (от 0.5 до 1.5 сек)
                time.sleep(random.uniform(0.5, 1.5))
                
            time.sleep(2) # Отдых между кругами WASD
            
    except Exception as e:
        print(f"Произошла ошибка (возможно выкинуло из игры): {e}")
    finally:
        driver.quit()
        print("Перезапуск через 15 секунд...")
        time.sleep(15)
        bot_loop()

@app.route('/')
def home():
    return "Бот работает"

if __name__ == "__main__":
    # Запуск фоновых процессов
    threading.Thread(target=anti_sleep, daemon=True).start()
    threading.Thread(target=bot_loop, daemon=True).start()
    
    # Запуск веб-сервера
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)