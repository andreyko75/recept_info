"""Flask веб-приложение для мультимодального кулинарного ассистента"""

import os
import uuid
import threading
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from flask import Flask, render_template, request, jsonify, send_file, send_from_directory
from werkzeug.utils import secure_filename
from dotenv import load_dotenv

from pipeline import run_pipeline

load_dotenv()

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50 MB max file size
app.config['UPLOAD_FOLDER'] = 'uploads'

# Создаем необходимые директории
Path(app.config['UPLOAD_FOLDER']).mkdir(exist_ok=True)
Path('outputs/text').mkdir(parents=True, exist_ok=True)
Path('outputs/images').mkdir(parents=True, exist_ok=True)
Path('outputs/logs').mkdir(parents=True, exist_ok=True)

# Хранилище задач (в продакшене использовать Redis или БД)
tasks = {}
executor = ThreadPoolExecutor(max_workers=2)


def process_task(task_id: str, file_path: str):
    """Обрабатывает задачу в фоновом потоке"""
    try:
        tasks[task_id]['status'] = 'running'
        tasks[task_id]['progress'] = 5
        tasks[task_id]['message'] = 'Валидация файла...'
        
        # Импортируем здесь, чтобы избежать циклических импортов
        from input_handler import load_input_file_auto
        
        # Валидация
        is_valid, resolved_path, input_type, error_msg = load_input_file_auto(file_path)
        if not is_valid:
            tasks[task_id]['status'] = 'error'
            tasks[task_id]['message'] = f'Ошибка валидации: {error_msg}'
            tasks[task_id]['error'] = error_msg
            return
        
        tasks[task_id]['progress'] = 15
        tasks[task_id]['message'] = 'Обработка входных данных...'
        
        # Запускаем пайплайн
        result = run_pipeline(resolved_path)
        
        if result['success']:
            tasks[task_id]['status'] = 'done'
            tasks[task_id]['progress'] = 100
            tasks[task_id]['message'] = 'Обработка завершена успешно'
            tasks[task_id]['result'] = {
                'recipe_data': result['recipe_data'],
                'image_path': result['image_path'],
                'text_path': result['text_path'],
                'log_path': result['log_path']
            }
        else:
            tasks[task_id]['status'] = 'error'
            tasks[task_id]['progress'] = 0
            tasks[task_id]['message'] = result.get('error', 'Неизвестная ошибка')
            tasks[task_id]['error'] = result.get('error', 'Неизвестная ошибка')
    except Exception as e:
        tasks[task_id]['status'] = 'error'
        tasks[task_id]['progress'] = 0
        tasks[task_id]['message'] = f'Ошибка: {str(e)}'
        tasks[task_id]['error'] = str(e)


@app.route('/')
def index():
    """Главная страница"""
    return render_template('index.html')


@app.route('/process', methods=['POST'])
def process():
    """Обработка загруженного файла"""
    if 'file' not in request.files:
        return jsonify({'error': 'Файл не найден'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'Файл не выбран'}), 400
    
    # Сохраняем файл
    filename = secure_filename(file.filename)
    task_id = str(uuid.uuid4())
    file_path = Path(app.config['UPLOAD_FOLDER']) / f"{task_id}_{filename}"
    file.save(str(file_path))
    
    # Создаем задачу
    tasks[task_id] = {
        'status': 'queued',
        'progress': 0,
        'message': 'Задача поставлена в очередь',
        'file_path': str(file_path)
    }
    
    # Запускаем обработку в фоне
    executor.submit(process_task, task_id, str(file_path))
    
    return jsonify({'task_id': task_id})


@app.route('/status/<task_id>')
def status(task_id):
    """Получение статуса задачи"""
    if task_id not in tasks:
        return jsonify({'error': 'Задача не найдена'}), 404
    
    task = tasks[task_id]
    response = {
        'status': task['status'],
        'progress': task['progress'],
        'message': task['message']
    }
    
    if task['status'] == 'done' and 'result' in task:
        result = task['result']
        response['result'] = {
            'recipe_data': result['recipe_data'],
            'image_url': f'/outputs/images/{Path(result["image_path"]).name}',
            'text_url': f'/outputs/text/{Path(result["text_path"]).name}',
            'log_url': f'/outputs/logs/{Path(result["log_path"]).name}'
        }
    elif task['status'] == 'error':
        response['error'] = task.get('error', 'Неизвестная ошибка')
    
    return jsonify(response)


@app.route('/result/<task_id>')
def result(task_id):
    """Страница результата"""
    if task_id not in tasks:
        return render_template('error.html', message='Задача не найдена'), 404
    
    task = tasks[task_id]
    
    if task['status'] != 'done':
        return render_template('error.html', message='Задача еще не завершена'), 400
    
    if 'result' not in task:
        return render_template('error.html', message='Результат не найден'), 404
    
    result_data = task['result']
    recipe_data = result_data['recipe_data']
    
    return render_template('result.html',
                         task_id=task_id,
                         recipe_data=recipe_data,
                         image_path=result_data['image_path'],
                         text_path=result_data['text_path'],
                         log_path=result_data['log_path'])


@app.route('/outputs/<path:subpath>')
def serve_outputs(subpath):
    """Безопасная выдача файлов из outputs/"""
    # Проверяем, что путь безопасный (защита от path traversal)
    safe_path = Path('outputs') / subpath
    outputs_dir = Path('outputs').resolve()
    safe_path_resolved = safe_path.resolve()
    
    # Проверяем, что файл находится внутри outputs/
    if not safe_path_resolved.is_relative_to(outputs_dir):
        return jsonify({'error': 'Доступ запрещен'}), 403
    
    if not safe_path.exists():
        return jsonify({'error': 'Файл не найден'}), 404
    
    directory = safe_path.parent
    filename = safe_path.name
    
    return send_from_directory(directory, filename)


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5001))  # Изменено на 5001, так как 5000 часто занят AirPlay на macOS
    app.run(host='0.0.0.0', port=port, debug=True)
