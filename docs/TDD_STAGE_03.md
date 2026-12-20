# TDD — блок 3: ученики

Основа: BR-01–05, BR-15–16 спецификации CRM 1.1. Добавлено 11 тестовых методов. Старые 16 тестов сохранены. Тестовые группы создаются непосредственно в временном JSON, поскольку операции групп относятся к следующему блоку.

## RED → GREEN → REFACTOR

1. RED: добавлены тесты до создания функций. 16 старых тестов прошли; 11 новых методов не прошли (19 ошибок с учётом под-тестов).
2. GREEN: реализованы три операции и проверка карточек. Все 27 тестов прошли.
3. REFACTOR: поиск существующей группы вынесен в `_group_exists()`, поведение не изменилось. Все 27 тестов прошли повторно.

## Решения для текущей реализации

- ID ученика: максимальный ID + 1, начиная с 1; одинаковые имена разрешены.
- Хотя бы один формат обучения обязателен. Выход из единственной группы требует выбора индивидуального формата или другой группы.
- ID тарифов назначаются автоматически, пользователь не вводит их напрямую.
- Имя — непустая строка; телефон, уровень и комментарий — строки, могут быть пустыми. Пробелы по краям удаляются.
- `edit_student()` принимает все поля карточки, а не отдельные изменения. ID сохраняется.
- Проверка отключения индивидуального формата при существующих занятиях отложена до блока 5. Общая спецификация и схема не изменены.
- Ошибки ввода: ValueError; повреждённые записи учеников и ошибки хранения: StorageError. Проверка записей групп и занятий — в следующих блоках.

## Фактические журналы запусков

### RED

