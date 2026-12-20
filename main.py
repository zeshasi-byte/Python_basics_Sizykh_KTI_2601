"""Русскоязычное консольное меню CRM 1.1."""
from datetime import datetime, timedelta

import crm
from storage import DATABASE_PATH, StorageError


def menu(title, actions, back='Назад'):
    """Показываем меню, пока пользователь не выберет 0."""
    while True:
        print(f'\n{title}')
        for number, (label, action) in enumerate(actions, 1):
            print(f'{number}. {label}')
        print(f'0. {back}')
        choice = input('Выберите действие: ').strip()
        if choice == '0':
            return
        try:
            if not choice.isascii() or not choice.isdecimal():
                raise ValueError('Выберите номер из меню.')
            index = int(choice) - 1
            if not 0 <= index < len(actions):
                raise ValueError('Выберите номер из меню.')
            actions[index][1]()
        except ValueError as error:
            print(f'Ошибка: {error}')


def number(prompt):
    try:
        return int(input(prompt).strip())
    except ValueError:
        raise ValueError('Введите целое число.') from None


def field(label, current=None, optional=False):
    """При редактировании Enter сохраняет значение, минус очищает поле."""
    hint = f' [{current or "пусто"}]' if current is not None else ''
    value = input(f'{label}{hint}: ').strip()
    if current is not None and not value:
        return current
    if optional and value == '-':
        return ''
    return value


def choose_record(records, label):
    """Выбираем запись по показанному ID; 0 отменяет выбор."""
    if not records:
        print('Нет доступных записей.')
        return None
    record_id = number(f'ID {label} (0 — назад): ')
    if record_id == 0:
        return None
    for record in records:
        if record['id'] == record_id:
            return record
    raise ValueError('Запись с таким ID не найдена.')


def print_students(students, groups):
    if not students:
        print('Учеников пока нет.')
    for student in students:
        group_name = next((g['name'] for g in groups if g['id'] == student['group_id']), '—')
        individual = 'да' if student['individual_tariff_id'] == 1 else 'нет'
        print(f"\n[{student['id']}] {student['full_name']} | Уровень: {student['level'] or '—'}")
        print(f"  Индивидуально: {individual} | Группа: {group_name}")
        print(f"  Телефон: {student['phone'] or '—'} | Комментарий: {student['comment'] or '—'}")


def list_students(path):
    print_students(crm.show_students(path), crm.show_groups(path))


def student_form(path, student=None):
    if student is not None:
        print('Enter — оставить значение; - — очистить телефон, уровень или комментарий.')
    current = student or {}
    name = field('Имя и фамилия', current.get('full_name'))
    phone = field('Телефон (необязательно)', current.get('phone'), optional=True)
    level = field('Уровень (необязательно)', current.get('level'), optional=True)
    old_individual = current.get('individual_tariff_id') == 1
    hint = f' [сейчас: {"да" if old_individual else "нет"}]' if student else ''
    choice = input(f'Индивидуальные занятия: 1 — да, 2 — нет{hint}: ').strip()
    if choice == '' and student is not None:
        individual = old_individual
    elif choice in ('1', '2'):
        individual = choice == '1'
    else:
        raise ValueError('Выберите 1 или 2.')
    groups = crm.show_groups(path)
    print('Группы:')
    for group in groups:
        print(f"  [{group['id']}] {group['name']}")
    if not groups:
        print('  Групп пока нет.')
    old_group = current.get('group_id')
    hint = f' [сейчас: {old_group or 0}]' if student else ''
    choice = input(f'ID группы (0 — без группы){hint}: ').strip()
    if not choice and student is not None:
        group_id = old_group
    else:
        try:
            group_id = int(choice) or None
        except ValueError:
            raise ValueError('Введите ID группы или 0.') from None
    comment = field('Комментарий (необязательно)', current.get('comment'), optional=True)
    fields = dict(individual=individual, group_id=group_id, phone=phone,
                  level=level, comment=comment, path=path)
    if student is None:
        result = crm.add_student(name, **fields)
    else:
        result = crm.edit_student(student['id'], name, **fields)
    print(f"Ученик сохранён: [{result['id']}] {result['full_name']}")


def edit_student_menu(path):
    students = crm.show_students(path)
    print_students(students, crm.show_groups(path))
    student = choose_record(students, 'ученика')
    if student is not None:
        student_form(path, student)


def students_menu(path):
    menu('Ученики', [
        ('Показать учеников', lambda: list_students(path)),
        ('Добавить ученика', lambda: student_form(path)),
        ('Редактировать ученика', lambda: edit_student_menu(path)),
    ])


def list_tariffs(path):
    for tariff in crm.show_tariffs(path):
        unit = 'с ученика за занятие' if tariff['id'] == 2 else 'за занятие'
        print(f"[{tariff['id']}] {tariff['name']}: {tariff['price']} руб. {unit}")


