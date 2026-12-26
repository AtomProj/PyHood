"""
===============================================================================
ЭТАП 4 (часть Б): Белый список инструментов (TOOLS) и белая схема (SCHEMA)
===============================================================================
Зачем нужен этот файл?
  Нейросеть (LLM) отлично работает со смыслом текста, но плохо считает точную
  арифметику (она предсказывает токены, а не вычисляет числа!).
  Поэтому расчёты, запросы в БД и системные операции выносят в Python-инструменты.

ГЛАВНОЕ ПРАВИЛО БЕЗОПАСНОСТИ:
  НИКОГДА не делайте `eval(llm_output)`!
  Вместо этого модель возвращает имя инструмента и словарь аргументов, а наш
  диспетчер `execute_tool`:
    1. Проверяет, что имя есть в белом словаре `TOOLS`.
    2. Проверяет, что переданы ТОЛЬКО разрешённые ключи из `SCHEMA[name]` (через `set`).
    3. Вызывает безопасную Python-функцию с распаковкой `**args`.

Связь с PyHood:
  - Модуль 8 (Множества): сравнение ключей аргументов `set(args.keys()) - allowed_keys`
  - Модуль 12 (Decimal): точные денежные расчёты без погрешности `float`
  - Модуль 15 (Функции как объекты): хранение ссылок на функции в словаре `TOOLS`
"""

from __future__ import annotations

from datetime import datetime, timezone
from decimal import Decimal, ROUND_HALF_UP
from typing import Any, Callable


class ToolSecurityError(ValueError):
    """Исключение при попытке вызвать запрещённый инструмент или передать лишние аргументы."""


def calc_price(licenses: int, discount_pct: int | None = None, unit_price_rub: int = 1000) -> dict[str, Any]:
    """
    Точный калькулятор стоимости лицензий Pro-тарифа (строго через Decimal!).

    Бизнес-правила (совпадают с data/docs/03_tariffs_and_error_codes.md):
      - Базовая цена 1 лицензии: 1000 ₽.
      - Если скидка не указана явно: от 10 лицензий — 20%, от 3 лицензий — 10%, иначе 0%.
    """
    qty = int(licenses)
    if qty < 1 or qty > 10_000:
        raise ToolSecurityError("Количество лицензий должно быть от 1 до 10 000")

    if discount_pct is None:
        if qty >= 10:
            disc = 20
        elif qty >= 3:
            disc = 10
        else:
            disc = 0
    else:
        disc = int(discount_pct)
        if disc < 0 or disc > 50:
            raise ToolSecurityError("Скидка должна быть в диапазоне 0..50%")

    unit = Decimal(str(unit_price_rub))
    gross = unit * Decimal(qty)
    multiplier = (Decimal("100") - Decimal(disc)) / Decimal("100")
    total = (gross * multiplier).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    return {
        "licenses": qty,
        "unit_price_rub": str(unit),
        "discount_pct": disc,
        "gross_rub": str(gross),
        "total_rub": str(total),
    }


def calc_token_cost(
    tokens_in: int,
    tokens_out: int,
    price_in_1k: str = "0.00015",
    price_out_1k: str = "0.00060",
) -> dict[str, str]:
    """Считает точную стоимость токенов в USD через Decimal (без погрешностей float)."""
    t_in = Decimal(max(0, int(tokens_in)))
    t_out = Decimal(max(0, int(tokens_out)))
    p_in = Decimal(str(price_in_1k))
    p_out = Decimal(str(price_out_1k))

    cost = ((t_in * p_in) + (t_out * p_out)) / Decimal("1000")
    return {
        "tokens_in": str(t_in),
        "tokens_out": str(t_out),
        "cost_usd": str(cost.quantize(Decimal("0.000001"), rounding=ROUND_HALF_UP)),
    }


def get_server_time_utc() -> dict[str, str]:
    """Безопасный вспомогательный инструмент без аргументов: возвращает текущее время UTC."""
    now = datetime.now(timezone.utc)
    return {"utc_iso": now.strftime("%Y-%m-%dT%H:%M:%SZ")}


# Белый реестр инструментов: имя -> ссылка на Python-функцию (Модуль 15 PyHood!)
TOOLS: dict[str, Callable[..., dict[str, Any]]] = {
    "calc_price": calc_price,
    "calc_token_cost": calc_token_cost,
    "get_server_time_utc": get_server_time_utc,
}

# Белая схема допустимых параметров (обязательные и опциональные ключи)
SCHEMA: dict[str, dict[str, set[str]]] = {
    "calc_price": {
        "required": {"licenses"},
        "optional": {"discount_pct", "unit_price_rub"},
    },
    "calc_token_cost": {
        "required": {"tokens_in", "tokens_out"},
        "optional": {"price_in_1k", "price_out_1k"},
    },
    "get_server_time_utc": {
        "required": set(),
        "optional": set(),
    },
}


def execute_tool(tool_name: str, args: dict[str, Any]) -> dict[str, Any]:
    """
    Безопасно вызывает инструмент из белого словаря TOOLS после проверки SCHEMA.
    Любое неизвестное имя (например, 'delete_db') или лишний ключ сразу блокируются!
    """
    if tool_name not in TOOLS:
        raise ToolSecurityError(f"Инструмент '{tool_name}' запрещён или не существует в белом списке TOOLS")

    if not isinstance(args, dict):
        raise ToolSecurityError("Аргументы инструмента должны быть словарём (JSON-объектом)")

    spec = SCHEMA[tool_name]
    provided_keys = set(args.keys())
    allowed_keys = spec["required"] | spec["optional"]

    unknown = provided_keys - allowed_keys
    if unknown:
        raise ToolSecurityError(f"Запрещённые аргументы для '{tool_name}': {sorted(unknown)}")

    missing = spec["required"] - provided_keys
    if missing:
        raise ToolSecurityError(f"Не хватает обязательных аргументов для '{tool_name}': {sorted(missing)}")

    return TOOLS[tool_name](**args)
