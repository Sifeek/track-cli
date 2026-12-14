"""CLI-утилита для фильтрации и анализа плейлиста треков."""
import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

from trackscli import __version__, MusicAnalyzer, TrackPipeline
from trackscli.factories import (
    create_genre_filter,
    create_duration_filter,
    create_bpm_filter,
)

LOG_FILE = Path("data/app.log")


def write_log(level: str, message: str) -> None:
    """Пишет строку в журнал data/app.log в режиме дозаписи."""
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(f"[{timestamp}] [{level}] {message}\n")


def load_data(path: str) -> list:
    """Читает JSON-файл и возвращает список треков. Бросает SystemExit с кодом."""
    p = Path(path)
    if not p.exists():
        print(f"Ошибка: файл не найден: {p}")
        write_log("ERROR", f"Файл не найден: {p}")
        raise SystemExit(1)
    if p.is_dir():
        print(f"Ошибка: путь указывает на папку, а не на файл: {p}")
        write_log("ERROR", f"Путь является папкой: {p}")
        raise SystemExit(1)
    if p.stat().st_size == 0:
        print(f"Предупреждение: файл пустой: {p}")
        write_log("WARNING", f"Пустой файл: {p}")
        return []
    try:
        text = p.read_text(encoding="utf-8")
        data = json.loads(text)
    except PermissionError:
        print(f"Ошибка: нет прав на чтение файла: {p}")
        write_log("ERROR", f"Нет прав на чтение: {p}")
        raise SystemExit(1)
    except json.JSONDecodeError as e:
        print(f"Ошибка: некорректный JSON в файле {p}: {e}")
        write_log("ERROR", f"Битый JSON в {p}: {e}")
        raise SystemExit(3)
    if not isinstance(data, list):
        print("Ошибка: ожидался JSON-массив треков.")
        write_log("ERROR", "Неверная структура JSON (не массив)")
        raise SystemExit(3)
    write_log("INFO", f"Загружен файл: {p} ({len(data)} треков)")
    return data


def save_data(path: str, data: list) -> None:
    """Сохраняет данные в JSON, создавая папку при необходимости."""
    p = Path(path)
    try:
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    except PermissionError:
        print(f"Ошибка: нет прав на запись в {p}")
        write_log("ERROR", f"Нет прав на запись: {p}")
        raise SystemExit(2)
    write_log("INFO", f"Сохранено: {p} ({len(data)} треков)")


def build_filters(args: argparse.Namespace) -> list:
    """Собирает список фильтров из аргументов командной строки."""
    filters = []
    if args.genre is not None:
        filters.append(create_genre_filter(args.genre))
    if args.max_duration is not None:
        filters.append(create_duration_filter(args.max_duration))
    if args.bpm is not None:
        filters.append(create_bpm_filter(args.bpm[0], args.bpm[1]))
    return filters


def mode_process(data, args):
    """Прогоняет данные через конвейер и сохраняет результат."""
    filters = build_filters(args)
    if not filters:
        print("Фильтры не заданы — возвращаю исходные данные")
        write_log("WARNING", "Фильтры не заданы")
        result = data
    else:
        result = TrackPipeline(filters, verbose=args.verbose).process(data)
        for f in filters:
            write_log("INFO", f"Применён фильтр: {f.__name__}")
    save_data(args.output, result)
    print(f"Треков осталось: {len(result)} -> {args.output}")
    return 0


def mode_analyze(data, args):
    """Применяет фильтры через анализатор и показывает историю."""
    filters = build_filters(args)
    analyzer = MusicAnalyzer(data)
    for f in filters:
        analyzer(f)
    print("Анализатор:", analyzer)
    print("Размер:", len(analyzer))
    print("История:", analyzer.history())
    write_log("INFO", f"Анализ: {len(analyzer)} треков, история {analyzer.history()}")
    return 0


def mode_stats(data, args):
    """Выводит сводную статистику по трекам."""
    if not data:
        print("Нет данных для статистики.")
        return 0
    durations = [t["duration"] for t in data]
    bpms = [t["bpm"] for t in data]
    genres = {t["genre"] for t in data}
    print(f"Всего треков: {len(data)}")
    print(f"Средняя длительность: {sum(durations) / len(durations):.1f} сек")
    print(f"Диапазон BPM: {min(bpms)}-{max(bpms)}")
    print(f"Уникальных жанров: {len(genres)} ({', '.join(sorted(genres))})")
    write_log("INFO", f"Статистика: {len(data)} треков, {len(genres)} жанров")
    return 0


def parse_args() -> argparse.Namespace:
    """Разбирает аргументы командной строки."""
    p = argparse.ArgumentParser(
        description="CLI для фильтрации и анализа плейлиста треков (Closure_5)."
    )
    p.add_argument("-i", "--input", required=True, help="путь к входному JSON-файлу")
    p.add_argument("-o", "--output", default="data/output.json", help="путь к выходному файлу")
    p.add_argument("-m", "--mode", choices=["process", "analyze", "stats"], default="process",
                   help="режим работы")
    p.add_argument("-v", "--verbose", action="store_true", help="подробный вывод")
    p.add_argument("--genre", type=str, default=None, help="фильтр по жанру")
    p.add_argument("--max-duration", type=int, default=None,
                   help="максимальная длительность трека, сек")
    p.add_argument("--bpm", nargs=2, type=int, default=None, metavar=("MIN", "MAX"),
                   help="диапазон BPM")
    return p.parse_args()


def main() -> int:
    """Точка входа. Возвращает код выхода."""
    args = parse_args()
    write_log("INFO", f"Запуск trackscli v{__version__}")
    write_log("INFO", f"Аргументы: {vars(args)}")
    data = load_data(args.input)
    if args.mode == "process":
        code = mode_process(data, args)
    elif args.mode == "analyze":
        code = mode_analyze(data, args)
    else:
        code = mode_stats(data, args)
    write_log("INFO", "Завершение работы")
    return code


if __name__ == "__main__":
    sys.exit(main())