def change_price(path, tariff_id):
    list_tariffs(path)
    price = number('Новая цена в рублях: ')
    crm.edit_tariff(tariff_id, price, path=path)
    print('Цена сохранена.')


def tariffs_menu(path):
    menu('Тарифы', [
        ('Показать тарифы', lambda: list_tariffs(path)),
        ('Изменить индивидуальную цену', lambda: change_price(path, 1)),
        ('Изменить групповую цену', lambda: change_price(path, 2)),
    ])


def print_groups(groups):
    if not groups:
        print('Групп пока нет.')
    for group in groups:
        print(f"[{group['id']}] {group['name']} | Уровень: {group['level'] or '—'}")
        for student in group['students']:
            print(f"  [{student['id']}] {student['full_name']}")
        if not group['students']:
            print('  Нет учеников.')


def create_group(path):
    name = field('Название группы')
    level = field('Уровень (необязательно)', optional=True)
    group = crm.add_group(name, level=level, path=path)
    print(f"Группа создана: [{group['id']}] {group['name']}")


def groups_menu(path):
    menu('Группы', [
        ('Показать группы и состав', lambda: print_groups(crm.show_groups(path))),
        ('Создать группу', lambda: create_group(path)),
    ])


def print_schedule(lessons):
    if not lessons:
        print('Занятий пока нет.')
    for lesson in lessons:
        start = datetime.fromisoformat(lesson['date'] + 'T' + lesson['start_time'])
        end = start + timedelta(minutes=lesson['duration'])
        end_label = end.strftime('%H:%M') if start.date() == end.date() else end.strftime('%Y-%m-%d %H:%M')
        kind = 'Индивидуальное' if lesson['lesson_type'] == 'individual' else 'Групповое'
        status = 'Отменено' if lesson['status'] == 'cancelled' else 'Запланировано'
        print(f"[{lesson['id']}] {lesson['date']} {lesson['start_time']}–{end_label} | "
              f"{lesson['target_name']} | {kind} | {status}")


def create_lesson(path):
    choice = input('Тип занятия: 1 — индивидуальное, 2 — групповое, 0 — назад: ').strip()
    if choice == '0':
        return
    if choice == '1':
        students = [s for s in crm.show_students(path) if s['individual_tariff_id'] == 1]
        print_students(students, crm.show_groups(path))
        target = choose_record(students, 'ученика')
        kind = 'individual'
    elif choice == '2':
        groups = crm.show_groups(path)
        print_groups(groups)
        target = choose_record(groups, 'группы')
        kind = 'group'
    else:
        raise ValueError('Выберите 1 или 2.')
    if target is None:
        return
    date = field('Дата (YYYY-MM-DD)')
    start = field('Время начала (HH:MM)')
    if kind == 'individual':
        lesson = crm.add_lesson(kind, date, start, student_id=target['id'], path=path)
    else:
        lesson = crm.add_lesson(kind, date, start, group_id=target['id'], path=path)
    print(f"Занятие создано: [{lesson['id']}], {lesson['duration']} мин.")


def change_lesson(path, cancel=False):
    lessons = crm.show_schedule(path)
    print_schedule(lessons)
    lesson = choose_record(lessons, 'занятия')
    if lesson is None:
        return
    if cancel:
        choice = input('Отменить занятие? 1 — да, 0 — нет: ').strip()
        if choice == '0':
            return
        if choice != '1':
            raise ValueError('Выберите 1 или 0.')
        crm.cancel_lesson(lesson['id'], path=path)
        print('Занятие отменено.')
    else:
        date = field('Новая дата (YYYY-MM-DD)', lesson['date'])
        start = field('Новое время (HH:MM)', lesson['start_time'])
        crm.edit_lesson(lesson['id'], date, start, path=path)
        print('Занятие перенесено.')


def schedule_menu(path):
    menu('Расписание', [
        ('Показать расписание', lambda: print_schedule(crm.show_schedule(path))),
        ('Добавить занятие', lambda: create_lesson(path)),
        ('Перенести занятие', lambda: change_lesson(path)),
        ('Отменить занятие', lambda: change_lesson(path, cancel=True)),
    ])


def main(path=DATABASE_PATH):
    try:
        # Проверяем все записи при запуске. Ошибочный файл не перезаписываем.
        crm.show_students(path)
        print('CRM преподавателя английского языка — версия 1.1')
        menu('Главное меню', [
            ('Ученики', lambda: students_menu(path)),
            ('Тарифы', lambda: tariffs_menu(path)),
            ('Группы', lambda: groups_menu(path)),
            ('Расписание', lambda: schedule_menu(path)),
        ], back='Выход')
    except StorageError as error:
        print(f'Ошибка хранения данных: {error}')
        print('Работа остановлена. Проверьте файл данных.')
        return 1
    except (EOFError, KeyboardInterrupt):
        print('\nРабота завершена.')
        return 0
    print('Работа завершена.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
