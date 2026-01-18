"""Модуль для генерации изображений блюд"""

import os
from openai import OpenAI
from dotenv import load_dotenv
from pathlib import Path

load_dotenv()


def generate_dish_image(prompt: str, output_dir: str, dish_name: str) -> str:
    """
    Генерирует изображение блюда с помощью DALL-E
    
    Args:
        prompt: Промпт для генерации изображения
        output_dir: Директория для сохранения
        dish_name: Название блюда (для имени файла)
    
    Returns:
        str: Путь к сохраненному изображению
    """
    api_key = os.getenv("OPENAI_API_KEY")
    dalle_model = os.getenv("DALLE_MODEL", "dall-e-2")
    
    if not api_key:
        raise ValueError("OPENAI_API_KEY не найден в переменных окружения")
    
    client = OpenAI(api_key=api_key)
    
    print(f"🎨 Генерация изображения блюда с помощью {dalle_model.upper()}...")
    
    try:
        response = client.images.generate(
            model=dalle_model,
            prompt=prompt,
            size="1024x1024",
            n=1,
        )
        
        image_url = response.data[0].url
        
        # Скачиваем изображение
        import requests
        img_response = requests.get(image_url)
        img_response.raise_for_status()
        
        # Сохраняем изображение
        safe_name = "".join(c for c in dish_name if c.isalnum() or c in (' ', '-', '_')).rstrip()
        safe_name = safe_name.replace(' ', '_')[:50]  # Ограничиваем длину имени
        
        output_path = Path(output_dir) / "images" / f"{safe_name}.png"
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'wb') as f:
            f.write(img_response.content)
        
        print(f"✓ Изображение сохранено: {output_path}")
        return str(output_path)
        
    except Exception as e:
        print(f"⚠ Ошибка при генерации изображения: {e}")
        raise
