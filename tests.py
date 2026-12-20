"""Тесты хранения, тарифов, учеников, групп и расписания CRM 1.1."""
import json
import crm
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from storage import StorageError, load_data, save_data
from crm import show_tariffs, edit_tariff


class StorageTests(unittest.TestCase):
    def setUp(self):
        # Каждый тест использует собственную временную папку.
        self.folder = TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.path = Path(self.folder.name) / 'data' / 'database.json'

    def test_first_launch(self):
        data = load_data(self.path)
        expected = {
            'students': [],
            'tariffs': [
                {'id': 1, 'name': 'Индивидуальный', 'price': 0},
                {'id': 2, 'name': 'Групповой', 'price': 0},
            ],
            'groups': [],
            'lessons': [],
        }
        self.assertEqual(data, expected)
        self.assertEqual(json.loads(self.path.read_text(encoding='utf-8')), expected)

    def test_save_and_reload(self):
        data = load_data(self.path)
        data['students'].append({
            'id': 1, 'full_name': 'Иван Иванов', 'phone': '',
            'level': 'B1', 'individual_tariff_id': 1,
            'group_tariff_id': None, 'group_id': None, 'comment': '',
        })
        data['tariffs'][0]['price'] = 1800
        save_data(data, self.path)
        self.assertEqual(load_data(self.path), data)
        self.assertIn('Иван Иванов', self.path.read_text(encoding='utf-8'))

    def test_read_does_not_change_file(self):
        load_data(self.path)
        original = self.path.read_bytes()
        load_data(self.path)
        self.assertEqual(self.path.read_bytes(), original)

    def test_broken_json_is_preserved(self):
        self.path.parent.mkdir()
        original = b'{broken'
        self.path.write_bytes(original)
        with self.assertRaises(StorageError):
            load_data(self.path)
        self.assertEqual(self.path.read_bytes(), original)

    def test_invalid_structure_is_preserved(self):
        self.path.parent.mkdir()
        for original in (b'[]', b'{"students": []}',
                         b'{"students": {}, "tariffs": [], "groups": [], "lessons": []}',
                         b'{"version": 1, "students": [], "tariffs": [], "groups": [], "lessons": []}'):
            with self.subTest(original=original):
                self.path.write_bytes(original)
                with self.assertRaises(StorageError):
                    load_data(self.path)
                self.assertEqual(self.path.read_bytes(), original)

    def test_save_failure_preserves_previous_data(self):
        data = load_data(self.path)
        original = self.path.read_bytes()
        data['tariffs'][0]['price'] = 1800
        with patch('storage.os.replace', side_effect=OSError('Test write failure')):
            with self.assertRaises(StorageError):
                save_data(data, self.path)
        self.assertEqual(self.path.read_bytes(), original)
        self.assertEqual(list(self.path.parent.iterdir()), [self.path])

    def test_invalid_data_cannot_be_saved(self):
        load_data(self.path)
        original = self.path.read_bytes()
        with self.assertRaises(StorageError):
            save_data({'students': []}, self.path)
        self.assertEqual(self.path.read_bytes(), original)


