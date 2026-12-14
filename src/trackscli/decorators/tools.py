"""Декораторы: логирование, подсчёт вызовов, повтор при ошибке."""
import functools
from typing import Callable


def log_calls(func: Callable) -> Callable:
    """Логирует имя, аргументы и результат."""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        print(f"[LOG] Вызов '{func.__name__}' с аргументами {args} {kwargs}")
        result = func(*args, **kwargs)
        print(f"[LOG] Результат: {result}")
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
                    print(f"[RETRY] Попытка {attempt}/{times}: {e}")
            raise last_exception
        return wrapper
    return decorator