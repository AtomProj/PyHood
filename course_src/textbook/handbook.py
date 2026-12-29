"""Unified Reference Handbook ('Справочник терминов и примеров') with smart hyperlink aliases.

Builds a comprehensive, searchable reference array stored inside `textbook.json['handbook']`:
- Harvests all Textbook definitions (92 entries across all 20 chapters)
- Adds 18 high-frequency standalone engineering & AI terms (RBAC, Docker, SQLite, FastAPI,
  Pydantic, asyncio, Рекурсия, Полиморфизм, Алиасинг, Deadlock, LRU-кэш, Rate Limit,
  Эмбеддинг, JSONL, ORM, TDD, Grounding, SSE-стриминг) = 110 total entries!
- Every entry has: id, term, category, aliases (for safe in-text hyperlinking),
  formal, simple ('Простыми словами'), code (crisp example), chapterId, chapterNum,
  secId, secNum, secTitle, exampleTitle.
"""

from __future__ import annotations

import re
from typing import Any

PART_CATEGORY = {
    1: "Основы и память",
    2: "Коллекции и матрицы",
    3: "Функции и ООП",
    4: "Инженерный стек",
    5: "RAG, Агенты и ИИ",
}

# Curated aliases & concise code snippets keyed by exact definition term prefix / exact term
TERM_CURATION: dict[str, dict[str, Any]] = {
    "Интерпретатор и байт-код": {
        "aliases": ["байт-код", "байт-кода", "PVM", "CPython"],
        "code": "import dis\ndis.dis(lambda x: x + 1)  # просмотр байт-кода PVM",
    },
    "Объект (PyObject) и ссылка": {
        "aliases": ["PyObject", "ob_refcnt"],
        "code": "a = [1, 2]\nb = a          # две ссылки на один объект\nprint(a is b)  # True",
    },
    "Синглтон None": {
        "aliases": ["NoneType", "синглтон None"],
        "code": "val = None\nif val is None:  # всегда через is, не ==!\n    print('Пусто')",
    },
    "Интернирование (кэширование объектов)": {
        "aliases": ["интернирование", "интернирования"],
        "code": "a, b = 100, 100\nprint(a is b)  # True (кэш малых int -5..256)",
    },
    "Строгая и динамическая типизация": {
        "aliases": ["динамическая типизация", "строгая типизация"],
        "code": "x = '5'\nprint(int(x) + 3)  # 8; '5' + 3 -> TypeError!",
    },
    "Интроспекция (Introspection)": {
        "aliases": ["интроспекция", "интроспекции"],
        "code": "obj = [1, 2]\nprint(type(obj).__name__, isinstance(obj, list), hasattr(obj, 'append'))",
    },
    "Отладка (pdb / breakpoint) и профилирование (cProfile)": {
        "aliases": ["breakpoint()", "pdb", "cProfile", "профилирование"],
        "code": "def calc(x):\n    breakpoint()  # пауза в pdb: n, s, p x, c\n    return x * 2",
    },
    "Стандарт IEEE 754 (float)": {
        "aliases": ["IEEE 754"],
        "code": "import math\nprint(0.1 + 0.2 == 0.3)              # False\nprint(math.isclose(0.1 + 0.2, 0.3))  # True",
    },
    "Decimal и Fraction": {
        "aliases": ["Decimal", "Fraction"],
        "code": "from decimal import Decimal\nprint(Decimal('0.1') + Decimal('0.2'))  # 0.3 (точно!)",
    },
    "Короткое замыкание (short-circuit)": {
        "aliases": ["short-circuit", "короткое замыкание", "короткого замыкания"],
        "code": "items = []\nif items and items[0] > 0:  # items[0] не выполнится!\n    print('ok')",
    },
    "Тернарный оператор и pattern matching": {
        "aliases": ["тернарный оператор", "тернарное выражение", "pattern matching", "match / case"],
        "code": "parity = 'чётное' if n % 2 == 0 else 'нечётное'",
    },
    "Кодировка (UTF-8) и raw-строка": {
        "aliases": ["UTF-8", "Unicode", "raw-строка", "raw-строку"],
        "code": "raw = 'Привет'.encode('utf-8')  # 12 байт\npath = r'C:\\new\\test'          # слэши буквально",
    },
    "Срез (Slice) [start:stop:step]": {
        "aliases": ["срез", "срезы", "срезов"],
        "code": "s = 'PYTHON'\nprint(s[1:4], s[::-1])  # YTH NOHTYP",
    },
    "Raw- и f-строки (Formatted String Literals)": {
        "aliases": ["f-строка", "f-строки", "f-строками"],
        "code": "price = 19.5\nprint(f'Итого: {price:.2f} ₽')  # Итого: 19.50 ₽",
    },
    "Граница слова \\b и квантификатор": {
        "aliases": ["регулярные выражения", "регулярных выражений", "квантификатор"],
        "code": "import re\nre.findall(r'\\bхлеб\\b', 'хлеб и хлебница')  # ['хлеб']",
    },
    "Объект range": {
        "aliases": ["ленивый range"],
        "code": "r = range(0, 1_000_000, 2)  # занимает всего 48 байт в RAM!",
    },
    "Ветка else у цикла": {
        "aliases": ["for...else", "for ... else"],
        "code": "for x in [2, 4, 6]:\n    if x % 2:\n        break\nelse:\n    print('Нечётных не было!')",
    },
    "Асимптотическая сложность (Big-O)": {
        "aliases": ["Big-O", "O(1)", "O(n)", "O(n²)", "O(log n)"],
        "code": "# x in list -> O(n) (перебор)\n# x in set  -> O(1) (мгновенный хеш-поиск)",
    },
    "Амортизированное O(1)": {
        "aliases": ["over-allocation", "амортизированное O(1)"],
        "code": "arr = []\nfor i in range(1000):\n    arr.append(i)  # в среднем O(1) за шаг",
    },
    "Поверхностная vs глубокая копия": {
        "aliases": ["deepcopy", "поверхностная копия", "глубокая копия", "copy.deepcopy"],
        "code": "import copy\norig = [[1, 2], [3, 4]]\ndeep = copy.deepcopy(orig)  # независимые вложенные списки",
    },
    "collections.deque": {
        "aliases": ["deque", "collections.deque"],
        "code": "from collections import deque\nq = deque(['a', 'b'])\nq.popleft()  # 'a' за O(1)!",
    },
    "Стек (LIFO) и очередь (FIFO)": {
        "aliases": ["LIFO", "FIFO"],
        "code": "stack = [1, 2]; stack.pop()      # LIFO -> 2\n# Для FIFO используйте deque.popleft()",
    },
    "Главная и побочная диагонали": {
        "aliases": ["главная диагональ", "побочная диагональ"],
        "code": "# Главная:  i == j\n# Побочная: i + j == n - 1",
    },
    "Транспонирование матрицы": {
        "aliases": ["транспонирование", "транспонирования"],
        "code": "m = [[1, 2, 3], [4, 5, 6]]\nT = [list(col) for col in zip(*m)]  # [[1, 4], [2, 5], [3, 6]]",
    },
    "Скалярное произведение (dot product)": {
        "aliases": ["скалярное произведение", "dot product"],
        "code": "dot = sum(x * y for x, y in zip([1, 2], [3, 4]))  # 11",
    },
    "Косинусное сходство (Cosine Similarity)": {
        "aliases": ["косинусное сходство", "косинусного сходства", "Cosine Similarity"],
        "code": "cos = dot(a, b) / (norm(a) * norm(b))  # 1.0 = близкие по смыслу",
    },
    "Хешируемый объект (hashable)": {
        "aliases": ["хешируемый", "хешируемость", "hashable", "unhashable"],
        "code": "hash((1, 'a'))   # OK (кортеж неизменяем)\n# hash([1, 2])   # TypeError: unhashable type: 'list'",
    },
    "Распаковка (Unpacking)": {
        "aliases": ["распаковка", "распаковки"],
        "code": "first, *middle, last = [10, 20, 30, 40]\nprint(first, middle, last)  # 10 [20, 30] 40",
    },
    "frozenset (замороженное множество)": {
        "aliases": ["frozenset"],
        "code": "key = frozenset({'python', 'rag'})\ncache = {key: 'ok'}  # можно использовать как ключ dict!",
    },
    "Коллизия хешей": {
        "aliases": ["коллизия", "коллизии", "хеш-коллизии"],
        "code": "# Два разных ключа дали один слот (hash(k) % size):\n# dict решает коллизию открытой адресацией (зонд).",
    },
    "Хеш-функция и открытая адресация": {
        "aliases": ["хеш-таблица", "хеш-таблицы", "хеш-таблицах", "открытой адресации"],
        "code": "d = {'id': 1, 'name': 'Аня'}\nprint('name' in d)  # O(1) через хеш-таблицу",
    },
    "View-объект словаря": {
        "aliases": ["view-объект", "view-объекты"],
        "code": "d = {'a': 1}\nks = d.keys()\nd['b'] = 2\nprint(list(ks))  # ['a', 'b'] (живое окно!)",
    },
    "Обратный индекс (Inverted Index)": {
        "aliases": ["обратный индекс", "обратного индекса", "инвертированный индекс", "inverted index"],
        "code": "inv = {'rag': {'d1', 'd3'}, 'sql': {'d2', 'd3'}}\nprint(inv['rag'] & inv['sql'])  # {'d3'}",
    },
    "Функция как объект первого класса": {
        "aliases": ["объект первого класса", "функции высшего порядка"],
        "code": "TOOLS = {'add': lambda a, b: a + b}\nprint(TOOLS['add'](2, 3))  # 5",
    },
    "Замыкание (Closure)": {
        "aliases": ["замыкание", "замыкания", "замыканий", "Closure"],
        "code": "def make_mul(k):\n    return lambda x: x * k  # помнит k из внешней области!\ntriple = make_mul(3)\nprint(triple(5))  # 15",
    },
    "Правило LEGB": {
        "aliases": ["LEGB", "nonlocal"],
        "code": "# Порядок поиска имени: Local -> Enclosing -> Global -> Built-in",
    },
    "Аннотации типов (Type Hints, TypedDict, Protocol, mypy)": {
        "aliases": ["Type Hints", "аннотации типов", "TypedDict", "mypy", "pyright"],
        "code": "def greet(name: str, limit: int | None = None) -> str:\n    return f'Привет, {name}'[:limit]",
    },
    "Мемоизация (@lru_cache)": {
        "aliases": ["мемоизация", "мемоизации", "@lru_cache", "lru_cache"],
        "code": "from functools import lru_cache\n@lru_cache(maxsize=None)\ndef fib(n): return n if n < 2 else fib(n-1) + fib(n-2)",
    },
    "Итератор (Iterator)": {
        "aliases": ["итератор", "итератора", "итераторы", "итератором", "Iterator", "StopIteration"],
        "code": "it = iter([10, 20])\nprint(next(it), next(it))  # 10 20 (далее StopIteration)",
    },
    "Ленивые вычисления (Lazy Evaluation)": {
        "aliases": ["ленивые вычисления", "ленивых вычислений", "Lazy Evaluation"],
        "code": "gen = (x * x for x in range(1_000_000))  # 200 байт вместо 8 МБ!",
    },
    "Функция-генератор и yield": {
        "aliases": ["генератор", "генератора", "генераторы", "yield", "yield from"],
        "code": "def chunks(words, size):\n    for i in range(0, len(words), size):\n        yield words[i:i + size]",
    },
    "Контекстный менеджер (Context Manager)": {
        "aliases": ["контекстный менеджер", "менеджер контекста", "Context Manager", "with open"],
        "code": "with open('data.txt', encoding='utf-8') as f:\n    text = f.read()  # файл закроется автоматически",
    },
    "Порядок try / except / else / finally": {
        "aliases": ["try / except", "try/except"],
        "code": "try: n = int(raw)\nexcept ValueError: n = 0\nelse: print('OK')\nfinally: print('Всегда')",
    },
    "Исключение (Exception) и раскрутка стека": {
        "aliases": ["исключение", "исключения", "исключений", "BaseException"],
        "code": "class InsufficientFundsError(Exception):\n    pass\n# raise InsufficientFundsError('Мало средств')",
    },
    "EAFP и LBYL": {
        "aliases": ["EAFP", "LBYL"],
        "code": "# EAFP (питонично):\ntry: val = d[k]\nexcept KeyError: val = 'default'",
    },
    "Traceback (трассировка стека)": {
        "aliases": ["traceback", "трассировка"],
        "code": "# Читайте traceback СНИЗУ ВВЕРХ:\n# 1) последняя строка = тип и суть ошибки\n# 2) ближайший файл вашего проекта",
    },
    "Логирование (logging)": {
        "aliases": ["logging", "логирование", "structlog"],
        "code": "import logging\nlog = logging.getLogger(__name__)\nlog.info('Индексировано чанков: %d', 16)",
    },
    "Декоратор (Decorator)": {
        "aliases": ["декоратор", "декоратора", "декораторы", "декоратором", "Decorator"],
        "code": "def trace(fn):\n    def wrap(*a, **kw):\n        return fn(*a, **kw)\n    return wrap",
    },
    "functools.wraps и сохранение метаданных": {
        "aliases": ["functools.wraps", "@functools.wraps"],
        "code": "import functools\ndef dec(fn):\n    @functools.wraps(fn)\n    def wrap(*a, **kw): return fn(*a, **kw)\n    return wrap",
    },
    "Фабрика декораторов": {
        "aliases": ["фабрика декораторов", "фабрику декораторов"],
        "code": "def retry(times=3):\n    def dec(fn):\n        def wrap(*a, **kw): return fn(*a, **kw)\n        return wrap\n    return dec",
    },
    "Свойство (@property)": {
        "aliases": ["@property", "property"],
        "code": "class Circle:\n    @property\n    def radius(self): return self._r\n    @radius.setter\n    def radius(self, v):\n        if v <= 0: raise ValueError('r > 0')\n        self._r = v",
    },
    "Атрибут класса vs атрибут экземпляра": {
        "aliases": ["атрибут класса", "атрибут экземпляра", "@classmethod", "@staticmethod"],
        "code": "class User:\n    role = 'reader'            # атрибут класса\n    def __init__(self, name):\n        self.name = name       # атрибут экземпляра",
    },
    "MRO (Method Resolution Order)": {
        "aliases": ["MRO", "super()"],
        "code": "print([c.__name__ for c in Warrior.__mro__])\n# ['Warrior', 'Character', 'object']",
    },
    "Инкапсуляция и name mangling": {
        "aliases": ["инкапсуляция", "инкапсуляции", "name mangling"],
        "code": "class Flatiron:\n    def __checking_temperature(self): ...\n# Python переименует в _Flatiron__checking_temperature",
    },
    "Утиная типизация и Protocol": {
        "aliases": ["утиная типизация", "duck typing", "Protocol", "abc.ABC"],
        "code": "def animal_sound(animal):\n    return animal.make_sound()  # важен метод, не класс!",
    },
    "__slots__ и @dataclass": {
        "aliases": ["__slots__", "@dataclass", "dataclass"],
        "code": "from dataclasses import dataclass\n@dataclass(frozen=True, slots=True)\nclass Chunk:\n    id: str\n    text: str",
    },
    "Модуль, пакет и sys.modules": {
        "aliases": ["sys.modules", "__init__.py"],
        "code": "import math, sys\nprint('math' in sys.modules)  # True (кэш модулей)",
    },
    "sys.path и точка входа __main__": {
        "aliases": ["sys.path", "__main__"],
        "code": "if __name__ == '__main__':\n    main()  # запустится только напрямую, не при import",
    },
    "Виртуальное окружение (venv)": {
        "aliases": ["venv", "виртуальное окружение", "pyproject.toml"],
        "code": "python3 -m venv .venv\nsource .venv/bin/activate",
    },
    "uv и ruff (современный стек Python 2025–2026)": {
        "aliases": ["uv", "ruff", "uv.lock"],
        "code": "uv init && uv add fastapi pydantic\nuv run ruff check . && uv run pytest",
    },
    "Git и CI/CD (GitHub Actions)": {
        "aliases": ["CI/CD", "GitHub Actions", "pre-commit", ".gitignore"],
        "code": "git switch -c feat/rag-search\ngit add -A && git commit -m 'Add hybrid search'",
    },
    "Mock-объект и покрытие кода (Coverage)": {
        "aliases": ["Mock", "MagicMock", "моки", "coverage.py"],
        "code": "from unittest.mock import MagicMock\nfake_llm = MagicMock(return_value={'answer': 'OK'})",
    },
    "Фикстуры и параметризация (pytest)": {
        "aliases": ["pytest", "parametrize", "tmp_path"],
        "code": "@pytest.mark.parametrize('a,b,res', [(2, 3, 5), (-1, 1, 0)])\ndef test_sum(a, b, res): assert a + b == res",
    },
    "GIL (Global Interpreter Lock)": {
        "aliases": ["GIL", "Global Interpreter Lock", "PEP 703"],
        "code": "# CPU-bound -> multiprocessing (свой GIL на процесс)\n# I/O-bound -> asyncio или threading",
    },
    "I/O-bound и CPU-bound задачи": {
        "aliases": ["I/O-bound", "CPU-bound", "multiprocessing"],
        "code": "# Сеть/БД/LLM = I/O-bound (asyncio)\n# Расчёты/парсинг = CPU-bound (multiprocessing)",
    },
    "Состояние гонки (Race Condition)": {
        "aliases": ["состояние гонки", "состояния гонки", "race condition", "threading.Lock"],
        "code": "lock = threading.Lock()\nwith lock:\n    counter += 1  # атомарно и безопасно!",
    },
    "Корутина и Event Loop": {
        "aliases": ["корутина", "корутины", "корутин", "Event Loop"],
        "code": "async def fetch():\n    await asyncio.sleep(0.05)\n    return 'ok'",
    },
    "Сериализация и десериализация": {
        "aliases": ["сериализация", "сериализации", "десериализация", "pickle"],
        "code": "raw = json.dumps({'msg': 'Привет'}, ensure_ascii=False)\ndata = json.loads(raw)",
    },
    "RCE (Remote Code Execution)": {
        "aliases": ["RCE", "pickle.loads"],
        "code": "# НИКОГДА: pickle.loads(untrusted_bytes)!\n# ВСЕГДА:  json.loads(text)",
    },
    "REST и идемпотентность HTTP": {
        "aliases": ["REST", "идемпотентность", "идемпотентности", "HTTP"],
        "code": "# GET /health (200) | POST /ask (200/403/422/429)",
    },
    "JWT, CORS и FastAPI Depends": {
        "aliases": ["JWT", "CORS", "FastAPI Depends", "Idempotency-Key", "WebSocket"],
        "code": "@app.post('/ask')\ndef ask(req: AskRequest, user=Depends(get_current_user)):\n    return service.ask(req, user)",
    },
    "Индекс базы данных (B-Tree)": {
        "aliases": ["B-Tree", "EXPLAIN QUERY PLAN", "PRIMARY KEY", "FOREIGN KEY"],
        "code": "CREATE INDEX idx_queries_user ON queries(user_id);",
    },
    "ACID": {
        "aliases": ["ACID", "транзакция", "транзакции", "ROLLBACK", "COMMIT"],
        "code": "conn.execute('BEGIN TRANSACTION')\n# UPDATE ... -> COMMIT или ROLLBACK при ошибке",
    },
    "SQL-инъекция": {
        "aliases": ["SQL-инъекция", "SQL-инъекции", "SQL-инъекций", "параметризованные запросы"],
        "code": "cur.execute('SELECT * FROM users WHERE name = ?', (user_input,))",
    },
    "Проблема N+1 запросов и миграции БД (Alembic)": {
        "aliases": ["N+1", "Alembic", "миграции"],
        "code": "SELECT u.name, COUNT(p.id) FROM users u LEFT JOIN posts p ON u.id = p.user_id GROUP BY u.id",
    },
    "RAG (Retrieval-Augmented Generation)": {
        "aliases": ["RAG", "Retrieval-Augmented Generation"],
        "code": "# Вопрос -> Поиск топ-3 чанков -> Промпт с фактами -> Ответ с [c1]",
    },
    "Чанк и overlap (перекрытие)": {
        "aliases": ["чанкинг", "чанкинга", "overlap", "чанки"],
        "code": "step = max(1, size - overlap)\nfor i in range(0, len(words), step):\n    yield ' '.join(words[i:i + size])",
    },
    "RRF (Reciprocal Rank Fusion)": {
        "aliases": ["RRF", "Reciprocal Rank Fusion"],
        "code": "rrf[doc_id] = rrf.get(doc_id, 0.0) + 1.0 / (60 + rank)",
    },
    "BM25 и TF-IDF": {
        "aliases": ["BM25", "TF-IDF"],
        "code": "# BM25 ценит редкие термины (ERR_429) и тормозит спам повторов (TF-насыщение).",
    },
    "Reranker (Cross-Encoder, двухэтапный поиск)": {
        "aliases": ["Reranker", "Cross-Encoder", "Bi-Encoder"],
        "code": "# 1) BM25 + Vector -> топ-20 быстро\n# 2) Cross-Encoder -> топ-3 максимально точно",
    },
    "Context Engineering и Prompt Caching": {
        "aliases": ["Context Engineering", "Prompt Caching"],
        "code": "# Статичный префикс (правила + инструменты) -> кэшируется (-75..90% цены)\n# Динамический хвост -> вопрос пользователя",
    },
    "Tool / Function Calling": {
        "aliases": ["Tool Calling", "Function Calling"],
        "code": "TOOLS = {'calc_price': calc_price}\nresult = TOOLS[tool_name](**validated_args)",
    },
    "ИИ-агент и цикл ReAct": {
        "aliases": ["ReAct", "max_steps"],
        "code": "for step in range(1, max_steps + 1):\n    # Thought -> Action (Tool/RAG) -> Observation",
    },
    "MCP (Model Context Protocol)": {
        "aliases": ["MCP", "Model Context Protocol"],
        "code": "# MCP = «USB-C для ИИ»: стандартное описание Tools, Resources и Prompts.",
    },
    "Structured Outputs (JSON Schema / Pydantic)": {
        "aliases": ["Structured Outputs", "JSON Schema", "response_format"],
        "code": "class Answer(BaseModel):\n    text: str\n    grounded: bool\n    citations: list[str]",
    },
    "Трасса (Trace) агента": {
        "aliases": ["трасса", "трассу"],
        "code": "trace.append({'step': i, 'action': tool_name, 'ms': elapsed_ms})",
    },
    "Prompt Injection": {
        "aliases": ["Prompt Injection", "Guardrails"],
        "code": "if re.search(r'игнорируй\\s+.*правил|delete_db', query, re.I):\n    raise PermissionError('HTTP 403: Prompt Injection')",
    },
    "Слоистая архитектура (Layered Architecture)": {
        "aliases": ["слоистая архитектура", "Dependency Injection"],
        "code": "# api.py (HTTP) -> agent.py (логика) -> retriever.py / storage.py (данные)",
    },
    "Перцентиль задержки p95": {
        "aliases": ["p95", "request_id"],
        "code": "lat = sorted(latencies_ms)\np95 = lat[int(0.95 * (len(lat) - 1))]",
    },
    "Recall@K и MRR": {
        "aliases": ["Recall@K", "Recall@3", "MRR", "RAG Eval"],
        "code": "recall_at_3 = hits / total_questions\nmrr = sum(1.0 / rank for rank in ranks) / total_questions",
    },
    "Золотой датасет (Golden Dataset)": {
        "aliases": ["золотой датасет", "Golden Dataset"],
        "code": "GOLDEN = [{'q': 'Тариф Pro?', 'expected_doc': 'tariffs.md', 'must_answer': True}]",
    },
    "LLM-as-a-Judge и Faithfulness (верность источникам)": {
        "aliases": ["LLM-as-a-Judge", "Faithfulness", "RAGAS"],
        "code": "# Faithfulness = доля фактов в ответе, подтверждённых найденными чанками.",
    },
}

