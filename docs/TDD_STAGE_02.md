# Блок 2 — тарифы

Требования BR-06–07, сценарии T01 и T06. Реализованы `show_tariffs(path=DATABASE_PATH)` (возвращает список словарей, вывод на экран позже в меню) и `edit_tariff(tariff_id, price, path=DATABASE_PATH)` (сохраняет изменение). Каждая операция загружает JSON через существующий `storage.py`. Аргумент `path` позволяет использовать временную базу в тестах.

Фиксированы два ID и названия. Цена — целое неотрицательное число, включая ноль; логические значения, строки и дроби не принимаются. При неверном пользовательском вводе — ValueError, при повреждённых тарифах в файле — StorageError. Изменяется одна запись, ссылки учеников остаются неизменными. Проверка остальных сущностей остаётся для следующих блоков. Список тарифов возвращается по возрастанию ID. Отдельных классов и сторонних зависимостей пока нет.

## Red

Добавлены девять тестовых методов и две заглушки с NotImplementedError. Семь прежних тестов прошли, девять новых не прошли (22 ошибки с учётом подслучаев).

## Green

Реализованы функции просмотра, редактирования и проверка двух фиксированных тарифов. Все 16 тестов прошли.

## Refactor

Повторяющуюся проверку цены вынесли в `_valid_price`. Все 16 тестов снова прошли.

## Фактические результаты запусков

### red

```text
test_broken_json_is_preserved (tests.StorageTests.test_broken_json_is_preserved) ... ok
test_first_launch (tests.StorageTests.test_first_launch) ... ok
test_invalid_data_cannot_be_saved (tests.StorageTests.test_invalid_data_cannot_be_saved) ... ok
test_invalid_structure_is_preserved (tests.StorageTests.test_invalid_structure_is_preserved) ... ok
test_read_does_not_change_file (tests.StorageTests.test_read_does_not_change_file) ... ok
test_save_and_reload (tests.StorageTests.test_save_and_reload) ... ok
test_save_failure_preserves_previous_data (tests.StorageTests.test_save_failure_preserves_previous_data) ... ok
test_edit_group_tariff (tests.TariffTests.test_edit_group_tariff) ... ERROR
test_edit_individual_tariff (tests.TariffTests.test_edit_individual_tariff) ... ERROR
...
----------------------------------------------------------------------
Ran 16 tests in 0.041s

FAILED (errors=22)
```

### green

```text
test_broken_json_is_preserved (tests.StorageTests.test_broken_json_is_preserved) ... ok
test_first_launch (tests.StorageTests.test_first_launch) ... ok
test_invalid_data_cannot_be_saved (tests.StorageTests.test_invalid_data_cannot_be_saved) ... ok
test_invalid_structure_is_preserved (tests.StorageTests.test_invalid_structure_is_preserved) ... ok
test_read_does_not_change_file (tests.StorageTests.test_read_does_not_change_file) ... ok
test_save_and_reload (tests.StorageTests.test_save_and_reload) ... ok
test_save_failure_preserves_previous_data (tests.StorageTests.test_save_failure_preserves_previous_data) ... ok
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
Ran 16 tests in 0.034s

OK
```

### refactor

```text
test_broken_json_is_preserved (tests.StorageTests.test_broken_json_is_preserved) ... ok
test_first_launch (tests.StorageTests.test_first_launch) ... ok
test_invalid_data_cannot_be_saved (tests.StorageTests.test_invalid_data_cannot_be_saved) ... ok
test_invalid_structure_is_preserved (tests.StorageTests.test_invalid_structure_is_preserved) ... ok
test_read_does_not_change_file (tests.StorageTests.test_read_does_not_change_file) ... ok
test_save_and_reload (tests.StorageTests.test_save_and_reload) ... ok
test_save_failure_preserves_previous_data (tests.StorageTests.test_save_failure_preserves_previous_data) ... ok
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
Ran 16 tests in 0.029s

OK
```