class TariffTests(unittest.TestCase):
    def setUp(self):
        self.folder = TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.path = Path(self.folder.name) / 'database.json'
        load_data(self.path)

    def test_show_fixed_tariffs(self):
        original = self.path.read_bytes()
        self.assertEqual(show_tariffs(self.path), [
            {'id': 1, 'name': 'Индивидуальный', 'price': 0},
            {'id': 2, 'name': 'Групповой', 'price': 0},
        ])
        self.assertEqual(self.path.read_bytes(), original)

    def test_edit_individual_tariff(self):
        edit_tariff(1, 1800, self.path)
        self.assertEqual(show_tariffs(self.path)[0]['price'], 1800)
        self.assertEqual(show_tariffs(self.path)[1]['price'], 0)

    def test_edit_group_tariff(self):
        edit_tariff(2, 900, self.path)
        self.assertEqual(show_tariffs(self.path)[1]['price'], 900)
        self.assertEqual(show_tariffs(self.path)[0]['price'], 0)

    def test_zero_price_is_allowed(self):
        edit_tariff(1, 1800, self.path)
        edit_tariff(1, 0, self.path)
        self.assertEqual(show_tariffs(self.path)[0]['price'], 0)

    def test_invalid_price_is_rejected(self):
        original = self.path.read_bytes()
        for price in (-1, 1.5, '900', True, None):
            with self.subTest(price=price):
                with self.assertRaises(ValueError):
                    edit_tariff(1, price, self.path)
                self.assertEqual(self.path.read_bytes(), original)

    def test_unknown_tariff_is_rejected(self):
        original = self.path.read_bytes()
        for tariff_id in (0, 3, '1', 1.0, True, None):
            with self.subTest(tariff_id=tariff_id):
                with self.assertRaises(ValueError):
                    edit_tariff(tariff_id, 900, self.path)
                self.assertEqual(self.path.read_bytes(), original)

    def test_shared_tariff_keeps_student_links(self):
        data = load_data(self.path)
        for student_id in (1, 2):
            data['students'].append({
                'id': student_id, 'full_name': f'Ученик {student_id}',
                'phone': '', 'level': '', 'individual_tariff_id': 1,
                'group_tariff_id': None, 'group_id': None, 'comment': '',
            })
        save_data(data, self.path)
        edit_tariff(1, 1800, self.path)
        updated = load_data(self.path)
        self.assertEqual(updated['students'], data['students'])
        self.assertEqual(updated['groups'], data['groups'])
        self.assertEqual(updated['lessons'], data['lessons'])
        prices = {tariff['id']: tariff['price'] for tariff in updated['tariffs']}
        for student in updated['students']:
            self.assertEqual(prices[student['individual_tariff_id']], 1800)

    def test_invalid_tariff_data_is_preserved(self):
        for tariffs in ([], [{'id': 1, 'name': 'Индивидуальный', 'price': 0}],
                        [{'id': 1, 'name': 'Индивидуальный', 'price': -1},
                         {'id': 2, 'name': 'Групповой', 'price': 0}],
                        [{'id': 1, 'name': 'Индивидуальный', 'price': 0},
                         {'id': 1, 'name': 'Групповой', 'price': 0}],
                        [None, None]):
            with self.subTest(tariffs=tariffs):
                data = load_data(self.path)
                data['tariffs'] = tariffs
                save_data(data, self.path)
                original = self.path.read_bytes()
                with self.assertRaises(StorageError):
                    show_tariffs(self.path)
                with self.assertRaises(StorageError):
                    edit_tariff(1, 900, self.path)
                self.assertEqual(self.path.read_bytes(), original)

    def test_failed_edit_preserves_file(self):
        original = self.path.read_bytes()
        with patch('storage.os.replace', side_effect=OSError('Test write failure')):
            with self.assertRaises(StorageError):
                edit_tariff(1, 900, self.path)
        self.assertEqual(self.path.read_bytes(), original)


