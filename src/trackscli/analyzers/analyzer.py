"""Класс-анализатор треков с историей применённых фильтров."""
from typing import Callable


class MusicAnalyzer:
    """Анализатор треков с историей применённых фильтров."""

    def __init__(self, data: list) -> None:
        self._data = list(data)
        self._history: list[str] = []

    def __call__(self, transformer: Callable) -> "MusicAnalyzer":
        """Применяет фильтр, мутирует текущий объект, пишет в историю."""
        self._data = [t for t in self._data if transformer(t)]
        self._history.append(transformer.__name__)
        return self

    def __len__(self) -> int:
        return len(self._data)

    def __str__(self) -> str:
        titles = [t["title"] for t in self._data[:3]]
        suffix = "..." if len(self._data) > 3 else ""
        return f"MusicAnalyzer({len(self._data)} треков: {titles}{suffix})"

    def history(self) -> list[str]:
        """Возвращает копию истории применённых фильтров."""
        return list(self._history)

    def data(self) -> list:
        """Возвращает текущий список треков."""
        return list(self._data)