"""CLI-утилита для фильтрации и анализа плейлиста треков."""
import argparse
import json
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

from trackscli import __version__, MusicAnalyzer, TrackPipeline
from trackscli.factories import (
    create_genre_filter,
    create_duration_filter,
    create_bpm_filter,
)
from trackscli.logger import setup_logging

LOG_FILE = Path("data/app.log")
logger = logging.getLogger("trackscli.main")


def load_data(path: str) -> list:
    """Читает JSON-файл и возвращает список треков. Бросает SystemExit с кодом."""
    p = Path(path)
    if not p.exists():
        logger.error("Файл не найден: %s", p)
        raise SystemExit(1)
    if p.is_dir():
        logger.error("Путь указывает на папку, а не на файл: %s", p)
        raise SystemExit(1)
    if p.stat().st_size == 0:
        logger.warning("Файл пуст: %s", p)
        return []
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except PermissionError:
        logger.error("Нет прав на чтение файла: %s", p)
        raise SystemExit(1)
    except json.JSONDecodeError as e:
        logger.error("Некорректный JSON в файле %s: %s", p, e)
        raise SystemExit(3)
    if not isinstance(data, list):
        logger.error("Ожидался JSON-массив треков")
        raise SystemExit(3)
    logger.info("Загружен файл: %s (%d треков)", p, len(data))
    return data


def save_data(path: str, data: list) -> None:
    """Сохраняет данные в JSON, создавая папку при необходимости."""
    p = Path(path)
    try:
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    except PermissionError:
        logger.error("Нет прав на запись: %s", p)
        raise SystemExit(2)
    logger.info("Сохранено: %s (%d треков)", p, len(data))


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
        logger.warning("Фильтры не заданы — данные возвращаются без изменений")
        result = data
    else:
        result = TrackPipeline(filters).process(data)
    logger.info("Фильтрация: было %d, стало %d", len(data), len(result))
    save_data(args.output, result)
    return 0


def mode_analyze(data, args):
    """Применяет фильтры через анализатор и показывает историю."""
    analyzer = MusicAnalyzer(data)
    for f in build_filters(args):
        analyzer(f)
    logger.info("Анализатор: %s", analyzer)
    logger.info("Размер: %d", len(analyzer))
    logger.info("История: %s", analyzer.history())
    return 0


def mode_stats(data, args):
    """Выводит сводную статистику по трекам."""
    if not data:
        logger.warning("Нет данных для статистики")
        return 0
    durations = [t["duration"] for t in data]
    bpms = [t["bpm"] for t in data]
    genres = {t["genre"] for t in data}
    logger.info("Всего треков: %d", len(data))
    logger.info("Средняя длительность: %.1f сек", sum(durations) / len(durations))
    logger.info("Диапазон BPM: %d-%d", min(bpms), max(bpms))
    logger.info("Уникальных жанров: %d (%s)", len(genres), ", ".join(sorted(genres)))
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
    p.add_argument("-v", "--verbose", action="store_true", help="включить DEBUG в консоли")
    p.add_argument("--genre", type=str, default=None, help="фильтр по жанру")
    p.add_argument("--max-duration", type=int, default=None, help="макс. длительность, сек")
    p.add_argument("--bpm", nargs=2, type=int, default=None, metavar=("MIN", "MAX"),
                   help="диапазон BPM")
    return p.parse_args()


def main() -> int:
    """Точка входа. Возвращает код выхода."""
    args = parse_args()
    setup_logging(LOG_FILE, verbose=args.verbose)
    logger.info("Запуск trackscli v%s", __version__)
    logger.debug("Аргументы: %s", vars(args))
    data = load_data(args.input)
    if args.mode == "process":
        code = mode_process(data, args)
    elif args.mode == "analyze":
        code = mode_analyze(data, args)
    else:
        code = mode_stats(data, args)
    logger.info("Завершение работы, код %d", code)
    return code


if __name__ == "__main__":
    sys.exit(main())