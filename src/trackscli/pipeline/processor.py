"""Класс-конвейер фильтров с логированием промежуточных результатов."""
from typing import Callable, Iterable


class TrackPipeline:
    """Конвейер фильтров с логированием промежуточных результатов."""

    def __init__(self, transformers: Iterable[Callable], verbose: bool = False) -> None:
        self._transformers = list(transformers)
        self._verbose = verbose

    def process(self, data: list) -> list:
        """Прогоняет данные через все фильтры по очереди."""
        current = data
        for i, transformer in enumerate(self._transformers, 1):
            current = [t for t in current if transformer(t)]
            if self._verbose:
                titles = [t["title"] for t in current]
                print(f"Шаг {i}: {transformer.__name__} -> {titles}")
        return current

    def __len__(self) -> int:
        return len(self._transformers)

    def __iter__(self):
        return iter(self._transformers)