# 18 extra standalone essential terms not already emitted as separate `definition` blocks
EXTRA_HANDBOOK_TERMS: list[dict[str, Any]] = [
    {
        "id": "term-aliasing",
        "term": "Алиасинг (общая ссылка)",
        "category": "Коллекции и матрицы",
        "aliases": ["алиасинг", "алиасинга"],
        "formal": "Ситуация, когда две переменные или строки матрицы (`[[0]*3]*3`) ссылаются на один и тот же изменяемый объект в памяти — изменение через одно имя меняет объект для всех.",
        "simple": "Две таблички на дверях ведут в одну и ту же комнату: переставили стул через первую дверь — он передвинулся и за второй.",
        "code": "m = [[0] * 3 for _ in range(3)]  # 3 РАЗНЫХ списка (правильно!)\n# m = [[0] * 3] * 3              # 3 ссылки на ОДИН список (ловушка!)",
        "chapterId": "ch-05-lists-copying-memory",
        "chapterNum": 5,
        "secId": "s5-2",
        "secNum": "5.2",
        "secTitle": "Алиасинг, поверхностное и глубокое копирование",
    },
    {
        "id": "term-recursion",
        "term": "Рекурсия и базовый случай",
        "category": "Функции и ООП",
        "aliases": ["рекурсия", "рекурсии", "рекурсию", "RecursionError"],
        "formal": "Вызов функцией самой себя на уменьшенной подзадаче до достижения базового случая (условия выхода). Глубина стека в CPython по умолчанию ограничена 1000 кадрами.",
        "simple": "Как матрёшка или фильм «Начало» (Адонин, Гл. 11.5): открываем меньшую внутри большей, пока не дойдём до самой маленькой (базовый случай).",
        "code": "def factorial(n):\n    if n <= 1: return 1          # базовый случай!\n    return n * factorial(n - 1)  # шаг к базе",
        "chapterId": "ch-09-functions-legb-recursion",
        "chapterNum": 9,
        "secId": "s9-4",
        "secNum": "9.4",
        "secTitle": "Рекурсия, стек вызовов (аналогия «Начало») и мемоизация",
    },
    {
        "id": "term-polymorphism",
        "term": "Полиморфизм",
        "category": "Функции и ООП",
        "aliases": ["полиморфизм", "полиморфизма", "полиморфизмом"],
        "formal": "Способность единого кода работать с объектами разных классов через общий интерфейс методов (например, `animal.make_sound()` для `Cat`, `Dog`, `Duck`).",
        "simple": "Одна кнопка «Пуск» на пульте — но телевизор включает экран, а чайник греет воду: команда одна, результат зависит от объекта.",
        "code": "def animal_sound(a): return a.make_sound()\n# Работает для Cat(), Dog(), Duck() без if/elif!",
        "chapterId": "ch-13-oop-dunder-slots",
        "chapterNum": 13,
        "secId": "s13-3",
        "secNum": "13.3",
        "secTitle": "Наследование, встроенные типы, делегирование, MRO и полиморфизм (Адонин, Гл. 16)",
    },
    {
        "id": "term-dunder",
        "term": "Магические (dunder) методы",
        "category": "Функции и ООП",
        "aliases": ["dunder", "магические методы", "магических методов", "__repr__", "__missing__", "__enter__"],
        "formal": "Специальные методы с двойным подчёркиванием (`__init__`, `__repr__`, `__add__`, `__eq__`, `__getitem__`, `__enter__`/`__exit__`), подключающие класс к встроенным операторам и протоколам Python.",
        "simple": "Переходники к стандартным «кнопкам» языка: описали `__add__` — ваши объекты научились складываться плюсом `+`!",
        "code": "class Point:\n    def __init__(self, x, y): self.x, self.y = x, y\n    def __add__(self, o): return Point(self.x + o.x, self.y + o.y)",
        "chapterId": "ch-13-oop-dunder-slots",
        "chapterNum": 13,
        "secId": "s13-4",
        "secNum": "13.4",
        "secTitle": "Специальные (dunder) методы: все 9 семейств (Адонин, Гл. 15)",
    },
    {
        "id": "term-tdd",
        "term": "TDD (Red → Green → Refactor)",
        "category": "Инженерный стек",
        "aliases": ["TDD", "Test-Driven Development"],
        "formal": "Методология разработки через тестирование: сначала пишется падающий тест (Red), затем минимальный код для его прохождения (Green), затем чистка и рефакторинг (Refactor).",
        "simple": "Сначала формулируем экзаменационный билет, убеждаемся что зачёт не сдан, затем пишем ровно тот код, который сдаёт экзамен на отлично.",
        "code": "# 1) Red:    assert discount(100, 10) == 90  (падает)\n# 2) Green:  def discount(p, d): return p * (100 - d) / 100\n# 3) Refactor: перевести на Decimal и проверить тесты!",
        "chapterId": "ch-14-modules-testing-tdd",
        "chapterNum": 14,
        "secId": "s14-4",
        "secNum": "14.4",
        "secTitle": "Моки (unittest.mock), покрытие кода и TDD (Red → Green → Refactor)",
    },
    {
        "id": "term-asyncio",
        "term": "asyncio (асинхронный Python)",
        "category": "Инженерный стек",
        "aliases": ["asyncio", "asyncio.gather", "async def"],
        "formal": "Встроенная библиотека кооперативной многозадачности в одном потоке через `async def`, `await` и `Event Loop` — идеальна для сотен параллельных сетевых запросов, БД и вызовов LLM.",
        "simple": "Один расторопный официант (Адонин, Гл. 20.5): передал заказ на кухню (`await`) и не стоит столбом, а сразу обслуживает соседние столики.",
        "code": "res = await asyncio.gather(fetch('BM25'), fetch('VectorDB'))  # ждут одновременно!",
        "chapterId": "ch-15-concurrency-gil-asyncio",
        "chapterNum": 15,
        "secId": "s15-3",
        "secNum": "15.3",
        "secTitle": "Асинхронный Python (asyncio): аналогия «официант и кухня»",
    },
    {
        "id": "term-deadlock",
        "term": "Deadlock (взаимная блокировка)",
        "category": "Инженерный стек",
        "aliases": ["deadlock", "взаимная блокировка"],
        "formal": "Вечное зависание двух или более потоков/транзакций, когда поток A держит замок 1 и ждёт замок 2, а поток B держит замок 2 и ждёт замок 1.",
        "simple": "Две машины встретились на узком мосту лоб в лоб и ни одна не хочет сдавать назад. Решение: всегда захватывать замки в одном строгом порядке!",
        "code": "# Все потоки берут замки строго в порядке (lock_a, затем lock_b):\nwith lock_a:\n    with lock_b:\n        transfer()",
        "chapterId": "ch-15-concurrency-gil-asyncio",
        "chapterNum": 15,
        "secId": "s15-2",
        "secNum": "15.2",
        "secTitle": "Потоки (threading), состояние гонки и Lock",
    },
    {
        "id": "term-jsonl",
        "term": "JSONL / NDJSON (построчный JSON)",
        "category": "Инженерный стек",
        "aliases": ["JSONL", "NDJSON"],
        "formal": "Формат, в котором каждая строка файла является отдельным валидным JSON-объектом. Позволяет дописывать записи в конец и читать гигабайтные датасеты построчно с памятью `O(1)`.",
        "simple": "Вместо одного огромного свитка `[...]` — пачка отдельных карточек: 1 строчка = 1 запись.",
        "code": "with open('logs.jsonl', encoding='utf-8') as f:\n    for line in f:\n        row = json.loads(line)",
        "chapterId": "ch-16-serialization-json-api",
        "chapterNum": 16,
        "secId": "s16-4",
        "secNum": "16.4",
        "secTitle": "JSONL и потоковое чтение файлов знаний",
    },
    {
        "id": "term-pydantic",
        "term": "Pydantic (валидация схем)",
        "category": "Инженерный стек",
        "aliases": ["Pydantic", "BaseModel"],
        "formal": "Главная библиотека валидации и сериализации данных Python (на базе Rust в v2): проверяет входящий JSON по типам и ограничениям `Field(...)` за доли миллисекунды.",
        "simple": "«Таможня» на входе в сервер: если клиент прислал пустую строку из пробелов или `top_k=500`, Pydantic мгновенно отдаёт HTTP 422 до запуска ИИ.",
        "code": "class AskRequest(BaseModel):\n    query: str = Field(..., min_length=2, max_length=1000)\n    top_k: int = Field(default=3, ge=1, le=5)",
        "chapterId": "ch-16-serialization-json-api",
        "chapterNum": 16,
        "secId": "s16-3",
        "secNum": "16.3",
        "secTitle": "Валидация схем (dataclass / Pydantic) и основы HTTP/REST API",
    },
    {
        "id": "term-fastapi",
        "term": "FastAPI",
        "category": "Инженерный стек",
        "aliases": ["FastAPI", "OpenAPI", "Swagger"],
        "formal": "Современный асинхронный веб-фреймворк Python на базе Starlette и Pydantic v2 с автоматической проверкой типов и автогенерацией документации OpenAPI (`/docs`).",
        "simple": "Быстрый и удобный способ превратить ваши Python-функции в веб-API, к которому может стучаться сайт, мобильное приложение или Telegram-бот.",
        "code": "@app.post('/ask')\ndef ask(req: AskRequest):\n    return {'answer': service.run(req.query)}",
        "chapterId": "ch-20-production-rag-service",
        "chapterNum": 20,
        "secId": "s20-2",
        "secNum": "20.2",
        "secTitle": "FastAPI, Pydantic, наблюдаемость (request_id и p95 latency)",
    },
    {
        "id": "term-sqlite",
        "term": "SQLite (модуль sqlite3)",
        "category": "Инженерный стек",
        "aliases": ["SQLite", "sqlite3"],
        "formal": "Встроенная в Python реляционная SQL-база данных, хранящая все таблицы и индексы в одном файле на диске без установки отдельного сервера.",
        "simple": "Карманная SQL-база прямо из коробки Python: идеально для обучения, прототипов, локальных сервисов и `my_rag_service`.",
        "code": "import sqlite3\nconn = sqlite3.connect('knowledge.db')\nrows = conn.execute('SELECT id, text FROM chunks LIMIT 3').fetchall()",
        "chapterId": "ch-17-databases-sql-acid",
        "chapterNum": 17,
        "secId": "s17-1",
        "secNum": "17.1",
        "secTitle": "Реляционные БД, DDL/DML, JOIN и агрегатные функции",
    },
    {
        "id": "term-orm",
        "term": "ORM (SQLAlchemy) и NoSQL",
        "category": "Инженерный стек",
        "aliases": ["ORM", "SQLAlchemy", "NoSQL", "MongoDB", "Redis"],
        "formal": "ORM (Object-Relational Mapping) отображает строки таблиц SQL в классы Python и автоматически параметризует запросы. NoSQL — нереляционные хранилища (документные, ключ-значение, графовые, столбцовые).",
        "simple": "ORM позволяет работать с таблицами как с обычными объектами Python, а NoSQL-базы (Redis, MongoDB, Neo4j) выручают там, где строгие таблицы мешают.",
        "code": "# SQLAlchemy ORM (защищено от SQL-инъекций):\nuser = session.query(User).filter_by(role='admin').first()",
        "chapterId": "ch-17-databases-sql-acid",
        "chapterNum": 17,
        "secId": "s17-4",
        "secNum": "17.4",
        "secTitle": "SQL vs NoSQL vs векторные БД и роль ORM",
    },
    {
        "id": "term-embedding",
        "term": "Эмбеддинг (Embedding / вектор смысла)",
        "category": "RAG, Агенты и ИИ",
        "aliases": ["эмбеддинг", "эмбеддингов", "эмбеддинги", "Embedding"],
        "formal": "Плотный числовой вектор фиксированной размерности (`D` координат), кодирующий семантический смысл текста так, что синонимичные фразы оказываются близки по косинусному сходству.",
        "simple": "GPS-координаты смысла: фразы «цена подписки» и «стоимость тарифа» получают почти соседние точки на карте, хотя слова разные!",
        "code": "# Сравнение двух векторов смысла:\nscore = cosine_similarity(embed('цена подписки'), embed('стоимость тарифа'))",
        "chapterId": "ch-18-rag-under-the-hood",
        "chapterNum": 18,
        "secId": "s18-3",
        "secNum": "18.3",
        "secTitle": "Гибридный поиск: BM25 + Vector Cosine + RRF",
    },
    {
        "id": "term-rbac",
        "term": "RBAC (контроль доступа по ролям)",
        "category": "RAG, Агенты и ИИ",
        "aliases": ["RBAC"],
        "formal": "Role-Based Access Control — фильтрация данных строго по роли пользователя (`user`, `admin`) **до** ранжирования RAG и **внутри ключа кэша** `(role, query, top_k)`.",
        "simple": "Библиотекарь проверяет пропуск ДО того, как открывать сейф с секретными папками — обычный гость их физически не увидит.",
        "code": "allowed = [c for c in chunks if c.role == 'public' or user_role == 'admin']",
        "chapterId": "ch-18-rag-under-the-hood",
        "chapterNum": 18,
        "secId": "s18-4",
        "secNum": "18.4",
        "secTitle": "RBAC-безопасность, порог уверенности и цитирование [chunk_id]",
    },
    {
        "id": "term-grounding",
        "term": "Grounding и отказ от галлюцинаций",
        "category": "RAG, Агенты и ИИ",
        "aliases": ["Grounding", "галлюцинаций", "галлюцинации", "abstain"],
        "formal": "Привязка каждого факта в ответе LLM к найденным чанкам с цитатами `[chunk_id]` и обязательный порог уверенности: если релевантных документов нет, сервис честно отказывает.",
        "simple": "Правило «не знаешь — не выдумывай»: если в базе знаний нет ответа про борщ, бот честно говорит «данных нет».",
        "code": "if not hits or hits[0].score < MIN_SCORE:\n    return {'answer': 'В базе знаний нет данных.', 'grounded': False}",
        "chapterId": "ch-18-rag-under-the-hood",
        "chapterNum": 18,
        "secId": "s18-4",
        "secNum": "18.4",
        "secTitle": "RBAC-безопасность, порог уверенности и цитирование [chunk_id]",
    },
    {
        "id": "term-lru-cache",
        "term": "LRU-кэш и Rate Limit (429)",
        "category": "RAG, Агенты и ИИ",
        "aliases": ["LRU-кэш", "LRU-кэше", "Rate Limit", "OrderedDict"],
        "formal": "LRU (Least Recently Used) ограничивает размер кэша, вытесняя самую давно неиспользуемую запись (`OrderedDict.popitem(last=False)`). Rate Limiter ограничивает частоту запросов на пользователя (HTTP 429).",
        "simple": "Кэш мгновенно и бесплатно отдаёт ответы на повторные вопросы, а Rate Limit не даёт одному боту «положить» ваш сервер спамом.",
        "code": "key = (role, query.strip().lower(), top_k)  # обязательно с ролью!\ncache.move_to_end(key)",
        "chapterId": "ch-20-production-rag-service",
        "chapterNum": 20,
        "secId": "s20-1",
        "secNum": "20.1",
        "secTitle": "Слоистая архитектура my_rag_service — всё изученное в одном проекте",
    },
    {
        "id": "term-sse",
        "term": "SSE-стриминг (Server-Sent Events)",
        "category": "RAG, Агенты и ИИ",
        "aliases": ["SSE", "SSE-стриминг", "StreamingResponse"],
        "formal": "Односторонняя потоковая передача данных от сервера к клиенту поверх обычного HTTP (`text/event-stream`) через Python-генератор `yield` — стандарт для вывода ответа LLM по словам.",
        "simple": "Пользователь видит ответ сразу с первого слова (как в ChatGPT), а не ждёт 8 секунд перед пустым экраном.",
        "code": "def stream_sse(words):\n    for w in words:\n        yield f'data: {json.dumps({\"delta\": w})}\\n\\n'",
        "chapterId": "ch-20-production-rag-service",
        "chapterNum": 20,
        "secId": "s20-2",
        "secNum": "20.2",
        "secTitle": "FastAPI, Pydantic, наблюдаемость (request_id и p95 latency)",
    },
    {
        "id": "term-docker",
        "term": "Docker, Dockerfile и .env",
        "category": "Инженерный стек",
        "aliases": ["Docker", "Dockerfile", "docker-compose", ".dockerignore"],
        "formal": "Контейнеризация упаковывает код, интерпретатор Python 3.12 и все зависимости в изолированный воспроизводимый образ. Секреты (`.env`) передаются строго в рантайме и никогда не зашиваются в образ.",
        "simple": "Стандартный морской контейнер для вашего приложения: одинаково запустится на ноутбуке, у коллеги и на любом облачном сервере.",
        "code": "FROM python:3.12-slim\nCOPY requirements.txt .\nRUN pip install -r requirements.txt\nCOPY app/ ./app/\nUSER appuser",
        "chapterId": "ch-20-production-rag-service",
        "chapterNum": 20,
        "secId": "s20-4",
        "secNum": "20.4",
        "secTitle": "Контейнеризация Docker, секреты .env и план развития инженера",
    },
]


