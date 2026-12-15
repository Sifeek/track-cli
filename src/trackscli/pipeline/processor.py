"""Класс-конвейер фильтров с логированием промежуточных результатов."""
import logging
from typing import Callable, Iterable

logger = logging.getLogger(__name__)

class TrackPipeline:
    """Конвейер фильтров с логированием промежуточных результатов."""

    def __init__(self, transformers: Iterable[Callable]) -> None:
        self._transformers = list(transformers)
        

    def process(self, data: list) -> list:
        """Прогоняет данные через все фильтры по очереди."""
        current = data
        for i, transformer in enumerate(self._transformers, 1):
            current = [t for t in current if transformer(t)]
            
            titles = [t["title"] for t in current]
            logger.debug("Шаг %d: %s -> %s", i, transformer.__name__, titles)
        return current

    def __len__(self) -> int:
        return len(self._transformers)

    def __iter__(self):
        return iter(self._transformers)