class StudentTests(unittest.TestCase):
    def setUp(self):
        self.folder = TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.path = Path(self.folder.name) / 'database.json'
        data = load_data(self.path)
        # Группы пока создаём как тестовые данные: их функции — блок 4.
        data['groups'] = [
            {'id': 1, 'name': 'B1', 'level': 'B1'},
            {'id': 2, 'name': 'B2', 'level': 'B2'},
        ]
        save_data(data, self.path)

    def test_empty_students(self):
        original = self.path.read_bytes()
        self.assertEqual(crm.show_students(self.path), [])
        self.assertEqual(self.path.read_bytes(), original)

    def test_add_individual_student(self):
        student = crm.add_student('  Иван Иванов  ', individual=True,
                                  phone='123', level='B1', comment='Заметка', path=self.path)
        expected = {'id': 1, 'full_name': 'Иван Иванов', 'phone': '123',
                    'level': 'B1', 'individual_tariff_id': 1,
                    'group_tariff_id': None, 'group_id': None, 'comment': 'Заметка'}
        self.assertEqual(student, expected)
        self.assertEqual(crm.show_students(self.path), [expected])

    def test_add_group_student(self):
        student = crm.add_student('Анна Петрова', group_id=1, path=self.path)
        self.assertIsNone(student['individual_tariff_id'])
        self.assertEqual(student['group_tariff_id'], 2)
        self.assertEqual(student['group_id'], 1)

    def test_add_combined_student(self):
        student = crm.add_student('Олег Сидоров', individual=True, group_id=2, path=self.path)
        self.assertEqual((student['individual_tariff_id'], student['group_tariff_id'],
                          student['group_id']), (1, 2, 2))

    def test_unique_ids_and_order(self):
        for name in ('Иван Иванов', 'Иван Иванов', 'Анна Петрова'):
            crm.add_student(name, individual=True, path=self.path)
        self.assertEqual([s['id'] for s in crm.show_students(self.path)], [1, 2, 3])

    def test_edit_student_and_transfer(self):
        crm.add_student('Иван Иванов', individual=True, group_id=1, path=self.path)
        other = crm.add_student('Анна Петрова', group_id=1, path=self.path)
        edited = crm.edit_student(1, 'Иван Петров', individual=True, group_id=2,
                                  phone='456', level='B2', comment='Новый', path=self.path)
        self.assertEqual(edited['id'], 1)
        self.assertEqual(edited['full_name'], 'Иван Петров')
        self.assertEqual((edited['group_id'], edited['group_tariff_id']), (2, 2))
        self.assertEqual((edited['phone'], edited['level'], edited['comment']), ('456', 'B2', 'Новый'))
        self.assertEqual(crm.show_students(self.path), [edited, other])

    def test_leave_group(self):
        crm.add_student('Иван Иванов', group_id=1, path=self.path)
        edited = crm.edit_student(1, 'Иван Иванов', individual=True, path=self.path)
        self.assertEqual((edited['individual_tariff_id'], edited['group_tariff_id'],
                          edited['group_id']), (1, None, None))
        self.assertEqual(crm.show_students(self.path), [edited])

    def test_invalid_student_input(self):
        original = self.path.read_bytes()
        for name, options in [('', {'individual': True}), ('  ', {'individual': True}),
                              (None, {'individual': True}), ('Иван', {}),
                              ('Иван', {'group_id': 99}), ('Иван', {'group_id': True}),
                              ('Иван', {'group_id': '1'}), ('Иван', {'individual': 1}),
                              ('Иван', {'individual': True, 'phone': 123})]:
            with self.subTest(name=name, options=options):
                with self.assertRaises(ValueError):
                    crm.add_student(name, path=self.path, **options)
                self.assertEqual(self.path.read_bytes(), original)

    def test_invalid_edit_preserves_file(self):
        crm.add_student('Иван Иванов', group_id=1, path=self.path)
        original = self.path.read_bytes()
        for sid, options in [(99, {'individual': True}), (True, {'individual': True}),
                             (1, {}), (1, {'group_id': 99})]:
            with self.subTest(sid=sid, options=options):
                with self.assertRaises(ValueError):
                    crm.edit_student(sid, 'Иван Иванов', path=self.path, **options)
                self.assertEqual(self.path.read_bytes(), original)

    def test_invalid_stored_student_preserved(self):
        student = crm.add_student('Иван Иванов', individual=True, path=self.path)
        for changes in ({'group_tariff_id': 2}, {'individual_tariff_id': True},
                        {'group_id': 99, 'group_tariff_id': 2}, {'full_name': ''},
                        {'individual_tariff_id': None}, {'id': 0}):
            with self.subTest(changes=changes):
                data = load_data(self.path)
                data['students'] = [dict(student, **changes)]
                save_data(data, self.path)
                original = self.path.read_bytes()
                with self.assertRaises(StorageError):
                    crm.show_students(self.path)
                with self.assertRaises(StorageError):
                    crm.add_student('Анна Петрова', individual=True, path=self.path)
                self.assertEqual(self.path.read_bytes(), original)
        data['students'] = [student, student]
        save_data(data, self.path)
        with self.assertRaises(StorageError):
            crm.show_students(self.path)

    def test_failed_student_save_preserves_file(self):
        crm.add_student('Иван Иванов', individual=True, path=self.path)
        original = self.path.read_bytes()
        with patch('storage.os.replace', side_effect=OSError('Test write failure')):
            with self.assertRaises(StorageError):
                crm.add_student('Анна Петрова', individual=True, path=self.path)
            with self.assertRaises(StorageError):
                crm.edit_student(1, 'Иван Петров', individual=True, path=self.path)
        self.assertEqual(self.path.read_bytes(), original)


