"""Модуль для обработки входных данных (изображения и аудио)"""

import os
from pathlib import Path
from typing import Tuple, Optional
from PIL import Image

# Путь к папке с входными файлами
INPUT_DIR = Path("input")


def validate_image_path(file_path: str) -> bool:
    """Проверяет, что файл является валидным изображением"""
    try:
        img = Image.open(file_path)
        img.verify()
        return True
    except Exception:
        return False


def validate_audio_path(file_path: str) -> bool:
    """
    Проверяет, что файл является аудиофайлом
    Поддерживаемые форматы соответствуют OpenAI Whisper API:
    flac, m4a, mp3, mp4, mpeg, mpga, oga, ogg, wav, webm
    """
    audio_extensions = {'.mp3', '.wav', '.m4a', '.ogg', '.flac', '.webm', 
                        '.mp4', '.mpeg', '.mpga', '.oga'}
    return Path(file_path).suffix.lower() in audio_extensions


def resolve_file_path(file_path: str) -> str:
    """
    Разрешает путь к файлу. Если указано только имя файла, ищет в папке input/
    
    Args:
        file_path: Путь к файлу или только имя файла
    
    Returns:
        str: Полный путь к файлу
    """
    path = Path(file_path)
    
    # Если это абсолютный путь или относительный путь с директориями
    if path.is_absolute() or '/' in file_path or '\\' in file_path:
        return str(path)
    
    # Если указано только имя файла, ищем в папке input/
    input_path = INPUT_DIR / file_path
    if input_path.exists():
        return str(input_path)
    
    # Если не найден в input/, возвращаем исходный путь (для обратной совместимости)
    return file_path


def load_input_file(file_path: str, input_type: str) -> Tuple[bool, Optional[str], Optional[str]]:
    """
    Загружает и валидирует входной файл
    
    Args:
        file_path: Путь к файлу или только имя файла
        input_type: Тип входных данных ('image' или 'audio')
    
    Returns:
        Tuple[bool, Optional[str], Optional[str]]: (успех, полный путь к файлу, сообщение об ошибке или None)
    """
    # Разрешаем путь к файлу
    resolved_path = resolve_file_path(file_path)
    
    if not os.path.exists(resolved_path):
        # Показываем подсказку о папке input/
        if not ('/' in file_path or '\\' in file_path):
            return False, None, f"Файл '{file_path}' не найден в папке input/. Убедитесь, что файл находится в {INPUT_DIR.absolute()}"
        return False, None, f"Файл не найден: {resolved_path}"
    
    if input_type == 'image':
        if not validate_image_path(resolved_path):
            return False, None, "Файл не является валидным изображением"
    elif input_type == 'audio':
        if not validate_audio_path(resolved_path):
            return False, None, "Файл не является поддерживаемым аудиоформатом"
    else:
        return False, None, f"Неизвестный тип входных данных: {input_type}"
    
    return True, resolved_path, None


def get_file_extension(file_path: str) -> str:
    """Возвращает расширение файла"""
    return Path(file_path).suffix.lower()


def detect_file_type(file_path: str) -> Optional[str]:
    """
    Автоматически определяет тип файла по расширению
    
    Args:
        file_path: Путь к файлу
    
    Returns:
        Optional[str]: 'image', 'audio' или None, если тип не определен
    """
    ext = get_file_extension(file_path)
    
    # Расширения изображений
    image_extensions = {'.jpg', '.jpeg', '.png', '.gif', '.webp', '.bmp', '.tiff', '.tif'}
    
    # Расширения аудио
    audio_extensions = {'.mp3', '.wav', '.m4a', '.ogg', '.flac', '.webm', 
                       '.mp4', '.mpeg', '.mpga', '.oga'}
    
    if ext in image_extensions:
        return 'image'
    elif ext in audio_extensions:
        return 'audio'
    else:
        return None


def load_input_file_auto(file_path: str) -> Tuple[bool, Optional[str], Optional[str], Optional[str]]:
    """
    Автоматически определяет тип файла и загружает его
    
    Args:
        file_path: Путь к файлу или только имя файла
    
    Returns:
        Tuple[bool, Optional[str], Optional[str], Optional[str]]: 
        (успех, полный путь к файлу, тип файла, сообщение об ошибке или None)
    """
    # Разрешаем путь к файлу
    resolved_path = resolve_file_path(file_path)
    
    if not os.path.exists(resolved_path):
        # Показываем подсказку о папке input/
        if not ('/' in file_path or '\\' in file_path):
            return False, None, None, f"Файл '{file_path}' не найден в папке input/. Убедитесь, что файл находится в {INPUT_DIR.absolute()}"
        return False, None, None, f"Файл не найден: {resolved_path}"
    
    # Автоматически определяем тип файла
    file_type = detect_file_type(resolved_path)
    
    if file_type is None:
        return False, None, None, f"Неподдерживаемый формат файла. Используйте изображение (jpg, png, webp и т.д.) или аудио (mp3, wav, m4a и т.д.)"
    
    # Валидируем файл в зависимости от типа
    if file_type == 'image':
        if not validate_image_path(resolved_path):
            return False, None, None, "Файл не является валидным изображением"
    elif file_type == 'audio':
        if not validate_audio_path(resolved_path):
            return False, None, None, "Файл не является поддерживаемым аудиоформатом"
    
    return True, resolved_path, file_type, None