def _slugify(idx: int, term: str) -> str:
    ascii_bits = re.findall(r"[a-zA-Z0-9]+", term.lower())
    tail = "-".join(ascii_bits[:3]) if ascii_bits else f"def-{idx}"
    return f"ref-{idx:03d}-{tail}"


def _auto_aliases(term: str) -> list[str]:
    """Generate safe fallback aliases if a definition isn't explicitly curated."""
    out: list[str] = []
    # Extract parenthetical English acronym/term if >= 3 chars
    for m in re.findall(r"\(([^)]+)\)", term):
        tok = m.strip()
        if 3 <= len(tok) <= 32 and tok not in out:
            out.append(tok)
    base = re.sub(r"\s*\([^)]*\)", "", term).strip()
    if 4 <= len(base) <= 36 and base not in out:
        out.append(base)
    return out


def build_handbook(parts: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Build unified sorted handbook entries from all textbook definitions + standalone essentials."""
    entries: list[dict[str, Any]] = []
    seen_ids: set[str] = set()
    used_aliases: set[str] = set()
    idx = 0

    for part in parts:
        cat = PART_CATEGORY.get(part.get("num", 1), "Основы и память")
        for ch in part.get("chapters", []):
            for sec in ch.get("sections", []):
                sec_examples = [b for b in sec.get("blocks", []) if b.get("type") == "example"]
                first_ex = sec_examples[0] if sec_examples else None
                for blk in sec.get("blocks", []):
                    if blk.get("type") != "definition":
                        continue
                    idx += 1
                    term = blk["term"]
                    cur = TERM_CURATION.get(term, {})
                    raw_aliases = list(cur.get("aliases") or _auto_aliases(term))
                    clean_aliases = []
                    for al in raw_aliases:
                        key = al.lower()
                        if len(al) >= 2 and key not in used_aliases:
                            used_aliases.add(key)
                            clean_aliases.append(al)

                    code_snip = cur.get("code", "")
                    if not code_snip and first_ex:
                        # Take concise first 6 lines of the section's verified example
                        code_snip = "\n".join(first_ex["code"].splitlines()[:6])

                    eid = _slugify(idx, term)
                    while eid in seen_ids:
                        eid += "x"
                    seen_ids.add(eid)

                    entries.append({
                        "id": eid,
                        "term": term,
                        "category": cat,
                        "aliases": clean_aliases,
                        "formal": blk["formal"],
                        "simple": blk["simple"],
                        "code": code_snip,
                        "chapterId": ch["id"],
                        "chapterNum": ch["num"],
                        "chapterTitle": ch["title"],
                        "secId": sec["id"],
                        "secNum": sec["num"],
                        "secTitle": sec["title"],
                        "exampleTitle": first_ex["title"] if first_ex else "",
                    })

    # Add curated standalone terms
    ch_lookup: dict[str, dict[str, Any]] = {}
    for part in parts:
        for ch in part.get("chapters", []):
            ch_lookup[ch["id"]] = ch

    for extra in EXTRA_HANDBOOK_TERMS:
        ch = ch_lookup.get(extra["chapterId"], {})
        sec_ex_title = ""
        for sec in ch.get("sections", []):
            if sec["id"] == extra["secId"]:
                exs = [b["title"] for b in sec.get("blocks", []) if b.get("type") == "example"]
                sec_ex_title = exs[0] if exs else ""
                break
        clean_aliases = []
        for al in extra.get("aliases", []):
            key = al.lower()
            if len(al) >= 2 and key not in used_aliases:
                used_aliases.add(key)
                clean_aliases.append(al)
        item = dict(extra)
        item["aliases"] = clean_aliases
        item["chapterTitle"] = ch.get("title", "")
        item["exampleTitle"] = sec_ex_title
        assert item["id"] not in seen_ids, f"Duplicate handbook id: {item['id']}"
        seen_ids.add(item["id"])
        entries.append(item)

    assert len(entries) >= 100, f"Expected >= 100 handbook entries, got {len(entries)}"
    return entries