class GroupTests(unittest.TestCase):
    def setUp(self):
        self.folder = TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.path = Path(self.folder.name) / 'database.json'
        load_data(self.path)

    def test_empty_groups(self):
        original = self.path.read_bytes()
        self.assertEqual(crm.show_groups(self.path), [])
        self.assertEqual(self.path.read_bytes(), original)

    def test_add_group_and_reload(self):
        group = crm.add_group('  English B1  ', level=' B1 ', path=self.path)
        self.assertEqual(group, {'id': 1, 'name': 'English B1', 'level': 'B1'})
        self.assertEqual(load_data(self.path)['groups'], [group])
        self.assertEqual(crm.show_groups(self.path), [dict(group, students=[])])

    def test_group_ids_and_optional_level(self):
        for name in ('English B1', 'English B2', 'English A2'):
            crm.add_group(name, path=self.path)
        groups = crm.show_groups(self.path)
        self.assertEqual([g['id'] for g in groups], [1, 2, 3])
        self.assertTrue(all(g['level'] == '' for g in groups))

    def test_group_membership_is_derived(self):
        crm.add_group('B1', path=self.path)
        crm.add_group('B2', path=self.path)
        anna = crm.add_student('Анна', group_id=1, path=self.path)
        ivan = crm.add_student('Иван', individual=True, group_id=1, path=self.path)
        crm.add_student('Олег', individual=True, path=self.path)
        original = self.path.read_bytes()
        groups = crm.show_groups(self.path)
        self.assertEqual(groups[0]['students'], [anna, ivan])
        self.assertEqual(groups[1]['students'], [])
        self.assertEqual(self.path.read_bytes(), original)
        self.assertTrue(all('students' not in g for g in load_data(self.path)['groups']))

    def test_transfer_and_leave_update_membership(self):
        crm.add_group('B1', path=self.path)
        crm.add_group('B2', path=self.path)
        crm.add_student('Анна', group_id=1, path=self.path)
        moved = crm.edit_student(1, 'Анна', group_id=2, path=self.path)
        groups = crm.show_groups(self.path)
        self.assertEqual(groups[0]['students'], [])
        self.assertEqual(groups[1]['students'], [moved])
        self.assertEqual(moved['group_tariff_id'], 2)
        crm.edit_student(1, 'Анна', individual=True, path=self.path)
        self.assertTrue(all(not g['students'] for g in crm.show_groups(self.path)))

    def test_group_size_not_limited(self):
        crm.add_group('B1', path=self.path)
        for i in range(5):
            crm.add_student(f'Ученик {i}', group_id=1, path=self.path)
        self.assertEqual(len(crm.show_groups(self.path)[0]['students']), 5)

    def test_invalid_group_input(self):
        original = self.path.read_bytes()
        for name, level in (('', ''), ('  ', ''), (None, ''), ('B1', 1)):
            with self.subTest(name=name, level=level):
                with self.assertRaises(ValueError):
                    crm.add_group(name, level=level, path=self.path)
                self.assertEqual(self.path.read_bytes(), original)

    def test_invalid_stored_group_preserved(self):
        good = {'id': 1, 'name': 'B1', 'level': ''}
        for groups in ([None], [dict(good, id=True)], [dict(good, id=0)],
                       [dict(good, name=' ')], [dict(good, level=1)],
                       [dict(good, id=1), good], [{'id': 1, 'name': 'B1'}]):
            with self.subTest(groups=groups):
                data = load_data(self.path)
                data['groups'] = groups
                save_data(data, self.path)
                original = self.path.read_bytes()
                for action in (lambda: crm.show_groups(self.path),
                               lambda: crm.add_group('B2', path=self.path),
                               lambda: crm.show_students(self.path)):
                    with self.assertRaises(StorageError):
                        action()
                self.assertEqual(self.path.read_bytes(), original)

    def test_failed_group_save_preserves_file(self):
        crm.add_group('B1', path=self.path)
        original = self.path.read_bytes()
        with patch('storage.os.replace', side_effect=OSError('Test write failure')):
            with self.assertRaises(StorageError):
                crm.add_group('B2', path=self.path)
        self.assertEqual(self.path.read_bytes(), original)