```text
test_broken_json_is_preserved (tests.StorageTests.test_broken_json_is_preserved) ... ok
test_first_launch (tests.StorageTests.test_first_launch) ... ok
test_invalid_data_cannot_be_saved (tests.StorageTests.test_invalid_data_cannot_be_saved) ... ok
test_invalid_structure_is_preserved (tests.StorageTests.test_invalid_structure_is_preserved) ... ok
test_read_does_not_change_file (tests.StorageTests.test_read_does_not_change_file) ... ok
test_save_and_reload (tests.StorageTests.test_save_and_reload) ... ok
test_save_failure_preserves_previous_data (tests.StorageTests.test_save_failure_preserves_previous_data) ... ok
test_add_combined_student (tests.StudentTests.test_add_combined_student) ... ERROR
test_add_group_student (tests.StudentTests.test_add_group_student) ... ERROR
test_add_individual_student (tests.StudentTests.test_add_individual_student) ... ERROR
test_edit_student_and_transfer (tests.StudentTests.test_edit_student_and_transfer) ... ERROR
test_empty_students (tests.StudentTests.test_empty_students) ... ERROR
test_failed_student_save_preserves_file (tests.StudentTests.test_failed_student_save_preserves_file) ... ERROR
test_invalid_edit_preserves_file (tests.StudentTests.test_invalid_edit_preserves_file) ... ERROR
test_invalid_stored_student_preserved (tests.StudentTests.test_invalid_stored_student_preserved) ... ERROR
test_invalid_student_input (tests.StudentTests.test_invalid_student_input) ... 
  test_invalid_student_input (tests.StudentTests.test_invalid_student_input) (name='', options={'individual': True}) ... ERROR
  test_invalid_student_input (tests.StudentTests.test_invalid_student_input) (name='  ', options={'individual': True}) ... ERROR
  test_invalid_student_input (tests.StudentTests.test_invalid_student_input) (name=None, options={'individual': True}) ... ERROR
  test_invalid_student_input (tests.StudentTests.test_invalid_student_input) (name='Иван', options={}) ... ERROR
  test_invalid_student_input (tests.StudentTests.test_invalid_student_input) (name='Иван', options={'group_id': 99}) ... ERROR
  test_invalid_student_input (tests.StudentTests.test_invalid_student_input) (name='Иван', options={'group_id': True}) ... ERROR
  test_invalid_student_input (tests.StudentTests.test_invalid_student_input) (name='Иван', options={'group_id': '1'}) ... ERROR
  test_invalid_student_input (tests.StudentTests.test_invalid_student_input) (name='Иван', options={'individual': 1}) ... ERROR
  test_invalid_student_input (tests.StudentTests.test_invalid_student_input) (name='Иван', options={'individual': True, 'phone': 123}) ... ERROR
test_leave_group (tests.StudentTests.test_leave_group) ... ERROR
test_unique_ids_and_order (tests.StudentTests.test_unique_ids_and_order) ... ERROR
test_edit_group_tariff (tests.TariffTests.test_edit_group_tariff) ... ok
test_edit_individual_tariff (tests.TariffTests.test_edit_individual_tariff) ... ok
test_failed_edit_preserves_file (tests.TariffTests.test_failed_edit_preserves_file) ... ok
test_invalid_price_is_rejected (tests.TariffTests.test_invalid_price_is_rejected) ... ok
test_invalid_tariff_data_is_preserved (tests.TariffTests.test_invalid_tariff_data_is_preserved) ... ok
test_shared_tariff_keeps_student_links (tests.TariffTests.test_shared_tariff_keeps_student_links) ... ok
test_show_fixed_tariffs (tests.TariffTests.test_show_fixed_tariffs) ... ok
test_unknown_tariff_is_rejected (tests.TariffTests.test_unknown_tariff_is_rejected) ... ok
test_zero_price_is_allowed (tests.TariffTests.test_zero_price_is_allowed) ... ok

======================================================================
ERROR: test_add_combined_student (tests.StudentTests.test_add_combined_student)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/mnt/data/crm-1.1-stage-03/tests.py", line 213, in test_add_combined_student
    student = crm.add_student('Олег Сидоров', individual=True, group_id=2, path=self.path)
              ^^^^^^^^^^^^^^^
AttributeError: module 'crm' has no attribute 'add_student'

======================================================================
ERROR: test_add_group_student (tests.StudentTests.test_add_group_student)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/mnt/data/crm-1.1-stage-03/tests.py", line 207, in test_add_group_student
    student = crm.add_student('Анна Петрова', group_id=1, path=self.path)
              ^^^^^^^^^^^^^^^
AttributeError: module 'crm' has no attribute 'add_student'

======================================================================
ERROR: test_add_individual_student (tests.StudentTests.test_add_individual_student)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/mnt/data/crm-1.1-stage-03/tests.py", line 198, in test_add_individual_student
    student = crm.add_student('  Иван Иванов  ', individual=True,
              ^^^^^^^^^^^^^^^
AttributeError: module 'crm' has no attribute 'add_student'

======================================================================
ERROR: test_edit_student_and_transfer (tests.StudentTests.test_edit_student_and_transfer)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/mnt/data/crm-1.1-stage-03/tests.py", line 223, in test_edit_student_and_transfer
    crm.add_student('Иван Иванов', individual=True, group_id=1, path=self.path)
    ^^^^^^^^^^^^^^^
AttributeError: module 'crm' has no attribute 'add_student'

======================================================================
ERROR: test_empty_students (tests.StudentTests.test_empty_students)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/mnt/data/crm-1.1-stage-03/tests.py", line 194, in test_empty_students
    self.assertEqual(crm.show_students(self.path), [])
                     ^^^^^^^^^^^^^^^^^
AttributeError: module 'crm' has no attribute 'show_students'

======================================================================
ERROR: test_failed_student_save_preserves_file (tests.StudentTests.test_failed_student_save_preserves_file)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/mnt/data/crm-1.1-stage-03/tests.py", line 283, in test_failed_student_save_preserves_file
    crm.add_student('Иван Иванов', individual=True, path=self.path)
    ^^^^^^^^^^^^^^^
AttributeError: module 'crm' has no attribute 'add_student'

======================================================================
ERROR: test_invalid_edit_preserves_file (tests.StudentTests.test_invalid_edit_preserves_file)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/mnt/data/crm-1.1-stage-03/tests.py", line 253, in test_invalid_edit_preserves_file
    crm.add_student('Иван Иванов', group_id=1, path=self.path)
    ^^^^^^^^^^^^^^^
AttributeError: module 'crm' has no attribute 'add_student'

======================================================================
ERROR: test_invalid_stored_student_preserved (tests.StudentTests.test_invalid_stored_student_preserved)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/mnt/data/crm-1.1-stage-03/tests.py", line 263, in test_invalid_stored_student_preserved
    student = crm.add_student('Иван Иванов', individual=True, path=self.path)
              ^^^^^^^^^^^^^^^
AttributeError: module 'crm' has no attribute 'add_student'

======================================================================
ERROR: test_invalid_student_input (tests.StudentTests.test_invalid_student_input) (name='', options={'individual': True})
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/mnt/data/crm-1.1-stage-03/tests.py", line 249, in test_invalid_student_input
    crm.add_student(name, path=self.path, **options)
    ^^^^^^^^^^^^^^^
AttributeError: module 'crm' has no attribute 'add_student'

======================================================================
ERROR: test_invalid_student_input (tests.StudentTests.test_invalid_student_input) (name='  ', options={'individual': True})
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/mnt/data/crm-1.1-stage-03/tests.py", line 249, in test_invalid_student_input
    crm.add_student(name, path=self.path, **options)
    ^^^^^^^^^^^^^^^
AttributeError: module 'crm' has no attribute 'add_student'

======================================================================
ERROR: test_invalid_student_input (tests.StudentTests.test_invalid_student_input) (name=None, options={'individual': True})
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/mnt/data/crm-1.1-stage-03/tests.py", line 249, in test_invalid_student_input
    crm.add_student(name, path=self.path, **options)
    ^^^^^^^^^^^^^^^
AttributeError: module 'crm' has no attribute 'add_student'

======================================================================
ERROR: test_invalid_student_input (tests.StudentTests.test_invalid_student_input) (name='Иван', options={})
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/mnt/data/crm-1.1-stage-03/tests.py", line 249, in test_invalid_student_input
    crm.add_student(name, path=self.path, **options)
    ^^^^^^^^^^^^^^^
AttributeError: module 'crm' has no attribute 'add_student'

======================================================================
ERROR: test_invalid_student_input (tests.StudentTests.test_invalid_student_input) (name='Иван', options={'group_id': 99})
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/mnt/data/crm-1.1-stage-03/tests.py", line 249, in test_invalid_student_input
    crm.add_student(name, path=self.path, **options)
    ^^^^^^^^^^^^^^^
AttributeError: module 'crm' has no attribute 'add_student'

======================================================================
ERROR: test_invalid_student_input (tests.StudentTests.test_invalid_student_input) (name='Иван', options={'group_id': True})
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/mnt/data/crm-1.1-stage-03/tests.py", line 249, in test_invalid_student_input
    crm.add_student(name, path=self.path, **options)
    ^^^^^^^^^^^^^^^
AttributeError: module 'crm' has no attribute 'add_student'

======================================================================
ERROR: test_invalid_student_input (tests.StudentTests.test_invalid_student_input) (name='Иван', options={'group_id': '1'})
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/mnt/data/crm-1.1-stage-03/tests.py", line 249, in test_invalid_student_input
    crm.add_student(name, path=self.path, **options)
    ^^^^^^^^^^^^^^^
AttributeError: module 'crm' has no attribute 'add_student'

======================================================================
ERROR: test_invalid_student_input (tests.StudentTests.test_invalid_student_input) (name='Иван', options={'individual': 1})
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/mnt/data/crm-1.1-stage-03/tests.py", line 249, in test_invalid_student_input
    crm.add_student(name, path=self.path, **options)
    ^^^^^^^^^^^^^^^
AttributeError: module 'crm' has no attribute 'add_student'

======================================================================
ERROR: test_invalid_student_input (tests.StudentTests.test_invalid_student_input) (name='Иван', options={'individual': True, 'phone': 123})
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/mnt/data/crm-1.1-stage-03/tests.py", line 249, in test_invalid_student_input
    crm.add_student(name, path=self.path, **options)
    ^^^^^^^^^^^^^^^
AttributeError: module 'crm' has no attribute 'add_student'

======================================================================
ERROR: test_leave_group (tests.StudentTests.test_leave_group)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/mnt/data/crm-1.1-stage-03/tests.py", line 234, in test_leave_group
    crm.add_student('Иван Иванов', group_id=1, path=self.path)
    ^^^^^^^^^^^^^^^
AttributeError: module 'crm' has no attribute 'add_student'

======================================================================
ERROR: test_unique_ids_and_order (tests.StudentTests.test_unique_ids_and_order)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/mnt/data/crm-1.1-stage-03/tests.py", line 219, in test_unique_ids_and_order
    crm.add_student(name, individual=True, path=self.path)
    ^^^^^^^^^^^^^^^
AttributeError: module 'crm' has no attribute 'add_student'

----------------------------------------------------------------------
Ran 27 tests in 0.052s

FAILED (errors=19)
```

