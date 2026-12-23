from common import h_dict, h_list, h_obj, h_tuple, v_idx, v_ref, v_val


def get_modules():
    # =========================================================
    # MODULE 12.1 — Модули random и string
    # =========================================================
    m121_l1 = {
        "id": "12.1-prng-seed",
        "title": "ГПСЧ и random.seed(42): воспроизводимые числа",
        "subtitle": "Почему random — детерминированный автомат и randint vs randrange",
        "theory": {
            "keyIdea": "random использует алгоритм Mersenne Twister (детерминированный генератор псевдослучайных чисел). Одинаковый seed() всегда выдаёт одну и ту же последовательность — идеально для тестов, но НЕ для криптографии (для паролей берите модуль secrets)!",
            "sections": [
                {
                    "heading": "randint(a, b) vs randrange(a, b)",
                    "text": "randint(1, 6) ВКЛЮЧАЕТ обе границы (как кубик: 1..6), а randrange(1, 6) работает как range — правая граница 6 НЕ включается (1..5)."
                }
            ]
        },
        "debugger": {
            "title": "Детерминированный бросок кубика",
            "code": [
                "import random",
                "random.seed(42)",
                "a = random.randint(1, 6)",
                "b = random.randrange(1, 6)",
                "print(a, b)"
            ],
            "steps": [
                {
                    "line": 2,
                    "explanation": "random.seed(42) сбрасывает внутреннее состояние ГПСЧ в фиксированную точку.",
                    "vars": [v_ref("PRNG", "0xC00", True)],
                    "heap": [h_obj("0xC00", "Random", "состояние ГПСЧ", [("seed", 42)], True)],
                    "stdout": []
                },
                {
                    "line": 3,
                    "explanation": "randint(1, 6) берёт число из диапазона [1..6] включительно → получаем a = 6 и сдвигаем состояние ГПСЧ.",
                    "vars": [v_ref("PRNG", "0xC00"), v_val("a", 6, True)],
                    "heap": [h_obj("0xC00", "Random", "состояние ГПСЧ", [("seed", 42), ("calls", 1)], changed_keys=["calls"])],
                    "stdout": []
                },
                {
                    "line": 4,
                    "explanation": "randrange(1, 6) берёт число из [1..5] (без 6!) → получаем b = 1.",
                    "vars": [v_ref("PRNG", "0xC00"), v_val("a", 6), v_val("b", 1, True)],
                    "heap": [h_obj("0xC00", "Random", "состояние ГПСЧ", [("seed", 42), ("calls", 2)], changed_keys=["calls"])],
                    "stdout": []
                },
                {
                    "line": 5,
                    "explanation": "При любом запуске с seed(42) вывод всегда одинаков: 6 1.",
                    "vars": [v_val("a", 6), v_val("b", 1)],
                    "heap": [h_obj("0xC00", "Random", "состояние ГПСЧ", [("seed", 42), ("calls", 2)])],
                    "stdout": ["6 1"]
                }
            ]
        },
        "traps": [
            {
                "id": "trap-1",
                "title": "random.randrange(1, 6) никогда не выдаёт 6",
                "question": "Что выведет код и почему?",
                "code": "import random\nrandom.seed(1)\nprint(6 in {random.randrange(1, 6) for _ in range(100)})",
                "output": "False",
                "explanation": "randrange(start, stop) исключает stop, как и обычный range(). Для кубика нужно randint(1, 6) или randrange(1, 7).",
                "fixCode": "random.randint(1, 6)"
            },
            {
                "id": "trap-2",
                "title": "Одинаковый seed внутри цикла замораживает «случайность»",
                "question": "Что выведет код и почему?",
                "code": "import random\nres = []\nfor _ in range(3):\n    random.seed(7)\n    res.append(random.randint(1, 10))\nprint(res)",
                "output": "[6, 6, 6]",
                "explanation": "Вызов seed(7) на каждой итерации сбрасывает ГПСЧ в начало. seed() нужно вызывать один раз до цикла.",
                "fixCode": "random.seed(7)\nres = [random.randint(1, 10) for _ in range(3)]"
            }
        ]
    }

    m121_l2 = {
        "id": "12.1-shuffle-sample",
        "title": "shuffle() на месте vs sample() и модуль string",
        "subtitle": "Почему shuffle возвращает None и как выбирать уникальные элементы",
        "theory": {
            "keyIdea": "random.shuffle(lst) перемешивает список прямо на месте (O(N), алгоритм Фишера–Йетса) и возвращает None. random.sample(seq, k) не трогает исходную коллекцию и гарантирует k элементов без повторов.",
            "sections": [
                {
                    "heading": "Модуль string вместо ручного алфавита",
                    "text": "Вместо строк 'abcdef...' с опечатками используйте константы string.ascii_lowercase, string.digits и string.ascii_letters."
                }
            ]
        },
        "debugger": {
            "title": "Перемешивание и выборка без повторов",
            "code": [
                "import random, string",
                "random.seed(0)",
                "deck = list(string.digits[:4])",
                "pick = random.sample(deck, 2)",
                "random.shuffle(deck)",
                "print(pick, deck)"
            ],
            "steps": [
                {
                    "line": 3,
                    "explanation": "Берём первые 4 цифры из string.digits в список deck (0xC10).",
                    "vars": [v_ref("deck", "0xC10", True)],
                    "heap": [h_list("0xC10", "deck", ["0", "1", "2", "3"], True)],
                    "stdout": []
                },
                {
                    "line": 4,
                    "explanation": "sample(deck, 2) создаёт НОВЫЙ список pick (0xC11) из 2 уникальных элементов, НЕ меняя deck!",
                    "vars": [v_ref("deck", "0xC10"), v_ref("pick", "0xC11", True)],
                    "heap": [h_list("0xC10", "deck (не тронут)", ["0", "1", "2", "3"]), h_list("0xC11", "pick", ["3", "1"], True)],
                    "stdout": []
                },
                {
                    "line": 5,
                    "explanation": "shuffle(deck) перемешивает сам объект 0xC10 НА МЕСТЕ и возвращает None.",
                    "vars": [v_ref("deck", "0xC10"), v_ref("pick", "0xC11")],
                    "heap": [h_list("0xC10", "deck (перемешан)", ["3", "2", "1", "0"], changed_idx=[0, 1, 2, 3]), h_list("0xC11", "pick", ["3", "1"])],
                    "stdout": []
                },
                {
                    "line": 6,
                    "explanation": "Выводим выборку и перемешанную колоду.",
                    "vars": [v_ref("pick", "0xC11"), v_ref("deck", "0xC10")],
                    "heap": [h_list("0xC10", "deck", ["3", "2", "1", "0"]), h_list("0xC11", "pick", ["3", "1"])],
                    "stdout": ["['3', '1'] ['3', '2', '1', '0']"]
                }
            ]
        },
        "traps": [
            {
                "id": "trap-1",
                "title": "deck = random.shuffle(deck) превращает список в None",
                "question": "Что выведет код и почему?",
                "code": "import random\na = [1, 2, 3]\na = random.shuffle(a)\nprint(a)",
                "output": "None",
                "explanation": "shuffle() мутирует список на месте и возвращает None.",
                "fixCode": "random.shuffle(a)\nprint(a)"
            },
            {
                "id": "trap-2",
                "title": "sample() падает, если k больше длины коллекции",
                "question": "Что выведет код и почему?",
                "code": "import random\nrandom.sample([1, 2], 5)",
                "output": "ValueError: Sample larger than population or is negative",
                "explanation": "Невозможно выбрать 5 уникальных элементов из 2. Для выборки С повторениями используйте random.choices([1, 2], k=5).",
                "fixCode": "random.choices([1, 2], k=5)"
            }
        ]
    }

    mod_121 = {
        "id": "12.1",
        "title": "Модуль 12.1 — Модули random и string",
        "description": "ГПСЧ и seed(), разница randint/randrange, shuffle() на месте и sample() без повторов.",
        "lessons": [m121_l1, m121_l2],
    }

    # =========================================================
    # MODULE 13.1 — Decimal, Fraction и Complex
    # =========================================================
    m131_l1 = {
        "id": "13.1-float-vs-decimal",
        "title": "Почему 0.1 + 0.2 != 0.3 и точные деньги через Decimal",
        "subtitle": "Двоичное представление IEEE 754 и ловушка Decimal(0.1)",
        "theory": {
            "keyIdea": "float хранит числа в двоичной системе (IEEE 754), где 0.1 — бесконечная дробь. Для денег и бухгалтерии создавайте Decimal ИЗ СТРОКИ: Decimal('0.1').",
            "sections": [
                {
                    "heading": "Критическая ошибка: Decimal(0.1)",
                    "text": "Если передать в Decimal уже готовый float 0.1, Python сначала превратит 0.1 в неточную двоичную дробь 0.10000000000000000555..., и Decimal честно сохранит этот мусор! Передавайте строку: Decimal('0.1')."
                }
            ]
        },
        "debugger": {
            "title": "Сравнение float и Decimal",
            "code": [
                "from decimal import Decimal",
                "f_ok = (0.1 + 0.2 == 0.3)",
                "price = Decimal('0.10') + Decimal('0.20')",
                "d_ok = (price == Decimal('0.30'))",
                "print(f_ok, price, d_ok)"
            ],
            "steps": [
                {
                    "line": 2,
                    "explanation": "0.1 + 0.2 в двоичном float даёт 0.30000000000000004, поэтому сравнение с 0.3 даёт False!",
                    "vars": [v_val("f_ok", "False", True)],
                    "heap": [],
                    "stdout": []
                },
                {
                    "line": 3,
                    "explanation": "Создаём десятичные объекты из СТРОК: 0.10 + 0.20 складываются точно как на бумаге → Decimal('0.30').",
                    "vars": [v_val("f_ok", "False"), v_ref("price", "0xD01", True)],
                    "heap": [h_obj("0xD01", "Decimal", "точный баланс", [("sign", "+"), ("digits", "0.30")], True)],
                    "stdout": []
                },
                {
                    "line": 4,
                    "explanation": "Сравнение с Decimal('0.30') возвращает True — без ошибок округления!",
                    "vars": [v_val("f_ok", "False"), v_ref("price", "0xD01"), v_val("d_ok", "True", True)],
                    "heap": [h_obj("0xD01", "Decimal", "точный баланс", [("sign", "+"), ("digits", "0.30")])],
                    "stdout": []
                },
                {
                    "line": 5,
                    "explanation": "Выводим: False 0.30 True.",
                    "vars": [v_val("f_ok", "False"), v_ref("price", "0xD01"), v_val("d_ok", "True")],
                    "heap": [h_obj("0xD01", "Decimal", "точный баланс", [("digits", "0.30")])],
                    "stdout": ["False 0.30 True"]
                }
            ]
        },
        "traps": [
            {
                "id": "trap-1",
                "title": "Decimal(0.1) из float сохраняет двоичный хвост!",
                "question": "Что выведет код и почему?",
                "code": "from decimal import Decimal\nprint(Decimal(0.1) == Decimal('0.1'))",
                "output": "False",
                "explanation": "В Decimal(0.1) передаётся уже неточный float 0.10000000000000000555..., который не равен точному Decimal('0.1').",
                "fixCode": "Decimal('0.1')"
            },
            {
                "id": "trap-2",
                "title": "Нельзя складывать Decimal и float напрямую",
                "question": "Что выведет код и почему?",
                "code": "from decimal import Decimal\nprint(Decimal('1.5') + 0.5)",
                "output": "TypeError: unsupported operand type(s) for +: 'decimal.Decimal' and 'float'",
                "explanation": "Python специально запрещает смешивать точный и приближённый типы, чтобы вы не потеряли точность незаметно.",
                "fixCode": "Decimal('1.5') + Decimal('0.5')"
            }
        ]
    }

    m131_l2 = {
        "id": "13.1-fraction-exact",
        "title": "Рациональные дроби Fraction и авто-сокращение",
        "subtitle": "Точное сложение 1/3 + 1/6 без потери точности float",
        "theory": {
            "keyIdea": "Fraction(числитель, знаменатель) хранит пару целых чисел и автоматически сокращает дробь на НОД (math.gcd), поэтому 1/3 + 1/6 всегда равно ровно 1/2.",
            "sections": [
                {
                    "heading": "Когда Fraction лучше Decimal",
                    "text": "Даже Decimal не может точно записать 1/3 (0.3333... бесконечно). Fraction хранит (1, 3) идеально точно при любой длине целых чисел."
                }
            ]
        },
        "debugger": {
            "title": "Точное сложение долей",
            "code": [
                "from fractions import Fraction",
                "a = Fraction(2, 6)",
                "b = Fraction(1, 6)",
                "total = a + b",
                "print(a, total, total.numerator, total.denominator)"
            ],
            "steps": [
                {
                    "line": 2,
                    "explanation": "Fraction(2, 6) автоматически делится на НОД(2, 6) = 2 и хранит 1/3 (0xD10).",
                    "vars": [v_ref("a", "0xD10", True)],
                    "heap": [h_obj("0xD10", "Fraction", "a", [("numerator", 1), ("denominator", 3)], True)],
                    "stdout": []
                },
                {
                    "line": 3,
                    "explanation": "Создаётся дробь b = 1/6 (0xD11).",
                    "vars": [v_ref("a", "0xD10"), v_ref("b", "0xD11", True)],
                    "heap": [h_obj("0xD10", "Fraction", "a", [("numerator", 1), ("denominator", 3)]), h_obj("0xD11", "Fraction", "b", [("numerator", 1), ("denominator", 6)], True)],
                    "stdout": []
                },
                {
                    "line": 4,
                    "explanation": "1/3 + 1/6 = 3/6 → сразу сокращается до 1/2 в новом объекте total (0xD12).",
                    "vars": [v_ref("a", "0xD10"), v_ref("b", "0xD11"), v_ref("total", "0xD12", True)],
                    "heap": [h_obj("0xD10", "Fraction", "a", [("numerator", 1), ("denominator", 3)]), h_obj("0xD11", "Fraction", "b", [("numerator", 1), ("denominator", 6)]), h_obj("0xD12", "Fraction", "total", [("numerator", 1), ("denominator", 2)], True)],
                    "stdout": []
                },
                {
                    "line": 5,
                    "explanation": "Печатаем: 1/3 1/2 1 2.",
                    "vars": [v_ref("total", "0xD12")],
                    "heap": [h_obj("0xD12", "Fraction", "total", [("numerator", 1), ("denominator", 2)])],
                    "stdout": ["1/3 1/2 1 2"]
                }
            ]
        },
        "traps": [
            {
                "id": "trap-1",
                "title": "Знаменатель 0 вызывает ZeroDivisionError",
                "question": "Что выведет код и почему?",
                "code": "from fractions import Fraction\nFraction(1, 0)",
                "output": "ZeroDivisionError: Fraction(1, 0)",
                "explanation": "Дробь со знаменателем 0 математически не определена — конструктор проверяет это сразу.",
                "fixCode": "# Проверяйте denominator != 0 до создания Fraction"
            },
            {
                "id": "trap-2",
                "title": "Fraction(0.1) переносит двоичную ошибку float",
                "question": "Что выведет код и почему?",
                "code": "from fractions import Fraction\nprint(Fraction(0.1) == Fraction('1/10'))",
                "output": "False",
                "explanation": "Передавайте строку Fraction('0.1') или два int Fraction(1, 10), но не float 0.1.",
                "fixCode": "Fraction('0.1')"
            }
        ]
    }

    mod_131 = {
        "id": "13.1",
        "title": "Модуль 13.1 — Decimal, Fraction и Complex",
        "description": "Точность IEEE 754, финансовые расчёты Decimal('0.1') и рациональные дроби Fraction.",
        "lessons": [m131_l1, m131_l2],
    }

    # =========================================================
    # MODULE 15.1 — Функции: *args, **kwargs и def f(x=[])
    # =========================================================
    m151_l1 = {
        "id": "15.1-args-kwargs",
        "title": "Упаковка *args (tuple) и **kwargs (dict) в памяти",
        "subtitle": "Как интерпретатор собирает произвольные аргументы при вызове функции",
        "theory": {
            "keyIdea": "При вызове функции лишние позиционные аргументы упаковываются в неизменяемый tuple под именем args, а именованные — в новый dict под именем kwargs.",
            "sections": [
                {
                    "heading": "Зачем args — кортеж, а kwargs — словарь",
                    "text": "Порядок позиционных аргументов фиксирован, поэтому tuple быстрее и компактнее списка. Именованным аргументам нужен быстрый поиск по имени — поэтому dict."
                }
            ]
        },
        "debugger": {
            "title": "Вызов log('INFO', 200, 304, user='ann')",
            "code": [
                "def log(level, *codes, **meta):",
                "    print(level, codes, meta)",
                "log('INFO', 200, 304, user='ann')"
            ],
            "steps": [
                {
                    "line": 3,
                    "explanation": "Готовимся вызвать log с 3 позиционными и 1 именованным аргументом.",
                    "vars": [v_val("level", '"INFO"', True)],
                    "heap": [],
                    "stdout": []
                },
                {
                    "line": 1,
                    "explanation": "В кадре функции создаются: level='INFO', кортеж codes (0xE01) = (200, 304) и словарь meta (0xE02) = {'user': 'ann'}.",
                    "vars": [v_val("level", '"INFO"'), v_ref("codes", "0xE01", True), v_ref("meta", "0xE02", True)],
                    "heap": [h_tuple("0xE01", "*codes", [200, 304], True), h_dict("0xE02", "**meta", [("'user'", "ann")], True)],
                    "stdout": []
                },
                {
                    "line": 2,
                    "explanation": "Функция печатает level, tuple и dict.",
                    "vars": [v_val("level", '"INFO"'), v_ref("codes", "0xE01"), v_ref("meta", "0xE02")],
                    "heap": [h_tuple("0xE01", "*codes", [200, 304]), h_dict("0xE02", "**meta", [("'user'", "ann")])],
                    "stdout": ["INFO (200, 304) {'user': 'ann'}"]
                }
            ]
        },
        "traps": [
            {
                "id": "trap-1",
                "title": "*args — всегда tuple, а не list",
                "question": "Что выведет код и почему?",
                "code": "def f(*args):\n    print(type(args).__name__, args)\nf(1, 2)",
                "output": "tuple (1, 2)",
                "explanation": "Позиционная упаковка всегда создаёт кортеж, поэтому вызвать args.append(3) нельзя.",
                "fixCode": "# Если нужно изменять — list(args)"
            },
            {
                "id": "trap-2",
                "title": "Передать f(x=1, x=2) или продублировать позиционный + именованный",
                "question": "Что выведет код и почему?",
                "code": "def f(a, **kw):\n    return a, kw\nf(1, a=2)",
                "output": "TypeError: f() got multiple values for argument 'a'",
                "explanation": "Имя 'a' уже занято позиционным аргументом 1, поэтому повторное a=2 вызывает TypeError.",
                "fixCode": "f(1, b=2)"
            }
        ]
    }

    m151_l2 = {
        "id": "15.1-mutable-default",
        "title": "Ловушка def add(x, box=[]): общий список между вызовами!",
        "subtitle": "Когда вычисляются значения по умолчанию (__defaults__) и паттерн box=None",
        "theory": {
            "keyIdea": "Значения по умолчанию вычисляются ОДИН раз в момент выполнения строки def (а не при каждом вызове функции!) и сохраняются в атрибуте f.__defaults__. Изменяемый [] становится общим для всех вызовов!",
            "sections": [
                {
                    "heading": "Единственно правильный паттерн: box=None",
                    "text": "Всегда пишите def add(x, box=None): if box is None: box = []. Тогда новый список создаётся внутри тела функции при каждом вызове, где аргумент не передан.",
                    "code": "def add(x, box=None):\n    if box is None:\n        box = []\n    box.append(x)\n    return box"
                }
            ]
        },
        "debugger": {
            "title": "Один адрес box в __defaults__",
            "code": [
                "def add(x, box=[]):",
                "    box.append(x)",
                "    return box",
                "r1 = add('a')",
                "r2 = add('b')",
                "print(r1, r2, r1 is r2)"
            ],
            "steps": [
                {
                    "line": 1,
                    "explanation": "В момент def создаётся функция add и ЕДИНСТВЕННЫЙ список [] по адресу 0xE11 внутри add.__defaults__!",
                    "vars": [v_ref("add", "0xE10", True)],
                    "heap": [h_obj("0xE10", "function", "add", [("__defaults__", {"ref": "0xE11"})], True), h_list("0xE11", "общий box=[]", [], True)],
                    "stdout": []
                },
                {
                    "line": 2,
                    "explanation": "Первый вызов add('a'): локальный box указывает на 0xE11. append('a') мутирует 0xE11 → ['a'].",
                    "vars": [v_ref("add", "0xE10"), v_ref("box", "0xE11", True)],
                    "heap": [h_obj("0xE10", "function", "add", [("__defaults__", {"ref": "0xE11"})]), h_list("0xE11", "общий box=[]", ["a"], changed_idx=[0])],
                    "stdout": []
                },
                {
                    "line": 4,
                    "explanation": "r1 получает ссылку → 0xE11 (['a']).",
                    "vars": [v_ref("add", "0xE10"), v_ref("r1", "0xE11", True)],
                    "heap": [h_obj("0xE10", "function", "add", [("__defaults__", {"ref": "0xE11"})]), h_list("0xE11", "общий box=[]", ["a"])],
                    "stdout": []
                },
                {
                    "line": 2,
                    "explanation": "Второй вызов add('b'): Python НЕ создаёт новый []! Снова берётся 0xE11 и в него добавляется 'b' → ['a', 'b']!",
                    "vars": [v_ref("add", "0xE10"), v_ref("r1", "0xE11"), v_ref("box", "0xE11", True)],
                    "heap": [h_obj("0xE10", "function", "add", [("__defaults__", {"ref": "0xE11"})]), h_list("0xE11", "общий box=[]", ["a", "b"], changed_idx=[1])],
                    "stdout": []
                },
                {
                    "line": 6,
                    "explanation": "И r1, и r2 смотрят на ОДИН адрес 0xE11: ['a', 'b'] ['a', 'b'] True!",
                    "vars": [v_ref("add", "0xE10"), v_ref("r1", "0xE11"), v_ref("r2", "0xE11", True)],
                    "heap": [h_obj("0xE10", "function", "add", [("__defaults__", {"ref": "0xE11"})]), h_list("0xE11", "общий box=[]", ["a", "b"])],
                    "stdout": ["['a', 'b'] ['a', 'b'] True"]
                }
            ]
        },
        "traps": [
            {
                "id": "trap-1",
                "title": "Как выглядит безопасный паттерн с None",
                "question": "Что выведет код и почему?",
                "code": "def add(x, box=None):\n    if box is None:\n        box = []\n    box.append(x)\n    return box\nprint(add(1), add(2))",
                "output": "[1] [2]",
                "explanation": "None неизменяемо, а новый список [] создаётся заново при каждом вызове функции.",
                "fixCode": "# Всегда используйте None для изменяемых дефолтов!"
            },
            {
                "id": "trap-2",
                "title": "Та же ловушка с пустым словарём cache={}",
                "question": "Что выведет код и почему?",
                "code": "def put(k, v, cache={}):\n    cache[k] = v\n    return cache\nput('a', 1)\nprint(put('b', 2))",
                "output": "{'a': 1, 'b': 2}",
                "explanation": "Словарь {} в аргументе по умолчанию тоже сохраняется в __defaults__ между вызовами.",
                "fixCode": "def put(k, v, cache=None):\n    if cache is None: cache = {}"
            }
        ]
    }

    m151_l3 = {
        "id": "15.1-scopes-legb",
        "title": "Области видимости LEGB, замыкания и UnboundLocalError",
        "subtitle": "Почему присваивание x += 1 внутри функции прячет глобальный x",
        "theory": {
            "keyIdea": "Python ищет имена в порядке LEGB (Local → Enclosing → Global → Built-in), но решает, локальное имя или нет, на этапе КОМПИЛЯЦИИ тела функции: если внутри есть присваивание x = ..., имя x считается локальным во всей функции!",
            "sections": [
                {
                    "heading": "Замыкания (Closure)",
                    "text": "Внутренняя функция может «захватить» ссылку на переменную из внешней области Enclosing и изменять её через nonlocal — так строят лёгкие счётчики и декораторы без классов."
                }
            ]
        },
        "debugger": {
            "title": "Замыкание-счётчик с nonlocal",
            "code": [
                "def make_counter():",
                "    count = 0",
                "    def inc():",
                "        nonlocal count",
                "        count += 1",
                "        return count",
                "    return inc",
                "c = make_counter()",
                "print(c(), c())"
            ],
            "steps": [
                {
                    "line": 8,
                    "explanation": "Вызываем make_counter(): создаётся ячейка замыкания cell (0xE20) с count = 0 и функция inc (0xE21), ссылающаяся на 0xE20.",
                    "vars": [v_ref("c", "0xE21", True)],
                    "heap": [h_obj("0xE21", "function", "inc (closure)", [("__closure__", {"ref": "0xE20"})], True), h_obj("0xE20", "cell", "count", [("value", 0)], True)],
                    "stdout": []
                },
                {
                    "line": 5,
                    "explanation": "Первый вызов c(): nonlocal count изменяет ячейку 0xE20 (0 → 1) и возвращает 1.",
                    "vars": [v_ref("c", "0xE21")],
                    "heap": [h_obj("0xE21", "function", "inc", [("__closure__", {"ref": "0xE20"})]), h_obj("0xE20", "cell", "count", [("value", 1)], changed_keys=["value"])],
                    "stdout": []
                },
                {
                    "line": 5,
                    "explanation": "Второй вызов c(): та же ячейка 0xE20 увеличивается 1 → 2 и возвращает 2!",
                    "vars": [v_ref("c", "0xE21")],
                    "heap": [h_obj("0xE21", "function", "inc", [("__closure__", {"ref": "0xE20"})]), h_obj("0xE20", "cell", "count", [("value", 2)], changed_keys=["value"])],
                    "stdout": []
                },
                {
                    "line": 9,
                    "explanation": "make_counter() давно завершился, а cell count живёт в куче, пока жива функция c!",
                    "vars": [v_ref("c", "0xE21")],
                    "heap": [h_obj("0xE21", "function", "inc", [("__closure__", {"ref": "0xE20"})]), h_obj("0xE20", "cell", "count", [("value", 2)])],
                    "stdout": ["1 2"]
                }
            ]
        },
        "traps": [
            {
                "id": "trap-1",
                "title": "UnboundLocalError при чтении и изменении x",
                "question": "Что выведет код и почему?",
                "code": "x = 10\ndef f():\n    x += 1\nf()",
                "output": "UnboundLocalError: cannot access local variable 'x' where it is not associated with a value",
                "explanation": "Из-за x += 1 компилятор пометил x как локальную переменную, но прочитать её до присваивания нельзя.",
                "fixCode": "def f(x):\n    return x + 1  # лучше передавать аргументом!"
            },
            {
                "id": "trap-2",
                "title": "Позднее связывание lambda в цикле!",
                "question": "Что выведет код и почему?",
                "code": "funcs = [lambda: i for i in range(3)]\nprint([fn() for fn in funcs])",
                "output": "[2, 2, 2]",
                "explanation": "Все три lambda ссылаются на одну и ту же переменную цикла i, которая к моменту вызова стала равна 2.",
                "fixCode": "funcs = [lambda i=i: i for i in range(3)]  # [0, 1, 2]"
            }
        ]
    }

    mod_151 = {
        "id": "15.1",
        "title": "Модуль 15.1 — Функции: *args, **kwargs и def f(x=[])",
        "description": "Упаковка аргументов в tuple/dict, ловушка __defaults__ и замыкания LEGB.",
        "lessons": [m151_l1, m151_l2, m151_l3],
    }

    # =========================================================
    # MODULE 15.4 — Функции высшего порядка
    # =========================================================
    m154_l1 = {
        "id": "15.4-funcs-as-objects",
        "title": "Функции как объекты в памяти и передача без скобок",
        "subtitle": "Почему key=len работает, а key=len() падает",
        "theory": {
            "keyIdea": "В Python функции — такие же объекты первого класса в куче, как числа и списки. Имя f без скобок передаёт ссылку на саму функцию, а f() немедленно вызывает её и передаёт результат.",
            "sections": [
                {
                    "heading": "Зачем передавать функцию в функцию",
                    "text": "Паттерн стратегий (key=..., validator=..., handler=...) убирает дублирование циклов и позволяет настраивать поведение sorted/min/max без copy-paste."
                }
            ]
        },
        "debugger": {
            "title": "Сортировка по ключу-функции",
            "code": [
                "words = ['python', 'go', 'rust']",
                "fn = len",
                "res = sorted(words, key=fn)",
                "print(res)"
            ],
            "steps": [
                {
                    "line": 2,
                    "explanation": "Имя fn сохраняет ссылку на встроенную функцию len (0xF00) — скобок нет, вызова нет!",
                    "vars": [v_ref("words", "0xF01"), v_ref("fn", "0xF00", True)],
                    "heap": [h_obj("0xF00", "builtin_function", "len", [("__name__", "len")], True), h_list("0xF01", "words", ["python", "go", "rust"])],
                    "stdout": []
                },
                {
                    "line": 3,
                    "explanation": "sorted вызывает fn() для каждого слова (6, 2, 4) и создаёт новый список res (0xF02).",
                    "vars": [v_ref("fn", "0xF00"), v_ref("res", "0xF02", True)],
                    "heap": [h_obj("0xF00", "builtin_function", "len", [("__name__", "len")]), h_list("0xF02", "res", ["go", "rust", "python"], True)],
                    "stdout": []
                },
                {
                    "line": 4,
                    "explanation": "Результат: ['go', 'rust', 'python'].",
                    "vars": [v_ref("res", "0xF02")],
                    "heap": [h_list("0xF02", "res", ["go", "rust", "python"])],
                    "stdout": ["['go', 'rust', 'python']"]
                }
            ]
        },
        "traps": [
            {
                "id": "trap-1",
                "title": "Лишние скобки key=len()",
                "question": "Что выведет код и почему?",
                "code": "sorted(['a', 'bb'], key=len())",
                "output": "TypeError: len() takes exactly one argument (0 given)",
                "explanation": "len() вызывается немедленно до старта sorted, вместо того чтобы передать саму функцию len.",
                "fixCode": "sorted(['a', 'bb'], key=len)"
            },
            {
                "id": "trap-2",
                "title": "Вызов return func vs return func()",
                "question": "Что выведет код и почему?",
                "code": "def hi(): return 'ok'\ndef get_fn(): return hi\nprint(callable(get_fn()), get_fn()())",
                "output": "True ok",
                "explanation": "get_fn() возвращает сам объект функции hi (callable == True), и вторые скобки () вызывают её.",
                "fixCode": "# Следите за количеством скобок!"
            }
        ]
    }

    m154_l2 = {
        "id": "15.4-lambda-map-filter",
        "title": "Ленивые итераторы map() и filter() (O(1) памяти)",
        "subtitle": "Почему повторный проход по map() пуст и когда лучше list comprehension",
        "theory": {
            "keyIdea": "В Python 3 map() и filter() возвращают ленивый ОДНОРАЗОВЫЙ итератор (O(1) памяти): элемент вычисляется только по запросу next(), а после первого полного прохода итератор исчерпывается!",
            "sections": [
                {
                    "heading": "map/filter vs генераторы списков",
                    "text": "Если нужна готовая коллекция в списке — генератор [x * 2 for x in nums if x > 0] читаемее и быстрее в CPython, чем связка map(lambda..., filter(lambda...)). Но для потоковой обработки гигантских файлов ленивый map/filter незаменим!"
                }
            ]
        },
        "debugger": {
            "title": "Исчерпание итератора map()",
            "code": [
                "nums = [1, 2, 3]",
                "it = map(lambda x: x * 10, nums)",
                "first = list(it)",
                "second = list(it)",
                "print(first, second)"
            ],
            "steps": [
                {
                    "line": 2,
                    "explanation": "map() НЕ вычисляет [10, 20, 30] сразу — в куче создан лёгкий объект-итератор it (0xF10) с курсором pos = 0.",
                    "vars": [v_ref("nums", "0xF11"), v_ref("it", "0xF10", True)],
                    "heap": [h_list("0xF11", "nums", [1, 2, 3]), h_obj("0xF10", "map iterator", "it", [("pos", 0), ("exhausted", False)], True)],
                    "stdout": []
                },
                {
                    "line": 3,
                    "explanation": "list(it) вытягивает все элементы до конца: pos доходит до 3, итератор исчерпан!",
                    "vars": [v_ref("it", "0xF10"), v_ref("first", "0xF12", True)],
                    "heap": [h_obj("0xF10", "map iterator", "it", [("pos", 3), ("exhausted", True)], changed_keys=["pos", "exhausted"]), h_list("0xF12", "first", [10, 20, 30], True)],
                    "stdout": []
                },
                {
                    "line": 4,
                    "explanation": "Повторный list(it) сразу получает StopIteration и возвращает пустой список []!",
                    "vars": [v_ref("it", "0xF10"), v_ref("first", "0xF12"), v_ref("second", "0xF13", True)],
                    "heap": [h_obj("0xF10", "map iterator", "it", [("pos", 3), ("exhausted", True)]), h_list("0xF12", "first", [10, 20, 30]), h_list("0xF13", "second", [], True)],
                    "stdout": []
                },
                {
                    "line": 5,
                    "explanation": "Выводим: [10, 20, 30] [].",
                    "vars": [v_ref("first", "0xF12"), v_ref("second", "0xF13")],
                    "heap": [h_list("0xF12", "first", [10, 20, 30]), h_list("0xF13", "second", [])],
                    "stdout": ["[10, 20, 30] []"]
                }
            ]
        },
        "traps": [
            {
                "id": "trap-1",
                "title": "print(map(...)) показывает адрес, а не числа",
                "question": "Что выведет код и почему?",
                "code": "print(type(map(int, ['1', '2'])).__name__)",
                "output": "map",
                "explanation": "map() возвращает ленивый итератор типа map, а не список. Чтобы увидеть элементы, оберните в list().",
                "fixCode": "print(list(map(int, ['1', '2'])))"
            },
            {
                "id": "trap-2",
                "title": "filter(None, items) убирает ВСЕ falsy-значения, включая 0!",
                "question": "Что выведет код и почему?",
                "code": "print(list(filter(None, [0, 1, '', 'ok', False])))",
                "output": "[1, 'ok']",
                "explanation": "filter(None, ...) проверяет bool(x), поэтому вместе с '' и False выкидывается и валидное число 0.",
                "fixCode": "[x for x in items if x is not None]"
            }
        ]
    }

    m154_l3 = {
        "id": "15.4-reduce-any-all",
        "title": "Short-circuit в any() / all() и functools.reduce",
        "subtitle": "Мгновенная остановка на первом совпадении против полного прохода",
        "theory": {
            "keyIdea": "any() останавливается на ПЕРВОМ True, а all() — на ПЕРВОМ False. В паре с генератором (x > 10 for x in data) это даёт ленивую проверку без выделения списка!",
            "sections": [
                {
                    "heading": "Замечание о reduce()",
                    "text": "Вместо reduce(lambda a, b: a + b, nums) всегда используйте встроенный sum(nums) на C. reduce() полезен, когда нужна произвольная свёртка (например, произведение или композиция)."
                }
            ]
        },
        "debugger": {
            "title": "Свёртка reduce и ленивый any()",
            "code": [
                "from functools import reduce",
                "nums = [2, 3, 4]",
                "prod = reduce(lambda a, b: a * b, nums)",
                "has_big = any(x > 2 for x in nums)",
                "print(prod, has_big)"
            ],
            "steps": [
                {
                    "line": 3,
                    "explanation": "reduce сворачивает слева направо: (2 * 3) = 6, затем (6 * 4) = 24.",
                    "vars": [v_ref("nums", "0xF20"), v_val("prod", 24, True)],
                    "heap": [h_list("0xF20", "nums", [2, 3, 4])],
                    "stdout": []
                },
                {
                    "line": 4,
                    "explanation": "any() проверяет x=2 (False), x=3 (True) — и СРАЗУ останавливается! Число 4 даже не проверяется.",
                    "vars": [v_val("prod", 24), v_val("has_big", "True", True)],
                    "heap": [h_list("0xF20", "nums", [2, 3, 4], active_idx=1)],
                    "stdout": []
                },
                {
                    "line": 5,
                    "explanation": "Выводим 24 True.",
                    "vars": [v_val("prod", 24), v_val("has_big", "True")],
                    "heap": [h_list("0xF20", "nums", [2, 3, 4])],
                    "stdout": ["24 True"]
                }
            ]
        },
        "traps": [
            {
                "id": "trap-1",
                "title": "all([]) возвращает True (вакуумная истинность)!",
                "question": "Что выведет код и почему?",
                "code": "print(all([]), any([]))",
                "output": "True False",
                "explanation": "В пустой коллекции нет ни одного False, поэтому all([]) == True, а ни одного True нет, поэтому any([]) == False.",
                "fixCode": "if items and all(cond for x in items): ..."
            },
            {
                "id": "trap-2",
                "title": "Лишние [] внутри any([x > 0 for x in data]) убивают ленивость",
                "question": "Что выведет код и почему?",
                "code": "print(any([x == 1 for x in [1, 2, 3]]))",
                "output": "True",
                "explanation": "Квадратные скобки заставляют Python вычислить ВСЕ элементы до старта any(). Убирайте скобки: any(x == 1 for x in data).",
                "fixCode": "any(x == 1 for x in data)"
            }
        ]
    }

    mod_154 = {
        "id": "15.4",
        "title": "Модуль 15.4 — Функции высшего порядка",
        "description": "Функции как объекты, ленивые итераторы map/filter и short-circuit в any()/all().",
        "lessons": [m154_l1, m154_l2, m154_l3],
    }

    # =========================================================
    # MODULE 17.2 — Файлы и with open(...)
    # =========================================================
    m172_l1 = {
        "id": "17.2-with-cursor",
        "title": "Файловый курсор (tell/seek) и менеджер контекста with",
        "subtitle": "Почему второй read() возвращает пустую строку и как with закрывает файл",
        "theory": {
            "keyIdea": "Файловый объект хранит позицию курсора (в байтах/символах). Чтение сдвигает курсор в конец файла; вернуться в начало можно через seek(0). Конструкция with гарантирует вызов close() даже при исключении!",
            "sections": [
                {
                    "heading": "Замечание о реальных файлах",
                    "text": "В примерах ниже для офлайн-проверки используется io.StringIO — полный аналог текстового файла в памяти. Для файлов на диске всегда указывайте encoding='utf-8'."
                }
            ]
        },
        "debugger": {
            "title": "Курсор потока TextIO и авто-закрытие with",
            "code": [
                "import io",
                "with io.StringIO('hi\\nbye\\n') as f:",
                "    a = f.readline().strip()",
                "    pos1 = f.tell()",
                "    f.seek(0)",
                "    b = f.readline().strip()",
                "print(a, pos1, b, f.closed)"
            ],
            "steps": [
                {
                    "line": 2,
                    "explanation": "Менеджер контекста with открывает поток f (0xF50): курсор pos = 0, closed = False.",
                    "vars": [v_ref("f", "0xF50", True)],
                    "heap": [h_obj("0xF50", "TextIO", "f ('hi\\nbye\\n')", [("pos", 0), ("closed", False)], True)],
                    "stdout": []
                },
                {
                    "line": 3,
                    "explanation": "readline() читает первую строку 'hi\\n' и сдвигает курсор на 3-й символ.",
                    "vars": [v_ref("f", "0xF50"), v_val("a", '"hi"', True)],
                    "heap": [h_obj("0xF50", "TextIO", "f", [("pos", 3), ("closed", False)], changed_keys=["pos"])],
                    "stdout": []
                },
                {
                    "line": 4,
                    "explanation": "f.tell() возвращает текущее смещение курсора: 3.",
                    "vars": [v_ref("f", "0xF50"), v_val("a", '"hi"'), v_val("pos1", 3, True)],
                    "heap": [h_obj("0xF50", "TextIO", "f", [("pos", 3), ("closed", False)])],
                    "stdout": []
                },
                {
                    "line": 5,
                    "explanation": "f.seek(0) перематывает курсор обратно в начало файла!",
                    "vars": [v_ref("f", "0xF50"), v_val("a", '"hi"'), v_val("pos1", 3)],
                    "heap": [h_obj("0xF50", "TextIO", "f", [("pos", 0), ("closed", False)], changed_keys=["pos"])],
                    "stdout": []
                },
                {
                    "line": 6,
                    "explanation": "Повторный readline() снова читает 'hi' (а не 'bye'), так как курсор был перемотан.",
                    "vars": [v_ref("f", "0xF50"), v_val("a", '"hi"'), v_val("pos1", 3), v_val("b", '"hi"', True)],
                    "heap": [h_obj("0xF50", "TextIO", "f", [("pos", 3), ("closed", False)], changed_keys=["pos"])],
                    "stdout": []
                },
                {
                    "line": 7,
                    "explanation": "После выхода из блока with Python автоматически вызвал f.close() → closed = True!",
                    "vars": [v_ref("f", "0xF50"), v_val("a", '"hi"'), v_val("pos1", 3), v_val("b", '"hi"')],
                    "heap": [h_obj("0xF50", "TextIO", "f (закрыт)", [("pos", 3), ("closed", True)], changed_keys=["closed"])],
                    "stdout": ["hi 3 hi True"]
                }
            ]
        },
        "traps": [
            {
                "id": "trap-1",
                "title": "Второй f.read() возвращает пустую строку",
                "question": "Что выведет код и почему?",
                "code": "import io\nf = io.StringIO('hello')\n_ = f.read()\nprint(repr(f.read()))",
                "output": "''",
                "explanation": "После первого read() курсор стоит в самом конце файла, поэтому повторное чтение без seek(0) даёт ''.",
                "fixCode": "f.seek(0)"
            },
            {
                "id": "trap-2",
                "title": "Чтение из закрытого файла вызывает ValueError",
                "question": "Что выведет код и почему?",
                "code": "import io\nwith io.StringIO('x') as f:\n    pass\nf.read()",
                "output": "ValueError: I/O operation on closed file",
                "explanation": "Блок with закрывает поток сразу при выходе. Работать с файлом нужно только внутри блока with.",
                "fixCode": "with io.StringIO('x') as f:\n    data = f.read()"
            }
        ]
    }

    m172_l2 = {
        "id": "17.2-streaming-vs-read",
        "title": "Построчное чтение for line in f (O(1) RAM) vs readlines()",
        "subtitle": "Почему нельзя грузить лог на 10 ГБ в память через readlines()",
        "theory": {
            "keyIdea": "readlines() сразу загружает ВСЕ строки файла в огромный список в RAM. Итерация for line in f читает по одной строке за O(1) памяти — безопасно для файлов любого размера!",
            "sections": [
                {
                    "heading": "Убирайте только '\\n' через rstrip('\\n')",
                    "text": "Вызов line.strip() удаляет и ведущие пробелы/отступы, что может сломать отступы в коде или TSV. Для аккуратного снятия переноса строки используйте line.rstrip('\\n')."
                }
            ]
        },
        "debugger": {
            "title": "Потоковый подсчёт ошибок в логе",
            "code": [
                "import io",
                "log = io.StringIO('OK\\nERR: db\\nOK\\nERR: io\\n')",
                "errs = 0",
                "for line in log:",
                "    if line.rstrip('\\n').startswith('ERR'):",
                "        errs += 1",
                "print(errs)"
            ],
            "steps": [
                {
                    "line": 3,
                    "explanation": "Открыт поток log (0xF55) — весь лог в список НЕ копируется!",
                    "vars": [v_ref("log", "0xF55", True), v_val("errs", 0, True)],
                    "heap": [h_obj("0xF55", "TextIO", "log stream", [("current", "начало")], True)],
                    "stdout": []
                },
                {
                    "line": 5,
                    "explanation": "Строка 1: 'OK\\n' → после rstrip('\\n') не начинается с 'ERR' (errs = 0).",
                    "vars": [v_ref("log", "0xF55"), v_val("errs", 0), v_val("line", '"OK\\n"', True)],
                    "heap": [h_obj("0xF55", "TextIO", "log stream", [("current", "строка 1")], changed_keys=["current"])],
                    "stdout": []
                },
                {
                    "line": 6,
                    "explanation": "Строка 2: 'ERR: db\\n' → совпадение! errs = 1.",
                    "vars": [v_ref("log", "0xF55"), v_val("errs", 1, True), v_val("line", '"ERR: db\\n"', True)],
                    "heap": [h_obj("0xF55", "TextIO", "log stream", [("current", "строка 2")], changed_keys=["current"])],
                    "stdout": []
                },
                {
                    "line": 6,
                    "explanation": "После 'OK\\n' строка 4: 'ERR: io\\n' → errs = 2.",
                    "vars": [v_ref("log", "0xF55"), v_val("errs", 2, True), v_val("line", '"ERR: io\\n"', True)],
                    "heap": [h_obj("0xF55", "TextIO", "log stream", [("current", "строка 4")], changed_keys=["current"])],
                    "stdout": []
                },
                {
                    "line": 7,
                    "explanation": "Посчитаны все ошибки за O(1) дополнительной памяти: 2.",
                    "vars": [v_val("errs", 2)],
                    "heap": [h_obj("0xF55", "TextIO", "log stream", [("current", "EOF")])],
                    "stdout": ["2"]
                }
            ]
        },
        "traps": [
            {
                "id": "trap-1",
                "title": "Скрытый символ '\\n' ломает == сравнение",
                "question": "Что выведет код и почему?",
                "code": "import io\nline = io.StringIO('admin\\n').readline()\nprint(line == 'admin', line.rstrip('\\n') == 'admin')",
                "output": "False True",
                "explanation": "readline() сохраняет перенос строки '\\n' в конце каждой строки.",
                "fixCode": "line.rstrip('\\n')"
            },
            {
                "id": "trap-2",
                "title": "line.strip() съедает важные пробелы слева",
                "question": "Что выведет код и почему?",
                "code": "s = '  indented\\n'\nprint(repr(s.strip()), repr(s.rstrip('\\n')))",
                "output": "'indented' '  indented'",
                "explanation": "strip() обрезает пробелы с обеих сторон, а rstrip('\\n') снимает только перенос строки справа.",
                "fixCode": "s.rstrip('\\n')"
            }
        ]
    }

    mod_172 = {
        "id": "17.2",
        "title": "Модуль 17.2 — Файлы и with open(...)",
        "description": "Файловый курсор tell/seek, гарантии блока with и потоковое чтение за O(1) RAM.",
        "lessons": [m172_l1, m172_l2],
    }

    # =========================================================
    # MODULE ООП — Бонус: Классы и self
    # =========================================================
    oop_l1 = {
        "id": "oop-self-dict",
        "title": "Экземпляр, ссылка self и словарь __dict__",
        "subtitle": "Как Python передаёт объект первым аргументом в методы класса BankAccount",
        "theory": {
            "keyIdea": "Каждый экземпляр класса в Python — это отдельный объект в куче со своим словарём атрибутов __dict__. Вызов acc.deposit(50) автоматически переписывается в BankAccount.deposit(acc, 50), где acc приходит в параметр self!",
            "sections": [
                {
                    "heading": "Зачем нужен self",
                    "text": "Код методов хранится на классе один раз (экономия памяти!), а при вызове на конкретном экземпляре ссылка self указывает именно на тот адрес в куче, чьи поля нужно прочитать или изменить."
                }
            ]
        },
        "debugger": {
            "title": "Два независимых счёта BankAccount",
            "code": [
                "class BankAccount:",
                "    def __init__(self, owner, balance=0):",
                "        self.owner = owner",
                "        self.balance = balance",
                "    def deposit(self, amount):",
                "        self.balance += amount",
                "a = BankAccount('Аня', 100)",
                "b = BankAccount('Боб', 50)",
                "a.deposit(40)",
                "print(a.owner, a.balance, '|', b.owner, b.balance)"
            ],
            "steps": [
                {
                    "line": 7,
                    "explanation": "Создаётся экземпляр BankAccount по адресу 0x901. Внутри __init__ self указывает на 0x901 и заполняет его __dict__.",
                    "vars": [v_ref("a", "0x901", True)],
                    "heap": [h_obj("0x901", "BankAccount", "a (__dict__)", [("owner", "Аня"), ("balance", 100)], True)],
                    "stdout": []
                },
                {
                    "line": 8,
                    "explanation": "Создаётся второй независимый объект b по адресу 0x902 со своим __dict__.",
                    "vars": [v_ref("a", "0x901"), v_ref("b", "0x902", True)],
                    "heap": [
                        h_obj("0x901", "BankAccount", "a (__dict__)", [("owner", "Аня"), ("balance", 100)]),
                        h_obj("0x902", "BankAccount", "b (__dict__)", [("owner", "Боб"), ("balance", 50)], True),
                    ],
                    "stdout": []
                },
                {
                    "line": 6,
                    "explanation": "a.deposit(40) передаёт self = 0x901! Обновляется balance только у Ани (100 → 140), счёт Боба (0x902) не затронут.",
                    "vars": [v_ref("a", "0x901"), v_ref("b", "0x902"), v_ref("self", "0x901", True), v_val("amount", 40, True)],
                    "heap": [
                        h_obj("0x901", "BankAccount", "a (__dict__)", [("owner", "Аня"), ("balance", 140)], changed_keys=["balance"]),
                        h_obj("0x902", "BankAccount", "b (__dict__)", [("owner", "Боб"), ("balance", 50)]),
                    ],
                    "stdout": []
                },
                {
                    "line": 10,
                    "explanation": "Печатаем оба счёта: Аня 140 | Боб 50.",
                    "vars": [v_ref("a", "0x901"), v_ref("b", "0x902")],
                    "heap": [
                        h_obj("0x901", "BankAccount", "a (__dict__)", [("owner", "Аня"), ("balance", 140)]),
                        h_obj("0x902", "BankAccount", "b (__dict__)", [("owner", "Боб"), ("balance", 50)]),
                    ],
                    "stdout": ["Аня 140 | Боб 50"]
                }
            ]
        },
        "traps": [
            {
                "id": "trap-1",
                "title": "Забыли параметр self в методе класса",
                "question": "Что выведет код и почему?",
                "code": "class A:\n    def ping():\n        return 'pong'\nA().ping()",
                "output": "TypeError: A.ping() takes 0 positional arguments but 1 was given",
                "explanation": "Вызов A().ping() автоматически передаёт сам экземпляр A() первым аргументом, но ping() не принимает параметров.",
                "fixCode": "def ping(self): return 'pong'"
            },
            {
                "id": "trap-2",
                "title": "Забыли self. при обращении к полю в __init__",
                "question": "Что выведет код и почему?",
                "code": "class User:\n    def __init__(self, name):\n        name = name\nUser('Аня').name",
                "output": "AttributeError: 'User' object has no attribute 'name'",
                "explanation": "Без self. присваивание name = name остаётся локальной переменной и не записывает атрибут в __dict__ экземпляра.",
                "fixCode": "self.name = name"
            }
        ]
    }

    oop_l2 = {
        "id": "oop-class-vs-instance",
        "title": "Атрибут класса vs экземпляра: ловушка class Cart: items = []",
        "subtitle": "Алиасинг корзины между всеми пользователями и правильный __init__",
        "theory": {
            "keyIdea": "Изменяемый атрибут, объявленный прямо в теле класса (items = []), создаётся ОДИН раз и принадлежит классу — все экземпляры разделяют одну ссылку в куче! Создавайте изменяемые поля только в __init__ через self.items = [].",
            "sections": [
                {
                    "heading": "Почему так легко допустить этот баг",
                    "text": "В c1.items.append('x') Python не находит 'items' в __dict__ объекта c1, поднимается вверх к классу Cart, находит общий список 0x910 и мутирует его прямо на месте — поэтому товар появляется и у c2!"
                }
            ]
        },
        "debugger": {
            "title": "Общая корзина у двух покупателей!",
            "code": [
                "class Cart:",
                "    items = []",
                "c1 = Cart()",
                "c2 = Cart()",
                "c1.items.append('книга')",
                "print(c2.items, c1.items is c2.items)"
            ],
            "steps": [
                {
                    "line": 2,
                    "explanation": "При создании класса Cart (0x909) создаётся ОДИН общий список items по адресу 0x910.",
                    "vars": [v_ref("Cart", "0x909", True)],
                    "heap": [h_obj("0x909", "class", "Cart", [("items", {"ref": "0x910"})], True), h_list("0x910", "Cart.items (общий!)", [], True)],
                    "stdout": []
                },
                {
                    "line": 4,
                    "explanation": "У c1 (0x911) и c2 (0x912) свои __dict__ пока пусты — при чтении .items оба берут ссылку 0x910 у класса!",
                    "vars": [v_ref("Cart", "0x909"), v_ref("c1", "0x911", True), v_ref("c2", "0x912", True)],
                    "heap": [
                        h_obj("0x909", "class", "Cart", [("items", {"ref": "0x910"})]),
                        h_obj("0x911", "Cart", "c1 (пустой __dict__)", []),
                        h_obj("0x912", "Cart", "c2 (пустой __dict__)", []),
                        h_list("0x910", "Cart.items (общий!)", []),
                    ],
                    "stdout": []
                },
                {
                    "line": 5,
                    "explanation": "c1.items.append('книга') находит общий список 0x910 на классе и мутирует его!",
                    "vars": [v_ref("Cart", "0x909"), v_ref("c1", "0x911"), v_ref("c2", "0x912")],
                    "heap": [
                        h_obj("0x909", "class", "Cart", [("items", {"ref": "0x910"})]),
                        h_obj("0x911", "Cart", "c1", []),
                        h_obj("0x912", "Cart", "c2", []),
                        h_list("0x910", "Cart.items (общий!)", ["книга"], changed_idx=[0]),
                    ],
                    "stdout": []
                },
                {
                    "line": 6,
                    "explanation": "Книга оказалась и в корзине c2! Правильно: объявлять self.items = [] внутри __init__.",
                    "vars": [v_ref("c1", "0x911"), v_ref("c2", "0x912")],
                    "heap": [
                        h_obj("0x909", "class", "Cart", [("items", {"ref": "0x910"})]),
                        h_obj("0x911", "Cart", "c1", []),
                        h_obj("0x912", "Cart", "c2", []),
                        h_list("0x910", "Cart.items (общий!)", ["книга"]),
                    ],
                    "stdout": ["['книга'] True"]
                }
            ]
        },
        "traps": [
            {
                "id": "trap-1",
                "title": "Как исправить класс Cart",
                "question": "Что выведет код и почему?",
                "code": "class Cart:\n    def __init__(self):\n        self.items = []\nc1, c2 = Cart(), Cart()\nc1.items.append('книга')\nprint(c2.items)",
                "output": "[]",
                "explanation": "self.items = [] выполняется отдельно для каждого нового экземпляра — у c1 и c2 разные адреса списков в куче.",
                "fixCode": "# Всегда создавайте изменяемые поля в __init__"
            },
            {
                "id": "trap-2",
                "title": "Перепривязка c1.x = 2 не меняет Cart.x!",
                "question": "Что выведет код и почему?",
                "code": "class Box:\n    x = 1\nb1, b2 = Box(), Box()\nb1.x = 2\nprint(b1.x, b2.x, Box.x)",
                "output": "2 1 1",
                "explanation": "b1.x = 2 создаёт ЛИЧНЫЙ атрибут 'x' в __dict__ экземпляра b1, перекрывая Box.x, но не изменяя сам Box.x.",
                "fixCode": "# Для изменения атрибута класса пишите Box.x = 2"
            }
        ]
    }

    mod_oop = {
        "id": "ООП",
        "title": "ООП — Бонус: Классы и self",
        "description": "Словарь экземпляра __dict__, ссылка self и ловушка изменяемого атрибута класса.",
        "lessons": [oop_l1, oop_l2],
    }

    return [mod_121, mod_131, mod_151, mod_154, mod_172, mod_oop]
