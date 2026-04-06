# landscape_model.py - Упрощенная версия без скачивания больших моделей

import json
from PIL import Image
from PIL import ImageStat

class LandscapeRecognizer:
    def __init__(self, config_path='config.json'):
        with open(config_path, 'r') as f:
            self.config = json.load(f)
        
        print("Загрузка упрощенной модели распознавания (без нейросетей)...")
        print("Модель готова!")
    
    def predict(self, image_path):
        """Упрощенное распознавание на основе анализа цветов"""
        image = Image.open(image_path).convert('RGB')
        
        # Анализируем изображение
        stat = ImageStat.Stat(image)
        
        # Получаем средние значения RGB
        r, g, b = stat.mean[0], stat.mean[1], stat.mean[2]
        brightness = (r + g + b) / 3
        
        # Определяем тип местности
        if brightness > 200:
            landscape = "пляж/светлая местность"
            confidence = 0.7
        elif brightness < 60:
            landscape = "темное помещение/ночь"
            confidence = 0.65
        elif g > r + 30 and g > b + 30:
            landscape = "лес/парк (много зелени)"
            confidence = 0.75
        elif r > g + 30 and r > b + 30:
            landscape = "город/пустыня (красные/коричневые тона)"
            confidence = 0.7
        elif b > r + 30 and b > g + 30:
            landscape = "небо/вода (синие тона)"
            confidence = 0.7
        else:
            landscape = "смешанная местность"
            confidence = 0.6
        
        return {
            'landscape': landscape,
            'confidence': confidence,
            'class_id': 0
        }