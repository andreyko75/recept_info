"""Модуль для определения блюда и генерации рецепта"""

import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()


def identify_dish_and_get_recipe(description: str) -> dict:
    """
    Определяет блюдо и генерирует классический рецепт
    
    Args:
        description: Описание блюда (из анализа изображения или транскрипции)
    
    Returns:
        dict: Словарь с информацией о блюде и рецепте
    """
    api_key = os.getenv("OPENAI_API_KEY")
    model = os.getenv("OPENAI_MODEL", "gpt-4o")
    
    if not api_key:
        raise ValueError("OPENAI_API_KEY не найден в переменных окружения")
    
    client = OpenAI(api_key=api_key)
    
    print("🍳 Определение блюда и генерация рецепта...")
    
    prompt = f"""На основе следующего описания определи блюдо и создай классический рецепт.

Описание: {description}

Верни ответ в следующем формате (на русском языке):

НАЗВАНИЕ: [название блюда]
КУХНЯ: [тип кухни, например: русская, итальянская, японская и т.д.]
КАТЕГОРИЯ: [категория, например: суп, второе блюдо, десерт, салат и т.д.]

ИНГРЕДИЕНТЫ:
- [ингредиент 1]
- [ингредиент 2]
- [и т.д.]

ТЕХНОЛОГИЯ ПРИГОТОВЛЕНИЯ:
[Подробное описание шагов приготовления]

ОПИСАНИЕ:
[Краткое описание блюда, его особенностей и истории, если уместно]
"""
    
    response = client.chat.completions.create(
        model=model,
        messages=[
            {
                "role": "system",
                "content": "Ты опытный шеф-повар и кулинарный эксперт. Твоя задача - точно определить блюдо и предоставить классический, проверенный рецепт."
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        max_tokens=1500,
        temperature=0.7
    )
    
    recipe_text = response.choices[0].message.content
    print("✓ Рецепт сгенерирован")
    
    # Парсим ответ для структурированного вывода
    recipe_data = parse_recipe_response(recipe_text)
    recipe_data['full_text'] = recipe_text
    
    return recipe_data


def parse_recipe_response(text: str) -> dict:
    """Парсит текстовый ответ модели в структурированный формат"""
    recipe_data = {
        'name': '',
        'cuisine': '',
        'category': '',
        'ingredients': [],
        'technology': '',
        'description': ''
    }
    
    lines = text.split('\n')
    current_section = None
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
        
        if line.startswith('НАЗВАНИЕ:'):
            recipe_data['name'] = line.replace('НАЗВАНИЕ:', '').strip()
        elif line.startswith('КУХНЯ:'):
            recipe_data['cuisine'] = line.replace('КУХНЯ:', '').strip()
        elif line.startswith('КАТЕГОРИЯ:'):
            recipe_data['category'] = line.replace('КАТЕГОРИЯ:', '').strip()
        elif line.startswith('ИНГРЕДИЕНТЫ:'):
            current_section = 'ingredients'
        elif line.startswith('ТЕХНОЛОГИЯ ПРИГОТОВЛЕНИЯ:'):
            current_section = 'technology'
        elif line.startswith('ОПИСАНИЕ:'):
            current_section = 'description'
        elif current_section == 'ingredients' and line.startswith('-'):
            recipe_data['ingredients'].append(line.replace('-', '').strip())
        elif current_section == 'technology':
            recipe_data['technology'] += line + '\n'
        elif current_section == 'description':
            recipe_data['description'] += line + '\n'
    
    recipe_data['technology'] = recipe_data['technology'].strip()
    recipe_data['description'] = recipe_data['description'].strip()
    
    return recipe_data
