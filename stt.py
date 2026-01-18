"""Модуль для преобразования речи в текст (Speech-to-Text)"""

import os
from io import BytesIO
from pathlib import Path
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()


def transcribe_audio(audio_file_path: str) -> str:
    """
    Преобразует аудиофайл в текст с помощью OpenAI Whisper
    
    Args:
        audio_file_path: Путь к аудиофайлу
    
    Returns:
        str: Транскрибированный текст
    """
    api_key = os.getenv("OPENAI_API_KEY")
    whisper_model = os.getenv("WHISPER_MODEL", "whisper-1")
    
    if not api_key:
        raise ValueError("OPENAI_API_KEY не найден в переменных окружения")
    
    client = OpenAI(api_key=api_key)
    
    print("🎤 Преобразование речи в текст...")
    
    # Проверяем размер файла (Whisper поддерживает до 25MB)
    file_size = os.path.getsize(audio_file_path)
    max_size = 25 * 1024 * 1024  # 25 MB
    if file_size > max_size:
        raise ValueError(f"Файл слишком большой ({file_size / 1024 / 1024:.2f} MB). Максимальный размер: 25 MB")
    
    if file_size == 0:
        raise ValueError("Файл пустой или поврежден")
    
    try:
        # Читаем файл в память и создаем BytesIO объект
        # Это необходимо для правильного определения формата m4a и других форматов
        with open(audio_file_path, "rb") as f:
            audio_bytes = f.read()
        
        # Создаем BytesIO объект и устанавливаем имя файла с расширением
        # Это критично для правильного определения формата API
        audio_buffer = BytesIO(audio_bytes)
        audio_buffer.name = Path(audio_file_path).name
        
        # Передаем файл в API
        transcript = client.audio.transcriptions.create(
            model=whisper_model,
            file=audio_buffer,
            language="ru"  # Поддержка русского языка
        )
        
        text = transcript.text
        if text:
            print(f"✓ Текст распознан: {text[:100]}...")
        else:
            print("⚠ Текст не распознан (возможно, файл пустой или без речи)")
        
        return text
    except Exception as e:
        error_msg = str(e)
        if "Invalid file format" in error_msg or "400" in error_msg or "invalid_request_error" in error_msg:
            supported_formats = "flac, m4a, mp3, mp4, mpeg, mpga, oga, ogg, wav, webm"
            raise ValueError(
                f"❌ Ошибка формата файла.\n"
                f"   Убедитесь, что файл '{Path(audio_file_path).name}' является валидным аудиофайлом.\n"
                f"   Поддерживаемые форматы: {supported_formats}\n"
                f"   Размер файла: {file_size / 1024:.2f} KB\n"
                f"   Возможно, файл поврежден или имеет неправильную структуру.\n"
                f"   Попробуйте конвертировать файл в другой формат (например, mp3 или wav)."
            )
        raise