class ScheduleTests(unittest.TestCase):
    def setUp(self):
        self.folder = TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.path = Path(self.folder.name) / 'database.json'
        crm.add_group('B1', path=self.path)
        crm.add_student('Иван', individual=True, group_id=1, path=self.path)
        crm.add_student('Анна', group_id=1, path=self.path)
        self.day = '2099-12-21'

    def individual(self, time='14:00', date=None):
        return crm.add_lesson('individual', date or self.day, time,
                              student_id=1, path=self.path)

    def group(self, time='15:00', date=None):
        return crm.add_lesson('group', date or self.day, time,
                              group_id=1, path=self.path)

    def test_empty_schedule(self):
        original = self.path.read_bytes()
        self.assertEqual(crm.show_schedule(self.path), [])
        self.assertEqual(self.path.read_bytes(), original)

    def test_create_and_reload(self):
        first = self.individual()
        second = self.group()
        self.assertEqual(first, {'id': 1, 'lesson_type': 'individual',
                                'student_id': 1, 'group_id': None,
                                'date': self.day, 'start_time': '14:00',
                                'duration': 60, 'status': 'scheduled'})
        self.assertEqual((second['id'], second['duration'], second['student_id'],
                          second['group_id']), (2, 90, None, 1))
        self.assertEqual(load_data(self.path)['lessons'], [first, second])

    def test_invalid_target_or_format(self):
        original = self.path.read_bytes()
        for kind, kwargs in [('individual', {'student_id': 2}),
                             ('individual', {'student_id': 99}),
                             ('individual', {'student_id': True}),
                             ('individual', {'student_id': 1, 'group_id': 1}),
                             ('individual', {}), ('group', {'student_id': 1}),
                             ('group', {'group_id': 99}),
                             ('group', {'group_id': 1, 'student_id': 1}),
                             ('other', {'group_id': 1})]:
            with self.subTest(kind=kind, kwargs=kwargs):
                with self.assertRaises(ValueError):
                    crm.add_lesson(kind, self.day, '14:00', path=self.path, **kwargs)
                self.assertEqual(self.path.read_bytes(), original)

    def test_invalid_date_time(self):
        original = self.path.read_bytes()
        for date, time in [('2099-02-29', '14:00'), ('2099-1-01', '14:00'),
                           (self.day, '24:00'), (self.day, '9:00'),
                           (self.day, '14:60'), (None, '14:00'),
                           (self.day, 1400), (self.day, '14:00:00')]:
            with self.subTest(date=date, time=time):
                with self.assertRaises(ValueError):
                    crm.add_lesson('individual', date, time, student_id=1, path=self.path)
                self.assertEqual(self.path.read_bytes(), original)

    def test_overlap_and_adjacent(self):
        self.individual()
        original = self.path.read_bytes()
        for time in ('13:00', '13:59', '14:00', '14:30'):
            with self.subTest(time=time):
                with self.assertRaises(ValueError):
                    self.group(time)
                self.assertEqual(self.path.read_bytes(), original)
        self.group('12:30')
        self.group('15:00')
        self.group('14:00', '2099-12-22')

    def test_overlap_across_midnight(self):
        self.group('23:30')
        with self.assertRaises(ValueError):
            self.individual('00:30', '2099-12-22')
        self.individual('01:00', '2099-12-22')

    def test_edit_lesson(self):
        self.individual()
        self.group('16:00')
        moved = crm.edit_lesson(1, self.day, '14:30', path=self.path)
        self.assertEqual((moved['id'], moved['start_time'], moved['duration']), (1, '14:30', 60))
        original = self.path.read_bytes()
        with self.assertRaises(ValueError):
            crm.edit_lesson(1, self.day, '15:30', path=self.path)
        self.assertEqual(self.path.read_bytes(), original)
        self.assertEqual(crm.edit_lesson(1, self.day, '14:30', path=self.path), moved)

    def test_cancel_frees_time(self):
        self.individual()
        cancelled = crm.cancel_lesson(1, path=self.path)
        self.assertEqual(cancelled['status'], 'cancelled')
        original = self.path.read_bytes()
        self.assertEqual(crm.cancel_lesson(1, path=self.path), cancelled)
        with self.assertRaises(ValueError):
            crm.edit_lesson(1, self.day, '17:00', path=self.path)
        self.assertEqual(self.path.read_bytes(), original)
        self.assertEqual(self.group('14:00')['id'], 2)

    def test_unknown_lesson(self):
        original = self.path.read_bytes()
        for lesson_id in (99, True, 0):
            with self.assertRaises(ValueError):
                crm.edit_lesson(lesson_id, self.day, '14:00', path=self.path)
            with self.assertRaises(ValueError):
                crm.cancel_lesson(lesson_id, path=self.path)
        self.assertEqual(self.path.read_bytes(), original)

    def test_schedule_order_and_names(self):
        self.group('16:00')
        self.individual('14:00')
        self.group('10:00', '2099-12-20')
        crm.cancel_lesson(3, path=self.path)
        original = self.path.read_bytes()
        schedule = crm.show_schedule(self.path)
        self.assertEqual([x['id'] for x in schedule], [3, 2, 1])
        self.assertEqual([x['target_name'] for x in schedule], ['B1', 'Иван', 'B1'])
        self.assertEqual(schedule[0]['status'], 'cancelled')
        self.assertEqual(self.path.read_bytes(), original)
        self.assertTrue(all('target_name' not in x for x in load_data(self.path)['lessons']))

    def test_disable_individual_requires_cancel(self):
        self.individual()
        original = self.path.read_bytes()
        with self.assertRaises(ValueError):
            crm.edit_student(1, 'Иван', group_id=1, path=self.path)
        self.assertEqual(self.path.read_bytes(), original)
        crm.cancel_lesson(1, path=self.path)
        crm.edit_student(1, 'Иван', group_id=1, path=self.path)
        self.assertEqual(crm.show_schedule(self.path)[0]['status'], 'cancelled')

    def test_past_lesson_remains_after_format_change(self):
        self.individual(date='2000-01-01')
        crm.edit_student(1, 'Иван', group_id=1, path=self.path)
        self.assertEqual(crm.show_schedule(self.path)[0]['target_name'], 'Иван')
        with self.assertRaises(ValueError):
            crm.edit_lesson(1, self.day, '14:00', path=self.path)

    def test_invalid_stored_lessons_preserved(self):
        good = self.individual()
        for lessons in ([dict(good, duration=90)], [dict(good, student_id=99)],
                        [dict(good, status='other')], [dict(good, date='bad')],
                        [good, good], [good, dict(good, id=2)], [None]):
            with self.subTest(lessons=lessons):
                data = load_data(self.path)
                data['lessons'] = lessons
                save_data(data, self.path)
                original = self.path.read_bytes()
                with self.assertRaises(StorageError):
                    crm.show_schedule(self.path)
                self.assertEqual(self.path.read_bytes(), original)

    def test_failed_schedule_save_preserves_file(self):
        self.individual()
        original = self.path.read_bytes()
        with patch('storage.os.replace', side_effect=OSError('Test write failure')):
            for action in (lambda: self.group(),
                           lambda: crm.edit_lesson(1, self.day, '17:00', path=self.path),
                           lambda: crm.cancel_lesson(1, path=self.path)):
                with self.assertRaises(StorageError):
                    action()
                self.assertEqual(self.path.read_bytes(), original)

