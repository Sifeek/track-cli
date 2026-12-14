"""Фабрики-замыкания для фильтрации треков."""
from typing import Callable, Iterable

Track = dict
Predicate = Callable[[Track], bool]


def create_genre_filter(genre: str) -> Predicate:
    """Возвращает фильтр, оставляющий треки указанного жанра."""
    def filter_(track: Track) -> bool:
        return track["genre"] == genre
    filter_.__name__ = f"genre_filter({genre})"
    return filter_


def create_duration_filter(max_seconds: int) -> Predicate:
    """Возвращает фильтр, оставляющий треки не длиннее max_seconds."""
    def filter_(track: Track) -> bool:
        return track["duration"] <= max_seconds
    filter_.__name__ = f"duration_filter(<={max_seconds}s)"
    return filter_


def create_bpm_filter(min_bpm: int, max_bpm: int) -> Predicate:
    """Возвращает фильтр по диапазону BPM [min_bpm, max_bpm]."""
    def filter_(track: Track) -> bool:
        return min_bpm <= track["bpm"] <= max_bpm
    filter_.__name__ = f"bpm_filter({min_bpm}-{max_bpm})"
    return filter_


def create_pipeline(funcs: Iterable[Predicate]) -> Callable[[list], list]:
    """Возвращает конвейер, применяющий фильтры по очереди."""
    funcs = list(funcs)

    def pipeline(tracks: list) -> list:
        result = tracks
        for func in funcs:
            result = [t for t in result if func(t)]
        return result

    return pipeline