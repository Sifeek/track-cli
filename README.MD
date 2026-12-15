CLI-утилита для фильтрации, анализа и сбора статистики по плейлисту музыкальных треков.
Читает JSON-файл, применяет фильтры по жанру, длительности и BPM, сохраняет результат и пишет журнал работы.

Вариант лабораторной работы номер 8 - Closure-5

Предметная область — треки/плейлист, тип данных — `list[dict]`, где каждая запись описывает один трек.



## Структура
tracks-cli/
├── main.py # точка входа CLI
├── data/
│ ├── input.json # пример входных данных
│ ├── output.json # результат (в .gitignore)
│ └── app.log # журнал работы (в .gitignore)
├── src/
│ └── trackscli/
│ ├── _init_.py
│ ├── factories/ # фабрики-замыкания (жанр, длительность, BPM, конвейер)
│ ├── decorators/ # log_calls, count_calls, retry
│ ├── analyzers/ # MusicAnalyzer
│ └── pipeline/ # TrackPipeline
├── tests/ # unittest-тесты
├── requirements.txt
├── LICENSE
└── README.md




## Установка

Требуется Python 3.10 или выше. Внешних зависимостей нет — только стандартная библиотека.

Клонируй репозиторий:
```bash
    git clone https://github.com/Sifeek/track-cli.git
    cd track-cli
```

2. (Необязательно) Создай и активируй виртуальное окружение:
```bash
    python -m venv .venv
    .venv\Scripts\activate      # Windows
    source .venv/bin/activate   # Linux / macOS
```
## Быстрый старт
```bash
    python main.py -i data/input.json -m process
```

## Примеры запуска

Показать справку:

```bash
python main.py --help
```

Отфильтровать рок-треки и сохранить результат:

```bash
python main.py -i data/input.json -o data/output.json -m process --genre rock -v
```

Применить несколько фильтров сразу (жанр, длительность, BPM):

```bash
python main.py -i data/input.json -m process --genre rock --max-duration 180 --bpm 100 220 -v
```

Проанализировать плейлист с историей фильтров:

```bash
python main.py -i data/input.json -m analyze --genre rock
```

Показать статистику по трекам:

```bash
python main.py -i data/input.json -m stats
```

## Формат входного файла

`data/input.json` — JSON-массив объектов:

```json
[
  {"title": "Rock1", "genre": "rock", "duration": 200, "bpm": 120},
  {"title": "Jazz1", "genre": "jazz", "duration": 300, "bpm": 90},
  {"title": "Rock2", "genre": "rock", "duration": 150, "bpm": 140},
  {"title": "Rock3", "genre": "rock", "duration": 180, "bpm": 110}
]
```

## Аргументы командной строки

| Аргумент | Обязательный | По умолчанию | Описание |
|---|---|---|---|
| `-i`, `--input` | да | — | путь к входному JSON-файлу |
| `-o`, `--output` | нет | `data/output.json` | путь к выходному файлу |
| `-m`, `--mode` | нет | `process` | режим: `process`, `analyze`, `stats` |
| `-v`, `--verbose` | нет | выкл. | подробный вывод по шагам конвейера |
| `--genre` | нет | — | фильтр по жанру (например, `rock`) |
| `--max-duration` | нет | — | максимальная длительность трека, сек |
| `--bpm` | нет | — | диапазон BPM, два числа: `MIN MAX` |

## Коды выхода

| Код | Значение |
|---|---|
| `0` | успех (в том числе пустой входной файл) |
| `1` | файл не найден / путь это папка / нет прав на чтение |
| `2` | нет прав на запись |
| `3` | некорректный JSON |

## Запуск тестов

```bash
python -m unittest discover tests -v
```

Если пакет не находится, укажи путь к `src`:

```bash
# Windows PowerShell
$env:PYTHONPATH="src"; python -m unittest discover tests -v

# Mac/Linux
PYTHONPATH=src python -m unittest discover tests -v
```

## Журнал работы

Все действия пишутся в `data/app.log` в режиме дозаписи:

## Логирование

Программа пишет журнал работы в файл `logs/app.log` и дублирует сообщения
в консоль. Формат строки: `[дата время] [УРОВЕНЬ] сообщение`.

Уровни логирования:
- DEBUG — подробная отладочная информация (содержимое треков, шаги фильтрации).
- INFO — основные события: запуск, загрузка файла, число треков, завершение.
- WARNING — некритичные проблемы (например, пустой результат фильтрации).
- ERROR — ошибки, из-за которых операция не выполнена.

Уровень задаётся при запуске:
    python main.py -i data/input.json -m process --log-level DEBUG

Лог-файл создаётся автоматически в папке `logs/`. Папка и файл лога
не коммитятся в репозиторий (см. `.gitignore`).

## Отладка

Запуск под отладчиком в VS Code:
1. Открой файл `main.py`.
2. Поставь точку останова слева от нужной строки (красная точка).
3. Нажми F5 и выбери «Python File» (или создай `launch.json` с полем
   `"args": ["-i", "data/input.json", "-m", "process"]`).
4. Управление: F10 — шаг с обходом, F11 — шаг с входом в функцию,
   Shift+F5 — остановить.

Запуск через встроенный отладчик Python (без VS Code):
    python -m pdb main.py -i data/input.json -m process

Основные команды pdb: `n` (next), `s` (step), `c` (continue),
`p имя_переменной` (печать значения), `q` (выход).

## Профилирование

Профилирование по времени через cProfile:

    python -m cProfile -o data/profile.prof main.py -i data/input.json -m process
    python -m pstats data/profile.prof

В оболочке pstats введи `sort cumulative`, затем `stats 15`, для выхода — `quit`.

Замер времени режимов через timeit:

    python -m timeit -n 5 -r 3 -s "import subprocess,sys" "subprocess.run([sys.executable,'main.py','-i','data/input.json','-m','process'],capture_output=True)"
    python -m timeit -n 5 -r 3 -s "import subprocess,sys" "subprocess.run([sys.executable,'main.py','-i','data/input.json','-m','analyze'],capture_output=True)"
    python -m timeit -n 5 -r 3 -s "import subprocess,sys" "subprocess.run([sys.executable,'main.py','-i','data/input.json','-m','stats'],capture_output=True)"

Результаты профилирования и выводы — в файле `REPORT_PROFILING.md`.
