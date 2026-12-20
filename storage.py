"""Хранение данных CRM в одном локальном JSON-файле."""
import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile

DATABASE_PATH = Path(__file__).resolve().parent / 'data' / 'database.json'
COLLECTIONS = ('students', 'tariffs', 'groups', 'lessons')


class StorageError(Exception):
    """Ошибка чтения или записи данных."""


def empty_data():
    """Начальное состояние CRM при первом запуске."""
    return {
        'students': [],
        'tariffs': [
            {'id': 1, 'name': 'Индивидуальный', 'price': 0},
            {'id': 2, 'name': 'Групповой', 'price': 0},
        ],
        'groups': [],
        'lessons': [],
    }


def check_structure(data):
    """Проверяем четыре списка. Правила сущностей добавим в ядре CRM."""
    if not isinstance(data, dict) or set(data) != set(COLLECTIONS):
        raise StorageError('Неверная структура файла данных CRM 1.1.')
    if not all(isinstance(data[name], list) for name in COLLECTIONS):
        raise StorageError('Данные каждой сущности должны быть списком.')


def load_data(path=DATABASE_PATH):
    """Загружаем существующие данные либо создаём новый файл."""
    path = Path(path)
    try:
        with path.open('r', encoding='utf-8') as file:
            data = json.load(file)
    except FileNotFoundError:
        data = empty_data()
        save_data(data, path)
    except (OSError, ValueError) as error:
        raise StorageError(f'Не удалось прочитать данные: {error}') from error
    check_structure(data)
    return data


def save_data(data, path=DATABASE_PATH):
    """Сохраняем данные, не заменяя старый файл до успешной записи."""
    check_structure(data)
    path = Path(path)
    temp_path = None
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        # Временный файл находится рядом с основным, на том же диске.
        with NamedTemporaryFile(mode='w', encoding='utf-8',
                                dir=path.parent, suffix='.tmp',
                                delete=False) as file:
            temp_path = Path(file.name)
            json.dump(data, file, ensure_ascii=False, indent=4)
        os.replace(temp_path, path)
        temp_path = None  # Временный файл уже стал основным.
    except (OSError, TypeError, ValueError) as error:
        raise StorageError(f'Не удалось сохранить данные: {error}') from error
    finally:
        if temp_path is not None:
            try:
                temp_path.unlink(missing_ok=True)
            except OSError:
                # Не скрываем первоначальную ошибку сохранения.
                pass
