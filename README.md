# 🍳 Мультимодальный кулинарный ассистент

Python-приложение для анализа блюд и генерации рецептов с использованием мультимодального AI. Извлекает информацию из изображений блюд или аудиофайлов с речевым описанием, определяет блюдо, генерирует классический рецепт и создает профессиональное изображение.

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![OpenAI](https://img.shields.io/badge/OpenAI-412991?logo=openai&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-000000?logo=flask&logoColor=white)
![DeepSeek](https://img.shields.io/badge/DeepSeek-2C2C2C?logo=deepseek&logoColor=white)
![Whisper](https://img.shields.io/badge/Whisper-412991?logo=openai&logoColor=white)
![DALL·E](https://img.shields.io/badge/DALL·E-412991?logo=openai&logoColor=white)
![Pillow](https://img.shields.io/badge/Pillow-3776AB?logo=python&logoColor=white)
![python-dotenv](https://img.shields.io/badge/python--dotenv-3776AB?logo=python&logoColor=white)
![Tailwind CSS](https://img.shields.io/badge/Tailwind_CSS-38B2AC?logo=tailwind-css&logoColor=white)

---

## 📋 Описание

Проект позволяет анализировать блюда через мультимодальный AI-пайплайн. На вход — изображение блюда или аудиофайл с речевым описанием. Приложение определяет блюдо, извлекает структурированную информацию (название, кухня, категория, ингредиенты) и генерирует классический рецепт. Затем создается профессиональное изображение блюда (food photography).

### Основные возможности

* ✅ Анализ изображений блюд через Vision (gpt-4.1 / gpt-4o)
* ✅ Распознавание речи из аудио (OpenAI Whisper, STT)
* ✅ Автоопределение типа файла по расширению
* ✅ Определение блюда и генерация классического рецепта
* ✅ Улучшение промптов для генерации изображений через DeepSeek API
* ✅ Генерация изображений блюд через DALL-E (food photography)
* ✅ Два режима: CLI и веб-интерфейс (Flask)
* ✅ Единая логика в `pipeline.py` для CLI и веб

---

## 🚀 Быстрый старт

### Требования

* Python 3.8+
* OpenAI API Key, DeepSeek API Key
* Модель GPT-4.1 с поддержкой vision (или gpt-4o, gpt-4-turbo)

### Установка

```bash
git clone https://github.com/andreyko75/recept_info.git
cd recept_info
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Создайте `.env`:

```env
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_MODEL=gpt-4.1
WHISPER_MODEL=whisper-1
DALLE_MODEL=dall-e-2
DEEPSEEK_API_KEY=your_deepseek_api_key_here
DEEPSEEK_MODEL=deepseek-chat
```

### Запуск

**CLI:** `python main.py`  
**Веб:** `python app.py` → http://127.0.0.1:5001

---

## 📁 Структура проекта

```
recept_info/
├── main.py # CLI
├── app.py # Flask веб-приложение
├── pipeline.py # Общая логика пайплайна
├── input_handler.py, stt.py, vision_analysis.py
├── recipe_logic.py, deepseek_prompt_enhancer.py, image_generator.py
├── requirements.txt, .env
├── templates/, input/, uploads/, outputs/
└── README.md
```

---

## 🛠 Технологии

* Python 3.8+, OpenAI API (GPT-4.1, Whisper, DALL-E), DeepSeek API
* Flask, python-dotenv, Pillow, Tailwind CSS (CDN)

---

**Репозиторий:** [https://github.com/andreyko75/recept_info](https://github.com/andreyko75/recept_info)

_Создано с ❤️ для автоматизации анализа блюд и генерации рецептов_