### GREEN

```text
test_broken_json_is_preserved (tests.StorageTests.test_broken_json_is_preserved) ... ok
test_first_launch (tests.StorageTests.test_first_launch) ... ok
test_invalid_data_cannot_be_saved (tests.StorageTests.test_invalid_data_cannot_be_saved) ... ok
test_invalid_structure_is_preserved (tests.StorageTests.test_invalid_structure_is_preserved) ... ok
test_read_does_not_change_file (tests.StorageTests.test_read_does_not_change_file) ... ok
test_save_and_reload (tests.StorageTests.test_save_and_reload) ... ok
test_save_failure_preserves_previous_data (tests.StorageTests.test_save_failure_preserves_previous_data) ... ok
test_add_combined_student (tests.StudentTests.test_add_combined_student) ... ok
test_add_group_student (tests.StudentTests.test_add_group_student) ... ok
test_add_individual_student (tests.StudentTests.test_add_individual_student) ... ok
test_edit_student_and_transfer (tests.StudentTests.test_edit_student_and_transfer) ... ok
test_empty_students (tests.StudentTests.test_empty_students) ... ok
test_failed_student_save_preserves_file (tests.StudentTests.test_failed_student_save_preserves_file) ... ok
test_invalid_edit_preserves_file (tests.StudentTests.test_invalid_edit_preserves_file) ... ok
test_invalid_stored_student_preserved (tests.StudentTests.test_invalid_stored_student_preserved) ... ok
test_invalid_student_input (tests.StudentTests.test_invalid_student_input) ... ok
test_leave_group (tests.StudentTests.test_leave_group) ... ok
test_unique_ids_and_order (tests.StudentTests.test_unique_ids_and_order) ... ok
test_edit_group_tariff (tests.TariffTests.test_edit_group_tariff) ... ok
test_edit_individual_tariff (tests.TariffTests.test_edit_individual_tariff) ... ok
test_failed_edit_preserves_file (tests.TariffTests.test_failed_edit_preserves_file) ... ok
test_invalid_price_is_rejected (tests.TariffTests.test_invalid_price_is_rejected) ... ok
test_invalid_tariff_data_is_preserved (tests.TariffTests.test_invalid_tariff_data_is_preserved) ... ok
test_shared_tariff_keeps_student_links (tests.TariffTests.test_shared_tariff_keeps_student_links) ... ok
test_show_fixed_tariffs (tests.TariffTests.test_show_fixed_tariffs) ... ok
test_unknown_tariff_is_rejected (tests.TariffTests.test_unknown_tariff_is_rejected) ... ok
test_zero_price_is_allowed (tests.TariffTests.test_zero_price_is_allowed) ... ok

----------------------------------------------------------------------
Ran 27 tests in 0.050s

OK
```

