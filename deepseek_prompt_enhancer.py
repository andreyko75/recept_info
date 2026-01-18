"""Модуль для улучшения промптов через DeepSeek API"""

import os
import requests
from dotenv import load_dotenv

load_dotenv()


def enhance_prompt_for_image_generation(recipe_data: dict) -> str:
    """
    Улучшает текстовый промпт для генерации изображения через DeepSeek
    
    Args:
        recipe_data: Словарь с данными о рецепте
    
    Returns:
        str: Улучшенный промпт для генерации изображения
    """
    api_key = os.getenv("DEEPSEEK_API_KEY")
    if not api_key:
        raise ValueError("DEEPSEEK_API_KEY не найден в переменных окружения")
    
    print("✨ Улучшение промпта для генерации изображения через DeepSeek...")
    
    base_prompt = f"""Блюдо: {recipe_data.get('name', '')}
Кухня: {recipe_data.get('cuisine', '')}
Категория: {recipe_data.get('category', '')}
Основные ингредиенты: {', '.join(recipe_data.get('ingredients', [])[:5])}
"""
    
    enhancement_prompt = f"""Создай оптимизированный промпт на английском языке для генерации изображения блюда с помощью DALL-E 2.

ВАЖНО: Промпт должен быть оптимизирован специально для DALL-E 2:
- DALL-E 2 лучше работает с короткими, конкретными описаниями (до 1000 символов)
- Избегай слишком сложных или абстрактных описаний
- Фокусируйся на ключевых визуальных элементах
- Используй простые, понятные термины

Информация о блюде:
{base_prompt}

Промпт ОБЯЗАТЕЛЬНО должен включать следующие конкретные технические детали food photography:
1. Название блюда и основные визуальные характеристики
2. Освещение: "natural window light" или "soft diffused studio light"
3. Глубина резкости: "shallow depth of field"
4. Объектив: "50mm lens look" или "f/1.8 look"
5. Детали: "steam, texture, garnish" (где уместно)
6. Композиция: "clean background, composition rule of thirds"
7. Качество: "realistic, no text, no watermark"

Верни только промпт на английском языке, без дополнительных пояснений. Промпт должен быть кратким и конкретным (желательно до 200 слов), но обязательно включи указанные технические детали."""
    
    url = "https://api.deepseek.com/v1/chat/completions"
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}"
    }
    
    data = {
        "model": "deepseek-chat",
        "messages": [
            {
                "role": "system",
                "content": "Ты эксперт по созданию промптов для DALL-E 2 в стиле профессиональной food photography. Твоя задача - создавать краткие, конкретные и эффективные промпты с обязательным включением технических деталей: освещение (natural window light / soft diffused studio light), глубина резкости (shallow depth of field), объектив (50mm lens look / f/1.8 look), детали (steam, texture, garnish), композиция (clean background, rule of thirds), качество (realistic, no text, no watermark). DALL-E 2 лучше работает с простыми, понятными описаниями, но технические детали критически важны для качества результата."
            },
            {
                "role": "user",
                "content": enhancement_prompt
            }
        ],
        "temperature": 0.7,
        "max_tokens": 300
    }
    
    try:
        response = requests.post(url, json=data, headers=headers)
        response.raise_for_status()
        
        result = response.json()
        enhanced_prompt = result['choices'][0]['message']['content'].strip()
        
        print("✓ Промпт улучшен")
        return enhanced_prompt
    except requests.exceptions.RequestException as e:
        print(f"⚠ Ошибка при обращении к DeepSeek API: {e}")
        print("Используется базовый промпт для DALL-E 2")
        # Возвращаем базовый промпт на английском, оптимизированный для DALL-E 2 с конкретными техническими деталями
        return f"Professional food photography of {recipe_data.get('name', 'dish')}, {recipe_data.get('cuisine', '')} cuisine, soft diffused studio light, shallow depth of field, 50mm lens look, steam texture garnish, clean background composition rule of thirds, realistic, no text, no watermark"


def enhance_prompt_fallback(recipe_data: dict) -> str:
    """Резервный метод для создания промпта без DeepSeek (оптимизирован для DALL-E 2 с конкретными техническими деталями)"""
    name = recipe_data.get('name', 'dish')
    cuisine = recipe_data.get('cuisine', '')
    ingredients = ', '.join(recipe_data.get('ingredients', [])[:3])  # Ограничиваем для краткости
    
    return f"Professional food photography of {name}, {cuisine} cuisine, {ingredients}, soft diffused studio light, shallow depth of field, 50mm lens look f/1.8, steam texture garnish, clean background composition rule of thirds, realistic, no text, no watermark"
