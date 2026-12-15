# Конфигурационный язык — вариант 14

Домашняя работа по конфигурационному управлению. Транслятор читает
учебный язык из файла и выводит YAML в stdout. Синтаксический анализ
выполняет Lark (LALR), сериализацию — PyYAML.

## Установка и запуск

Python 3.9 или новее. Из корня проекта:

```cmd
python -m pip install -r requirements.txt
python -m src.main --input examples/network.cfg
python -m unittest discover -v
```

Windows: `run.bat -i examples/network.cfg`.
Linux: `./run.sh -i examples/network.cfg`.
Ключ `-i` / `--input` задаёт путь к входному файлу UTF-8.
Ключ `-h` / `--help` выводит справку. Сборка не требуется.
Ошибки выводятся в stderr, код завершения 1 (ошибки аргументов — 2).

## Синтаксис

- Числа: `\d+`, неотрицательные целые.
- Массивы: `[1, 2, [3]]`.
- Словари: `{key: 1; nested: {x: 2;};}`.
- Имена: `[a-zA-Z][_a-zA-Z0-9]*`.
- Комментарии: отдельная строка с `C` и пробелом; блок `=begin ... =end`.
- Константы: `10 -> limit`, подстановка: `|limit|`.

Принятые соглашения: документ содержит ноль или более объявлений
констант, затем одно итоговое значение. Константы не выводятся сами
по себе, доступны после объявления. Повторные имена констант и ключей
словаря запрещены. Пустые массивы и словари допустимы.

## Примеры

Сеть (`examples/network.cfg`):

```text
8080 -> port
{ server: { port: |port|; retries: 3; }; ports: [80, |port|]; }
```

Игра (`examples/game.cfg`):

```text
[10, 20, 30] -> rewards
{ levels: [1, 2, 3]; rewards: |rewards|; }
```

Метеостанция (`examples/weather.cfg`):

```text
60 -> interval
{ sensor: { interval: |interval|; }; samples: [[12, 14], [15, 16]]; }
```

Каждый пример запускается через `python -m src.main -i ПУТЬ`.

## Модули

- `src/parser.py`: грамматика и функция `parse`.
- `src/compiler.py`: `Evaluator` преобразует дерево в значения Python,
  `compile_config` объединяет синтаксический анализ и вычисление.
- `src/main.py`: `main` читает файл, вызывает компилятор и выводит YAML.
- `tests/test_config.py`: тесты конструкций, вложенности, ошибок и CLI.
### game.cfg — YAML

```yaml
levels:
- 1
- 2
- 3
rewards:
- 10
- 20
- 30
```
### network.cfg — YAML

```yaml
server:
  port: 8080
  retries: 3
ports:
- 80
- 8080
```
### weather.cfg — YAML

```yaml
sensor:
  interval: 60
samples:
- - 12
  - 14
- - 15
  - 16
```