class MenuTests(unittest.TestCase):
    def setUp(self):
        self.folder = TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.path = Path(self.folder.name) / 'database.json'

    def run_menu(self, answers):
        from main import main
        from io import StringIO
        from contextlib import redirect_stdout
        output = StringIO()
        with patch('builtins.input', side_effect=answers), redirect_stdout(output):
            result = main(self.path)
        return result, output.getvalue()

    def test_menu_first_launch_and_navigation(self):
        result, text = self.run_menu(['1', '1', '0', '2', '1', '0',
                                      '3', '1', '0', '4', '1', '0', '0'])
        self.assertEqual(result, 0)
        self.assertTrue(self.path.exists())
        for word in ('Ученики', 'Тарифы', 'Группы', 'Расписание', 'Индивидуальный'):
            self.assertIn(word, text)

    def test_menu_prices(self):
        self.run_menu(['2', '2', '1800', '3', '900', '1', '0', '0'])
        self.assertEqual([t['price'] for t in crm.show_tariffs(self.path)], [1800, 900])

    def test_menu_groups_and_students(self):
        self.run_menu(['3', '2', 'English B1', 'B1', '0',
                       '1', '2', 'Иван Иванов', '123', 'B1', '1', '1', 'Заметка', '1', '0', '0'])
        student = crm.show_students(self.path)[0]
        self.assertEqual((student['individual_tariff_id'], student['group_tariff_id'],
                          student['group_id']), (1, 2, 1))
        self.assertEqual(crm.show_groups(self.path)[0]['students'], [student])

    def test_menu_edit_keeps_values(self):
        crm.add_group('B1', path=self.path)
        crm.add_student('Иван', individual=True, group_id=1, phone='123',
                        level='B1', comment='Заметка', path=self.path)
        self.run_menu(['1', '3', '1', '', '', 'B2', '', '', '', '0', '0'])
        student = crm.show_students(self.path)[0]
        self.assertEqual((student['full_name'], student['phone'], student['level'],
                          student['individual_tariff_id'], student['group_id'], student['comment']),
                         ('Иван', '123', 'B2', 1, 1, 'Заметка'))

    def test_menu_clear_optional_fields(self):
        crm.add_group('B1', path=self.path)
        crm.add_student('Иван', individual=True, group_id=1, phone='123',
                        level='B1', comment='Заметка', path=self.path)
        self.run_menu(['1', '3', '1', '', '-', '-', '', '0', '-', '0', '0'])
        student = crm.show_students(self.path)[0]
        self.assertEqual((student['phone'], student['level'], student['group_id'],
                          student['group_tariff_id'], student['comment']), ('', '', None, None, ''))

    def test_menu_schedule_and_conflict(self):
        crm.add_student('Иван', individual=True, path=self.path)
        crm.add_group('B1', path=self.path)
        _, text = self.run_menu(['4', '2', '1', '1', '2030-01-01', '14:00',
                                 '2', '2', '1', '2030-01-01', '14:30',
                                 '2', '2', '1', '2030-01-01', '15:00',
                                 '3', '2', '', '16:00', '4', '1', '1', '1', '0', '0'])
        self.assertIn('пересекается', text)
        self.assertIn('Отменено', text)
        self.assertIn('16:00', text)
        lessons = crm.show_schedule(self.path)
        self.assertEqual([(x['status'], x['start_time']) for x in lessons],
                         [('cancelled', '14:00'), ('scheduled', '16:00')])

    def test_menu_invalid_input_recovers(self):
        _, text = self.run_menu(['9', '2', '2', 'abc', '2', '-1', '2', '100', '0', '0'])
        self.assertIn('Ошибка', text)
        self.assertEqual(crm.show_tariffs(self.path)[0]['price'], 100)

    def test_menu_corrupt_file_preserved(self):
        self.path.write_text('{broken', encoding='utf-8')
        original = self.path.read_bytes()
        result, text = self.run_menu([])
        self.assertEqual(result, 1)
        self.assertIn('Ошибка', text)
        self.assertEqual(self.path.read_bytes(), original)

    def test_menu_eof(self):
        from main import main
        from io import StringIO
        from contextlib import redirect_stdout
        with patch('builtins.input', side_effect=EOFError), redirect_stdout(StringIO()):
            self.assertEqual(main(self.path), 0)


if __name__ == '__main__':
    unittest.main()
