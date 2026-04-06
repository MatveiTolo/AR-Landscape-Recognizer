from flask import Flask, request, jsonify
from flask_cors import CORS
from landscape_model import LandscapeRecognizer
import os
import json
from datetime import datetime

# Создаем Flask приложение
app = Flask(__name__)
CORS(app)  # Разрешаем запросы из Unity

# Загружаем конфиг
with open('config.json', 'r') as f:
    config = json.load(f)

# Создаем папку для сохранения фото
os.makedirs(config['image_save_folder'], exist_ok=True)

# Инициализируем модель
print("=" * 50)
print("Запуск AR сервера распознавания местности")
print("=" * 50)
recognizer = LandscapeRecognizer()
print("Сервер готов к работе!")
print(f"Сервер слушает порт: {config['server_port']}")
print(f"Сохранять фото: {config['save_images']}")
print("=" * 50)

@app.route('/analyze', methods=['POST'])
def analyze_landscape():
    """
    Эндпоинт для анализа изображения
    """
    try:
        # Проверяем наличие файла
        if 'image' not in request.files:
            return jsonify({'error': 'No image file'}), 400
        
        file = request.files['image']
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        temp_path = f"temp_{timestamp}.jpg"
        
        # Сохраняем временный файл
        file.save(temp_path)
        
        # Анализируем
        result = recognizer.predict(temp_path)
        
        # Сохраняем для истории (опционально)
        if config['save_images']:
            save_path = os.path.join(
                config['image_save_folder'],
                f"{result['landscape']}_{timestamp}.jpg"
            )
            os.rename(temp_path, save_path)
        else:
            os.remove(temp_path)
        
        # Отправляем результат
        return jsonify({
            'success': True,
            'landscape': result['landscape'],
            'confidence': result['confidence'],
            'timestamp': datetime.now().isoformat()
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/health', methods=['GET'])
def health_check():
    """Проверка работы сервера"""
    return jsonify({
        'status': 'ok',
        'message': 'Server is running',
        'model_loaded': True
    })

@app.route('/')
def index():
    """Главная страница"""
    return jsonify({
        'service': 'Landscape Recognition AR Server',
        'version': '1.0',
        'endpoints': {
            '/analyze': 'POST - Send image for analysis',
            '/health': 'GET - Check server status'
        }
    })

if __name__ == '__main__':
    app.run(
        host=config['server_host'],
        port=config['server_port'],
        debug=True,
        threaded=True
    )