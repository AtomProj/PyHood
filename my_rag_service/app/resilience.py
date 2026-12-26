"""
===============================================================================
ЭТАП 5 (часть А): Надёжность и скорость — LRU-кэш, Rate Limit (429) и @retry
===============================================================================
Зачем нужен этот файл?
  Когда сервис выходит в сеть, возникают три боевые проблемы:
    1. Одинаковые вопросы жгут деньги на LLM → лечим LRU-кэшем за O(1).
    2. Один пользователь может заспамить сервер → лечим RateLimiter (HTTP 429).
    3. Внешний API нейросети иногда моргает (503 / Timeout) → лечим декоратором `@retry`.

Связь с PyHood:
  - Модуль 10 (Словари) + `collections.OrderedDict`: вытеснение старых записей (LRU)
  - Модуль 6 (Кортежи): ключ кэша — неизменяемый кортеж `(role, normalized_query, top_k)`!
  - Модуль «Продв+»: урок `eng-decorators-retry` (декоратор `@retry` с backoff)
"""

from __future__ import annotations

import functools
import time
from collections import OrderedDict, deque
from typing import Any, Callable, TypeVar

T = TypeVar("T")


class RoleAwareLRUCache:
    """
    LRU-кэш (Least Recently Used — вытесняет самые давно не использовавшиеся записи)
    на базе `OrderedDict`.

    КРИТИЧЕСКИЙ НЮАНС БЕЗОПАСНОСТИ:
      Ключ кэша ОБЯЗАТЕЛЬНО включает роль пользователя:
          key = (role, normalized_query, top_k)
      Если сделать ключ только по тексту вопроса `query`, то администратор спросит
      про закрытый регламент, ответ ляжет в кэш, а следом обычный `user` задаст
      тот же вопрос и получит СЕКРЕТНЫЙ ответ администратора из кэша!
    """

    def __init__(self, max_size: int = 64) -> None:
        self.max_size = max(1, max_size)
        self._data: OrderedDict[tuple[str, str, int], Any] = OrderedDict()

    @staticmethod
    def make_key(role: str, query: str, top_k: int) -> tuple[str, str, int]:
        # Нормализуем пробелы и регистр, чтобы «Что такое RAG?» и «  что такое rag? » попали в один кэш
        normalized = " ".join(query.strip().lower().split())
        return (role, normalized, int(top_k))

    def get(self, role: str, query: str, top_k: int) -> Any | None:
        key = self.make_key(role, query, top_k)
        if key not in self._data:
            return None
        # Перемещаем запись в конец (помечаем как «свежую»)
        self._data.move_to_end(key)
        return self._data[key]

    def set(self, role: str, query: str, top_k: int, value: Any) -> None:
        key = self.make_key(role, query, top_k)
        if key in self._data:
            self._data.move_to_end(key)
        self._data[key] = value
        # Если превысили max_size — удаляем самую старую запись с начала (защита от утечки RAM!)
        if len(self._data) > self.max_size:
            self._data.popitem(last=False)

    def clear(self) -> None:
        self._data.clear()

    def __len__(self) -> int:
        return len(self._data)


class SlidingWindowRateLimiter:
    """
    Ограничитель частоты запросов (Rate Limiter) по `user_id` за скользящее окно (60 сек).
    При превышении квоты API возвращает стандартный код HTTP 429 Too Many Requests.
    """

    def __init__(self, limit_per_window: int = 20, window_seconds: float = 60.0) -> None:
        self.limit = max(1, limit_per_window)
        self.window = float(window_seconds)
        self._hits: dict[str, deque[float]] = {}

    def allow(self, user_id: str, now: float | None = None) -> tuple[bool, int]:
        """
        Возвращает `(разрешено_ли, сколько_запросов_осталось)`.
        Сложность амортизированная O(1): старые метки времени удаляются с левого края deque.
        """
        ts = time.monotonic() if now is None else now
        bucket = self._hits.setdefault(user_id, deque())

        # Выбрасываем все запросы старше окна (например, старше 60 секунд)
        cutoff = ts - self.window
        while bucket and bucket[0] <= cutoff:
            bucket.popleft()

        if len(bucket) >= self.limit:
            return False, 0

        bucket.append(ts)
        return True, self.limit - len(bucket)


def retry_transient(
    max_attempts: int = 3,
    base_delay_sec: float = 0.2,
    retry_exceptions: tuple[type[BaseException], ...] = (TimeoutError, ConnectionError),
) -> Callable[[Callable[..., T]], Callable[..., T]]:
    """
    Декоратор автоповтора с экспоненциальной паузой (Exponential Backoff):
      попытка 1 → пауза base_delay → попытка 2 → пауза 2*base_delay → попытка 3.

    ВАЖНЫЙ НЮАНС:
      Повторять можно ТОЛЬКО временные сетевые сбои (TimeoutError, ConnectionError, 503).
      Ошибки логики/валидации (ValueError, KeyError, HTTP 400/403/422) повторять
      бессмысленно — они упадут точно так же и только затормозят сервер!
    """

    def decorator(func: Callable[..., T]) -> Callable[..., T]:
        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> T:
            delay = base_delay_sec
            last_error: BaseException | None = None
            for attempt in range(1, max_attempts + 1):
                try:
                    return func(*args, **kwargs)
                except retry_exceptions as exc:
                    last_error = exc
                    if attempt == max_attempts:
                        raise
                    if delay > 0:
                        time.sleep(delay)
                    delay *= 2.0
            assert last_error is not None
            raise last_error

        return wrapper

    return decorator