### REFACTOR

```text
test_broken_json_is_preserved (tests.StorageTests.test_broken_json_is_preserved) ... ok
test_first_launch (tests.StorageTests.test_first_launch) ... ok
test_invalid_data_cannot_be_saved (tests.StorageTests.test_invalid_data_cannot_be_saved) ... ok
test_invalid_structure_is_preserved (tests.StorageTests.test_invalid_structure_is_preserved) ... ok
test_read_does_not_change_file (tests.StorageTests.test_read_does_not_change_file) ... ok
test_save_and_reload (tests.StorageTests.test_save_and_reload) ... ok
test_save_failure_preserves_previous_data (tests.StorageTests.test_save_failure_preserves_previous_data) ... ok
test_add_combined_student (tests.StudentTests.test_add_combined_student) ... ok
test_add_group_student (tests.StudentTests.test_add_group_student) ... ok
test_add_individual_student (tests.StudentTests.test_add_individual_student) ... ok
test_edit_student_and_transfer (tests.StudentTests.test_edit_student_and_transfer) ... ok
test_empty_students (tests.StudentTests.test_empty_students) ... ok
test_failed_student_save_preserves_file (tests.StudentTests.test_failed_student_save_preserves_file) ... ok
test_invalid_edit_preserves_file (tests.StudentTests.test_invalid_edit_preserves_file) ... ok
test_invalid_stored_student_preserved (tests.StudentTests.test_invalid_stored_student_preserved) ... ok
test_invalid_student_input (tests.StudentTests.test_invalid_student_input) ... ok
test_leave_group (tests.StudentTests.test_leave_group) ... ok
test_unique_ids_and_order (tests.StudentTests.test_unique_ids_and_order) ... ok
test_edit_group_tariff (tests.TariffTests.test_edit_group_tariff) ... ok
test_edit_individual_tariff (tests.TariffTests.test_edit_individual_tariff) ... ok
test_failed_edit_preserves_file (tests.TariffTests.test_failed_edit_preserves_file) ... ok
test_invalid_price_is_rejected (tests.TariffTests.test_invalid_price_is_rejected) ... ok
test_invalid_tariff_data_is_preserved (tests.TariffTests.test_invalid_tariff_data_is_preserved) ... ok
test_shared_tariff_keeps_student_links (tests.TariffTests.test_shared_tariff_keeps_student_links) ... ok
test_show_fixed_tariffs (tests.TariffTests.test_show_fixed_tariffs) ... ok
test_unknown_tariff_is_rejected (tests.TariffTests.test_unknown_tariff_is_rejected) ... ok
test_zero_price_is_allowed (tests.TariffTests.test_zero_price_is_allowed) ... ok

----------------------------------------------------------------------
Ran 27 tests in 0.060s

OK
```
