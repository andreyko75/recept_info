"""Главный модуль CLI-приложения для мультимодального кулинарного ассистента"""

import os
import sys
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv

# Импортируем модули
from input_handler import load_input_file_auto
from pipeline import run_pipeline

load_dotenv()


def setup_output_directories():
    """Создает необходимые директории для выходных файлов"""
    base_dir = Path("outputs")
    dirs = ["text", "images", "logs"]
    
    for dir_name in dirs:
        (base_dir / dir_name).mkdir(parents=True, exist_ok=True)
    
    # Создаем папку input, если её нет
    input_dir = Path("input")
    input_dir.mkdir(parents=True, exist_ok=True)
    
    return base_dir


def print_recipe_summary(recipe_data: dict):
    """Выводит структурированную информацию о рецепте в консоль"""
    print()
    print("=" * 60)
    print("🍽️  РЕЗУЛЬТАТ АНАЛИЗА")
    print("=" * 60)
    print()
    print(f"📌 Название: {recipe_data.get('name', 'Не определено')}")
    print(f"🌍 Кухня: {recipe_data.get('cuisine', 'Не определена')}")
    print(f"📂 Категория: {recipe_data.get('category', 'Не определена')}")
    print()
    
    ingredients = recipe_data.get('ingredients', [])
    if ingredients:
        print("🥘 ИНГРЕДИЕНТЫ:")
        for i, ingredient in enumerate(ingredients, 1):
            print(f"   {i}. {ingredient}")
        print()
    
    technology = recipe_data.get('technology', '')
    if technology:
        print("👨‍🍳 ТЕХНОЛОГИЯ ПРИГОТОВЛЕНИЯ:")
        # Разбиваем на абзацы для лучшей читаемости
        paragraphs = technology.split('\n')
        for para in paragraphs:
            if para.strip():
                print(f"   {para.strip()}")
        print()
    
    description = recipe_data.get('description', '')
    if description:
        print("📝 ОПИСАНИЕ:")
        paragraphs = description.split('\n')
        for para in paragraphs:
            if para.strip():
                print(f"   {para.strip()}")
        print()


def main():
    """Главная функция CLI-приложения"""
    print("=" * 60)
    print("🍳 МУЛЬТИМОДАЛЬНЫЙ КУЛИНАРНЫЙ АССИСТЕНТ")
    print("=" * 60)
    print()
    
    # Создаем директории для выходных файлов
    output_dir = setup_output_directories()
    
    # Ввод пути к файлу
    print("💡 Подсказка: Вы можете указать полный путь к файлу или просто имя файла")
    print("   (если указано только имя, файл будет искаться в папке input/)")
    print("   Поддерживаются: изображения (jpg, png, webp и т.д.) и аудио (mp3, wav, m4a и т.д.)")
    print()
    file_input = input("Введите путь или имя файла: ").strip()
    
    # Автоматическое определение типа файла и валидация
    is_valid, resolved_path, input_type, error_msg = load_input_file_auto(file_input)
    if not is_valid:
        print(f"❌ Ошибка: {error_msg}")
        sys.exit(1)
    
    file_path = resolved_path
    
    # Определяем тип файла для вывода
    type_name = "изображение" if input_type == "image" else "аудиофайл"
    print(f"\n✓ Файл найден: {file_path}")
    print(f"✓ Определен тип: {type_name} ({input_type})")
    print()
    
    # Запускаем пайплайн обработки
    result = run_pipeline(file_input, output_dir)
    
    if not result["success"]:
        print(f"❌ Ошибка: {result.get('error', 'Неизвестная ошибка')}")
        sys.exit(1)
    
    # Выводим структурированную информацию о рецепте
    print_recipe_summary(result["recipe_data"])
    
    # Итоговый вывод с информацией о сохраненных файлах
    print("=" * 60)
    print("✅ ОБРАБОТКА ЗАВЕРШЕНА УСПЕШНО!")
    print("=" * 60)
    print()
    print("💾 Сохраненные файлы:")
    print(f"   📄 Текстовый результат: {result['text_path']}")
    print(f"   🖼️  Изображение: {result['image_path']}")
    print(f"   📋 Лог работы: {result['log_path']}")
    print()


if __name__ == "__main__":
    main()
