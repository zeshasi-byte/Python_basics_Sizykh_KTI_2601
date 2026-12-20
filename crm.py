"""Бизнес-логика CRM: тарифы, ученики, группы и расписание."""
from datetime import datetime, timedelta

from storage import DATABASE_PATH, StorageError, load_data, save_data

TARIFF_NAMES = {1: 'Индивидуальный', 2: 'Групповой'}


def _valid_price(price):
    """Цена выражается в целых неотрицательных рублях."""
    return type(price) is int and price >= 0


def _load_tariff_data(path):
    """Загружаем данные и проверяем два фиксированных тарифа."""
    data = load_data(path)
    tariffs = data['tariffs']
    if len(tariffs) != 2:
        raise StorageError('В CRM должно быть ровно два тарифа.')
    ids = set()
    for tariff in tariffs:
        if not isinstance(tariff, dict):
            raise StorageError('Некорректная запись тарифа.')
        tariff_id = tariff.get('id')
        price = tariff.get('price')
        if (type(tariff_id) is not int or tariff_id not in TARIFF_NAMES
                or tariff_id in ids or tariff.get('name') != TARIFF_NAMES[tariff_id]
                or not _valid_price(price)):
            raise StorageError('Некорректные данные тарифа.')
        ids.add(tariff_id)
    return data


def show_tariffs(path=DATABASE_PATH):
    """Возвращаем список тарифов в порядке ID, не изменяя файл."""
    data = _load_tariff_data(path)
    return sorted(data['tariffs'], key=lambda tariff: tariff['id'])


def edit_tariff(tariff_id, price, path=DATABASE_PATH):
    """Изменяем цену существующего тарифа и сохраняем данные."""
    if type(tariff_id) is not int or tariff_id not in TARIFF_NAMES:
        raise ValueError('Выберите тариф 1 или 2.')
    if not _valid_price(price):
        raise ValueError('Цена должна быть целым неотрицательным числом.')
    data = _load_tariff_data(path)
    for tariff in data['tariffs']:
        if tariff['id'] == tariff_id:
            tariff['price'] = price
            break
    save_data(data, path)


def _check_groups(data):
    """Проверяем названия, уровни и уникальные ID сохранённых групп."""
    ids = set()
    for group in data['groups']:
        if not isinstance(group, dict):
            raise StorageError('Некорректная запись группы.')
        group_id = group.get('id')
        name = group.get('name')
        level = group.get('level')
        if (type(group_id) is not int or group_id <= 0 or group_id in ids
                or not isinstance(name, str) or not name.strip()
                or not isinstance(level, str)):
            raise StorageError('Некорректные данные группы.')
        ids.add(group_id)


def _group_exists(data, group_id):
    """Проверяем, что группа с таким целочисленным ID существует."""
    return any(isinstance(group, dict) and type(group.get('id')) is int
               and group['id'] == group_id for group in data['groups'])


def _student_fields(data, full_name, individual, group_id, phone, level, comment):
    """Проверяем ввод и формируем поля карточки, кроме ID."""
    if not isinstance(full_name, str) or not full_name.strip():
        raise ValueError('Укажите имя и фамилию ученика.')
    if not all(isinstance(value, str) for value in (phone, level, comment)):
        raise ValueError('Телефон, уровень и комментарий должны быть строками.')
    if type(individual) is not bool:
        raise ValueError('Укажите, занимается ли ученик индивидуально.')
    if group_id is not None:
        if (type(group_id) is not int or group_id <= 0 or
                not _group_exists(data, group_id)):
            raise ValueError('Такой группы не существует.')
    if not individual and group_id is None:
        raise ValueError('Выберите хотя бы один формат обучения.')
    return {
        'full_name': full_name.strip(),
        'phone': phone.strip(),
        'level': level.strip(),
        'individual_tariff_id': 1 if individual else None,
        'group_tariff_id': 2 if group_id is not None else None,
        'group_id': group_id,
        'comment': comment.strip(),
    }


def _load_student_data(path):
    """Проверяем существующие карточки и ссылки перед работой с учениками."""
    data = _load_tariff_data(path)
    _check_groups(data)
    ids = set()
    for student in data['students']:
        try:
            student_id = student['id']
            individual_id = student['individual_tariff_id']
            group_tariff_id = student['group_tariff_id']
            if type(student_id) is not int or student_id <= 0 or student_id in ids:
                raise ValueError('Некорректный ID ученика.')
            if individual_id is not None and (type(individual_id) is not int or individual_id != 1):
                raise ValueError('Некорректный индивидуальный тариф.')
            if group_tariff_id is not None and (type(group_tariff_id) is not int or group_tariff_id != 2):
                raise ValueError('Некорректный групповой тариф.')
            fields = _student_fields(data, student['full_name'], individual_id is not None,
                                     student['group_id'], student['phone'],
                                     student['level'], student['comment'])
            if group_tariff_id != fields['group_tariff_id']:
                raise ValueError('Группа и групповой тариф не согласованы.')
            ids.add(student_id)
        except (KeyError, TypeError, ValueError) as error:
            raise StorageError(f'Некорректная карточка ученика: {error}') from error
    _check_lessons(data)
    return data


