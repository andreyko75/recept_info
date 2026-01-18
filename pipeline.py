"""Модуль с общей логикой пайплайна обработки блюд"""

import os
from pathlib import Path
from datetime import datetime
from typing import Dict, Optional

from input_handler import load_input_file_auto
from stt import transcribe_audio
from vision_analysis import analyze_image
from recipe_logic import identify_dish_and_get_recipe
from deepseek_prompt_enhancer import enhance_prompt_for_image_generation, enhance_prompt_fallback
from image_generator import generate_dish_image


def run_pipeline(input_path: str, output_dir: Optional[Path] = None) -> Dict:
    """
    Запускает полный пайплайн обработки блюда
    
    Args:
        input_path: Путь к входному файлу (изображение или аудио)
        output_dir: Директория для сохранения результатов (по умолчанию outputs/)
    
    Returns:
        dict: Словарь с результатами обработки:
            - success: bool
            - recipe_data: dict с данными о рецепте
            - image_path: str путь к сгенерированному изображению
            - text_path: str путь к текстовому файлу
            - log_path: str путь к логу
            - error: str сообщение об ошибке (если success=False)
    """
    if output_dir is None:
        output_dir = Path("outputs")
    
    # Создаем директории для выходных файлов
    for dir_name in ["text", "images", "logs"]:
        (output_dir / dir_name).mkdir(parents=True, exist_ok=True)
    
    log_entries = []
    log_entries.append(f"Путь к файлу: {input_path}")
    log_entries.append(f"Время начала: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    log_entries.append("")
    
    try:
        # Шаг 1: Валидация и определение типа файла
        is_valid, resolved_path, input_type, error_msg = load_input_file_auto(input_path)
        if not is_valid:
            error = f"Ошибка валидации файла: {error_msg}"
            log_entries.append(error)
            return {
                "success": False,
                "error": error,
                "log_entries": log_entries
            }
        
        file_path = resolved_path
        log_entries.append(f"Тип входных данных: {input_type} (определен автоматически)")
        log_entries.append(f"Разрешенный путь: {file_path}")
        log_entries.append("")
        
        # Шаг 2: Обработка входных данных
        if input_type == "audio":
            description = transcribe_audio(file_path)
            log_entries.append(f"Транскрипция: {description[:200]}...")
        else:  # image
            description = analyze_image(file_path)
            log_entries.append(f"Анализ изображения: {description[:200]}...")
        
        log_entries.append("")
        
        # Шаг 3: Определение блюда и генерация рецепта
        recipe_data = identify_dish_and_get_recipe(description)
        dish_name = recipe_data.get('name', 'Неизвестное_блюдо')
        log_entries.append(f"Определено блюдо: {dish_name}")
        log_entries.append("")
        
        # Шаг 4: Улучшение промпта через DeepSeek
        try:
            enhanced_prompt = enhance_prompt_for_image_generation(recipe_data)
            log_entries.append(f"Улучшенный промпт: {enhanced_prompt[:200]}...")
        except Exception as e:
            log_entries.append(f"Предупреждение: {e}")
            enhanced_prompt = enhance_prompt_fallback(recipe_data)
            log_entries.append(f"Использован базовый промпт: {enhanced_prompt[:200]}...")
        
        log_entries.append("")
        
        # Шаг 5: Генерация изображения
        image_path = generate_dish_image(enhanced_prompt, str(output_dir), dish_name)
        log_entries.append(f"Изображение сохранено: {image_path}")
        log_entries.append("")
        
        # Шаг 6: Сохранение текстового вывода
        text_path = save_text_output(recipe_data, output_dir, dish_name)
        log_entries.append(f"Текстовый файл сохранен: {text_path}")
        
        # Шаг 7: Сохранение лога
        log_text = "\n".join(log_entries)
        log_path = save_log(log_text, output_dir)
        
        return {
            "success": True,
            "recipe_data": recipe_data,
            "image_path": str(image_path),
            "text_path": str(text_path),
            "log_path": str(log_path),
            "log_entries": log_entries
        }
        
    except Exception as e:
        error_msg = f"Критическая ошибка: {str(e)}"
        log_entries.append(error_msg)
        log_entries.append(f"Время ошибки: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        log_text = "\n".join(log_entries)
        log_path = save_log(log_text, output_dir)
        
        return {
            "success": False,
            "error": error_msg,
            "log_path": str(log_path),
            "log_entries": log_entries
        }


def save_text_output(recipe_data: dict, output_dir: Path, dish_name: str) -> Path:
    """Сохраняет текстовый вывод в файл"""
    safe_name = "".join(c for c in dish_name if c.isalnum() or c in (' ', '-', '_')).rstrip()
    safe_name = safe_name.replace(' ', '_')[:50]
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_path = output_dir / "text" / f"{safe_name}_{timestamp}.txt"
    
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write("=" * 60 + "\n")
        f.write("КУЛИНАРНЫЙ АССИСТЕНТ - РЕЗУЛЬТАТ АНАЛИЗА\n")
        f.write("=" * 60 + "\n\n")
        f.write(f"НАЗВАНИЕ: {recipe_data.get('name', 'Не определено')}\n")
        f.write(f"КУХНЯ: {recipe_data.get('cuisine', 'Не определена')}\n")
        f.write(f"КАТЕГОРИЯ: {recipe_data.get('category', 'Не определена')}\n\n")
        f.write("ИНГРЕДИЕНТЫ:\n")
        for ingredient in recipe_data.get('ingredients', []):
            f.write(f"  - {ingredient}\n")
        f.write("\n")
        f.write("ТЕХНОЛОГИЯ ПРИГОТОВЛЕНИЯ:\n")
        f.write(recipe_data.get('technology', 'Не указана') + "\n\n")
        f.write("ОПИСАНИЕ:\n")
        f.write(recipe_data.get('description', 'Не указано') + "\n")
    
    return output_path


def save_log(log_text: str, output_dir: Path) -> Path:
    """Сохраняет лог работы"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_path = output_dir / "logs" / f"log_{timestamp}.txt"
    
    with open(log_path, 'w', encoding='utf-8') as f:
        f.write(f"Лог работы кулинарного ассистента\n")
        f.write(f"Время: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write("=" * 60 + "\n\n")
        f.write(log_text)
    
    return log_path
