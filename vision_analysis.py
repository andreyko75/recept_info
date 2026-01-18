"""Модуль для анализа изображений с помощью vision-возможностей модели"""

import os
import base64
from openai import OpenAI
from dotenv import load_dotenv
from pathlib import Path

load_dotenv()


def encode_image(image_path: str) -> str:
    """Кодирует изображение в base64"""
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode('utf-8')


def analyze_image(image_path: str) -> str:
    """
    Анализирует изображение блюда с помощью GPT-4 Vision
    
    Args:
        image_path: Путь к изображению
    
    Returns:
        str: Описание блюда на основе анализа изображения
    """
    api_key = os.getenv("OPENAI_API_KEY")
    model = os.getenv("OPENAI_MODEL", "gpt-4o")
    
    if not api_key:
        raise ValueError("OPENAI_API_KEY не найден в переменных окружения")
    
    client = OpenAI(api_key=api_key)
    
    print("📸 Анализ изображения...")
    
    # Кодируем изображение
    base64_image = encode_image(image_path)
    
    # Определяем MIME тип
    ext = Path(image_path).suffix.lower()
    mime_type = {
        '.jpg': 'image/jpeg',
        '.jpeg': 'image/jpeg',
        '.png': 'image/png',
        '.gif': 'image/gif',
        '.webp': 'image/webp'
    }.get(ext, 'image/jpeg')
    
    response = client.chat.completions.create(
        model=model,
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": "Проанализируй это изображение блюда. Опиши, что ты видишь: название блюда, тип кухни, основные ингредиенты, которые можно определить визуально, способ приготовления (жареное, вареное, запеченное и т.д.). Ответь на русском языке."
                    },
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:{mime_type};base64,{base64_image}"
                        }
                    }
                ]
            }
        ],
        max_tokens=500
    )
    
    description = response.choices[0].message.content
    print(f"✓ Изображение проанализировано")
    
    return description