def show_students(path=DATABASE_PATH):
    """Возвращаем список учеников в порядке ID."""
    data = _load_student_data(path)
    return sorted(data['students'], key=lambda student: student['id'])


def add_student(full_name, *, individual=False, group_id=None, phone='',
                level='', comment='', path=DATABASE_PATH):
    """Добавляем ученика, автоматически назначаем тарифы и сохраняем."""
    data = _load_student_data(path)
    fields = _student_fields(data, full_name, individual, group_id, phone, level, comment)
    student_id = max((student['id'] for student in data['students']), default=0) + 1
    student = {'id': student_id, **fields}
    data['students'].append(student)
    save_data(data, path)
    return student


def edit_student(student_id, full_name, *, individual=False, group_id=None,
                 phone='', level='', comment='', path=DATABASE_PATH):
    """Заменяем поля карточки, оставляя прежний ID. Передаётся вся карточка."""
    if type(student_id) is not int or student_id <= 0:
        raise ValueError('Некорректный ID ученика.')
    data = _load_student_data(path)
    fields = _student_fields(data, full_name, individual, group_id, phone, level, comment)
    for student in data['students']:
        if student['id'] == student_id:
            if student['individual_tariff_id'] == 1 and not individual:
                _check_individual_change(data, student_id)
            student.update(fields)
            save_data(data, path)
            return student
    raise ValueError('Такого ученика не существует.')



def add_group(name, *, level='', path=DATABASE_PATH):
    """Создаём пустую группу с уникальным ID и сохраняем её."""
    if not isinstance(name, str) or not name.strip():
        raise ValueError('Укажите название группы.')
    if not isinstance(level, str):
        raise ValueError('Уровень должен быть строкой.')
    data = _load_student_data(path)
    group_id = max((group['id'] for group in data['groups']), default=0) + 1
    group = {'id': group_id, 'name': name.strip(), 'level': level.strip()}
    data['groups'].append(group)
    save_data(data, path)
    return group


def show_groups(path=DATABASE_PATH):
    """Возвращаем группы с текущим составом, не записывая состав в JSON."""
    data = _load_student_data(path)
    groups = sorted(data['groups'], key=lambda group: group['id'])
    students = sorted(data['students'], key=lambda student: student['id'])
    result = []
    for group in groups:
        members = [student for student in students
                   if student['group_id'] == group['id']]
        result.append(dict(group, students=members))
    return result


# Расписание
DURATIONS = {'individual': 60, 'group': 90}


def _interval(date, start_time, duration):
    """Преобразуем дату и время в начало и конец занятия."""
    if not isinstance(date, str) or not isinstance(start_time, str):
        raise ValueError('Укажите дату YYYY-MM-DD и время HH:MM.')
    try:
        start = datetime.strptime(date + ' ' + start_time, '%Y-%m-%d %H:%M')
        if start.date().isoformat() != date or start.strftime('%H:%M') != start_time:
            raise ValueError('Неверный формат.')
        return start, start + timedelta(minutes=duration)
    except (ValueError, OverflowError) as error:
        raise ValueError('Укажите корректные дату YYYY-MM-DD и время HH:MM.') from error


def _lesson_interval(lesson):
    return _interval(lesson['date'], lesson['start_time'], lesson['duration'])


def _lesson_target(data, lesson_type, student_id, group_id, require_tariff=True):
    """Находим единственную цель занятия и при необходимости проверяем тариф."""
    if lesson_type == 'individual' and type(student_id) is int and group_id is None:
        for student in data['students']:
            if student['id'] == student_id:
                if require_tariff and student['individual_tariff_id'] != 1:
                    raise ValueError('У ученика нет индивидуального тарифа.')
                return student['full_name']
    elif lesson_type == 'group' and type(group_id) is int and student_id is None:
        for group in data['groups']:
            if group['id'] == group_id:
                return group['name']
    raise ValueError('Укажите тип занятия и одну существующую цель: ученика или группу.')


