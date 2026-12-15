"""Декораторы: логирование, подсчёт вызовов, повтор при ошибке."""
import functools
import logging
from typing import Callable

logger = logging.getLogger(__name__)


def log_calls(func: Callable) -> Callable:
    """Логирует имя, аргументы и результат через logger.debug."""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        logger.debug("Вызов '%s' с аргументами %s %s", func.__name__, args, kwargs)
        result = func(*args, **kwargs)
        logger.debug("Результат: %s", result)
        return result
    return wrapper


def count_calls(func: Callable) -> Callable:
    """Считает вызовы; счётчик доступен как func.call_count."""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        wrapper.call_count += 1
        return func(*args, **kwargs)
    wrapper.call_count = 0
    return wrapper


def retry(times: int = 3) -> Callable:
    """Повторяет вызов при исключении до times раз."""
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            last_exception = None
            for attempt in range(1, times + 1):
                try:
                    return func(*args, **kwargs)
                except Exception as e:  # noqa: BLE001 - повторяем любую ошибку вызова
                    last_exception = e
                    logger.warning("Попытка %d/%d: %s", attempt, times, e)
            raise last_exception
        return wrapper
    return decorator