# Визуализатор зависимостей Ubuntu

Небольшая консольная программа для построения графа зависимостей пакетов
Ubuntu. Параметры хранятся в файле `config.ini`.

## Настройки

- `package` — имя анализируемого пакета.
- `repository` — URL индекса пакетов или путь к тестовому графу.
- `test_mode` — `true` для тестового файла, `false` для Ubuntu.
- `version` — версия анализируемого пакета.
- `image_file` — имя PNG-файла с графом.
- `show_install_order` — выводить порядок установки.

## Запуск

В Windows: `run.bat`

В Linux или WSL: `sh run.sh`

Другой файл настроек можно передать через `--config`.

## Тесты

Запуск: `python -m unittest discover -s tests`

Тестовый граф находится в `testdata/simple_graph.txt`.
