from common import h_list, h_set, h_tuple, h_dict, v_idx, v_ref, v_val


def get_modules():
    # =========================================================
    # MODULE 6.2 — Кортежи. Часть 1
    # =========================================================
    m62_l1 = {
        "id": "6.2-tuple-memory",
        "title": "tuple vs list в памяти: зачем нужен кортеж",
        "subtitle": "Отсутствие over-allocation, синтаксис (5,) и обмен a, b = b, a",
        "theory": {
            "keyIdea": "list выделяет запас памяти под будущие append(), а tuple фиксированной длины хранит ровно указатели на элементы — поэтому он меньше в RAM, быстрее создаётся и безопасен как ключ словаря.",
            "sections": [
                {
                    "heading": "Оптимально по памяти и скорости",
                    "text": "В CPython пустой list() занимает ~56 байт, а пустой tuple() — ~40 байт (и он вообще синглтон — один адрес на всю программу!). Для неизменяемых записей (координаты, RGB-цвет, дата) выбирайте tuple."
                },
                {
                    "heading": "Запятая, а не скобки",
                    "text": "Кортеж создаёт запятая: single = (5,) — это tuple, а x = (5) — обычное число int(5). При обмене a, b = b, a Python неявно упаковывает правую часть в кортеж."
                }
            ]
        },
        "debugger": {
            "title": "Размер и обмен через кортеж",
            "code": [
                "import sys",
                "t = (1, 2, 3)",
                "lst = [1, 2, 3]",
                "smaller = sys.getsizeof(t) < sys.getsizeof(lst)",
                "a, b = 10, 20",
                "a, b = b, a",
                "print(smaller, a, b)"
            ],
            "steps": [
                {
                    "line": 2,
                    "explanation": "Создаётся неизменяемый кортеж t (0x620) ровно на 3 слота, без запаса под расширение.",
                    "vars": [v_ref("t", "0x620", True)],
                    "heap": [h_tuple("0x620", "t (фиксирован)", [1, 2, 3], True)],
                    "stdout": []
                },
                {
                    "line": 3,
                    "explanation": "Создаётся список lst (0x621): он занимает больше байт, так как хранит указатель на буфер с запасом.",
                    "vars": [v_ref("t", "0x620"), v_ref("lst", "0x621", True)],
                    "heap": [h_tuple("0x620", "t (фиксирован)", [1, 2, 3]), h_list("0x621", "lst (+запас)", [1, 2, 3], True)],
                    "stdout": []
                },
                {
                    "line": 4,
                    "explanation": "sys.getsizeof(t) < sys.getsizeof(lst) возвращает True — кортеж компактнее списка.",
                    "vars": [v_ref("t", "0x620"), v_ref("lst", "0x621"), v_val("smaller", "True", True)],
                    "heap": [h_tuple("0x620", "t (фиксирован)", [1, 2, 3]), h_list("0x621", "lst (+запас)", [1, 2, 3])],
                    "stdout": []
                },
                {
                    "line": 5,
                    "explanation": "Связываем имена a = 10 и b = 20.",
                    "vars": [v_val("smaller", "True"), v_val("a", 10, True), v_val("b", 20, True)],
                    "heap": [h_tuple("0x620", "t (фиксирован)", [1, 2, 3]), h_list("0x621", "lst (+запас)", [1, 2, 3])],
                    "stdout": []
                },
                {
                    "line": 6,
                    "explanation": "a, b = b, a сначала собирает временный кортеж (20, 10) и распаковывает его обратно в имена a и b.",
                    "vars": [v_val("smaller", "True"), v_val("a", 20, True), v_val("b", 10, True)],
                    "heap": [h_tuple("0x620", "t (фиксирован)", [1, 2, 3]), h_list("0x621", "lst (+запас)", [1, 2, 3])],
                    "stdout": []
                },
                {
                    "line": 7,
                    "explanation": "Выводим True 20 10.",
                    "vars": [v_val("smaller", "True"), v_val("a", 20), v_val("b", 10)],
                    "heap": [h_tuple("0x620", "t (фиксирован)", [1, 2, 3]), h_list("0x621", "lst (+запас)", [1, 2, 3])],
                    "stdout": ["True 20 10"]
                }
            ]
        },
        "traps": [
            {
                "id": "trap-1",
                "title": "Забыли запятую в кортеже из 1 элемента",
                "question": "Что выведет код и почему?",
                "code": "x = (5)\ny = (5,)\nprint(type(x).__name__, type(y).__name__)",
                "output": "int tuple",
                "explanation": "Скобки без запятой — это обычная математическая группировка. Кортеж создаёт именно запятая.",
                "fixCode": "y = (5,)"
            },
            {
                "id": "trap-2",
                "title": "Попытка заменить слот кортежа",
                "question": "Что выведет код и почему?",
                "code": "t = (1, 2, 3)\nt[0] = 99",
                "output": "TypeError: 'tuple' object does not support item assignment",
                "explanation": "Ссылки внутри кортежа заморожены навсегда — нельзя перепривязать t[0] к другому объекту.",
                "fixCode": "t = (99,) + t[1:]  # создаёт новый кортеж"
            }
        ]
    }

    m62_l2 = {
        "id": "6.2-tuple-mutable-inside",
        "title": "Изменяемый список внутри неизменяемого кортежа",
        "subtitle": "Почему tuple замораживает только ссылки, но не объекты по ним",
        "theory": {
            "keyIdea": "Неизменяемость tuple означает, что нельзя заменить ССЫЛКУ в слоте t[i]. Если по этой ссылке лежит list, сам список в куче остаётся изменяемым!",
            "sections": [
                {
                    "heading": "Самая знаменитая загадка Python: t[0] += [3]",
                    "text": "Выражение t[0] += [3] выполняется в 2 шага: сначала list.__iadd__ мутирует список НА МЕСТЕ (добавляя 3), а затем Python пытается перезаписать ссылку обратно в слот t[0] и падает с TypeError. В итоге и ошибка выброшена, и список уже изменён!"
                }
            ]
        },
        "debugger": {
            "title": "Мутация списка внутри кортежа",
            "code": [
                "items = [1, 2]",
                "record = ('order', items)",
                "record[1].append(3)",
                "print(record)",
                "print(items)"
            ],
            "steps": [
                {
                    "line": 1,
                    "explanation": "Создаётся изменяемый список items по адресу 0x624.",
                    "vars": [v_ref("items", "0x624", True)],
                    "heap": [h_list("0x624", "items", [1, 2], True)],
                    "stdout": []
                },
                {
                    "line": 2,
                    "explanation": "Кортеж record (0x623) хранит строку 'order' и ССЫЛКУ → 0x624 на список items. Теперь на 0x624 есть 2 ссылки!",
                    "vars": [v_ref("items", "0x624"), v_ref("record", "0x623", True)],
                    "heap": [h_tuple("0x623", "record", ["order", {"ref": "0x624"}], True), h_list("0x624", "items", [1, 2])],
                    "stdout": []
                },
                {
                    "line": 3,
                    "explanation": "record[1].append(3) НЕ меняет слот кортежа — он идёт по ссылке → 0x624 и мутирует сам список! Ошибки нет.",
                    "vars": [v_ref("items", "0x624"), v_ref("record", "0x623")],
                    "heap": [h_tuple("0x623", "record", ["order", {"ref": "0x624"}], active_idx=1), h_list("0x624", "items", [1, 2, 3], changed_idx=[2])],
                    "stdout": []
                },
                {
                    "line": 5,
                    "explanation": "И record, и items видят изменённый список [1, 2, 3]. Такой кортеж нельзя положить в set или сделать ключом dict (TypeError: unhashable type: 'list').",
                    "vars": [v_ref("items", "0x624"), v_ref("record", "0x623")],
                    "heap": [h_tuple("0x623", "record", ["order", {"ref": "0x624"}]), h_list("0x624", "items", [1, 2, 3])],
                    "stdout": ["('order', [1, 2, 3])", "[1, 2, 3]"]
                }
            ]
        },
        "traps": [
            {
                "id": "trap-1",
                "title": "Парадокс t[0] += [3]: и мутация, и TypeError",
                "question": "Что выведет код и почему?",
                "code": "t = ([1, 2],)\ntry:\n    t[0] += [3]\nexcept TypeError:\n    pass\nprint(t)",
                "output": "([1, 2, 3],)",
                "explanation": "Оператор += сначала мутировал список на месте ([1, 2, 3]), а затем при попытке записать ссылку обратно в кортеж бросил TypeError.",
                "fixCode": "t[0].extend([3])  # явная мутация без попытки присваивания в tuple"
            },
            {
                "id": "trap-2",
                "title": "Кортеж со списком нельзя использовать как ключ dict",
                "question": "Что выведет код и почему?",
                "code": "k = (1, [2, 3])\nd = {k: 'val'}",
                "output": "TypeError: unhashable type: 'list'",
                "explanation": "Кортеж хешируем только тогда, когда хешируемы ВСЕ его вложенные элементы. Список внутри делает hash(k) невозможным.",
                "fixCode": "k = (1, (2, 3))  # вложенный tuple"
            }
        ]
    }

    mod_62 = {
        "id": "6.2",
        "title": "Модуль 6.2 — Кортежи. Часть 1",
        "description": "Сравнение tuple и list в памяти, синтаксис (5,), обмен значений и мутация списка внутри кортежа.",
        "lessons": [m62_l1, m62_l2],
    }

    # =========================================================
    # MODULE 6.3 — Кортежи. Часть 2
    # =========================================================
    m63_l1 = {
        "id": "6.3-unpacking-star",
        "title": "Возврат нескольких значений и звёздочная распаковка",
        "subtitle": "head, *mid, tail и почему mid всегда становится list",
        "theory": {
            "keyIdea": "Функция в Python всегда возвращает ОДИН объект: запись return a, b неявно упаковывает пару в tuple, а распаковка head, *mid, tail разбирает любую последовательность за один проход.",
            "sections": [
                {
                    "heading": "Реальный пример: разбор строки лога/оценок",
                    "text": "Вместо хрупких срезов parts[0], parts[1:-1], parts[-1] используйте name, *scores, status = row. Переменная со звёздочкой * всегда собирает новый объект list — даже если элементов 0 или 1."
                }
            ]
        },
        "debugger": {
            "title": "Распаковка записи студента",
            "code": [
                "def stats(nums):",
                "    return min(nums), max(nums)",
                "row = ('Иван', 4, 5, 5, 'зачёт')",
                "name, *scores, status = row",
                "lo, hi = stats(scores)",
                "print(name, scores, lo, hi, status)"
            ],
            "steps": [
                {
                    "line": 3,
                    "explanation": "Кортеж row (0x630) содержит 5 элементов записи студента.",
                    "vars": [v_ref("row", "0x630", True)],
                    "heap": [h_tuple("0x630", "row", ["Иван", 4, 5, 5, "зачёт"], True)],
                    "stdout": []
                },
                {
                    "line": 4,
                    "explanation": "Звёздочка *scores забирает середину в НОВЫЙ список 0x631 ([4, 5, 5]), а name и status получают края.",
                    "vars": [v_ref("row", "0x630"), v_val("name", '"Иван"', True), v_ref("scores", "0x631", True), v_val("status", '"зачёт"', True)],
                    "heap": [h_tuple("0x630", "row", ["Иван", 4, 5, 5, "зачёт"]), h_list("0x631", "scores (*mid)", [4, 5, 5], True)],
                    "stdout": []
                },
                {
                    "line": 5,
                    "explanation": "stats(scores) возвращает кортеж (4, 5), который сразу распаковывается в lo = 4 и hi = 5.",
                    "vars": [v_val("name", '"Иван"'), v_ref("scores", "0x631"), v_val("status", '"зачёт"'), v_val("lo", 4, True), v_val("hi", 5, True)],
                    "heap": [h_list("0x631", "scores (*mid)", [4, 5, 5])],
                    "stdout": []
                },
                {
                    "line": 6,
                    "explanation": "Выводим разобранные поля: Иван [4, 5, 5] 4 5 зачёт.",
                    "vars": [v_val("name", '"Иван"'), v_ref("scores", "0x631"), v_val("lo", 4), v_val("hi", 5), v_val("status", '"зачёт"')],
                    "heap": [h_list("0x631", "scores (*mid)", [4, 5, 5])],
                    "stdout": ["Иван [4, 5, 5] 4 5 зачёт"]
                }
            ]
        },
        "traps": [
            {
                "id": "trap-1",
                "title": "Переменная со звёздочкой — всегда list, даже если пусто",
                "question": "Что выведет код и почему?",
                "code": "a, *mid, b = (1, 2)\nprint(type(mid).__name__, mid)",
                "output": "list []",
                "explanation": "Даже когда между a и b не осталось элементов, *mid всегда создаёт пустой список [].",
                "fixCode": "# Не ждите tuple от *args-подобной распаковки!"
            },
            {
                "id": "trap-2",
                "title": "Нельзя ставить две звёздочки в одном присваивании",
                "question": "Что выведет код и почему?",
                "code": "eval('compile(\"*a, *b = [1, 2, 3]\", \"<x>\", \"exec\")')",
                "output": "SyntaxError: multiple starred expressions in assignment (<x>, line 1)",
                "explanation": "Интерпретатор не знает, как однозначно разделить элементы между двумя *переменными, поэтому это SyntaxError.",
                "fixCode": "a, *b = [1, 2, 3]"
            }
        ]
    }

    m63_l2 = {
        "id": "6.3-tuple-sort-keys",
        "title": "Сортировка кортежей (-score, name) для лидерборда",
        "subtitle": "Многокритериальная сортировка Timsort за один проход",
        "theory": {
            "keyIdea": "Кортежи сравниваются поэлементно слева направо: вернув ключ (-score, name), вы сортируете таблицу лидеров по убыванию баллов и по алфавиту при равенстве — за один стабильный проход!",
            "sections": [
                {
                    "heading": "Оптимально vs двойной sorted()",
                    "text": "Инвертировать число можно минусом (-score), не включая reverse=True (который сломал бы алфавитный порядок имён). В CPython сортировка Timsort использует паттерн decorate-sort-undecorate и вызывает key ровно 1 раз на элемент."
                }
            ]
        },
        "debugger": {
            "title": "Рейтинг игроков",
            "code": [
                "players = [('Борис', 50), ('Анна', 80), ('Вера', 80)]",
                "board = sorted(players, key=lambda p: (-p[1], p[0]))",
                "print(board[0])",
                "print(board[1])",
                "print(board[2])"
            ],
            "steps": [
                {
                    "line": 1,
                    "explanation": "Исходный список кортежей players (0x633) содержит двух лидеров с одинаковым баллом 80.",
                    "vars": [v_ref("players", "0x633", True)],
                    "heap": [
                        h_list("0x633", "players", [{"ref": "0x634"}, {"ref": "0x635"}, {"ref": "0x636"}], True),
                        h_tuple("0x634", "p0", ["Борис", 50]),
                        h_tuple("0x635", "p1", ["Анна", 80]),
                        h_tuple("0x636", "p2", ["Вера", 80]),
                    ],
                    "stdout": []
                },
                {
                    "line": 2,
                    "explanation": "Вычисляются ключи: (-50, 'Борис'), (-80, 'Анна'), (-80, 'Вера'). Так как -80 < -50, а 'Анна' < 'Вера', новый список board (0x637) ссылается на ТЕ ЖЕ кортежи в правильном порядке!",
                    "vars": [v_ref("players", "0x633"), v_ref("board", "0x637", True)],
                    "heap": [
                        h_list("0x633", "players", [{"ref": "0x634"}, {"ref": "0x635"}, {"ref": "0x636"}]),
                        h_list("0x637", "board (ключи)", [{"ref": "0x635"}, {"ref": "0x636"}, {"ref": "0x634"}], True),
                        h_tuple("0x635", "ключ (-80,'Анна')", ["Анна", 80]),
                        h_tuple("0x636", "ключ (-80,'Вера')", ["Вера", 80]),
                        h_tuple("0x634", "ключ (-50,'Борис')", ["Борис", 50]),
                    ],
                    "stdout": []
                },
                {
                    "line": 5,
                    "explanation": "Печатаем лидерборд: Анна (80), Вера (80), Борис (50). Исходный players остался нетронутым.",
                    "vars": [v_ref("board", "0x637")],
                    "heap": [
                        h_list("0x637", "board", [{"ref": "0x635"}, {"ref": "0x636"}, {"ref": "0x634"}]),
                        h_tuple("0x635", "#1", ["Анна", 80]),
                        h_tuple("0x636", "#2", ["Вера", 80]),
                        h_tuple("0x634", "#3", ["Борис", 50]),
                    ],
                    "stdout": ["('Анна', 80)", "('Вера', 80)", "('Борис', 50)"]
                }
            ]
        },
        "traps": [
            {
                "id": "trap-1",
                "title": "reverse=True ломает второй критерий",
                "question": "Что выведет код и почему?",
                "code": "players = [('Анна', 80), ('Вера', 80)]\nprint(sorted(players, key=lambda p: (p[1], p[0]), reverse=True)[0])",
                "output": "('Вера', 80)",
                "explanation": "reverse=True развернул и имена тоже, поэтому 'Вера' оказалась перед 'Анной'.",
                "fixCode": "sorted(players, key=lambda p: (-p[1], p[0]))  # ('Анна', 80)"
            },
            {
                "id": "trap-2",
                "title": "Строковое сравнение чисел ('100' < '20')",
                "question": "Что выведет код и почему?",
                "code": "print(('100', 'Анна') < ('20', 'Борис'))",
                "output": "True",
                "explanation": "Если баллы не приведены к int, сравниваются первые символы: '1' < '2'!",
                "fixCode": "key=lambda p: (-int(p[1]), p[0])"
            }
        ]
    }

    mod_63 = {
        "id": "6.3",
        "title": "Модуль 6.3 — Кортежи. Часть 2",
        "description": "Множественный возврат, звёздочная распаковка и многокритериальная сортировка кортежей (-score, name).",
        "lessons": [m63_l1, m63_l2],
    }

    # =========================================================
    # MODULE 8.4 — Множества (set) под капотом
    # =========================================================
    m84_l1 = {
        "id": "8.4-set-hash-o1",
        "title": "Хеш-таблица set: поиск за O(1) vs O(N)",
        "subtitle": "Фильтрация чёрного списка IP/слов без линейного перебора list",
        "theory": {
            "keyIdea": "Проверка x in my_list просматривает элементы подряд за O(N), а проверка x in my_set вычисляет hash(x) и сразу прыгает в ячейку таблицы за O(1) — в тысячи раз быстрее на больших данных!",
            "sections": [
                {
                    "heading": "Реальная ситуация: бан-лист или стоп-слова",
                    "text": "Если у вас 100 000 пользователей и 50 000 забаненных ID, проверка id in banned_list выполнит до 5 миллиардов сравнений. Один раз переведя banned = set(banned_list), вы получаете O(1) на каждую проверку."
                }
            ]
        },
        "debugger": {
            "title": "Фильтрация запрещённых тегов",
            "code": [
                "blocked = {'spam', 'ads'}",
                "incoming = ['news', 'spam', 'python']",
                "clean = []",
                "for tag in incoming:",
                "    if tag not in blocked:",
                "        clean.append(tag)",
                "print(clean)"
            ],
            "steps": [
                {
                    "line": 1,
                    "explanation": "Хеш-таблица blocked (0x840) сохраняет 'spam' и 'ads' по их хеш-слотам для поиска за O(1).",
                    "vars": [v_ref("blocked", "0x840", True)],
                    "heap": [h_set("0x840", "blocked (hash)", ["spam", "ads"], True)],
                    "stdout": []
                },
                {
                    "line": 3,
                    "explanation": "Создаём входящую очередь incoming (0x841) и пустой результат clean (0x842).",
                    "vars": [v_ref("blocked", "0x840"), v_ref("incoming", "0x841", True), v_ref("clean", "0x842", True)],
                    "heap": [h_set("0x840", "blocked", ["spam", "ads"]), h_list("0x841", "incoming", ["news", "spam", "python"], True), h_list("0x842", "clean", [], True)],
                    "stdout": []
                },
                {
                    "line": 6,
                    "explanation": "tag = 'news': hash('news') нет в blocked (за O(1)) → добавляем 'news' в clean.",
                    "vars": [v_ref("blocked", "0x840"), v_val("tag", '"news"', True), v_ref("clean", "0x842")],
                    "heap": [h_set("0x840", "blocked", ["spam", "ads"]), h_list("0x841", "incoming", ["news", "spam", "python"], active_idx=0), h_list("0x842", "clean", ["news"], changed_idx=[0])],
                    "stdout": []
                },
                {
                    "line": 5,
                    "explanation": "tag = 'spam': hash('spam') найден мгновенно в blocked → пропускаем без append!",
                    "vars": [v_ref("blocked", "0x840"), v_val("tag", '"spam"', True), v_ref("clean", "0x842")],
                    "heap": [h_set("0x840", "blocked", ["spam", "ads"]), h_list("0x841", "incoming", ["news", "spam", "python"], active_idx=1), h_list("0x842", "clean", ["news"])],
                    "stdout": []
                },
                {
                    "line": 6,
                    "explanation": "tag = 'python': нет в blocked → добавляем 'python' в clean.",
                    "vars": [v_ref("blocked", "0x840"), v_val("tag", '"python"', True), v_ref("clean", "0x842")],
                    "heap": [h_set("0x840", "blocked", ["spam", "ads"]), h_list("0x841", "incoming", ["news", "spam", "python"], active_idx=2), h_list("0x842", "clean", ["news", "python"], changed_idx=[1])],
                    "stdout": []
                },
                {
                    "line": 7,
                    "explanation": "Отфильтрованный список: ['news', 'python'].",
                    "vars": [v_ref("clean", "0x842")],
                    "heap": [h_list("0x842", "clean", ["news", "python"])],
                    "stdout": ["['news', 'python']"]
                }
            ]
        },
        "traps": [
            {
                "id": "trap-1",
                "title": "Пустые {} — это dict, а не set!",
                "question": "Что выведет код и почему?",
                "code": "s = {}\nprint(type(s).__name__)",
                "output": "dict",
                "explanation": "Исторически {} зарезервировано за пустым словарём. Пустое множество создают только вызовом set().",
                "fixCode": "s = set()"
            },
            {
                "id": "trap-2",
                "title": "1, True и 1.0 в одном множестве — один и тот же элемент!",
                "question": "Что выведет код и почему?",
                "code": "print(len({1, True, 1.0}))",
                "output": "1",
                "explanation": "В Python 1 == True == 1.0 и их хеши hash() совпадают, поэтому множество хранит только первый добавленный объект.",
                "fixCode": "# Учитывайте равенство bool и int в хеш-таблицах"
            }
        ]
    }

    m84_l2 = {
        "id": "8.4-set-algebra",
        "title": "Операции множеств: |, &, -, ^",
        "subtitle": "Пересечение прав и ролей без вложенных циклов + мутация |=",
        "theory": {
            "keyIdea": "Вместо вложенных циклов for x in a: if x in b используйте алгебру множеств: a & b (общие), a | b (объединение), a - b (разность), a ^ b (только в одном из двух).",
            "sections": [
                {
                    "heading": "Новый объект vs обновление на месте",
                    "text": "a | b создаёт новое множество в куче, а a |= b (или a.update(b)) мутирует существующее множество a на месте без лишней аллокации. Операторы (|, &, -, ^) работают только со множествами, а методы (.union, .intersection) принимают любой iterable."
                }
            ]
        },
        "debugger": {
            "title": "Сравнение прав двух пользователей",
            "code": [
                "alice = {'read', 'write'}",
                "bob = {'read', 'admin'}",
                "both = alice & bob",
                "only_alice = alice - bob",
                "diff = alice ^ bob",
                "print(sorted(both), sorted(only_alice), sorted(diff))"
            ],
            "steps": [
                {
                    "line": 2,
                    "explanation": "Два множества прав: alice (0x844) и bob (0x845).",
                    "vars": [v_ref("alice", "0x844", True), v_ref("bob", "0x845", True)],
                    "heap": [h_set("0x844", "alice", ["read", "write"], True), h_set("0x845", "bob", ["read", "admin"], True)],
                    "stdout": []
                },
                {
                    "line": 3,
                    "explanation": "alice & bob создаёт новое множество общих прав both (0x846): {'read'}.",
                    "vars": [v_ref("alice", "0x844"), v_ref("bob", "0x845"), v_ref("both", "0x846", True)],
                    "heap": [h_set("0x844", "alice", ["read", "write"]), h_set("0x845", "bob", ["read", "admin"]), h_set("0x846", "both (&)", ["read"], True)],
                    "stdout": []
                },
                {
                    "line": 4,
                    "explanation": "alice - bob оставляет права только у Алисы (0x847): {'write'}.",
                    "vars": [v_ref("both", "0x846"), v_ref("only_alice", "0x847", True)],
                    "heap": [h_set("0x846", "both (&)", ["read"]), h_set("0x847", "only_alice (-)", ["write"], True)],
                    "stdout": []
                },
                {
                    "line": 5,
                    "explanation": "alice ^ bob (симметрическая разность) собирает уникальные права каждого (0x848): {'write', 'admin'}.",
                    "vars": [v_ref("both", "0x846"), v_ref("only_alice", "0x847"), v_ref("diff", "0x848", True)],
                    "heap": [h_set("0x846", "both (&)", ["read"]), h_set("0x847", "only_alice (-)", ["write"]), h_set("0x848", "diff (^)", ["write", "admin"], True)],
                    "stdout": []
                },
                {
                    "line": 6,
                    "explanation": "Через sorted() выводим в предсказуемом порядке (порядок внутри самого set не гарантирован).",
                    "vars": [v_ref("both", "0x846"), v_ref("only_alice", "0x847"), v_ref("diff", "0x848")],
                    "heap": [h_set("0x846", "both (&)", ["read"]), h_set("0x847", "only_alice (-)", ["write"]), h_set("0x848", "diff (^)", ["write", "admin"])],
                    "stdout": ["['read'] ['write'] ['admin', 'write']"]
                }
            ]
        },
        "traps": [
            {
                "id": "trap-1",
                "title": "Оператор | требует set с обеих сторон",
                "question": "Что выведет код и почему?",
                "code": "s = {1, 2}\nprint(s | [3, 4])",
                "output": "TypeError: unsupported operand type(s) for |: 'set' and 'list'",
                "explanation": "Оператор | работает только между множествами, а метод s.union([3, 4]) принимает любой список или кортеж.",
                "fixCode": "print(sorted(s.union([3, 4])))"
            },
            {
                "id": "trap-2",
                "title": "remove() падает с KeyError, а discard() — нет",
                "question": "Что выведет код и почему?",
                "code": "s = {1, 2}\ns.remove(99)",
                "output": "KeyError: 99",
                "explanation": "remove() требует присутствия элемента. Если его может не быть, используйте s.discard(99).",
                "fixCode": "s.discard(99)  # тихо игнорирует отсутствие"
            }
        ]
    }

    m84_l3 = {
        "id": "8.4-set-dedup-order",
        "title": "Удаление дубликатов с сохранением порядка за O(N)",
        "subtitle": "seen = set() или dict.fromkeys() против медленного O(N²)",
        "theory": {
            "keyIdea": "list(set(items)) теряет исходный порядок! А наивное if x not in res: res.append(x) работает за O(N²). Правильный паттерн: list(dict.fromkeys(items)) или пара res + seen = set() за O(N).",
            "sections": [
                {
                    "heading": "Почему dict.fromkeys() — золото Python 3.7+",
                    "text": "Словарь в Python 3.7+ гарантированно сохраняет порядок первого появления каждого ключа и реализован на C, поэтому list(dict.fromkeys(items)) одновременно кратко, быстро и точно."
                }
            ]
        },
        "debugger": {
            "title": "Дедупликация с сохранением порядка",
            "code": [
                "items = ['a', 'b', 'a', 'c', 'b']",
                "seen = set()",
                "res = []",
                "for x in items:",
                "    if x not in seen:",
                "        seen.add(x)",
                "        res.append(x)",
                "print(res)"
            ],
            "steps": [
                {
                    "line": 3,
                    "explanation": "Создаём вспомогательное множество seen (0x84A) для O(1)-проверки и список res (0x84B) для порядка.",
                    "vars": [v_ref("items", "0x849"), v_ref("seen", "0x84A", True), v_ref("res", "0x84B", True)],
                    "heap": [h_list("0x849", "items", ["a", "b", "a", "c", "b"]), h_set("0x84A", "seen", [], True), h_list("0x84B", "res", [], True)],
                    "stdout": []
                },
                {
                    "line": 7,
                    "explanation": "x = 'a': ещё не видели → добавляем в seen и в res.",
                    "vars": [v_val("x", '"a"', True), v_ref("seen", "0x84A"), v_ref("res", "0x84B")],
                    "heap": [h_set("0x84A", "seen", ["a"], True), h_list("0x84B", "res", ["a"], changed_idx=[0])],
                    "stdout": []
                },
                {
                    "line": 7,
                    "explanation": "x = 'b': ещё не видели → добавляем в seen и в res.",
                    "vars": [v_val("x", '"b"', True), v_ref("seen", "0x84A"), v_ref("res", "0x84B")],
                    "heap": [h_set("0x84A", "seen", ["a", "b"], True), h_list("0x84B", "res", ["a", "b"], changed_idx=[1])],
                    "stdout": []
                },
                {
                    "line": 5,
                    "explanation": "x = 'a': уже есть в seen (проверка за O(1)) → дубликат пропущен!",
                    "vars": [v_val("x", '"a"', True), v_ref("seen", "0x84A"), v_ref("res", "0x84B")],
                    "heap": [h_set("0x84A", "seen", ["a", "b"]), h_list("0x84B", "res", ["a", "b"])],
                    "stdout": []
                },
                {
                    "line": 7,
                    "explanation": "x = 'c': новый элемент → добавляем в seen и res. Следующий 'b' тоже пропустится.",
                    "vars": [v_val("x", '"c"', True), v_ref("seen", "0x84A"), v_ref("res", "0x84B")],
                    "heap": [h_set("0x84A", "seen", ["a", "b", "c"], True), h_list("0x84B", "res", ["a", "b", "c"], changed_idx=[2])],
                    "stdout": []
                },
                {
                    "line": 8,
                    "explanation": "Результат ['a', 'b', 'c'] — порядок первого появления сохранён за O(N)!",
                    "vars": [v_ref("res", "0x84B")],
                    "heap": [h_list("0x84B", "res", ["a", "b", "c"])],
                    "stdout": ["['a', 'b', 'c']"]
                }
            ]
        },
        "traps": [
            {
                "id": "trap-1",
                "title": "Индексация множества не работает",
                "question": "Что выведет код и почему?",
                "code": "s = {10, 20, 30}\nprint(s[0])",
                "output": "TypeError: 'set' object is not subscriptable",
                "explanation": "set не хранит позиции элементов — у него нет индексов [0]. Нужен порядок — используйте list или tuple.",
                "fixCode": "print(list(dict.fromkeys([10, 20, 30]))[0])"
            },
            {
                "id": "trap-2",
                "title": "set() от строки разбирает её на символы",
                "question": "Что выведет код и почему?",
                "code": "print(sorted(set('aba')))",
                "output": "['a', 'b']",
                "explanation": "set('aba') итерируется по символам строки, а не кладёт строку целиком. Для одной строки используйте литерал {'aba'}.",
                "fixCode": "print({'aba'})"
            }
        ]
    }

    mod_84 = {
        "id": "8.4",
        "title": "Модуль 8.4 — Множества (set) под капотом",
        "description": "Хеш-таблица O(1), операции алгебры множеств и удаление дубликатов с сохранением порядка.",
        "lessons": [m84_l1, m84_l2, m84_l3],
    }

    # =========================================================
    # MODULE 8.7 — Генераторы множеств и frozenset
    # =========================================================
    m87_l1 = {
        "id": "8.7-set-comp",
        "title": "Генераторы множеств {expr for ...}",
        "subtitle": "Нормализация тегов и фильтрация без промежуточного списка",
        "theory": {
            "keyIdea": "Генератор {w.lower() for w in words if len(w) > 2} сразу кладёт уникальные нормализованные значения в хеш-таблицу, не тратя память на промежуточный list.",
            "sections": [
                {
                    "heading": "Оптимально по RAM",
                    "text": "Запись set([expr for x in data]) сначала строит огромный список в памяти, а потом перекладывает его в set. Фигурные скобки {expr for x in data} делают это в один проход."
                }
            ]
        },
        "debugger": {
            "title": "Нормализация пользовательских тегов",
            "code": [
                "raw = ['Py', 'JS', 'py', 'SQL', 'js']",
                "tags = {w.lower() for w in raw if len(w) >= 2}",
                "print(len(tags), sorted(tags))"
            ],
            "steps": [
                {
                    "line": 1,
                    "explanation": "Входной список raw (0x870) содержит дубликаты в разном регистре.",
                    "vars": [v_ref("raw", "0x870", True)],
                    "heap": [h_list("0x870", "raw", ["Py", "JS", "py", "SQL", "js"], True)],
                    "stdout": []
                },
                {
                    "line": 2,
                    "explanation": "За один проход генератор приводит строки к нижнему регистру и отбрасывает дубли 'py' и 'js' прямо в таблице tags (0x871).",
                    "vars": [v_ref("raw", "0x870"), v_ref("tags", "0x871", True)],
                    "heap": [h_list("0x870", "raw", ["Py", "JS", "py", "SQL", "js"]), h_set("0x871", "tags (unique)", ["py", "js", "sql"], True)],
                    "stdout": []
                },
                {
                    "line": 3,
                    "explanation": "Вместо 5 строк осталось 3 уникальных тега: ['js', 'py', 'sql'].",
                    "vars": [v_ref("tags", "0x871")],
                    "heap": [h_set("0x871", "tags", ["py", "js", "sql"])],
                    "stdout": ["3 ['js', 'py', 'sql']"]
                }
            ]
        },
        "traps": [
            {
                "id": "trap-1",
                "title": "Забыли двоеточие — получили set вместо dict",
                "question": "Что выведет код и почему?",
                "code": "x = {i for i in range(3)}\nprint(type(x).__name__)",
                "output": "set",
                "explanation": "С двоеточием {i: i*2 for ...} создаётся dict, а без двоеточия {i for ...} — set.",
                "fixCode": "x = {i: i * 2 for i in range(3)}  # dict"
            },
            {
                "id": "trap-2",
                "title": "Лишние [] внутри set([...]) выделяют ненужный список",
                "question": "Что выведет код и почему?",
                "code": "print(sorted(set([x % 3 for x in range(6)])))",
                "output": "[0, 1, 2]",
                "explanation": "Результат верен, но сначала в куче создался целый список из 6 элементов. Лучше писать сразу {x % 3 for x in range(6)}.",
                "fixCode": "print(sorted({x % 3 for x in range(6)}))"
            }
        ]
    }

    m87_l2 = {
        "id": "8.7-frozenset-keys",
        "title": "frozenset как ключ словаря и элемент множества",
        "subtitle": "Почему set нельзя положить внутрь set или dict, а frozenset — можно",
        "theory": {
            "keyIdea": "Обычный set изменяем, поэтому его хеш мог бы измениться после вставки — Python запрещает это (TypeError: unhashable). Неизменяемый frozenset вычисляет хеш один раз и подходит для ключей словарей (например, пар друзей или рёбер графа без порядка).",
            "sections": [
                {
                    "heading": "Реальная задача: ребро неориентированного графа",
                    "text": "В графе ребро (Аня — Борис) и (Борис — Аня) — это одно и то же ребро. Ключ frozenset({'Аня', 'Борис'}) равен frozenset({'Борис', 'Аня'}) и сразу находит вес ребра в dict за O(1)."
                }
            ]
        },
        "debugger": {
            "title": "Веса рёбер через frozenset",
            "code": [
                "edges = {}",
                "pair = frozenset({'Аня', 'Боб'})",
                "edges[pair] = 5",
                "query = frozenset({'Боб', 'Аня'})",
                "print(edges[query])"
            ],
            "steps": [
                {
                    "line": 1,
                    "explanation": "Создаётся пустой словарь edges (0x875).",
                    "vars": [v_ref("edges", "0x875", True)],
                    "heap": [h_dict("0x875", "edges", {}, True)],
                    "stdout": []
                },
                {
                    "line": 2,
                    "explanation": "Создаётся неизменяемый frozenset pair (0x876) — он имеет постоянный hash().",
                    "vars": [v_ref("edges", "0x875"), v_ref("pair", "0x876", True)],
                    "heap": [h_dict("0x875", "edges", {}), h_set("0x876", "frozenset (immutable)", ["Аня", "Боб"], True)],
                    "stdout": []
                },
                {
                    "line": 3,
                    "explanation": "Записываем вес 5 под ключом frozenset({'Аня', 'Боб'}).",
                    "vars": [v_ref("edges", "0x875"), v_ref("pair", "0x876")],
                    "heap": [h_dict("0x875", "edges", [("frozenset({'Аня','Боб'})", 5)], changed_keys=["frozenset({'Аня','Боб'})"]), h_set("0x876", "frozenset", ["Аня", "Боб"])],
                    "stdout": []
                },
                {
                    "line": 5,
                    "explanation": "query с обратным порядком {'Боб', 'Аня'} имеет тот же хеш и равен pair → edges[query] находит 5 за O(1)!",
                    "vars": [v_ref("edges", "0x875"), v_ref("query", "0x877", True)],
                    "heap": [h_dict("0x875", "edges", [("frozenset({'Аня','Боб'})", 5)]), h_set("0x877", "query (тот же hash)", ["Боб", "Аня"], True)],
                    "stdout": ["5"]
                }
            ]
        },
        "traps": [
            {
                "id": "trap-1",
                "title": "Множество внутри множества вызывает TypeError",
                "question": "Что выведет код и почему?",
                "code": "s = {{1, 2}}",
                "output": "TypeError: unhashable type: 'set'",
                "explanation": "Внутреннее множество изменяемо и не имеет hash(), поэтому его нельзя поместить внутрь другого множества.",
                "fixCode": "s = {frozenset({1, 2})}"
            },
            {
                "id": "trap-2",
                "title": "У frozenset нет add() / remove()",
                "question": "Что выведет код и почему?",
                "code": "fs = frozenset({1, 2})\nfs.add(3)",
                "output": "AttributeError: 'frozenset' object has no attribute 'add'",
                "explanation": "frozenset неизменяем — чтобы получить новое множество с элементом 3, используйте fs | {3}.",
                "fixCode": "fs = fs | {3}"
            }
        ]
    }

    mod_87 = {
        "id": "8.7",
        "title": "Модуль 8.7 — Генераторы множеств и frozenset",
        "description": "Однопроходные set comprehensions и неизменяемый frozenset как ключ словаря и элемент set.",
        "lessons": [m87_l1, m87_l2],
    }

    return [mod_62, mod_63, mod_84, mod_87]