def check_overlap(lessons, date, start_time, duration, exclude_id=None):
    """True, если новый интервал пересекается с неотменённым занятием."""
    start, end = _interval(date, start_time, duration)
    for lesson in lessons:
        if lesson['status'] == 'cancelled' or lesson['id'] == exclude_id:
            continue
        other_start, other_end = _lesson_interval(lesson)
        if start < other_end and end > other_start:
            return True
    return False


def _check_lessons(data):
    """Проверяем сохранённые занятия, их связи и отсутствие пересечений."""
    ids = set()
    checked = []
    for lesson in data['lessons']:
        try:
            lesson_id = lesson['id']
            kind = lesson['lesson_type']
            duration = lesson['duration']
            if type(lesson_id) is not int or lesson_id <= 0 or lesson_id in ids:
                raise ValueError('Некорректный ID занятия.')
            if type(duration) is not int or duration != DURATIONS.get(kind):
                raise ValueError('Некорректный тип или длительность занятия.')
            if lesson['status'] not in ('scheduled', 'cancelled'):
                raise ValueError('Некорректный статус занятия.')
            _lesson_target(data, kind, lesson['student_id'], lesson['group_id'],
                           require_tariff=False)
            _lesson_interval(lesson)
            if lesson['status'] == 'scheduled' and check_overlap(
                    checked, lesson['date'], lesson['start_time'], duration):
                raise ValueError('Сохранённые занятия пересекаются.')
            ids.add(lesson_id)
            checked.append(lesson)
        except (KeyError, TypeError, ValueError) as error:
            raise StorageError(f'Некорректное занятие: {error}') from error


def _check_individual_change(data, student_id):
    """Нельзя отключить формат, пока есть незавершившиеся уроки этого типа."""
    now = datetime.now()
    for lesson in data['lessons']:
        if lesson['student_id'] == student_id and lesson['status'] == 'scheduled':
            _, end = _lesson_interval(lesson)
            if end > now:
                raise ValueError('Сначала отмените предстоящие индивидуальные занятия ученика.')


def add_lesson(lesson_type, date, start_time, *, student_id=None, group_id=None,
               path=DATABASE_PATH):
    """Создаём занятие с автоматической длительностью."""
    data = _load_student_data(path)
    _lesson_target(data, lesson_type, student_id, group_id)
    duration = DURATIONS[lesson_type]
    if check_overlap(data['lessons'], date, start_time, duration):
        raise ValueError('Занятие пересекается с другим занятием.')
    lesson_id = max((lesson['id'] for lesson in data['lessons']), default=0) + 1
    lesson = {'id': lesson_id, 'lesson_type': lesson_type, 'student_id': student_id,
              'group_id': group_id, 'date': date, 'start_time': start_time,
              'duration': duration, 'status': 'scheduled'}
    data['lessons'].append(lesson)
    save_data(data, path)
    return lesson


def _find_lesson(data, lesson_id):
    if type(lesson_id) is int:
        for lesson in data['lessons']:
            if lesson['id'] == lesson_id:
                return lesson
    raise ValueError('Такого занятия не существует.')


def edit_lesson(lesson_id, date, start_time, path=DATABASE_PATH):
    """Меняем только дату и время; исключаем сам урок из проверки."""
    data = _load_student_data(path)
    lesson = _find_lesson(data, lesson_id)
    if lesson['status'] == 'cancelled':
        raise ValueError('Отменённое занятие нельзя переносить.')
    _lesson_target(data, lesson['lesson_type'], lesson['student_id'], lesson['group_id'])
    if check_overlap(data['lessons'], date, start_time, lesson['duration'], lesson_id):
        raise ValueError('Занятие пересекается с другим занятием.')
    lesson.update(date=date, start_time=start_time)
    save_data(data, path)
    return lesson


def cancel_lesson(lesson_id, path=DATABASE_PATH):
    """Отмечаем занятие отменённым, не удаляя запись."""
    data = _load_student_data(path)
    lesson = _find_lesson(data, lesson_id)
    if lesson['status'] != 'cancelled':
        lesson['status'] = 'cancelled'
        save_data(data, path)
    return lesson


def show_schedule(path=DATABASE_PATH):
    """Возвращаем занятия по дате и времени с именем ученика или группы."""
    data = _load_student_data(path)
    lessons = sorted(data['lessons'], key=lambda x: (x['date'], x['start_time'], x['id']))
    result = []
    for lesson in lessons:
        name = _lesson_target(data, lesson['lesson_type'], lesson['student_id'],
                              lesson['group_id'], require_tariff=False)
        result.append(dict(lesson, target_name=name))
    return result
