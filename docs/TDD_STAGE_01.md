# Блок 1 — хранение JSON

Требования: BR-06 (начальные тарифы), BR-14–16 (хранение), сценарии T01, T14, T15. Автосохранение после пользовательских операций и реакция интерфейса на сбой пока не реализованы.

## Red

Сначала созданы семь тестов и заглушки `load_data`, `save_data`, возбуждающие `NotImplementedError`. Запуск завершился кодом 1: семь тестов не прошли (10 ошибок с учётом подслучаев).

## Green

Реализованы начальные данные, проверка верхнего уровня JSON, загрузка, сохранение через временный файл и исключение `StorageError`. Все семь тестов прошли.

## Refactor

После успешной замены файла больше не требуется попытка удаления временного пути. После этого небольшого изменения семь тестов снова прошли.

Тесты не проверяют полноценную модель данных: проверка каждого поля и ссылок относится к следующим блокам. Отдельная резервная копия не реализована; временный файл защищает предыдущую запись при обычной ошибке записи или замены, но не гарантирует восстановление после любых сбоев. Данные хранятся как словарь списков записей; преобразование моделей согласуется с ядром позднее.

## Реальные результаты запусков

### red

```text

----------------------------------------------------------------------
Ran 7 tests in 0.008s

FAILED (errors=10)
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

----------------------------------------------------------------------
Ran 7 tests in 0.010s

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

----------------------------------------------------------------------
Ran 7 tests in 0.013s

OK
```
