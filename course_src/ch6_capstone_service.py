from common import h_dict, h_list, h_obj, h_set, v_idx, v_ref, v_val


def get_modules():
    # =========================================================
    # MODULE Продв+ — Инженерный Python: исключения, yield, декораторы, БД
    # =========================================================
    e_l1 = {
        "id": "eng-try-except-finally",
        "title": "Исключения try / except / else / finally в продакшн-коде",
        "subtitle": "Как перехватывать сбои ввода и API, не роняя весь сервис",
        "theory": {
            "keyIdea": "Блок else выполняется ТОЛЬКО если в try не было ошибки, а finally выполняется ВСЕГДА — даже при исключении или return (идеально для освобождения ресурсов и логов).",
            "sections": [
                {
                    "heading": "Почему нельзя писать голый except:",
                    "text": "Голый except: перехватывает даже системные сигналы вроде KeyboardInterrupt (Ctrl+C). В сервисах всегда указывают конкретный тип (ValueError, KeyError, TimeoutError) — так реальные баги не прячутся молча.",
                    "code": "try:\n    val = int(raw)\nexcept ValueError:\n    val = 0\nelse:\n    ok = True\nfinally:\n    done = True"
                },
                {
                    "heading": "Зачем это в ИИ-сервисе",
                    "text": "Внешний API LLM может вернуть битый JSON или таймаут. Изоляция опасной строки в try/except позволяет вернуть аккуратный fallback-ответ вместо падения всего сервера с кодом 500."
                }
            ]
        },
        "debugger": {
            "title": "Разбор try / except / else / finally на двух входах",
            "code": [
                "log = []",
                "for raw in ['42', 'bad']:",
                "    try:",
                "        num = int(raw)",
                "    except ValueError:",
                "        log.append('err')",
                "    else:",
                "        log.append(f'ok:{num}')",
                "    finally:",
                "        log.append('done')",
                "print(log)"
            ],
            "steps": [
                {
                    "line": 1,
                    "explanation": "Создаём пустой журнал событий log (0xC10).",
                    "vars": [v_ref("log", "0xC10", True)],
                    "heap": [h_list("0xC10", "log", [], True)],
                    "stdout": []
                },
                {
                    "line": 4,
                    "explanation": "raw = '42': int('42') успешно возвращает 42 без исключения.",
                    "vars": [v_val("raw", "'42'", True), v_val("num", 42, True), v_ref("log", "0xC10")],
                    "heap": [h_list("0xC10", "log", [])],
                    "stdout": []
                },
                {
                    "line": 8,
                    "explanation": "Ошибки не было → блок except пропущен, выполняется else: добавляем 'ok:42'.",
                    "vars": [v_val("raw", "'42'"), v_val("num", 42), v_ref("log", "0xC10")],
                    "heap": [h_list("0xC10", "log", ["'ok:42'"], changed_idx=[0])],
                    "stdout": []
                },
                {
                    "line": 10,
                    "explanation": "finally срабатывает всегда — записываем 'done'.",
                    "vars": [v_val("raw", "'42'"), v_ref("log", "0xC10")],
                    "heap": [h_list("0xC10", "log", ["'ok:42'", "'done'"], changed_idx=[1])],
                    "stdout": []
                },
                {
                    "line": 6,
                    "explanation": "raw = 'bad': int('bad') бросает ValueError → управление прыгает в except, else пропускается!",
                    "vars": [v_val("raw", "'bad'", True), v_ref("log", "0xC10")],
                    "heap": [h_list("0xC10", "log", ["'ok:42'", "'done'", "'err'"], changed_idx=[2])],
                    "stdout": []
                },
                {
                    "line": 10,
                    "explanation": "finally снова срабатывает после except — добавляем 'done'.",
                    "vars": [v_val("raw", "'bad'"), v_ref("log", "0xC10")],
                    "heap": [h_list("0xC10", "log", ["'ok:42'", "'done'", "'err'", "'done'"], changed_idx=[3])],
                    "stdout": []
                },
                {
                    "line": 11,
                    "explanation": "Цикл завершён чисто, сервис не упал: ['ok:42', 'done', 'err', 'done'].",
                    "vars": [v_ref("log", "0xC10")],
                    "heap": [h_list("0xC10", "log", ["'ok:42'", "'done'", "'err'", "'done'"])],
                    "stdout": ["['ok:42', 'done', 'err', 'done']"]
                }
            ]
        },
        "traps": [
            {
                "id": "trap-1",
                "title": "return внутри finally перетирает return из try!",
                "question": "Что выведет код и почему?",
                "code": "def f():\n    try:\n        return 'from_try'\n    finally:\n        return 'from_finally'\nprint(f())",
                "output": "from_finally",
                "explanation": "Блок finally обязан выполниться перед выходом из функции, поэтому его return полностью переписывает возврат из try.",
                "fixCode": "# Не пишите return внутри finally — только очистку ресурсов"
            },
            {
                "id": "trap-2",
                "title": "Перехват Exception не спасает от NameError в самом except",
                "question": "Что выведет код и почему?",
                "code": "try:\n    x = int('a')\nexcept ValueError:\n    pass\nprint('x' in locals())",
                "output": "False",
                "explanation": "int('a') упал ДО присваивания, поэтому переменная x так и не была создана.",
                "fixCode": "x = None\ntry:\n    x = int('a')\nexcept ValueError:\n    pass"
            }
        ]
    }

    e_l2 = {
        "id": "eng-generators-yield",
        "title": "Генераторы (yield) и потоковый стриминг ответов LLM",
        "subtitle": "Заморозка кадра стека и обработка данных за O(1) памяти",
        "theory": {
            "keyIdea": "Функция с yield не вычисляет весь список сразу — она возвращает объект-генератор, который выдаёт по одному элементу при каждом next() и запоминает точку остановки в памяти.",
            "sections": [
                {
                    "heading": "Почему стриминг в ChatGPT/Gemini работает на генераторах",
                    "text": "Вместо того чтобы ждать 5 секунд, пока LLM сгенерирует 300 слов, сервер отдаёт пользователю каждый токен сразу через yield chunk (Server-Sent Events). И для чтения гигабайтных файлов перед индексацией RAG генератор тратит O(1) RAM.",
                    "code": "def stream_tokens(words):\n    for w in words:\n        yield w"
                }
            ]
        },
        "debugger": {
            "title": "Пошаговая работа генератора-стримера",
            "code": [
                "def stream_reply(words):",
                "    for w in words:",
                "        yield w.upper()",
                "gen = stream_reply(['rag', 'ok'])",
                "first = next(gen)",
                "rest = list(gen)",
                "print(first, rest)"
            ],
            "steps": [
                {
                    "line": 4,
                    "explanation": "Вызов stream_reply(...) НЕ запускает тело цикла! Создаётся ленивый объект-генератор gen (0xC20) в состоянии «на старте».",
                    "vars": [v_ref("gen", "0xC20", True)],
                    "heap": [h_obj("0xC20", "generator", "gen", [("state", "'suspended'"), ("index", 0)], True)],
                    "stdout": []
                },
                {
                    "line": 3,
                    "explanation": "next(gen) запускает генератор до первого yield: w = 'rag', отдаём 'RAG' и замораживаем кадр стека.",
                    "vars": [v_val("w", "'rag'", True), v_val("first", "'RAG'", True), v_ref("gen", "0xC20")],
                    "heap": [h_obj("0xC20", "generator", "gen", [("state", "'paused @ line 3'"), ("index", 1)], changed_keys=["state", "index"])],
                    "stdout": []
                },
                {
                    "line": 6,
                    "explanation": "list(gen) дочитывает ТОЛЬКО оставшиеся элементы с места паузы: получает ['OK'], после чего генератор исчерпан (exhausted).",
                    "vars": [v_val("first", "'RAG'"), v_ref("rest", "0xC21", True), v_ref("gen", "0xC20")],
                    "heap": [
                        h_obj("0xC20", "generator", "gen", [("state", "'exhausted'"), ("index", 2)], changed_keys=["state", "index"]),
                        h_list("0xC21", "rest", ["'OK'"], True)
                    ],
                    "stdout": []
                },
                {
                    "line": 7,
                    "explanation": "Печатаем первый токен и остаток потока: RAG ['OK']. Повторный list(gen) вернул бы [].",
                    "vars": [v_val("first", "'RAG'"), v_ref("rest", "0xC21")],
                    "heap": [h_list("0xC21", "rest", ["'OK'"])],
                    "stdout": ["RAG ['OK']"]
                }
            ]
        },
        "traps": [
            {
                "id": "trap-1",
                "title": "Повторный проход по генератору даёт пустоту",
                "question": "Что выведет код и почему?",
                "code": "g = (x * 2 for x in [1, 2])\nprint(sum(g), sum(g))",
                "output": "6 0",
                "explanation": "Генератор одноразовый: первый sum(g) исчерпал его до конца, поэтому второй sum(g) получил 0 элементов.",
                "fixCode": "nums = [x * 2 for x in [1, 2]]  # если нужно читать дважды"
            },
            {
                "id": "trap-2",
                "title": "next() на пустом генераторе без default бросает StopIteration",
                "question": "Что выведет код и почему?",
                "code": "g = iter([])\nprint(next(g))",
                "output": "StopIteration: ",
                "explanation": "Когда элементы закончились, next(g) сигнализирует StopIteration. Передайте второй аргумент default, чтобы избежать ошибки.",
                "fixCode": "print(next(g, None))"
            }
        ]
    }

    e_l3 = {
        "id": "eng-decorators-retry",
        "title": "Декораторы под капотом: обёртка @retry и роутинг API",
        "subtitle": "Почему @decorator — это просто синтаксический сахар для fn = decorator(fn)",
        "theory": {
            "keyIdea": "Декоратор принимает функцию как объект, заворачивает её в замыкание wrapper(*args, **kwargs) и возвращает новую функцию. Так устроены @app.post('/ask') в FastAPI, @lru_cache и @retry для запросов к LLM.",
            "sections": [
                {
                    "heading": "Как работает @retry для нестабильной сети",
                    "text": "Вместо того чтобы дублировать циклы попыток в каждой функции вызова API, логику повтора выносят в один декоратор. В памяти имя функции начинает ссылаться на wrapper, а исходная функция хранится внутри его замыкания.",
                    "code": "def retry_once(fn):\n    def wrapper(*args, **kwargs):\n        try:\n            return fn(*args, **kwargs)\n        except RuntimeError:\n            return fn(*args, **kwargs)\n    return wrapper"
                }
            ]
        },
        "debugger": {
            "title": "Декоратор @retry_once спасает сбойный вызов LLM",
            "code": [
                "def retry_once(fn):",
                "    def wrapper():",
                "        try:",
                "            return fn()",
                "        except RuntimeError:",
                "            return fn()",
                "    return wrapper",
                "attempts = [0]",
                "@retry_once",
                "def call_llm():",
                "    attempts[0] += 1",
                "    if attempts[0] == 1:",
                "        raise RuntimeError('timeout')",
                "    return 'OK'",
                "res = call_llm()",
                "print(res, attempts[0])"
            ],
            "steps": [
                {
                    "line": 9,
                    "explanation": "Синтаксис @retry_once сразу после def вызывает call_llm = retry_once(call_llm). Имя call_llm теперь указывает на wrapper (0xC31), хранящий ссылку на оригинал (0xC30).",
                    "vars": [v_ref("call_llm", "0xC31", True), v_ref("attempts", "0xC32", True)],
                    "heap": [
                        h_obj("0xC31", "function", "wrapper", [("__closure__.fn", {"ref": "0xC30"})], True),
                        h_obj("0xC30", "function", "orig_call_llm", [("name", "'call_llm'")]),
                        h_list("0xC32", "attempts", [0], True)
                    ],
                    "stdout": []
                },
                {
                    "line": 13,
                    "explanation": "Попытка 1 внутри wrapper: attempts[0] становится 1, оригинал бросает RuntimeError('timeout').",
                    "vars": [v_ref("call_llm", "0xC31"), v_ref("attempts", "0xC32")],
                    "heap": [
                        h_obj("0xC31", "function", "wrapper", [("__closure__.fn", {"ref": "0xC30"})]),
                        h_obj("0xC30", "function", "orig_call_llm", [("name", "'call_llm'")]),
                        h_list("0xC32", "attempts", [1], changed_idx=[0])
                    ],
                    "stdout": []
                },
                {
                    "line": 6,
                    "explanation": "except RuntimeError перехватывает сбой и делает повторный вызов fn()!",
                    "vars": [v_ref("call_llm", "0xC31"), v_ref("attempts", "0xC32")],
                    "heap": [
                        h_obj("0xC31", "function", "wrapper", [("__closure__.fn", {"ref": "0xC30"})]),
                        h_obj("0xC30", "function", "orig_call_llm", [("name", "'call_llm'")]),
                        h_list("0xC32", "attempts", [1])
                    ],
                    "stdout": []
                },
                {
                    "line": 14,
                    "explanation": "Попытка 2: attempts[0] = 2 → условие сбоя ложно, возвращается 'OK'.",
                    "vars": [v_val("res", "'OK'", True), v_ref("attempts", "0xC32")],
                    "heap": [h_list("0xC32", "attempts", [2], changed_idx=[0])],
                    "stdout": []
                },
                {
                    "line": 16,
                    "explanation": "Клиент получил 'OK' со 2-й попытки, даже не заметив временный таймаут!",
                    "vars": [v_val("res", "'OK'"), v_ref("attempts", "0xC32")],
                    "heap": [h_list("0xC32", "attempts", [2])],
                    "stdout": ["OK 2"]
                }
            ]
        },
        "traps": [
            {
                "id": "trap-1",
                "title": "Забыли return в wrapper — функция возвращает None",
                "question": "Что выведет код и почему?",
                "code": "def log(fn):\n    def wrapper():\n        fn()\n    return wrapper\n@log\ndef hi():\n    return 42\nprint(hi())",
                "output": "None",
                "explanation": "wrapper вызвал fn(), но не вернул его результат через return fn().",
                "fixCode": "return fn()"
            },
            {
                "id": "trap-2",
                "title": "Без @functools.wraps(fn) теряется __name__ функции",
                "question": "Что выведет код и почему?",
                "code": "def dec(fn):\n    def wrap():\n        return fn()\n    return wrap\n@dec\ndef ask():\n    return 1\nprint(ask.__name__)",
                "output": "wrap",
                "explanation": "Имя ask теперь ссылается на объект wrap. Чтобы сохранить имя и документацию для FastAPI/логов, ставьте @functools.wraps(fn).",
                "fixCode": "from functools import wraps\n@wraps(fn)\ndef wrap(): ..."
            }
        ]
    }

    e_l4 = {
        "id": "eng-json-sqlite-store",
        "title": "JSON и локальная БД sqlite3: сохраняем базу знаний RAG",
        "subtitle": "Сериализация json.dumps + параметризованные SQL-запросы без инъекций",
        "theory": {
            "keyIdea": "sqlite3 встроен прямо в стандартную библиотеку Python и не требует отдельного сервера: в одной таблице можно хранить чанки, JSON-метаданные и эмбеддинги. Всегда подставляйте значения через (?, ?), а не f-строки!",
            "sections": [
                {
                    "heading": "Почему нельзя склеивать SQL через f-строки",
                    "text": "Если пользователь введёт в поиск строку со спецсимволами (SQL-инъекция), f-строка изменит структуру запроса. Передача кортежа параметров execute('... WHERE tag = ?', (tag,)) полностью исключает SQL-инъекции.",
                    "code": "conn = sqlite3.connect(':memory:')\ncur.execute('INSERT INTO chunks VALUES (?, ?)', (cid, json.dumps(meta)))"
                }
            ]
        },
        "debugger": {
            "title": "Хранение и поиск чанков RAG в встроенной SQLite БД",
            "code": [
                "import json, sqlite3",
                "conn = sqlite3.connect(':memory:')",
                "conn.execute('CREATE TABLE chunks (id TEXT, text TEXT, meta TEXT)')",
                "meta = json.dumps({'src': 'guide.md', 'page': 2}, ensure_ascii=False)",
                "conn.execute('INSERT INTO chunks VALUES (?, ?, ?)', ('c1', 'dict O(1)', meta))",
                "row = conn.execute('SELECT id, meta FROM chunks WHERE id = ?', ('c1',)).fetchone()",
                "loaded = json.loads(row[1])",
                "print(row[0], loaded['src'], loaded['page'])"
            ],
            "steps": [
                {
                    "line": 3,
                    "explanation": "Открываем локальную SQLite БД в RAM (':memory:') и создаём таблицу chunks (id, text, meta).",
                    "vars": [v_ref("conn", "0xC40", True)],
                    "heap": [h_obj("0xC40", "sqlite3.Connection", "chunks_db", [("table", "'chunks (0 rows)'")], True)],
                    "stdout": []
                },
                {
                    "line": 4,
                    "explanation": "Сериализуем словарь метаданных в JSON-строку с ensure_ascii=False (чтобы кириллица не превращалась в \\uXXXX).",
                    "vars": [v_val("meta", "'{\"src\": \"guide.md\", \"page\": 2}'", True), v_ref("conn", "0xC40")],
                    "heap": [h_obj("0xC40", "sqlite3.Connection", "chunks_db", [("table", "'chunks (0 rows)'")])],
                    "stdout": []
                },
                {
                    "line": 5,
                    "explanation": "Вставляем чанк 'c1' безопасным параметризованным запросом (?, ?, ?) — в таблице появилась 1 запись.",
                    "vars": [v_ref("conn", "0xC40")],
                    "heap": [h_obj("0xC40", "sqlite3.Connection", "chunks_db", [("table", "'chunks (1 row: c1)'")], changed_keys=["table"])],
                    "stdout": []
                },
                {
                    "line": 7,
                    "explanation": "Читаем строку по id='c1' и десериализуем JSON обратно в Python-словарь loaded (0xC41).",
                    "vars": [v_ref("loaded", "0xC41", True)],
                    "heap": [h_dict("0xC41", "loaded", [("'src'", "guide.md"), ("'page'", 2)], True)],
                    "stdout": []
                },
                {
                    "line": 8,
                    "explanation": "Выводим id и восстановленные метаданные источника: c1 guide.md 2.",
                    "vars": [v_ref("loaded", "0xC41")],
                    "heap": [h_dict("0xC41", "loaded", [("'src'", "guide.md"), ("'page'", 2)])],
                    "stdout": ["c1 guide.md 2"]
                }
            ]
        },
        "traps": [
            {
                "id": "trap-1",
                "title": "В JSON ключи-числа превращаются в строки!",
                "question": "Что выведет код и почему?",
                "code": "import json\nd = json.loads(json.dumps({1: 'a'}))\nprint(1 in d, '1' in d)",
                "output": "False True",
                "explanation": "По стандарту JSON ключами объекта могут быть только строки — числовой ключ 1 при сериализации стал строкой '1'.",
                "fixCode": "# Приводите ключи: {int(k): v for k, v in d.items()}"
            },
            {
                "id": "trap-2",
                "title": "Параметр execute(..., ('c1')) без запятой — это str, а не tuple!",
                "question": "Что выведет код и почему?",
                "code": "p = ('c1')\nprint(type(p).__name__, len(p))",
                "output": "str 2",
                "explanation": "Без запятой ('c1') — обычная строка длины 2, и sqlite3 воспримет её как 2 параметра ('c', '1') → ProgrammingError!",
                "fixCode": "p = ('c1',)  # кортеж из 1 элемента"
            }
        ]
    }

    mod_eng = {
        "id": "Продв+",
        "title": "Инженерный Python — try/except, yield, декораторы, SQLite",
        "description": "Мост к продакшн-коду: надёжная обработка ошибок, стриминг yield, @retry и хранение знаний в JSON/SQLite.",
        "lessons": [e_l1, e_l2, e_l3, e_l4],
    }

    # =========================================================
    # MODULE Проект — Свой ИИ-сервис: от строки кода до RAG-агента
    # =========================================================
    pr_l1 = {
        "id": "proj-01-schema-config",
        "title": "Этап 1. Контракт данных, валидация запроса и конфиг сервиса",
        "subtitle": "Зачем любой современный сервис начинается со схемы (dataclass / Pydantic)",
        "theory": {
            "keyIdea": "Прежде чем писать ИИ-логику, зафиксируйте строгий контракт входа/выхода: нормализация строки, проверка пустого запроса, ограничение top_k и чтение настроек без захардкоженных ключей.",
            "sections": [
                {
                    "heading": "От словарей курса к контракту API",
                    "text": "В FastAPI запрос приходит как JSON-словарь. Валидатор (Pydantic или dataclass) проверяет его на границе сервиса: обрезает пробелы, ограничивает top_k диапазоном 1..5 и сразу отсекает некорректные запросы с ошибкой 422.",
                    "code": "from dataclasses import dataclass\n@dataclass\nclass AskReq:\n    user_id: str\n    query: str\n    top_k: int = 3"
                }
            ]
        },
        "debugger": {
            "title": "Валидация входящего JSON-запроса к RAG-сервису",
            "code": [
                "def parse_request(raw):",
                "    q = str(raw.get('query', '')).strip()",
                "    if not q:",
                "        raise ValueError('empty query')",
                "    k = max(1, min(5, int(raw.get('top_k', 2))))",
                "    return {'query': q, 'top_k': k}",
                "payload = {'query': '  Что такое RAG?  ', 'top_k': 99}",
                "req = parse_request(payload)",
                "print(req)"
            ],
            "steps": [
                {
                    "line": 7,
                    "explanation": "На вход API пришёл «грязный» JSON payload (0xB10): лишние пробелы и огромный top_k = 99.",
                    "vars": [v_ref("payload", "0xB10", True)],
                    "heap": [h_dict("0xB10", "payload", [("'query'", "  Что такое RAG?  "), ("'top_k'", 99)], True)],
                    "stdout": []
                },
                {
                    "line": 2,
                    "explanation": "Безопасно читаем raw.get('query', '') и очищаем пробелы через .strip().",
                    "vars": [v_val("q", "'Что такое RAG?'", True), v_ref("payload", "0xB10")],
                    "heap": [h_dict("0xB10", "payload", [("'query'", "  Что такое RAG?  "), ("'top_k'", 99)])],
                    "stdout": []
                },
                {
                    "line": 5,
                    "explanation": "Зажимаем top_k в безопасный коридор [1, 5]: 99 превращается в 5 — защита от переполнения контекста LLM!",
                    "vars": [v_val("q", "'Что такое RAG?'"), v_val("k", 5, True)],
                    "heap": [h_dict("0xB10", "payload", [("'query'", "  Что такое RAG?  "), ("'top_k'", 99)])],
                    "stdout": []
                },
                {
                    "line": 8,
                    "explanation": "Возвращаем новый чистый словарь req (0xB11), не мутируя исходный payload.",
                    "vars": [v_ref("req", "0xB11", True)],
                    "heap": [h_dict("0xB11", "req", [("'query'", "Что такое RAG?"), ("'top_k'", 5)], True)],
                    "stdout": []
                },
                {
                    "line": 9,
                    "explanation": "Контракт соблюдён: {'query': 'Что такое RAG?', 'top_k': 5} можно безопасно передавать в RAG.",
                    "vars": [v_ref("req", "0xB11")],
                    "heap": [h_dict("0xB11", "req", [("'query'", "Что такое RAG?"), ("'top_k'", 5)])],
                    "stdout": ["{'query': 'Что такое RAG?', 'top_k': 5}"]
                }
            ]
        },
        "traps": [
            {
                "id": "trap-1",
                "title": "raw.get('query', '') вернёт None, если в JSON явно пришло {'query': null}",
                "question": "Что выведет код и почему?",
                "code": "raw = {'query': None}\nprint(repr(raw.get('query', '')))",
                "output": "None",
                "explanation": "Ключ 'query' существует, поэтому default '' не используется! Пишите (raw.get('query') or '').strip().",
                "fixCode": "q = (raw.get('query') or '').strip()"
            },
            {
                "id": "trap-2",
                "title": "Строка из одних пробелов '   ' считается True в if raw['query']:",
                "question": "Что выведет код и почему?",
                "code": "q = '   '\nprint(bool(q), bool(q.strip()))",
                "output": "True False",
                "explanation": "Непустая строка из пробелов истинна. Всегда вызывайте .strip() ДО проверки if not q.",
                "fixCode": "q = q.strip()\nif not q: raise ValueError('empty')"
            }
        ]
    }

    pr_l2 = {
        "id": "proj-02-ingest-db",
        "title": "Этап 2. Инжест базы знаний: документы → чанки → индекс",
        "subtitle": "Превращаем сырые статьи в структурированное хранилище + обратный индекс",
        "theory": {
            "keyIdea": "Конвейер индексации (Ingestion) запускается офлайн или при загрузке файла: режет тексты окном с перекрытием, привязывает источник (source) к каждому чанку и строит обратный индекс word → chunk_ids.",
            "sections": [
                {
                    "heading": "Почему индекс и хранилище разделены",
                    "text": "В таблице store (dict/SQLite) лежат полные тексты и метаданные чанков по id, а в inv_index (dict → set) — только слова и ссылки на id. При поиске мы мгновенно находим нужные id за O(1) и подтягиваем текст только для топ-K."
                }
            ]
        },
        "debugger": {
            "title": "Индексация 2 документов в локальную RAG-базу",
            "code": [
                "docs = [('faq.md', 'dict hash o1 fast'), ('rag.md', 'rag uses chunk index')]",
                "store = {}",
                "index = {}",
                "cid = 0",
                "for src, text in docs:",
                "    words = text.split()",
                "    for i in range(0, len(words), 2):",
                "        cid += 1",
                "        key = f'c{cid}'",
                "        chunk = words[i:i + 3]",
                "        store[key] = {'src': src, 'text': ' '.join(chunk)}",
                "        for w in set(chunk):",
                "            index.setdefault(w, []).append(key)",
                "print(len(store), index['rag'])"
            ],
            "steps": [
                {
                    "line": 4,
                    "explanation": "Инициализируем хранилище чанков store (0xB20), обратный индекс index (0xB21) и счётчик cid = 0.",
                    "vars": [v_val("cid", 0, True), v_ref("store", "0xB20", True), v_ref("index", "0xB21", True)],
                    "heap": [h_dict("0xB20", "store", {}, True), h_dict("0xB21", "index", {}, True)],
                    "stdout": []
                },
                {
                    "line": 11,
                    "explanation": "faq.md, i=0: чанк c1 = 'dict hash o1' (3 слова, шаг 2 → перекрытие 1 слово). Кладём в store['c1'].",
                    "vars": [v_val("key", "'c1'", True), v_idx("i", 0, True), v_ref("store", "0xB20"), v_ref("index", "0xB21")],
                    "heap": [
                        h_dict("0xB20", "store", [("'c1'", "faq.md: dict hash o1")], changed_keys=["'c1'"]),
                        h_dict("0xB21", "index", [("'dict'", "['c1']"), ("'hash'", "['c1']"), ("'o1'", "['c1']")], True)
                    ],
                    "stdout": []
                },
                {
                    "line": 11,
                    "explanation": "faq.md, i=2: чанк c2 = 'o1 fast' (слово 'o1' попало в оба чанка из-за перекрытия!).",
                    "vars": [v_val("key", "'c2'", True), v_idx("i", 2, True), v_ref("store", "0xB20"), v_ref("index", "0xB21")],
                    "heap": [
                        h_dict("0xB20", "store", [("'c1'", "faq.md: dict hash o1"), ("'c2'", "faq.md: o1 fast")], changed_keys=["'c2'"]),
                        h_dict("0xB21", "index", [("'o1'", "['c1', 'c2']"), ("'fast'", "['c2']")], changed_keys=["'o1'", "'fast'"])
                    ],
                    "stdout": []
                },
                {
                    "line": 13,
                    "explanation": "rag.md даёт ещё 2 чанка (c3='rag uses chunk', c4='chunk index'). В index['rag'] записан ['c3'].",
                    "vars": [v_val("cid", 4, True), v_ref("store", "0xB20"), v_ref("index", "0xB21")],
                    "heap": [
                        h_dict("0xB20", "store", [("'c1'", "faq.md"), ("'c2'", "faq.md"), ("'c3'", "rag.md"), ("'c4'", "rag.md")], changed_keys=["'c3'", "'c4'"]),
                        h_dict("0xB21", "index", [("'rag'", "['c3']"), ("'chunk'", "['c3', 'c4']"), ("'index'", "['c4']")], changed_keys=["'rag'", "'chunk'"])
                    ],
                    "stdout": []
                },
                {
                    "line": 14,
                    "explanation": "База готова: 4 чанка в store, а запрос по слову 'rag' за O(1) находит ['c3']!",
                    "vars": [v_ref("store", "0xB20"), v_ref("index", "0xB21")],
                    "heap": [
                        h_dict("0xB20", "store", [("'c1'", "faq.md"), ("'c2'", "faq.md"), ("'c3'", "rag.md"), ("'c4'", "rag.md")]),
                        h_dict("0xB21", "index", [("'rag'", "['c3']"), ("'chunk'", "['c3', 'c4']")])
                    ],
                    "stdout": ["4 ['c3']"]
                }
            ]
        },
        "traps": [
            {
                "id": "trap-1",
                "title": "Общий словарь метаданных meta для всех чанков документа",
                "question": "Что выведет код и почему?",
                "code": "meta = {'src': 'a.md'}\nchunks = []\nfor p in [1, 2]:\n    meta['page'] = p\n    chunks.append(meta)\nprint(chunks[0]['page'])",
                "output": "2",
                "explanation": "В chunks дважды положили ссылку на один dict meta, поэтому page=2 перезаписал первый чанк!",
                "fixCode": "chunks.append({**meta, 'page': p})"
            },
            {
                "id": "trap-2",
                "title": "Забыли нижний регистр при индексации — 'RAG' != 'rag'",
                "question": "Что выведет код и почему?",
                "code": "idx = {'RAG': ['c1']}\nprint(idx.get('rag', []))",
                "output": "[]",
                "explanation": "Ключи словаря чувствительны к регистру. Нормализуйте текст .lower() и при индексации, и при поиске.",
                "fixCode": "w = w.lower()"
            }
        ]
    }

    pr_l3_vecs = [{"ref": "0xB31"}, {"ref": "0xB32"}]
    pr_l3 = {
        "id": "proj-03-hybrid-retriever",
        "title": "Этап 3. Поисковый движок: матрица векторов + гибридный ранг",
        "subtitle": "Соединяем матрицы (2D-сетка), косинус и лексику в класс HybridRetriever",
        "theory": {
            "keyIdea": "В реальном RAG-сервисе поиск оформляют как класс HybridRetriever: он хранит матрицу эмбеддингов (N×D) и лексический индекс, вычисляет гибридный скор и возвращает строго Top-K чанков с оценками.",
            "sections": [
                {
                    "heading": "Как здесь сходятся все знания курса",
                    "text": "Вложенный список 2D-матрицы хранит векторы чанков, zip() считает скалярное произведение, dict копит баллы, а sorted(..., key=lambda x: -x[1]) выбирает победителей!"
                }
            ]
        },
        "debugger": {
            "title": "Гибридный поиск по матрице эмбеддингов 2 × 2 (2D-сетка)",
            "code": [
                "vecs = [[0.9, 0.1], [0.2, 0.9]]",
                "kw_hit = [1, 0]",
                "q_vec = [0.8, 0.2]",
                "scores = []",
                "for i in range(len(vecs)):",
                "    dot = sum(a * b for a, b in zip(q_vec, vecs[i]))",
                "    hybrid = round(0.7 * dot + 0.3 * kw_hit[i], 3)",
                "    scores.append((i, hybrid))",
                "scores.sort(key=lambda p: -p[1])",
                "print(scores)"
            ],
            "steps": [
                {
                    "line": 4,
                    "explanation": "Матрица vecs (0xB30 → 2 строки 0xB31, 0xB32) хранит эмбеддинги 2 чанков. Переключите «2D-сетка», чтобы видеть её как таблицу!",
                    "vars": [v_ref("vecs", "0xB30", True), v_ref("scores", "0xB33", True)],
                    "heap": [
                        h_list("0xB30", "vecs", pr_l3_vecs, True),
                        h_list("0xB31", "чанк 0", [0.9, 0.1], True),
                        h_list("0xB32", "чанк 1", [0.2, 0.9], True),
                        h_list("0xB33", "scores", [], True)
                    ],
                    "stdout": []
                },
                {
                    "line": 8,
                    "explanation": "i = 0: dot = 0.8*0.9 + 0.2*0.1 = 0.74, плюс совпадение по слову (kw_hit=1) → hybrid = 0.818.",
                    "vars": [v_idx("i", 0, True), v_val("hybrid", 0.818, True), v_ref("vecs", "0xB30"), v_ref("scores", "0xB33")],
                    "heap": [
                        h_list("0xB30", "vecs", pr_l3_vecs),
                        h_list("0xB31", "чанк 0", [0.9, 0.1], active_idx=0),
                        h_list("0xB32", "чанк 1", [0.2, 0.9]),
                        h_list("0xB33", "scores", ["(0, 0.818)"], changed_idx=[0])
                    ],
                    "stdout": []
                },
                {
                    "line": 8,
                    "explanation": "i = 1: dot = 0.8*0.2 + 0.2*0.9 = 0.34, ключевых слов нет → hybrid = 0.238.",
                    "vars": [v_idx("i", 1, True), v_val("hybrid", 0.238, True), v_ref("vecs", "0xB30"), v_ref("scores", "0xB33")],
                    "heap": [
                        h_list("0xB30", "vecs", pr_l3_vecs),
                        h_list("0xB31", "чанк 0", [0.9, 0.1]),
                        h_list("0xB32", "чанк 1", [0.2, 0.9], active_idx=0),
                        h_list("0xB33", "scores", ["(0, 0.818)", "(1, 0.238)"], changed_idx=[1])
                    ],
                    "stdout": []
                },
                {
                    "line": 10,
                    "explanation": "Сортируем по убыванию -p[1]: уверенно побеждает чанк 0 (0.818 против 0.238).",
                    "vars": [v_ref("scores", "0xB33")],
                    "heap": [
                        h_list("0xB30", "vecs", pr_l3_vecs),
                        h_list("0xB31", "чанк 0", [0.9, 0.1]),
                        h_list("0xB32", "чанк 1", [0.2, 0.9]),
                        h_list("0xB33", "scores", ["(0, 0.818)", "(1, 0.238)"])
                    ],
                    "stdout": ["[(0, 0.818), (1, 0.238)]"]
                }
            ]
        },
        "traps": [
            {
                "id": "trap-1",
                "title": "zip() молча обрезает векторы разной размерности",
                "question": "Что выведет код и почему?",
                "code": "a = [1, 2, 3]\nb = [10, 20]\nprint(sum(x * y for x, y in zip(a, b)))",
                "output": "50",
                "explanation": "zip() остановился на длине 2, потеряв 3-ю координату! В Python 3.10+ используйте zip(a, b, strict=True), чтобы сразу поймать несовпадение размерностей эмбеддингов.",
                "fixCode": "zip(a, b, strict=True)"
            },
            {
                "id": "trap-2",
                "title": "scores.sort() возвращает None!",
                "question": "Что выведет код и почему?",
                "code": "s = [(0, 0.2), (1, 0.9)]\ntop = s.sort(key=lambda p: -p[1])\nprint(top)",
                "output": "None",
                "explanation": "list.sort() сортирует список на месте и возвращает None. Для нового списка используйте sorted().",
                "fixCode": "top = sorted(s, key=lambda p: -p[1])"
            }
        ]
    }

    pr_l4 = {
        "id": "proj-04-agent-orchestrator",
        "title": "Этап 4. Оркестратор ИИ-агента: RAG + Tools + Guardrails",
        "subtitle": "Собираем единый класс RagAgent: безопасность → поиск → инструмент → ответ с цитатой",
        "theory": {
            "keyIdea": "Оркестратор связывает всё в один управляемый конвейер: 1) Guardrail режет инъекции; 2) роутер решает — нужен инструмент (calc/db) или база знаний RAG; 3) ответ всегда сопровождается источником и пишется в память сессии.",
            "sections": [
                {
                    "heading": "Почему агент — это обычный ООП-класс с чётким состоянием",
                    "text": "Внутри self хранятся ссылки на kb (база знаний), tools (белый словарь инструментов) и history (история диалога). Никакой магии — только чистая архитектура, которую легко тестировать и отлаживать."
                }
            ]
        },
        "debugger": {
            "title": "Работа класса RagAgent на 2 запросах (инструмент и RAG)",
            "code": [
                "class RagAgent:",
                "    def __init__(self, kb, tools):",
                "        self.kb = kb",
                "        self.tools = tools",
                "        self.history = []",
                "    def ask(self, query):",
                "        if 'delete' in query:",
                "            return 'BLOCKED'",
                "        if query.startswith('calc:'):",
                "            a, b = map(int, query[5:].split('*'))",
                "            ans = str(self.tools['mul'](a, b))",
                "        else:",
                "            ans = self.kb.get(query, 'Нет данных')",
                "        self.history.append((query, ans))",
                "        return ans",
                "agent = RagAgent({'rag': 'Поиск + LLM [d1]'}, {'mul': lambda x, y: x * y})",
                "print(agent.ask('calc:3*990'))",
                "print(agent.ask('rag'), len(agent.history))"
            ],
            "steps": [
                {
                    "line": 16,
                    "explanation": "Создаём экземпляр agent (0xB40): self.kb (0xB41), self.tools (0xB42) и пустой список self.history (0xB43).",
                    "vars": [v_ref("agent", "0xB40", True)],
                    "heap": [
                        h_obj("0xB40", "RagAgent", "agent", [("kb", {"ref": "0xB41"}), ("tools", {"ref": "0xB42"}), ("history", {"ref": "0xB43"})], True),
                        h_dict("0xB41", "kb", [("'rag'", "Поиск + LLM [d1]")]),
                        h_dict("0xB42", "tools", [("'mul'", "<lambda>")]),
                        h_list("0xB43", "history", [])
                    ],
                    "stdout": []
                },
                {
                    "line": 11,
                    "explanation": "Запрос 'calc:3*990': Guardrail пройден, роутер вызывает self.tools['mul'](3, 990) → '2970' (точный расчёт без галлюцинаций LLM!).",
                    "vars": [v_val("query", "'calc:3*990'", True), v_val("ans", "'2970'", True), v_ref("agent", "0xB40")],
                    "heap": [
                        h_obj("0xB40", "RagAgent", "agent", [("kb", {"ref": "0xB41"}), ("tools", {"ref": "0xB42"}), ("history", {"ref": "0xB43"})]),
                        h_dict("0xB41", "kb", [("'rag'", "Поиск + LLM [d1]")]),
                        h_dict("0xB42", "tools", [("'mul'", "<lambda>")]),
                        h_list("0xB43", "history", [])
                    ],
                    "stdout": []
                },
                {
                    "line": 17,
                    "explanation": "Сохраняем пару в history (0xB43) и печатаем 2970.",
                    "vars": [v_ref("agent", "0xB40")],
                    "heap": [
                        h_obj("0xB40", "RagAgent", "agent", [("kb", {"ref": "0xB41"}), ("tools", {"ref": "0xB42"}), ("history", {"ref": "0xB43"})]),
                        h_dict("0xB41", "kb", [("'rag'", "Поиск + LLM [d1]")]),
                        h_dict("0xB42", "tools", [("'mul'", "<lambda>")]),
                        h_list("0xB43", "history", ["('calc:3*990', '2970')"], changed_idx=[0])
                    ],
                    "stdout": ["2970"]
                },
                {
                    "line": 13,
                    "explanation": "Запрос 'rag': инструмент не нужен → агент достаёт ответ со ссылкой [d1] из self.kb.",
                    "vars": [v_val("query", "'rag'", True), v_val("ans", "'Поиск + LLM [d1]'", True), v_ref("agent", "0xB40")],
                    "heap": [
                        h_obj("0xB40", "RagAgent", "agent", [("kb", {"ref": "0xB41"}), ("tools", {"ref": "0xB42"}), ("history", {"ref": "0xB43"})]),
                        h_dict("0xB41", "kb", [("'rag'", "Поиск + LLM [d1]")]),
                        h_dict("0xB42", "tools", [("'mul'", "<lambda>")]),
                        h_list("0xB43", "history", ["('calc:3*990', '2970')"])
                    ],
                    "stdout": ["2970"]
                },
                {
                    "line": 18,
                    "explanation": "Ответ записан в history (длина 2) и возвращён пользователю: 'Поиск + LLM [d1] 2'.",
                    "vars": [v_ref("agent", "0xB40")],
                    "heap": [
                        h_obj("0xB40", "RagAgent", "agent", [("kb", {"ref": "0xB41"}), ("tools", {"ref": "0xB42"}), ("history", {"ref": "0xB43"})]),
                        h_dict("0xB41", "kb", [("'rag'", "Поиск + LLM [d1]")]),
                        h_dict("0xB42", "tools", [("'mul'", "<lambda>")]),
                        h_list("0xB43", "history", ["('calc:3*990', '2970')", "('rag', 'Поиск + LLM [d1]')"], changed_idx=[1])
                    ],
                    "stdout": ["2970", "Поиск + LLM [d1] 2"]
                }
            ]
        },
        "traps": [
            {
                "id": "trap-1",
                "title": "history = [] на уровне класса смешивает диалоги разных пользователей!",
                "question": "Что выведет код и почему?",
                "code": "class Bot:\n    history = []\na, b = Bot(), Bot()\na.history.append('secret')\nprint(b.history)",
                "output": "['secret']",
                "explanation": "Атрибут класса общий для всех сессий — чужая переписка утечёт другому пользователю! Всегда создавайте self.history = [] в __init__.",
                "fixCode": "def __init__(self):\n    self.history = []"
            },
            {
                "id": "trap-2",
                "title": "Проверка 'delete' in query без .lower() пропускает 'DELETE'",
                "question": "Что выведет код и почему?",
                "code": "q = 'DELETE all'\nprint('delete' in q, 'delete' in q.lower())",
                "output": "False True",
                "explanation": "Злоумышленник легко обойдёт наивный регистрозависимый фильтр. Всегда нормализуйте строку через .lower().",
                "fixCode": "if 'delete' in query.lower():"
            }
        ]
    }

    pr_l5 = {
        "id": "proj-05-api-cache-resilience",
        "title": "Этап 5. Веб-API сервиса: Rate Limit, LRU-кэш и HTTP-ответ",
        "subtitle": "Защищаем кошелёк от спама и ускоряем повторные вопросы с 2 сек до 1 мс",
        "theory": {
            "keyIdea": "Перед дорогим вызовом LLM веб-сервер (FastAPI) проверяет 2 вещи в dict: 1) не превышен ли лимит запросов пользователя (HTTP 429); 2) нет ли готового ответа в кэше (cache HIT — 0 токенов!).",
            "sections": [
                {
                    "heading": "Зачем кэшировать ответы в RAG-сервисе",
                    "text": "В реальных проектах 20–40% вопросов пользователей повторяются (например, «как сбросить пароль»). Попадание в словарь cache экономит деньги на API-токенах и отвечает мгновенно."
                }
            ]
        },
        "debugger": {
            "title": "Обработка 3 запросов через Rate Limiter (лимит 2) и кэш",
            "code": [
                "cache = {}",
                "quota = {}",
                "def handle_post(user, q):",
                "    if quota.get(user, 0) >= 2:",
                "        return (429, 'rate_limit')",
                "    quota[user] = quota.get(user, 0) + 1",
                "    if q in cache:",
                "        return (200, 'HIT:' + cache[q])",
                "    cache[q] = 'ans_' + q",
                "    return (200, 'MISS:' + cache[q])",
                "print(handle_post('u1', 'rag'))",
                "print(handle_post('u1', 'rag'))",
                "print(handle_post('u1', 'ai'))"
            ],
            "steps": [
                {
                    "line": 2,
                    "explanation": "Сервер стартует с двумя словарями в памяти: cache (0xB50) и счётчиком квот quota (0xB51).",
                    "vars": [v_ref("cache", "0xB50", True), v_ref("quota", "0xB51", True)],
                    "heap": [h_dict("0xB50", "cache", {}, True), h_dict("0xB51", "quota", {}, True)],
                    "stdout": []
                },
                {
                    "line": 11,
                    "explanation": "Запрос 1 ('u1', 'rag'): квота 0 < 2 → увеличиваем до 1; в кэше пусто (MISS) → вызываем агента и кэшируем 'ans_rag'.",
                    "vars": [v_val("user", "'u1'", True), v_val("q", "'rag'", True), v_ref("cache", "0xB50"), v_ref("quota", "0xB51")],
                    "heap": [
                        h_dict("0xB50", "cache", [("'rag'", "ans_rag")], changed_keys=["'rag'"]),
                        h_dict("0xB51", "quota", [("'u1'", 1)], changed_keys=["'u1'"])
                    ],
                    "stdout": ["(200, 'MISS:ans_rag')"]
                },
                {
                    "line": 12,
                    "explanation": "Запрос 2 ('u1', 'rag'): квота 1 → 2; ключ 'rag' УЖЕ в cache (HIT)! Отвечаем мгновенно за 0 токенов!",
                    "vars": [v_val("user", "'u1'"), v_val("q", "'rag'"), v_ref("cache", "0xB50"), v_ref("quota", "0xB51")],
                    "heap": [
                        h_dict("0xB50", "cache", [("'rag'", "ans_rag")]),
                        h_dict("0xB51", "quota", [("'u1'", 2)], changed_keys=["'u1'"])
                    ],
                    "stdout": ["(200, 'MISS:ans_rag')", "(200, 'HIT:ans_rag')"]
                },
                {
                    "line": 13,
                    "explanation": "Запрос 3 ('u1', 'ai'): quota['u1'] == 2 >= 2 → срабатывает Rate Limiter (HTTP 429), защита от перерасхода!",
                    "vars": [v_val("user", "'u1'"), v_val("q", "'ai'", True), v_ref("cache", "0xB50"), v_ref("quota", "0xB51")],
                    "heap": [
                        h_dict("0xB50", "cache", [("'rag'", "ans_rag")]),
                        h_dict("0xB51", "quota", [("'u1'", 2)])
                    ],
                    "stdout": ["(200, 'MISS:ans_rag')", "(200, 'HIT:ans_rag')", "(429, 'rate_limit')"]
                }
            ]
        },
        "traps": [
            {
                "id": "trap-1",
                "title": "Кэш без лимита размера вызывает утечку памяти (OOM)",
                "question": "Что выведет код и почему?",
                "code": "cache = {}\nfor i in range(1000):\n    cache[f'q{i}'] = 'x'\nprint(len(cache))",
                "output": "1000",
                "explanation": "Обычный dict растёт бесконечно. В проде ограничивайте размер (LRU на dict или Redis с TTL).",
                "fixCode": "if len(cache) >= 500: del cache[next(iter(cache))]"
            },
            {
                "id": "trap-2",
                "title": "Кэш только по тексту вопроса без учёта прав пользователя",
                "question": "Что выведет код и почему?",
                "code": "cache = {'salary': 'admin_only_data'}\nprint(cache.get('salary'))",
                "output": "admin_only_data",
                "explanation": "Если документы имеют разный доступ, ключ кэша обязан быть кортежем (role, query)!",
                "fixCode": "key = (user_role, query)"
            }
        ]
    }

    pr_l6 = {
        "id": "proj-06-eval-deploy",
        "title": "Этап 6. Оценка качества (RAG Eval), бюджет токенов и деплой",
        "subtitle": "Как доказать цифрами (Recall@K и цитирование), что ваш ИИ-сервис работает надёжно",
        "theory": {
            "keyIdea": "«На глаз вроде работает» в ИИ-сервисах не годится: создайте мини-датасет из 10–30 эталонных пар (вопрос → ожидаемый doc_id) и автоматически считайте Recall@K + долю ответов со ссылками перед каждым деплоем.",
            "sections": [
                {
                    "heading": "Минимальный чек-лист перед запуском в прод",
                    "text": "1) Eval-скрипт на Python (Recall@K ≥ 0.85). 2) Подсчёт стоимости токенов через Decimal. 3) Логирование latency и ошибок. 4) Упаковка в Dockerfile + секреты только в переменных окружения (.env)."
                }
            ]
        },
        "debugger": {
            "title": "Авто-оценка качества поиска (Recall@2) перед деплоем",
            "code": [
                "eval_set = [('dict', 'd1'), ('rag', 'd3'), ('agent', 'd5')]",
                "retrieved = {'dict': ['d1', 'd2'], 'rag': ['d2', 'd3'], 'agent': ['d1', 'd2']}",
                "hits = 0",
                "for q, expected in eval_set:",
                "    if expected in retrieved.get(q, []):",
                "        hits += 1",
                "recall = round(hits / len(eval_set), 2)",
                "ready = recall >= 0.65",
                "print(f'Recall@2={recall} ready={ready}')"
            ],
            "steps": [
                {
                    "line": 3,
                    "explanation": "Загружаем эталонный набор eval_set (3 вопроса), фактическую выдачу retrieved (0xB60) и счётчик hits = 0.",
                    "vars": [v_val("hits", 0, True), v_ref("retrieved", "0xB60", True)],
                    "heap": [h_dict("0xB60", "retrieved", [("'dict'", "['d1', 'd2']"), ("'rag'", "['d2', 'd3']"), ("'agent'", "['d1', 'd2']")], True)],
                    "stdout": []
                },
                {
                    "line": 6,
                    "explanation": "q='dict', expected='d1': 'd1' есть в ['d1', 'd2'] → попадание! hits = 1.",
                    "vars": [v_val("q", "'dict'", True), v_val("expected", "'d1'", True), v_val("hits", 1, True), v_ref("retrieved", "0xB60")],
                    "heap": [h_dict("0xB60", "retrieved", [("'dict'", "['d1', 'd2']"), ("'rag'", "['d2', 'd3']"), ("'agent'", "['d1', 'd2']")])],
                    "stdout": []
                },
                {
                    "line": 6,
                    "explanation": "q='rag', expected='d3': 'd3' найден на 2-м месте → попадание! hits = 2.",
                    "vars": [v_val("q", "'rag'", True), v_val("expected", "'d3'", True), v_val("hits", 2, True), v_ref("retrieved", "0xB60")],
                    "heap": [h_dict("0xB60", "retrieved", [("'dict'", "['d1', 'd2']"), ("'rag'", "['d2', 'd3']"), ("'agent'", "['d1', 'd2']")])],
                    "stdout": []
                },
                {
                    "line": 5,
                    "explanation": "q='agent', expected='d5': промах (в топе только d1, d2). Значит, нужно улучшить чанкинг или синонимы для 'agent'!",
                    "vars": [v_val("q", "'agent'", True), v_val("expected", "'d5'", True), v_val("hits", 2), v_ref("retrieved", "0xB60")],
                    "heap": [h_dict("0xB60", "retrieved", [("'dict'", "['d1', 'd2']"), ("'rag'", "['d2', 'd3']"), ("'agent'", "['d1', 'd2']")])],
                    "stdout": []
                },
                {
                    "line": 9,
                    "explanation": "Recall@2 = 2/3 = 0.67 >= 0.65 → базовый порог пройден (ready=True), а промах по 'agent' записан в план улучшений.",
                    "vars": [v_val("recall", 0.67, True), v_val("ready", "True", True)],
                    "heap": [h_dict("0xB60", "retrieved", [("'dict'", "['d1', 'd2']"), ("'rag'", "['d2', 'd3']"), ("'agent'", "['d1', 'd2']")])],
                    "stdout": ["Recall@2=0.67 ready=True"]
                }
            ]
        },
        "traps": [
            {
                "id": "trap-1",
                "title": "Пустой eval_set вызывает ZeroDivisionError в hits / len(eval_set)",
                "question": "Что выведет код и почему?",
                "code": "eval_set = []\nprint(0 / len(eval_set))",
                "output": "ZeroDivisionError: division by zero",
                "explanation": "Всегда проверяйте len(eval_set) > 0 в метриках качества, чтобы CI-тест не падал с неясной ошибкой.",
                "fixCode": "recall = hits / len(eval_set) if eval_set else 0.0"
            },
            {
                "id": "trap-2",
                "title": "Подсчёт стоимости токенов через float накапливает погрешность",
                "question": "Что выведет код и почему?",
                "code": "print(0.001 + 0.002 == 0.003)",
                "output": "True",
                "explanation": "На малых суммах может повезти, но при сложении тысяч запросов 0.1 + 0.2 != 0.3 — для биллинга всегда используйте Decimal!",
                "fixCode": "from decimal import Decimal\nDecimal('0.001') + Decimal('0.002')"
            }
        ]
    }

    mod_project = {
        "id": "Проект",
        "title": "Проект — Свой ИИ-сервис от строки кода до RAG-агента",
        "description": "Полная цепочка создания современного сервиса: схема API → RAG-БД → гибридный поиск → агент с Guardrails → кэш/Rate Limit → Eval и деплой.",
        "lessons": [pr_l1, pr_l2, pr_l3, pr_l4, pr_l5, pr_l6],
    }

    import ch6_beginner_theory
    return ch6_beginner_theory.apply([mod_eng, mod_project])
