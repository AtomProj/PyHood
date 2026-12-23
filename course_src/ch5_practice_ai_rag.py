from common import h_dict, h_list, h_obj, h_set, v_idx, v_ref, v_val


def get_modules():
    # =========================================================
    # MODULE Задачи — Практикум: доп. задачи повышенной сложности
    # =========================================================
    p_l1 = {
        "id": "prac-sales-nested-dict",
        "title": "Агрегация покупок: вложенный словарь sales[buyer][item]",
        "subtitle": "Классическая задача Stepik: двухуровневый словарь учёта с независимыми ветками",
        "theory": {
            "keyIdea": "Для учёта вида «покупатель → товар → количество» связывайте sales.setdefault(buyer, {}) и затем basket[item] = basket.get(item, 0) + qty — каждый покупатель получит отдельный словарь в куче.",
            "sections": [
                {
                    "heading": "Зачем два шага вместо одной длинной строки",
                    "text": "Выделение локальной ссылки basket = sales.setdefault(buyer, {}) избавляет от повторного поиска по внешнему словарю и делает код читаемым. Изменение basket[item] сразу мутирует нужный вложенный dict по адресу в памяти.",
                    "code": "basket = sales.setdefault(buyer, {})\nbasket[item] = basket.get(item, 0) + qty"
                },
                {
                    "heading": "Сортировка отчёта на выходе",
                    "text": "Когда данные собраны, легко вывести их по алфавиту покупателей и товаров: for buyer in sorted(sales): ... for item in sorted(sales[buyer]): ..."
                }
            ]
        },
        "debugger": {
            "title": "Сбор чеков в двухуровневый dict",
            "code": [
                "rows = [('Аня', 'чай', 2), ('Боб', 'кофе', 1), ('Аня', 'чай', 3)]",
                "sales = {}",
                "for buyer, item, qty in rows:",
                "    basket = sales.setdefault(buyer, {})",
                "    basket[item] = basket.get(item, 0) + qty",
                "print(sales)"
            ],
            "steps": [
                {
                    "line": 2,
                    "explanation": "Создаётся пустой внешний словарь sales (0xD00).",
                    "vars": [v_ref("sales", "0xD00", True)],
                    "heap": [h_dict("0xD00", "sales", {}, True)],
                    "stdout": []
                },
                {
                    "line": 4,
                    "explanation": "('Аня', 'чай', 2): покупателя 'Аня' ещё нет — создаётся пустой словарь корзины 0xD01.",
                    "vars": [v_val("buyer", "'Аня'", True), v_val("item", "'чай'", True), v_val("qty", 2, True), v_ref("sales", "0xD00"), v_ref("basket", "0xD01", True)],
                    "heap": [
                        h_dict("0xD00", "sales", [("'Аня'", {"ref": "0xD01"})], changed_keys=["'Аня'"]),
                        h_dict("0xD01", "корзина Ани", {}, True),
                    ],
                    "stdout": []
                },
                {
                    "line": 5,
                    "explanation": "Обновляем basket['чай'] = 0 + 2 = 2 по адресу 0xD01 — sales['Аня'] сразу видит это значение.",
                    "vars": [v_val("buyer", "'Аня'"), v_val("item", "'чай'"), v_val("qty", 2), v_ref("sales", "0xD00"), v_ref("basket", "0xD01")],
                    "heap": [
                        h_dict("0xD00", "sales", [("'Аня'", {"ref": "0xD01"})]),
                        h_dict("0xD01", "корзина Ани", [("'чай'", 2)], changed_keys=["'чай'"]),
                    ],
                    "stdout": []
                },
                {
                    "line": 4,
                    "explanation": "('Боб', 'кофе', 1): создаётся второй независимый словарь корзины 0xD02 для Боба.",
                    "vars": [v_val("buyer", "'Боб'", True), v_val("item", "'кофе'", True), v_val("qty", 1, True), v_ref("sales", "0xD00"), v_ref("basket", "0xD02", True)],
                    "heap": [
                        h_dict("0xD00", "sales", [("'Аня'", {"ref": "0xD01"}), ("'Боб'", {"ref": "0xD02"})], changed_keys=["'Боб'"]),
                        h_dict("0xD01", "корзина Ани", [("'чай'", 2)]),
                        h_dict("0xD02", "корзина Боба", {}, True),
                    ],
                    "stdout": []
                },
                {
                    "line": 5,
                    "explanation": "В корзину Боба (0xD02) записывается 'кофе': 1.",
                    "vars": [v_val("buyer", "'Боб'"), v_val("item", "'кофе'"), v_val("qty", 1), v_ref("sales", "0xD00"), v_ref("basket", "0xD02")],
                    "heap": [
                        h_dict("0xD00", "sales", [("'Аня'", {"ref": "0xD01"}), ("'Боб'", {"ref": "0xD02"})]),
                        h_dict("0xD01", "корзина Ани", [("'чай'", 2)]),
                        h_dict("0xD02", "корзина Боба", [("'кофе'", 1)], changed_keys=["'кофе'"]),
                    ],
                    "stdout": []
                },
                {
                    "line": 5,
                    "explanation": "('Аня', 'чай', 3): setdefault вернул существующую корзину 0xD01, суммируем 2 + 3 = 5!",
                    "vars": [v_val("buyer", "'Аня'", True), v_val("item", "'чай'", True), v_val("qty", 3, True), v_ref("sales", "0xD00"), v_ref("basket", "0xD01", True)],
                    "heap": [
                        h_dict("0xD00", "sales", [("'Аня'", {"ref": "0xD01"}), ("'Боб'", {"ref": "0xD02"})]),
                        h_dict("0xD01", "корзина Ани", [("'чай'", 5)], changed_keys=["'чай'"]),
                        h_dict("0xD02", "корзина Боба", [("'кофе'", 1)]),
                    ],
                    "stdout": []
                },
                {
                    "line": 6,
                    "explanation": "Итоговый вложенный словарь готов за один проход O(N).",
                    "vars": [v_ref("sales", "0xD00")],
                    "heap": [
                        h_dict("0xD00", "sales", [("'Аня'", {"ref": "0xD01"}), ("'Боб'", {"ref": "0xD02"})]),
                        h_dict("0xD01", "корзина Ани", [("'чай'", 5)]),
                        h_dict("0xD02", "корзина Боба", [("'кофе'", 1)]),
                    ],
                    "stdout": ["{'Аня': {'чай': 5}, 'Боб': {'кофе': 1}}"]
                }
            ]
        },
        "traps": [
            {
                "id": "trap-1",
                "title": "dict.fromkeys() объединит корзины всех покупателей!",
                "question": "Что выведет код и почему?",
                "code": "sales = dict.fromkeys(['Аня', 'Боб'], {})\nsales['Аня']['чай'] = 2\nprint(sales['Боб'])",
                "output": "{'чай': 2}",
                "explanation": "Общий {} был создан один раз, поэтому заказ Ани попал в корзину Боба.",
                "fixCode": "sales.setdefault(buyer, {})"
            },
            {
                "id": "trap-2",
                "title": "Обращение sales[buyer][item] += qty без инициализации",
                "question": "Что выведет код и почему?",
                "code": "sales = {'Аня': {}}\nsales['Аня']['чай'] += 1",
                "output": "KeyError: 'чай'",
                "explanation": "Оператор += сначала пытается прочитать старое значение sales['Аня']['чай'].",
                "fixCode": "basket = sales.setdefault('Аня', {})\nbasket['чай'] = basket.get('чай', 0) + 1"
            }
        ]
    }

    p_l2 = {
        "id": "prac-sliding-window-dict",
        "title": "Скользящее окно + dict: самая длинная подстрока без повторов",
        "subtitle": "Алгоритм O(N) с двумя указателями left/right и картой последних позиций",
        "theory": {
            "keyIdea": "Словарь last хранит индекс последнего появления каждого символа. При повторе внутри окна левая граница прыгает сразу на last[ch] + 1 — без вложенных циклов!",
            "sections": [
                {
                    "heading": "Критическое условие last[ch] >= left",
                    "text": "Если повторный символ встречался ДО текущей левой границы left, он уже не внутри окна! Без проверки last[ch] >= left указатель left может откатиться назад и включить старые дубликаты.",
                    "code": "if ch in last and last[ch] >= left:\n    left = last[ch] + 1"
                }
            ]
        },
        "debugger": {
            "title": "Окно без повторов на строке 'abca'",
            "code": [
                "s = 'abca'",
                "last = {}",
                "left = 0",
                "best = 0",
                "for right, ch in enumerate(s):",
                "    if ch in last and last[ch] >= left:",
                "        left = last[ch] + 1",
                "    last[ch] = right",
                "    best = max(best, right - left + 1)",
                "print(best)"
            ],
            "steps": [
                {
                    "line": 4,
                    "explanation": "Инициализируем словарь позиций last (0xD10), левую границу left = 0 и максимум best = 0.",
                    "vars": [v_val("s", "'abca'"), v_ref("last", "0xD10", True), v_idx("left", 0, True), v_val("best", 0, True)],
                    "heap": [h_dict("0xD10", "last", {}, True)],
                    "stdout": []
                },
                {
                    "line": 8,
                    "explanation": "right = 0, ch = 'a': повтора нет. Запоминаем 'a' → 0 в словаре last.",
                    "vars": [v_idx("left", 0), v_idx("right", 0, True), v_val("ch", "'a'", True), v_val("best", 0), v_ref("last", "0xD10")],
                    "heap": [h_dict("0xD10", "last", [("'a'", 0)], changed_keys=["'a'"])],
                    "stdout": []
                },
                {
                    "line": 9,
                    "explanation": "Окно 'a' (длина 0 - 0 + 1 = 1). Обновляем best = 1.",
                    "vars": [v_idx("left", 0), v_idx("right", 0), v_val("ch", "'a'"), v_val("best", 1, True), v_ref("last", "0xD10")],
                    "heap": [h_dict("0xD10", "last", [("'a'", 0)])],
                    "stdout": []
                },
                {
                    "line": 9,
                    "explanation": "right = 1, ch = 'b': last['b'] = 1, окно 'ab' длины 2 → best = 2.",
                    "vars": [v_idx("left", 0), v_idx("right", 1, True), v_val("ch", "'b'", True), v_val("best", 2, True), v_ref("last", "0xD10")],
                    "heap": [h_dict("0xD10", "last", [("'a'", 0), ("'b'", 1)], changed_keys=["'b'"])],
                    "stdout": []
                },
                {
                    "line": 9,
                    "explanation": "right = 2, ch = 'c': last['c'] = 2, окно 'abc' длины 3 → best = 3.",
                    "vars": [v_idx("left", 0), v_idx("right", 2, True), v_val("ch", "'c'", True), v_val("best", 3, True), v_ref("last", "0xD10")],
                    "heap": [h_dict("0xD10", "last", [("'a'", 0), ("'b'", 1), ("'c'", 2)], changed_keys=["'c'"])],
                    "stdout": []
                },
                {
                    "line": 7,
                    "explanation": "right = 3, ch = 'a': повтор найден (last['a'] = 0 >= left = 0)! Сдвигаем left = 1.",
                    "vars": [v_idx("left", 1, True), v_idx("right", 3, True), v_val("ch", "'a'", True), v_val("best", 3), v_ref("last", "0xD10")],
                    "heap": [h_dict("0xD10", "last", [("'a'", 0), ("'b'", 1), ("'c'", 2)])],
                    "stdout": []
                },
                {
                    "line": 9,
                    "explanation": "Обновляем last['a'] = 3. Новое окно 'bca' имеет длину 3 - 1 + 1 = 3, best остаётся 3.",
                    "vars": [v_idx("left", 1), v_idx("right", 3), v_val("ch", "'a'"), v_val("best", 3), v_ref("last", "0xD10")],
                    "heap": [h_dict("0xD10", "last", [("'a'", 3), ("'b'", 1), ("'c'", 2)], changed_keys=["'a'"])],
                    "stdout": []
                },
                {
                    "line": 10,
                    "explanation": "Выводим ответ: 3 (подстрока 'abc' или 'bca').",
                    "vars": [v_val("best", 3)],
                    "heap": [h_dict("0xD10", "last", [("'a'", 3), ("'b'", 1), ("'c'", 2)])],
                    "stdout": ["3"]
                }
            ]
        },
        "traps": [
            {
                "id": "trap-1",
                "title": "Откат left назад без проверки last[ch] >= left",
                "question": "Что выведет код и почему?",
                "code": "last = {'a': 0, 'b': 1}\nleft = 2\nch = 'a'\nleft = last[ch] + 1\nprint(left)",
                "output": "1",
                "explanation": "Без проверки last[ch] >= left левая граница откатилась с 2 на 1 — окно снова захватило дубликат!",
                "fixCode": "if ch in last and last[ch] >= left:\n    left = last[ch] + 1"
            },
            {
                "id": "trap-2",
                "title": "Ошибка на единицу: right - left вместо right - left + 1",
                "question": "Что выведет код и почему?",
                "code": "s = 'a'\nleft, right = 0, 0\nprint(right - left)",
                "output": "0",
                "explanation": "Обе границы включены в окно, поэтому длина одного символа равна 0 - 0 + 1 = 1.",
                "fixCode": "print(right - left + 1)"
            }
        ]
    }

    p_l3 = {
        "id": "prac-stack-flatten",
        "title": "Распаковка вложенных списков стеком (без рекурсии)",
        "subtitle": "Итеративный обход любой глубины без риска RecursionError",
        "theory": {
            "keyIdea": "Явный стек stack = [data] хранит задачи на разбор. Доставая элемент через pop(): если это list — кладём его элементы в стек через extend(reversed(cur)), иначе добавляем в flat.",
            "sections": [
                {
                    "heading": "Почему нужен reversed(cur)",
                    "text": "Стек работает по принципу LIFO (последним вошёл — первым вышел). Чтобы обработать элементы списка слева направо, их нужно положить на вершину стека в обратном порядке."
                }
            ]
        },
        "debugger": {
            "title": "Выпрямление [1, [2, [3]], 4] стеком",
            "code": [
                "data = [1, [2, [3]], 4]",
                "stack = [data]",
                "flat = []",
                "while stack:",
                "    cur = stack.pop()",
                "    if isinstance(cur, list):",
                "        stack.extend(reversed(cur))",
                "    else:",
                "        flat.append(cur)",
                "print(flat)"
            ],
            "steps": [
                {
                    "line": 3,
                    "explanation": "В стеке лежит ссылка на исходный список [1, [2, [3]], 4], результат flat пуст.",
                    "vars": [v_ref("stack", "0xD20", True), v_ref("flat", "0xD21", True)],
                    "heap": [h_list("0xD20", "stack", ["[1,[2,[3]],4]"], True), h_list("0xD21", "flat", [], True)],
                    "stdout": []
                },
                {
                    "line": 7,
                    "explanation": "Достали внешний список и положили элементы в обратном порядке: [4, [2, [3]], 1].",
                    "vars": [v_ref("stack", "0xD20"), v_ref("flat", "0xD21")],
                    "heap": [h_list("0xD20", "stack", [4, "[2,[3]]", 1], True), h_list("0xD21", "flat", [])],
                    "stdout": []
                },
                {
                    "line": 9,
                    "explanation": "pop() снял 1 — это не список, добавляем в flat: [1].",
                    "vars": [v_val("cur", 1, True), v_ref("stack", "0xD20"), v_ref("flat", "0xD21")],
                    "heap": [h_list("0xD20", "stack", [4, "[2,[3]]"]), h_list("0xD21", "flat", [1], changed_idx=[0])],
                    "stdout": []
                },
                {
                    "line": 7,
                    "explanation": "Сняли [2, [3]] и разложили обратно на вершину стека: [4, [3], 2].",
                    "vars": [v_ref("stack", "0xD20"), v_ref("flat", "0xD21")],
                    "heap": [h_list("0xD20", "stack", [4, "[3]", 2], True), h_list("0xD21", "flat", [1])],
                    "stdout": []
                },
                {
                    "line": 9,
                    "explanation": "Сняли 2, затем раскрыли [3] и сняли 3, затем 4 — flat стал [1, 2, 3, 4].",
                    "vars": [v_val("cur", 4, True), v_ref("stack", "0xD20"), v_ref("flat", "0xD21")],
                    "heap": [h_list("0xD20", "stack", []), h_list("0xD21", "flat", [1, 2, 3, 4], changed_idx=[1, 2, 3])],
                    "stdout": []
                },
                {
                    "line": 10,
                    "explanation": "Стек опустел — выводим выпрямленный список [1, 2, 3, 4].",
                    "vars": [v_ref("flat", "0xD21")],
                    "heap": [h_list("0xD21", "flat", [1, 2, 3, 4])],
                    "stdout": ["[1, 2, 3, 4]"]
                }
            ]
        },
        "traps": [
            {
                "id": "trap-1",
                "title": "Забыли reversed() при extend()",
                "question": "Что выведет код и почему?",
                "code": "s = [[1, 2]]\nout = []\nwhile s:\n    x = s.pop()\n    if isinstance(x, list): s.extend(x)\n    else: out.append(x)\nprint(out)",
                "output": "[2, 1]",
                "explanation": "pop() всегда снимает последний элемент списка, поэтому без reversed() порядок переворачивается.",
                "fixCode": "s.extend(reversed(x))"
            },
            {
                "id": "trap-2",
                "title": "append() вместо extend() теряет распаковку",
                "question": "Что выведет код и почему?",
                "code": "s = []\ns.append(list(reversed([1, 2])))\nprint(len(s))",
                "output": "1",
                "explanation": "append() кладёт весь список одним элементом, а extend() добавляет элементы по отдельности.",
                "fixCode": "s.extend(reversed([1, 2]))"
            }
        ]
    }

    p_l4 = {
        "id": "prac-dispatch-dict",
        "title": "Таблица диспетчеризации: словарь функций вместо if/elif",
        "subtitle": "Чистая архитектура командных парсеров и обработчиков событий",
        "theory": {
            "keyIdea": "Функции в Python — обычные объекты. Их можно положить в словарь ops = {'inc': f1, 'dbl': f2} без скобок и вызывать нужную за O(1) через ops.get(cmd, fallback)(val).",
            "sections": [
                {
                    "heading": "Почему это основа Tool Calling в ИИ-агентах",
                    "text": "Точно так же работает реестр инструментов LLM-агента: имя команды приходит строкой из JSON, а словарь мгновенно находит и вызывает нужную Python-функцию."
                }
            ]
        },
        "debugger": {
            "title": "Выполнение команд через ops-словарь",
            "code": [
                "ops = {'inc': lambda x: x + 1, 'dbl': lambda x: x * 2}",
                "val = 3",
                "for cmd in ['inc', 'dbl', 'noop']:",
                "    fn = ops.get(cmd, lambda x: x)",
                "    val = fn(val)",
                "print(val)"
            ],
            "steps": [
                {
                    "line": 2,
                    "explanation": "Словарь ops (0xD30) хранит ссылки на две функции-обработчики, val = 3.",
                    "vars": [v_ref("ops", "0xD30", True), v_val("val", 3, True)],
                    "heap": [h_dict("0xD30", "ops", [("'inc'", "<fn +1>"), ("'dbl'", "<fn *2>")], True)],
                    "stdout": []
                },
                {
                    "line": 5,
                    "explanation": "cmd = 'inc': найдена функция <fn +1>. Вызываем fn(3) → val = 4.",
                    "vars": [v_val("cmd", "'inc'", True), v_val("fn", "<fn +1>", True), v_val("val", 4, True), v_ref("ops", "0xD30")],
                    "heap": [h_dict("0xD30", "ops", [("'inc'", "<fn +1>"), ("'dbl'", "<fn *2>")], changed_keys=["'inc'"])],
                    "stdout": []
                },
                {
                    "line": 5,
                    "explanation": "cmd = 'dbl': найдена функция <fn *2>. Вызываем fn(4) → val = 8.",
                    "vars": [v_val("cmd", "'dbl'", True), v_val("fn", "<fn *2>", True), v_val("val", 8, True), v_ref("ops", "0xD30")],
                    "heap": [h_dict("0xD30", "ops", [("'inc'", "<fn +1>"), ("'dbl'", "<fn *2>")], changed_keys=["'dbl'"])],
                    "stdout": []
                },
                {
                    "line": 5,
                    "explanation": "cmd = 'noop': ключа нет, поэтому .get() вернул безопасную заглушку lambda x: x → val остаётся 8.",
                    "vars": [v_val("cmd", "'noop'", True), v_val("fn", "<fn identity>", True), v_val("val", 8), v_ref("ops", "0xD30")],
                    "heap": [h_dict("0xD30", "ops", [("'inc'", "<fn +1>"), ("'dbl'", "<fn *2>")])],
                    "stdout": []
                },
                {
                    "line": 6,
                    "explanation": "Конечный результат: 8.",
                    "vars": [v_val("val", 8)],
                    "heap": [h_dict("0xD30", "ops", [("'inc'", "<fn +1>"), ("'dbl'", "<fn *2>")])],
                    "stdout": ["8"]
                }
            ]
        },
        "traps": [
            {
                "id": "trap-1",
                "title": "ops.get(cmd)(val) упадёт на неизвестной команде",
                "question": "Что выведет код и почему?",
                "code": "ops = {'inc': lambda x: x + 1}\nops.get('bad')(5)",
                "output": "TypeError: 'NoneType' object is not callable",
                "explanation": "ops.get('bad') вернул None, а попытка вызвать None(5) вызывает TypeError.",
                "fixCode": "fn = ops.get('bad', lambda x: x)\nfn(5)"
            },
            {
                "id": "trap-2",
                "title": "Скобки внутри словаря вызывают функцию сразу!",
                "question": "Что выведет код и почему?",
                "code": "ops = {'hi': print('run')}\nprint(ops['hi'])",
                "output": "run\nNone",
                "explanation": "print('run') выполнился в момент создания словаря, а в ops['hi'] сохранился результат None.",
                "fixCode": "ops = {'hi': lambda: print('run')}"
            }
        ]
    }

    p_l5_refs = [{"ref": "0xD51"}, {"ref": "0xD52"}, {"ref": "0xD53"}]
    p_l5 = {
        "id": "prac-similarity-matrix",
        "title": "Матрица сходства документов (верхний треугольник i < j)",
        "subtitle": "Зачем в RAG считают только j in range(i + 1, n) и зеркалят sim[j][i] = sim[i][j]",
        "theory": {
            "keyIdea": "Сходство документа A с B равно сходству B с A, а диагональ (i == j) всегда 1.0. Заполняя только верхний треугольник (j > i) и зеркально копируя в sim[j][i], мы экономим более половины вычислений!",
            "sections": [
                {
                    "heading": "Связь матриц Stepik и дедупликации в RAG",
                    "text": "В задачах на матрицы вы уже видели главную диагональ (i == j) и верхний треугольник (i < j). В RAG точно так же ищут похожие чанки: для N документов вместо N² сравнений достаточно N*(N-1)//2 пар при j in range(i + 1, n).",
                    "code": "sim = [[1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]\nfor i in range(n):\n    for j in range(i + 1, n):\n        s = round(len(docs[i] & docs[j]) / len(docs[i] | docs[j]), 2)\n        sim[i][j] = sim[j][i] = s"
                }
            ]
        },
        "debugger": {
            "title": "Симметричная матрица Жаккара 3 × 3 (2D-сетка)",
            "code": [
                "docs = [{'py', 'rag'}, {'py', 'ai'}, {'py', 'rag'}]",
                "n = len(docs)",
                "sim = [[1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]",
                "for i in range(n):",
                "    for j in range(i + 1, n):",
                "        s = round(len(docs[i] & docs[j]) / len(docs[i] | docs[j]), 2)",
                "        sim[i][j] = sim[j][i] = s",
                "print(sim)"
            ],
            "steps": [
                {
                    "line": 3,
                    "explanation": "Создаём 3 независимые строки матрицы sim (0xD51..0xD53): на главной диагонали i == j уже стоят 1.0.",
                    "vars": [v_val("n", 3, True), v_ref("sim", "0xD50", True)],
                    "heap": [
                        h_list("0xD50", "sim", p_l5_refs, True),
                        h_list("0xD51", "строка 0", [1.0, 0.0, 0.0], True),
                        h_list("0xD52", "строка 1", [0.0, 1.0, 0.0], True),
                        h_list("0xD53", "строка 2", [0.0, 0.0, 1.0], True)
                    ],
                    "stdout": []
                },
                {
                    "line": 7,
                    "explanation": "i = 0, j = 1 (верхний треугольник): пересечение {'py'} (1) / объединение 3 = 0.33. Записываем сразу в sim[0][1] и симметрично в sim[1][0].",
                    "vars": [v_idx("i", 0, True), v_idx("j", 1, True), v_val("s", 0.33, True), v_ref("sim", "0xD50")],
                    "heap": [
                        h_list("0xD50", "sim", p_l5_refs),
                        h_list("0xD51", "строка 0", [1.0, 0.33, 0.0], changed_idx=[1]),
                        h_list("0xD52", "строка 1", [0.33, 1.0, 0.0], changed_idx=[0]),
                        h_list("0xD53", "строка 2", [0.0, 0.0, 1.0])
                    ],
                    "stdout": []
                },
                {
                    "line": 7,
                    "explanation": "i = 0, j = 2: документы 0 и 2 идентичны → s = 1.0 (дубликат найден!). Зеркалим в sim[0][2] и sim[2][0].",
                    "vars": [v_idx("i", 0), v_idx("j", 2, True), v_val("s", 1.0, True), v_ref("sim", "0xD50")],
                    "heap": [
                        h_list("0xD50", "sim", p_l5_refs),
                        h_list("0xD51", "строка 0", [1.0, 0.33, 1.0], changed_idx=[2]),
                        h_list("0xD52", "строка 1", [0.33, 1.0, 0.0]),
                        h_list("0xD53", "строка 2", [1.0, 0.0, 1.0], changed_idx=[0])
                    ],
                    "stdout": []
                },
                {
                    "line": 7,
                    "explanation": "i = 1, j = 2: s = 0.33. Записываем в sim[1][2] и sim[2][1]. Всего 3 расчёта вместо 9!",
                    "vars": [v_idx("i", 1, True), v_idx("j", 2), v_val("s", 0.33, True), v_ref("sim", "0xD50")],
                    "heap": [
                        h_list("0xD50", "sim", p_l5_refs),
                        h_list("0xD51", "строка 0", [1.0, 0.33, 1.0]),
                        h_list("0xD52", "строка 1", [0.33, 1.0, 0.33], changed_idx=[2]),
                        h_list("0xD53", "строка 2", [1.0, 0.33, 1.0], changed_idx=[1])
                    ],
                    "stdout": []
                },
                {
                    "line": 8,
                    "explanation": "Выводим готовую симметричную матрицу сходства (переключитесь на «2D-сетка», чтобы увидеть её как таблицу!).",
                    "vars": [v_ref("sim", "0xD50")],
                    "heap": [
                        h_list("0xD50", "sim", p_l5_refs),
                        h_list("0xD51", "строка 0", [1.0, 0.33, 1.0]),
                        h_list("0xD52", "строка 1", [0.33, 1.0, 0.33]),
                        h_list("0xD53", "строка 2", [1.0, 0.33, 1.0])
                    ],
                    "stdout": ["[[1.0, 0.33, 1.0], [0.33, 1.0, 0.33], [1.0, 0.33, 1.0]]"]
                }
            ]
        },
        "traps": [
            {
                "id": "trap-1",
                "title": "Инициализация [[0.0]*n]*n ломает симметричную матрицу",
                "question": "Что выведет код и почему?",
                "code": "sim = [[0.0] * 2] * 2\nsim[0][1] = 0.5\nprint(sim)",
                "output": "[[0.0, 0.5], [0.0, 0.5]]",
                "explanation": "Обе строки указывают на один список, поэтому запись в sim[0][1] портит и sim[1][1] на диагонали!",
                "fixCode": "sim = [[0.0] * 2 for _ in range(2)]"
            },
            {
                "id": "trap-2",
                "title": "Перебор range(n) вместо range(i + 1, n) дублирует пары",
                "question": "Что выведет код и почему?",
                "code": "pairs = [(i, j) for i in range(3) for j in range(3) if i != j]\nprint(len(pairs))",
                "output": "6",
                "explanation": "Без условия i < j каждая пара (0, 1) и (1, 0) считается дважды — в 2 раза больше работы.",
                "fixCode": "pairs = [(i, j) for i in range(3) for j in range(i + 1, 3)]"
            }
        ]
    }

    mod_practice = {
        "id": "Задачи",
        "title": "Практикум — Дополнительные задачи повышенной сложности",
        "description": "Агрегация sales[buyer][item], скользящее окно, стек, таблица функций и матрица сходства (i < j).",
        "lessons": [p_l1, p_l2, p_l3, p_l4, p_l5],
    }

    # =========================================================
    # MODULE RAG — Поиск с генерацией под капотом (чистый Python)
    # =========================================================
    r_l1 = {
        "id": "rag-chunking-overlap",
        "title": "Чанкинг текста с перекрытием (Sliding Window Chunking)",
        "subtitle": "Как RAG режет документы на фрагменты, чтобы не терять смысл на стыках",
        "theory": {
            "keyIdea": "Документы дробятся окном ширины size с шагом step = size - overlap: соседние чанки делят overlap слов, поэтому ответ на границе двух абзацев не разрывается.",
            "sections": [
                {
                    "heading": "Почему каждый чанк — отдельный dict",
                    "text": "В реальных RAG-системах каждый фрагмент хранит id, текст и копию метаданных (source, page). Если записать всем чанкам ссылку на один общий словарь meta, правка метаданных одного чанка испортит все остальные!",
                    "code": "step = size - overlap\nfor start in range(0, len(words), step):\n    chunk = words[start:start + size]\n    chunks.append({'id': idx, 'text': ' '.join(chunk)})"
                }
            ]
        },
        "debugger": {
            "title": "Нарезка 6 слов окном size=3, overlap=1",
            "code": [
                "words = ['python', 'dict', 'hash', 'o1', 'rag', 'ai']",
                "size, overlap = 3, 1",
                "chunks = []",
                "for i in range(0, len(words) - overlap, size - overlap):",
                "    piece = ' '.join(words[i:i + size])",
                "    chunks.append({'id': len(chunks), 'text': piece})",
                "print(len(chunks))",
                "print(chunks[1]['text'])"
            ],
            "steps": [
                {
                    "line": 3,
                    "explanation": "Список слов words (0xE01), размер окна 3, перекрытие 1 (шаг = 2) и пустой список chunks (0xE00).",
                    "vars": [v_ref("words", "0xE01"), v_val("size", 3, True), v_val("overlap", 1, True), v_ref("chunks", "0xE00", True)],
                    "heap": [h_list("0xE01", "words", ["python", "dict", "hash", "o1", "rag", "ai"]), h_list("0xE00", "chunks", [], True)],
                    "stdout": []
                },
                {
                    "line": 6,
                    "explanation": "i = 0: срез [0:3] → создаётся первый dict чанка (0xE02): 'python dict hash'.",
                    "vars": [v_idx("i", 0, True), v_val("piece", "'python dict hash'", True), v_ref("chunks", "0xE00")],
                    "heap": [
                        h_list("0xE00", "chunks", [{"ref": "0xE02"}], changed_idx=[0]),
                        h_dict("0xE02", "chunk 0", [("'id'", 0), ("'text'", "python dict hash")], True),
                    ],
                    "stdout": []
                },
                {
                    "line": 6,
                    "explanation": "i = 2: слово 'hash' попало и сюда! Создаётся независимый dict чанка (0xE03): 'hash o1 rag'.",
                    "vars": [v_idx("i", 2, True), v_val("piece", "'hash o1 rag'", True), v_ref("chunks", "0xE00")],
                    "heap": [
                        h_list("0xE00", "chunks", [{"ref": "0xE02"}, {"ref": "0xE03"}], changed_idx=[1]),
                        h_dict("0xE02", "chunk 0", [("'id'", 0), ("'text'", "python dict hash")]),
                        h_dict("0xE03", "chunk 1", [("'id'", 1), ("'text'", "hash o1 rag")], True),
                    ],
                    "stdout": []
                },
                {
                    "line": 6,
                    "explanation": "i = 4: срез [4:7] безопасно обрезается до конца списка → чанк 2 (0xE04): 'rag ai'.",
                    "vars": [v_idx("i", 4, True), v_val("piece", "'rag ai'", True), v_ref("chunks", "0xE00")],
                    "heap": [
                        h_list("0xE00", "chunks", [{"ref": "0xE02"}, {"ref": "0xE03"}, {"ref": "0xE04"}], changed_idx=[2]),
                        h_dict("0xE02", "chunk 0", [("'id'", 0), ("'text'", "python dict hash")]),
                        h_dict("0xE03", "chunk 1", [("'id'", 1), ("'text'", "hash o1 rag")]),
                        h_dict("0xE04", "chunk 2", [("'id'", 2), ("'text'", "rag ai")], True),
                    ],
                    "stdout": []
                },
                {
                    "line": 8,
                    "explanation": "Готово 3 чанка; средний чанк связывает стыки обоих соседей: 'hash o1 rag'.",
                    "vars": [v_ref("chunks", "0xE00")],
                    "heap": [
                        h_list("0xE00", "chunks", [{"ref": "0xE02"}, {"ref": "0xE03"}, {"ref": "0xE04"}]),
                        h_dict("0xE02", "chunk 0", [("'id'", 0), ("'text'", "python dict hash")]),
                        h_dict("0xE03", "chunk 1", [("'id'", 1), ("'text'", "hash o1 rag")]),
                        h_dict("0xE04", "chunk 2", [("'id'", 2), ("'text'", "rag ai")]),
                    ],
                    "stdout": ["3", "hash o1 rag"]
                }
            ]
        },
        "traps": [
            {
                "id": "trap-1",
                "title": "overlap >= size даёт нулевой или отрицательный шаг",
                "question": "Что выведет код и почему?",
                "code": "size, overlap = 3, 3\nprint(list(range(0, 6, size - overlap)))",
                "output": "ValueError: range() arg 3 must not be zero",
                "explanation": "Если перекрытие равно размеру чанка, шаг равен 0 — цикл никогда бы не продвинулся.",
                "fixCode": "if overlap >= size: raise ValueError('overlap < size')"
            },
            {
                "id": "trap-2",
                "title": "Общий словарь meta во всех чанках",
                "question": "Что выведет код и почему?",
                "code": "meta = {'page': 1}\nc = [{'meta': meta}, {'meta': meta}]\nc[1]['meta']['page'] = 2\nprint(c[0]['meta']['page'])",
                "output": "2",
                "explanation": "Оба чанка ссылаются на один объект meta — передавайте копию meta.copy().",
                "fixCode": "c = [{'meta': meta.copy()}, {'meta': meta.copy()}]"
            }
        ]
    }

    r_l2 = {
        "id": "rag-inverted-index",
        "title": "Инвертированный индекс и лексический поиск (как ищет RAG)",
        "subtitle": "От словаря term → [doc_ids] до ранжирования документов по релевантности",
        "theory": {
            "keyIdea": "Вместо перебора всех текстов на каждый запрос RAG строит обратный индекс index[word] = [doc_ids] и мгновенно находит документы-кандидаты за O(количество слов в запросе).",
            "sections": [
                {
                    "heading": "Ранжирование через словарь scores",
                    "text": "Для каждого слова запроса увеличиваем счётчик scores[doc_id] = scores.get(doc_id, 0) + 1. Сортировка по (-score, doc_id) ставит на первое место самые релевантные чанки."
                }
            ]
        },
        "debugger": {
            "title": "Поиск по запросу 'python rag'",
            "code": [
                "docs = {'d1': 'python dict', 'd2': 'python rag', 'd3': 'rag ai'}",
                "index = {}",
                "for did, text in docs.items():",
                "    for word in text.split():",
                "        index.setdefault(word, []).append(did)",
                "scores = {}",
                "for q in 'python rag'.split():",
                "    for did in index.get(q, []):",
                "        scores[did] = scores.get(did, 0) + 1",
                "print(sorted(scores.items(), key=lambda p: (-p[1], p[0])))"
            ],
            "steps": [
                {
                    "line": 2,
                    "explanation": "База из 3 мини-документов docs (0xE10) и пустой обратный индекс index (0xE11).",
                    "vars": [v_ref("docs", "0xE10"), v_ref("index", "0xE11", True)],
                    "heap": [
                        h_dict("0xE10", "docs", [("'d1'", "python dict"), ("'d2'", "python rag"), ("'d3'", "rag ai")]),
                        h_dict("0xE11", "index", {}, True),
                    ],
                    "stdout": []
                },
                {
                    "line": 5,
                    "explanation": "Индекс построен: 'python' ведёт в ['d1', 'd2'], 'rag' ведёт в ['d2', 'd3'].",
                    "vars": [v_ref("index", "0xE11")],
                    "heap": [
                        h_dict("0xE11", "index", [("'python'", {"ref": "0xE12"}), ("'dict'", {"ref": "0xE13"}), ("'rag'", {"ref": "0xE14"}), ("'ai'", {"ref": "0xE15"})], True),
                        h_list("0xE12", "python", ["d1", "d2"]),
                        h_list("0xE13", "dict", ["d1"]),
                        h_list("0xE14", "rag", ["d2", "d3"]),
                        h_list("0xE15", "ai", ["d3"]),
                    ],
                    "stdout": []
                },
                {
                    "line": 9,
                    "explanation": "Слово запроса q = 'python': увеличиваем scores для 'd1' и 'd2' → {'d1': 1, 'd2': 1}.",
                    "vars": [v_val("q", "'python'", True), v_ref("index", "0xE11"), v_ref("scores", "0xE16", True)],
                    "heap": [
                        h_dict("0xE11", "index", [("'python'", {"ref": "0xE12"}), ("'rag'", {"ref": "0xE14"})]),
                        h_list("0xE12", "python", ["d1", "d2"]),
                        h_list("0xE14", "rag", ["d2", "d3"]),
                        h_dict("0xE16", "scores", [("'d1'", 1), ("'d2'", 1)], True),
                    ],
                    "stdout": []
                },
                {
                    "line": 9,
                    "explanation": "Слово запроса q = 'rag': 'd2' получает 2-е совпадение, 'd3' — 1-е.",
                    "vars": [v_val("q", "'rag'", True), v_ref("scores", "0xE16")],
                    "heap": [
                        h_dict("0xE16", "scores", [("'d1'", 1), ("'d2'", 2), ("'d3'", 1)], changed_keys=["'d2'", "'d3'"]),
                    ],
                    "stdout": []
                },
                {
                    "line": 10,
                    "explanation": "Сортировка по (-score, doc_id) выводит 'd2' (оба слова) на первое место!",
                    "vars": [v_ref("scores", "0xE16")],
                    "heap": [
                        h_dict("0xE16", "scores", [("'d1'", 1), ("'d2'", 2), ("'d3'", 1)]),
                    ],
                    "stdout": ["[('d2', 2), ('d1', 1), ('d3', 1)]"]
                }
            ]
        },
        "traps": [
            {
                "id": "trap-1",
                "title": "Разный регистр ломает поиск по точному ключу",
                "question": "Что выведет код и почему?",
                "code": "index = {'python': ['d1']}\nprint(index.get('Python', []))",
                "output": "[]",
                "explanation": "Строки 'Python' и 'python' имеют разные хеши. Нормализуйте .lower() и при индексации, и в запросе!",
                "fixCode": "word = word.lower()"
            },
            {
                "id": "trap-2",
                "title": "Вывод scores без сортировки теряет лучший документ",
                "question": "Что выведет код и почему?",
                "code": "scores = {'d1': 1, 'd2': 2}\nprint(list(scores))",
                "output": "['d1', 'd2']",
                "explanation": "list(scores) возвращает порядок вставки, а не убывание релевантности.",
                "fixCode": "sorted(scores.items(), key=lambda p: -p[1])"
            }
        ]
    }

    r_l3 = {
        "id": "rag-cosine-similarity",
        "title": "Векторы-эмбеддинги и косинусное сходство в матрицах",
        "subtitle": "Семантический поиск RAG на чистом Python (доступен вид «2D-сетка»!)",
        "theory": {
            "keyIdea": "Косинусное сходство измеряет угол между векторами от -1 до 1: dot(q, v) / (||q|| * ||v||). Чем ближе результат к 1.0, тем ближе смысл текста к запросу.",
            "sections": [
                {
                    "heading": "Почему матрица эмбеддингов — обычный 2D-список",
                    "text": "Каждый документ превращается в строку чисел (вектор). Все документы вместе образуют матрицу N × D — переключите панель памяти в режим «2D-сетка», чтобы увидеть матрицу docs наглядно!"
                },
                {
                    "heading": "Зачем делить на нормы векторов",
                    "text": "Обычное скалярное произведение благоволит слишком длинным векторам. Деление на произведение длин ||q||·||v|| оставляет только направление смысла."
                }
            ]
        },
        "debugger": {
            "title": "Сравнение вектора запроса с матрицей документов",
            "code": [
                "import math",
                "q = [0.8, 0.6]",
                "docs = [[0.9, 0.4], [0.1, 0.9]]",
                "norm_q = math.sqrt(sum(x * x for x in q))",
                "scores = []",
                "for i, v in enumerate(docs):",
                "    dot = sum(a * b for a, b in zip(q, v))",
                "    norm_v = math.sqrt(sum(x * x for x in v))",
                "    scores.append(round(dot / (norm_q * norm_v), 3))",
                "print(scores, scores.index(max(scores)))"
            ],
            "steps": [
                {
                    "line": 3,
                    "explanation": "Вектор запроса q (0xE23) и матрица 2×2 docs (0xE20) с двумя строками-эмбеддингами (0xE21 и 0xE22).",
                    "vars": [v_ref("q", "0xE23", True), v_ref("docs", "0xE20", True)],
                    "heap": [
                        h_list("0xE23", "query q", [0.8, 0.6], True),
                        h_list("0xE20", "docs", [{"ref": "0xE21"}, {"ref": "0xE22"}], True),
                        h_list("0xE21", "doc 0", [0.9, 0.4], True),
                        h_list("0xE22", "doc 1", [0.1, 0.9], True),
                    ],
                    "stdout": []
                },
                {
                    "line": 4,
                    "explanation": "Норма запроса norm_q = √(0.8² + 0.6²) = 1.0.",
                    "vars": [v_ref("q", "0xE23"), v_ref("docs", "0xE20"), v_val("norm_q", 1.0, True)],
                    "heap": [
                        h_list("0xE23", "query q", [0.8, 0.6]),
                        h_list("0xE20", "docs", [{"ref": "0xE21"}, {"ref": "0xE22"}]),
                        h_list("0xE21", "doc 0", [0.9, 0.4]),
                        h_list("0xE22", "doc 1", [0.1, 0.9]),
                    ],
                    "stdout": []
                },
                {
                    "line": 9,
                    "explanation": "doc 0 ([0.9, 0.4]): dot = 0.96, norm_v ≈ 0.985 → сходство cos = 0.975 (очень близко!).",
                    "vars": [v_idx("i", 0, True), v_val("dot", 0.96, True), v_ref("docs", "0xE20"), v_ref("scores", "0xE24", True)],
                    "heap": [
                        h_list("0xE20", "docs", [{"ref": "0xE21"}, {"ref": "0xE22"}]),
                        h_list("0xE21", "doc 0", [0.9, 0.4], active_idx=0),
                        h_list("0xE22", "doc 1", [0.1, 0.9]),
                        h_list("0xE24", "scores", [0.975], changed_idx=[0]),
                    ],
                    "stdout": []
                },
                {
                    "line": 9,
                    "explanation": "doc 1 ([0.1, 0.9]): dot = 0.62, norm_v ≈ 0.906 → сходство cos = 0.685.",
                    "vars": [v_idx("i", 1, True), v_val("dot", 0.62, True), v_ref("docs", "0xE20"), v_ref("scores", "0xE24")],
                    "heap": [
                        h_list("0xE20", "docs", [{"ref": "0xE21"}, {"ref": "0xE22"}]),
                        h_list("0xE21", "doc 0", [0.9, 0.4]),
                        h_list("0xE22", "doc 1", [0.1, 0.9], active_idx=1),
                        h_list("0xE24", "scores", [0.975, 0.685], changed_idx=[1]),
                    ],
                    "stdout": []
                },
                {
                    "line": 10,
                    "explanation": "Побеждает документ с индексом 0 (0.975 > 0.685).",
                    "vars": [v_ref("scores", "0xE24")],
                    "heap": [
                        h_list("0xE20", "docs", [{"ref": "0xE21"}, {"ref": "0xE22"}]),
                        h_list("0xE21", "doc 0", [0.9, 0.4]),
                        h_list("0xE22", "doc 1", [0.1, 0.9]),
                        h_list("0xE24", "scores", [0.975, 0.685]),
                    ],
                    "stdout": ["[0.975, 0.685] 0"]
                }
            ]
        },
        "traps": [
            {
                "id": "trap-1",
                "title": "Нулевой вектор вызывает ZeroDivisionError",
                "question": "Что выведет код и почему?",
                "code": "dot, norm_q, norm_v = 0.0, 1.0, 0.0\nprint(dot / (norm_q * norm_v))",
                "output": "ZeroDivisionError: float division by zero",
                "explanation": "У пустого или нулевого эмбеддинга длина равна 0. Всегда возвращайте 0.0, если norm_q == 0 or norm_v == 0.",
                "fixCode": "cos = 0.0 if norm_q == 0 or norm_v == 0 else dot / (norm_q * norm_v)"
            },
            {
                "id": "trap-2",
                "title": "zip() молча обрежет векторы разной размерности",
                "question": "Что выведет код и почему?",
                "code": "q, v = [1, 2], [3, 4, 99]\nprint(sum(a * b for a, b in zip(q, v)))",
                "output": "11",
                "explanation": "Третье измерение 99 было проигнорировано без ошибки. Проверяйте len(q) == len(v) или используйте zip(..., strict=True)!",
                "fixCode": "sum(a * b for a, b in zip(q, v, strict=True))"
            }
        ]
    }

    r_l4 = {
        "id": "rag-context-budget",
        "title": "Сборка контекста RAG: дедупликация и лимит токенов",
        "subtitle": "Жадная упаковка лучших чанков через set и проверку budget",
        "theory": {
            "keyIdea": "Перед отправкой в LLM контекст нужно очистить от дублей (seen = set()) и остановить добавление, если used + cost > budget — иначе промпт переполнится и обрежется.",
            "sections": [
                {
                    "heading": "Почему проверяют used + cost <= budget",
                    "text": "Наивная проверка used < budget позволит добавить чанк размером 5 при остатке 3 токена, превысив лимит модели."
                }
            ]
        },
        "debugger": {
            "title": "Упаковка чанков в лимит budget = 8",
            "code": [
                "ranked = [('c1', 4), ('c1', 4), ('c2', 5), ('c3', 3)]",
                "budget, used = 8, 0",
                "seen, selected = set(), []",
                "for cid, cost in ranked:",
                "    if cid not in seen and used + cost <= budget:",
                "        seen.add(cid)",
                "        selected.append(cid)",
                "        used += cost",
                "print(selected, used)"
            ],
            "steps": [
                {
                    "line": 3,
                    "explanation": "Бюджет 8 токенов, пустое множество seen (0xE30) и список выбранных чанков selected (0xE31).",
                    "vars": [v_val("budget", 8, True), v_val("used", 0, True), v_ref("seen", "0xE30", True), v_ref("selected", "0xE31", True)],
                    "heap": [h_set("0xE30", "seen", [], True), h_list("0xE31", "selected", [], True)],
                    "stdout": []
                },
                {
                    "line": 8,
                    "explanation": "('c1', 4): нет в seen и 0 + 4 <= 8 → берём 'c1', used = 4.",
                    "vars": [v_val("cid", "'c1'", True), v_val("cost", 4, True), v_val("used", 4, True), v_ref("seen", "0xE30"), v_ref("selected", "0xE31")],
                    "heap": [h_set("0xE30", "seen", ["c1"], True), h_list("0xE31", "selected", ["c1"], changed_idx=[0])],
                    "stdout": []
                },
                {
                    "line": 5,
                    "explanation": "('c1', 4): дубликат! cid not in seen ложно — пропускаем без траты бюджета.",
                    "vars": [v_val("cid", "'c1'"), v_val("cost", 4), v_val("used", 4), v_ref("seen", "0xE30"), v_ref("selected", "0xE31")],
                    "heap": [h_set("0xE30", "seen", ["c1"]), h_list("0xE31", "selected", ["c1"])],
                    "stdout": []
                },
                {
                    "line": 5,
                    "explanation": "('c2', 5): 4 + 5 = 9 > 8 — слишком большой чанк, пропускаем.",
                    "vars": [v_val("cid", "'c2'", True), v_val("cost", 5, True), v_val("used", 4), v_ref("seen", "0xE30"), v_ref("selected", "0xE31")],
                    "heap": [h_set("0xE30", "seen", ["c1"]), h_list("0xE31", "selected", ["c1"])],
                    "stdout": []
                },
                {
                    "line": 8,
                    "explanation": "('c3', 3): 4 + 3 = 7 <= 8 — отлично помещается! Добавляем 'c3', used = 7.",
                    "vars": [v_val("cid", "'c3'", True), v_val("cost", 3, True), v_val("used", 7, True), v_ref("seen", "0xE30"), v_ref("selected", "0xE31")],
                    "heap": [h_set("0xE30", "seen", ["c1", "c3"], True), h_list("0xE31", "selected", ["c1", "c3"], changed_idx=[1])],
                    "stdout": []
                },
                {
                    "line": 9,
                    "explanation": "Контекст собран без дублей и в пределах лимита: ['c1', 'c3'], 7 токенов.",
                    "vars": [v_val("used", 7), v_ref("selected", "0xE31")],
                    "heap": [h_set("0xE30", "seen", ["c1", "c3"]), h_list("0xE31", "selected", ["c1", "c3"])],
                    "stdout": ["['c1', 'c3'] 7"]
                }
            ]
        },
        "traps": [
            {
                "id": "trap-1",
                "title": "Проверка used < budget переполняет контекст",
                "question": "Что выведет код и почему?",
                "code": "budget, used, cost = 8, 5, 5\nif used < budget:\n    used += cost\nprint(used)",
                "output": "10",
                "explanation": "На момент проверки 5 < 8 было истинно, но после добавления чанка размер стал 10 > 8.",
                "fixCode": "if used + cost <= budget:\n    used += cost"
            },
            {
                "id": "trap-2",
                "title": "Без set() дубликаты съедают половину окна LLM",
                "question": "Что выведет код и почему?",
                "code": "selected = []\nfor cid, cost in [('c1', 4), ('c1', 4)]:\n    if sum(x[1] for x in selected) + cost <= 8:\n        selected.append((cid, cost))\nprint(len(selected))",
                "output": "2",
                "explanation": "Один и тот же чанк c1 попал в контекст дважды — проверяйте cid not in seen!",
                "fixCode": "if cid not in seen and used + cost <= 8:"
            }
        ]
    }

    r_l5 = {
        "id": "rag-bm25-hybrid",
        "title": "Гибридный поиск (ключевые слова + векторы) через RRF",
        "subtitle": "Объединяем два рейтинга формулой Reciprocal Rank Fusion 1 / (k + rank)",
        "theory": {
            "keyIdea": "Поиск по словам (BM25) отлично ловит точные коды и имена, а векторный поиск — смысл. Формула RRF суммирует 1 / (k + rank) по обоим спискам, выводя наверх документы, сильные сразу в двух поисках.",
            "sections": [
                {
                    "heading": "Почему RRF лучше простого сложения оценок",
                    "text": "BM25 может выдавать числа вроде 14.7, а косинус — от 0 до 1. Складывать их напрямую нельзя! RRF использует только ПОЗИЦИИ (ранги 1, 2, 3...) в каждом списке, поэтому шкалы выравниваются автоматически.",
                    "code": "rrf = {}\nfor ranking in (bm25_top, vec_top):\n    for rank, doc_id in enumerate(ranking, start=1):\n        rrf[doc_id] = rrf.get(doc_id, 0.0) + 1 / (k + rank)"
                }
            ]
        },
        "debugger": {
            "title": "Объединение BM25 и векторного топа (RRF, k = 10)",
            "code": [
                "bm25_top = ['d1', 'd2']",
                "vec_top = ['d2', 'd3']",
                "k = 10",
                "rrf = {}",
                "for ranking in (bm25_top, vec_top):",
                "    for rank, doc_id in enumerate(ranking, start=1):",
                "        rrf[doc_id] = round(rrf.get(doc_id, 0.0) + 1 / (k + rank), 4)",
                "best = max(rrf, key=rrf.get)",
                "print(best, rrf[best])"
            ],
            "steps": [
                {
                    "line": 4,
                    "explanation": "Есть два списка кандидатов: BM25 поставил первым d1, векторный поиск — d2. Создаём пустой словарь rrf (0xE50).",
                    "vars": [v_val("k", 10), v_ref("rrf", "0xE50", True)],
                    "heap": [h_dict("0xE50", "rrf", {}, True)],
                    "stdout": []
                },
                {
                    "line": 7,
                    "explanation": "Список bm25_top, rank=1, doc_id='d1': добавляем 1 / (10 + 1) = 0.0909.",
                    "vars": [v_idx("rank", 1, True), v_val("doc_id", "'d1'", True), v_ref("rrf", "0xE50")],
                    "heap": [h_dict("0xE50", "rrf", [("'d1'", 0.0909)], changed_keys=["'d1'"])],
                    "stdout": []
                },
                {
                    "line": 7,
                    "explanation": "Список bm25_top, rank=2, doc_id='d2': добавляем 1 / (10 + 2) = 0.0833.",
                    "vars": [v_idx("rank", 2, True), v_val("doc_id", "'d2'", True), v_ref("rrf", "0xE50")],
                    "heap": [h_dict("0xE50", "rrf", [("'d1'", 0.0909), ("'d2'", 0.0833)], changed_keys=["'d2'"])],
                    "stdout": []
                },
                {
                    "line": 7,
                    "explanation": "Список vec_top, rank=1, doc_id='d2': d2 уже был в rrf! Складываем 0.0833 + 0.0909 = 0.1742 — d2 вырывается вперёд!",
                    "vars": [v_idx("rank", 1, True), v_val("doc_id", "'d2'"), v_ref("rrf", "0xE50")],
                    "heap": [h_dict("0xE50", "rrf", [("'d1'", 0.0909), ("'d2'", 0.1742)], changed_keys=["'d2'"])],
                    "stdout": []
                },
                {
                    "line": 7,
                    "explanation": "Список vec_top, rank=2, doc_id='d3': записываем 0.0833.",
                    "vars": [v_idx("rank", 2, True), v_val("doc_id", "'d3'", True), v_ref("rrf", "0xE50")],
                    "heap": [h_dict("0xE50", "rrf", [("'d1'", 0.0909), ("'d2'", 0.1742), ("'d3'", 0.0833)], changed_keys=["'d3'"])],
                    "stdout": []
                },
                {
                    "line": 9,
                    "explanation": "max(rrf, key=rrf.get) выбирает 'd2' с итоговым баллом 0.1742 — он был в топе обоих поисков.",
                    "vars": [v_val("best", "'d2'", True), v_ref("rrf", "0xE50")],
                    "heap": [h_dict("0xE50", "rrf", [("'d1'", 0.0909), ("'d2'", 0.1742), ("'d3'", 0.0833)])],
                    "stdout": ["d2 0.1742"]
                }
            ]
        },
        "traps": [
            {
                "id": "trap-1",
                "title": "enumerate(ranking) без start=1 даёт деление на 0 при k=0",
                "question": "Что выведет код и почему?",
                "code": "k = 0\nfor rank, doc in enumerate(['d1']):\n    print(1 / (k + rank))",
                "output": "ZeroDivisionError: division by zero",
                "explanation": "По умолчанию enumerate начинает с 0. В RRF всегда используют start=1 (и обычно k=60).",
                "fixCode": "for rank, doc in enumerate(['d1'], start=1):"
            },
            {
                "id": "trap-2",
                "title": "max(rrf) без key=rrf.get сравнивает строки-ключи, а не оценки",
                "question": "Что выведет код и почему?",
                "code": "rrf = {'d1': 0.9, 'd3': 0.1}\nprint(max(rrf))",
                "output": "d3",
                "explanation": "max(dict) сравнивает ключи лексикографически ('d3' > 'd1'), игнорируя значения!",
                "fixCode": "print(max(rrf, key=rrf.get))"
            }
        ]
    }

    r_l6 = {
        "id": "rag-rerank-dedup",
        "title": "Дедупликация и Reranking чанков перед подачей в LLM",
        "subtitle": "Убираем повторяющиеся фрагменты через set() и пересортировываем топ-K",
        "theory": {
            "keyIdea": "После гибридного поиска один и тот же чанк или его дубликат может прийти дважды. Фильтрация через seen = set() и сортировка по оценке reranker'а очищают контекст LLM от мусора.",
            "sections": [
                {
                    "heading": "Порядок шагов: сначала rerank, потом dedup и срез [:k]",
                    "text": "Сначала сортируем кандидатов по убыванию rerank-оценки (-c['score']), затем идём по отсортированному списку, пропуская уже встреченные тексты через seen. Так для каждого текста остаётся его лучшая версия."
                }
            ]
        },
        "debugger": {
            "title": "Reranking + удаление дубликатов (top_k = 2)",
            "code": [
                "cands = [{'id': 'c1', 'text': 'dict O(1)', 'score': 0.7}, {'id': 'c2', 'text': 'dict O(1)', 'score': 0.95}, {'id': 'c3', 'text': 'set hash', 'score': 0.85}]",
                "ranked = sorted(cands, key=lambda c: -c['score'])",
                "seen = set()",
                "top = []",
                "for c in ranked:",
                "    if c['text'] not in seen:",
                "        seen.add(c['text'])",
                "        top.append(c['id'])",
                "print(top[:2])"
            ],
            "steps": [
                {
                    "line": 2,
                    "explanation": "Сортируем кандидатов по -score: порядок id становится ['c2' (0.95), 'c3' (0.85), 'c1' (0.7)].",
                    "vars": [v_ref("seen", "0xE60", True), v_ref("top", "0xE61", True)],
                    "heap": [h_set("0xE60", "seen", [], True), h_list("0xE61", "top", [], True)],
                    "stdout": []
                },
                {
                    "line": 8,
                    "explanation": "Берём лучший c2 ('dict O(1)', 0.95): текста ещё нет в seen → добавляем в seen и top.",
                    "vars": [v_val("c['id']", "'c2'", True), v_ref("seen", "0xE60"), v_ref("top", "0xE61")],
                    "heap": [h_set("0xE60", "seen", ["dict O(1)"], True), h_list("0xE61", "top", ["'c2'"], changed_idx=[0])],
                    "stdout": []
                },
                {
                    "line": 8,
                    "explanation": "Берём c3 ('set hash', 0.85): новый текст → добавляем в seen и top.",
                    "vars": [v_val("c['id']", "'c3'", True), v_ref("seen", "0xE60"), v_ref("top", "0xE61")],
                    "heap": [h_set("0xE60", "seen", ["dict O(1)", "set hash"], True), h_list("0xE61", "top", ["'c2'", "'c3'"], changed_idx=[1])],
                    "stdout": []
                },
                {
                    "line": 6,
                    "explanation": "Проверяем c1 ('dict O(1)', 0.7): текст УЖЕ есть в seen (O(1)) — дубликат отбрасывается!",
                    "vars": [v_val("c['id']", "'c1'", True), v_ref("seen", "0xE60"), v_ref("top", "0xE61")],
                    "heap": [h_set("0xE60", "seen", ["dict O(1)", "set hash"]), h_list("0xE61", "top", ["'c2'", "'c3'"])],
                    "stdout": []
                },
                {
                    "line": 9,
                    "explanation": "В промпт LLM уходят два разных и самых релевантных чанка: ['c2', 'c3'].",
                    "vars": [v_ref("top", "0xE61")],
                    "heap": [h_list("0xE61", "top", ["'c2'", "'c3'"])],
                    "stdout": ["['c2', 'c3']"]
                }
            ]
        },
        "traps": [
            {
                "id": "trap-1",
                "title": "set(cands) на списке словарей падает с TypeError",
                "question": "Что выведет код и почему?",
                "code": "cands = [{'id': 'c1'}, {'id': 'c1'}]\nprint(set(cands))",
                "output": "TypeError: unhashable type: 'dict'",
                "explanation": "Словари изменяемы и не могут лежать в set. Кладите в seen хешируемый ключ — c['text'] или c['id'].",
                "fixCode": "seen = set()  # хранить c['text']"
            },
            {
                "id": "trap-2",
                "title": "sorted(..., key=lambda c: c['score']) сортирует по возрастанию",
                "question": "Что выведет код и почему?",
                "code": "cands = [{'id': 'a', 'score': 0.9}, {'id': 'b', 'score': 0.2}]\nprint(sorted(cands, key=lambda c: c['score'])[0]['id'])",
                "output": "b",
                "explanation": "По умолчанию sorted() ставит минимальный score первым — худший чанк окажется на 1-м месте!",
                "fixCode": "sorted(cands, key=lambda c: c['score'], reverse=True)"
            }
        ]
    }

    mod_rag = {
        "id": "RAG",
        "title": "RAG — Поиск с генерацией под капотом (чистый Python)",
        "description": "Чанкинг с перекрытием, инвертированный индекс, косинусное сходство (2D-сетка), бюджет токенов, RRF и reranking.",
        "lessons": [r_l1, r_l2, r_l3, r_l4, r_l5, r_l6],
    }

    # =========================================================
    # MODULE Агенты — ИИ-агенты под капотом (Tools, ReAct, Memory)
    # =========================================================
    a_l1 = {
        "id": "agent-tool-registry",
        "title": "Tool Calling: реестр инструментов агента и распаковка **args",
        "subtitle": "Как JSON-ответ от LLM безопасно вызывает нужную Python-функцию",
        "theory": {
            "keyIdea": "LLM сама не исполняет код — она возвращает JSON вида {'tool': 'mul', 'args': {'a': 6, 'b': 7}}. Python ищет функцию в словаре TOOLS.get(name) и вызывает fn(**args).",
            "sections": [
                {
                    "heading": "Зачем нужна обёртка try/except при вызове инструмента",
                    "text": "Модель может галлюцинировать несуществующий инструмент или лишний аргумент. Безопасный диспетчер перехватывает ошибки и возвращает строку-наблюдение, чтобы агент мог исправиться на следующем шаге."
                }
            ]
        },
        "debugger": {
            "title": "Диспетчер вызова инструмента {'tool': 'mul', 'args': ...}",
            "code": [
                "TOOLS = {'mul': lambda a, b: a * b, 'len': lambda text: len(text)}",
                "call = {'tool': 'mul', 'args': {'a': 6, 'b': 7}}",
                "fn = TOOLS.get(call['tool'])",
                "out = fn(**call['args']) if fn else 'unknown tool'",
                "result = {'role': 'tool', 'output': out}",
                "print(result)"
            ],
            "steps": [
                {
                    "line": 2,
                    "explanation": "Создаётся реестр функций TOOLS (0xF00) и входящий JSON-вызов call (0xF01) с вложенным словарём args (0xF02).",
                    "vars": [v_ref("TOOLS", "0xF00", True), v_ref("call", "0xF01", True)],
                    "heap": [
                        h_dict("0xF00", "TOOLS", [("'mul'", "<fn mul>"), ("'len'", "<fn len>")], True),
                        h_dict("0xF01", "call", [("'tool'", "mul"), ("'args'", {"ref": "0xF02"})], True),
                        h_dict("0xF02", "args", [("'a'", 6), ("'b'", 7)], True),
                    ],
                    "stdout": []
                },
                {
                    "line": 3,
                    "explanation": "TOOLS.get('mul') находит ссылку на функцию <fn mul> за O(1).",
                    "vars": [v_ref("TOOLS", "0xF00"), v_ref("call", "0xF01"), v_val("fn", "<fn mul>", True)],
                    "heap": [
                        h_dict("0xF00", "TOOLS", [("'mul'", "<fn mul>"), ("'len'", "<fn len>")], changed_keys=["'mul'"]),
                        h_dict("0xF01", "call", [("'tool'", "mul"), ("'args'", {"ref": "0xF02"})]),
                        h_dict("0xF02", "args", [("'a'", 6), ("'b'", 7)]),
                    ],
                    "stdout": []
                },
                {
                    "line": 4,
                    "explanation": "**call['args'] распаковывает словарь в именованные аргументы mul(a=6, b=7) → out = 42.",
                    "vars": [v_val("fn", "<fn mul>"), v_val("out", 42, True), v_ref("call", "0xF01")],
                    "heap": [
                        h_dict("0xF01", "call", [("'tool'", "mul"), ("'args'", {"ref": "0xF02"})]),
                        h_dict("0xF02", "args", [("'a'", 6), ("'b'", 7)]),
                    ],
                    "stdout": []
                },
                {
                    "line": 5,
                    "explanation": "Ответ инструмента упаковывается в сообщение result (0xF03), которое вернётся обратно в LLM.",
                    "vars": [v_val("out", 42), v_ref("result", "0xF03", True)],
                    "heap": [
                        h_dict("0xF03", "result", [("'role'", "tool"), ("'output'", 42)], True),
                    ],
                    "stdout": []
                },
                {
                    "line": 6,
                    "explanation": "Печатаем результат: {'role': 'tool', 'output': 42}.",
                    "vars": [v_ref("result", "0xF03")],
                    "heap": [
                        h_dict("0xF03", "result", [("'role'", "tool"), ("'output'", 42)]),
                    ],
                    "stdout": ["{'role': 'tool', 'output': 42}"]
                }
            ]
        },
        "traps": [
            {
                "id": "trap-1",
                "title": "Прямой доступ TOOLS[name] падает на галлюцинации имени",
                "question": "Что выведет код и почему?",
                "code": "TOOLS = {'mul': lambda a, b: a * b}\nprint(TOOLS['divide'])",
                "output": "KeyError: 'divide'",
                "explanation": "LLM может придумать инструмент 'divide', которого нет в словаре — используйте TOOLS.get(name).",
                "fixCode": "fn = TOOLS.get(name)"
            },
            {
                "id": "trap-2",
                "title": "Неправильное имя ключа в **args вызывает TypeError",
                "question": "Что выведет код и почему?",
                "code": "mul = lambda a, b: a * b\nmul(**{'x': 6, 'b': 7})",
                "output": "TypeError: <lambda>() got an unexpected keyword argument 'x'",
                "explanation": "Распаковка ** передаёт ключи словаря как имена параметров. Проверяйте схему или оборачивайте в try/except TypeError.",
                "fixCode": "try:\n    out = fn(**args)\nexcept TypeError as err:\n    out = f'bad args: {err}'"
            }
        ]
    }

    a_l2 = {
        "id": "agent-react-loop",
        "title": "Цикл ReAct (Thought → Action → Observation) и лимит max_steps",
        "subtitle": "Сердце автономного ИИ-агента на обычном цикле for с историей сообщений",
        "theory": {
            "keyIdea": "Агент — это цикл, в котором модель смотрит на историю history, выбирает действие (вызвать инструмент или завершить), получает наблюдение Observation и повторяет цикл не больше max_steps раз.",
            "sections": [
                {
                    "heading": "Почему for range(1, max_steps + 1) безопаснее while True",
                    "text": "Если инструмент возвращает ошибку или модель зациклится, while True сожжёт весь бюджет токенов и зависнет. Жёсткий потолок max_steps — обязательный предохранитель!"
                }
            ]
        },
        "debugger": {
            "title": "Двухшаговый агент ReAct",
            "code": [
                "kb = {'py': '1991'}",
                "history = []",
                "max_steps = 3",
                "for step in range(1, max_steps + 1):",
                "    if not history:",
                "        obs = kb.get('py', 'нет')",
                "        history.append({'step': step, 'obs': obs})",
                "    else:",
                "        answer = 'Python: ' + history[-1]['obs']",
                "        break",
                "print(answer, len(history))"
            ],
            "steps": [
                {
                    "line": 3,
                    "explanation": "База kb (0xF10), пустая история history (0xF11) и предохранитель max_steps = 3.",
                    "vars": [v_ref("kb", "0xF10"), v_ref("history", "0xF11", True), v_val("max_steps", 3, True)],
                    "heap": [h_dict("0xF10", "kb", [("'py'", "1991")]), h_list("0xF11", "history", [], True)],
                    "stdout": []
                },
                {
                    "line": 6,
                    "explanation": "Шаг 1: история пуста — агент обращается к инструменту kb.get('py') и получает наблюдение '1991'.",
                    "vars": [v_idx("step", 1, True), v_val("obs", "'1991'", True), v_ref("kb", "0xF10"), v_ref("history", "0xF11")],
                    "heap": [h_dict("0xF10", "kb", [("'py'", "1991")]), h_list("0xF11", "history", [])],
                    "stdout": []
                },
                {
                    "line": 7,
                    "explanation": "Наблюдение сохраняется в history как новый словарь 0xF12.",
                    "vars": [v_idx("step", 1), v_val("obs", "'1991'"), v_ref("history", "0xF11")],
                    "heap": [
                        h_list("0xF11", "history", [{"ref": "0xF12"}], changed_idx=[0]),
                        h_dict("0xF12", "step 1", [("'step'", 1), ("'obs'", "1991")], True),
                    ],
                    "stdout": []
                },
                {
                    "line": 9,
                    "explanation": "Шаг 2: в history уже есть факт '1991' — агент формирует финальный ответ 'Python: 1991'.",
                    "vars": [v_idx("step", 2, True), v_val("answer", "'Python: 1991'", True), v_ref("history", "0xF11")],
                    "heap": [
                        h_list("0xF11", "history", [{"ref": "0xF12"}]),
                        h_dict("0xF12", "step 1", [("'step'", 1), ("'obs'", "1991")]),
                    ],
                    "stdout": []
                },
                {
                    "line": 10,
                    "explanation": "break завершает цикл досрочно на 2-м шаге из 3.",
                    "vars": [v_idx("step", 2), v_val("answer", "'Python: 1991'"), v_ref("history", "0xF11")],
                    "heap": [
                        h_list("0xF11", "history", [{"ref": "0xF12"}]),
                        h_dict("0xF12", "step 1", [("'step'", 1), ("'obs'", "1991")]),
                    ],
                    "stdout": []
                },
                {
                    "line": 11,
                    "explanation": "Итог: 'Python: 1991', 1 запись наблюдения в истории.",
                    "vars": [v_val("answer", "'Python: 1991'")],
                    "heap": [
                        h_list("0xF11", "history", [{"ref": "0xF12"}]),
                        h_dict("0xF12", "step 1", [("'step'", 1), ("'obs'", "1991")]),
                    ],
                    "stdout": ["Python: 1991 1"]
                }
            ]
        },
        "traps": [
            {
                "id": "trap-1",
                "title": "history=[] в аргументе по умолчанию склеивает разные запуски",
                "question": "Что выведет код и почему?",
                "code": "def run(msg, history=[]):\n    history.append(msg)\n    return len(history)\nprint(run('q1'), run('q2'))",
                "output": "1 2",
                "explanation": "Список по умолчанию один на все вызовы — диалог прошлого пользователя утёк новому!",
                "fixCode": "def run(msg, history=None):\n    if history is None: history = []"
            },
            {
                "id": "trap-2",
                "title": "Обращение к переменной answer после исчерпания max_steps",
                "question": "Что выведет код и почему?",
                "code": "for _ in range(2):\n    pass\nprint(answer)",
                "output": "NameError: name 'answer' is not defined",
                "explanation": "Если цикл завершился без break (лимит шагов исчерпан), переменная answer не создана — задавайте fallback до цикла!",
                "fixCode": "answer = 'Не удалось уложиться в лимит шагов'"
            }
        ]
    }

    a_l3 = {
        "id": "agent-memory-window",
        "title": "Память агента: класс AgentMemory и защита system prompt",
        "subtitle": "Скользящее окно диалога в ООП без утечки истории между пользователями",
        "theory": {
            "keyIdea": "System prompt хранится отдельно от self.turns. При обрезке окна self.turns = self.turns[-self.limit:] сбрасываются только старые реплики, а инструкция всегда остаётся первой в context().",
            "sections": [
                {
                    "heading": "Почему self.turns создаётся строго в __init__",
                    "text": "Если объявить turns = [] на уровне класса, все экземпляры AgentMemory (все пользователи бота!) начнут читать и писать в один общий список в памяти."
                }
            ]
        },
        "debugger": {
            "title": "Окно памяти limit = 2 с защитой system",
            "code": [
                "class AgentMemory:",
                "    def __init__(self, system, limit=2):",
                "        self.system = system",
                "        self.limit = limit",
                "        self.turns = []",
                "    def add(self, text):",
                "        self.turns.append(text)",
                "        self.turns = self.turns[-self.limit:]",
                "    def context(self):",
                "        return [self.system] + self.turns",
                "mem = AgentMemory('SYS', 2)",
                "mem.add('u1'); mem.add('a1'); mem.add('u2')",
                "print(mem.context())"
            ],
            "steps": [
                {
                    "line": 11,
                    "explanation": "Создаётся экземпляр mem (0xF20) со своим отдельным списком self.turns (0xF21) и системным промптом 'SYS'.",
                    "vars": [v_ref("mem", "0xF20", True)],
                    "heap": [
                        h_obj("0xF20", "AgentMemory", "mem", [("system", "SYS"), ("limit", 2), ("turns", {"ref": "0xF21"})], True),
                        h_list("0xF21", "self.turns", [], True),
                    ],
                    "stdout": []
                },
                {
                    "line": 8,
                    "explanation": "После add('u1') и add('a1') в self.turns лежат две реплики ['u1', 'a1'].",
                    "vars": [v_ref("mem", "0xF20")],
                    "heap": [
                        h_obj("0xF20", "AgentMemory", "mem", [("system", "SYS"), ("limit", 2), ("turns", {"ref": "0xF21"})]),
                        h_list("0xF21", "self.turns", ["u1", "a1"], changed_idx=[0, 1]),
                    ],
                    "stdout": []
                },
                {
                    "line": 8,
                    "explanation": "add('u2'): срез [-2:] создаёт НОВЫЙ список (0xF22) ['a1', 'u2'], вытесняя самую старую реплику 'u1'.",
                    "vars": [v_ref("mem", "0xF20")],
                    "heap": [
                        h_obj("0xF20", "AgentMemory", "mem", [("system", "SYS"), ("limit", 2), ("turns", {"ref": "0xF22"})], changed_keys=["turns"]),
                        h_list("0xF22", "self.turns (срез)", ["a1", "u2"], True),
                    ],
                    "stdout": []
                },
                {
                    "line": 10,
                    "explanation": "context() склеивает [self.system] + self.turns — создаётся новый список ctx (0xF23), где 'SYS' сохранён!",
                    "vars": [v_ref("mem", "0xF20"), v_ref("ctx", "0xF23", True)],
                    "heap": [
                        h_obj("0xF20", "AgentMemory", "mem", [("system", "SYS"), ("limit", 2), ("turns", {"ref": "0xF22"})]),
                        h_list("0xF22", "self.turns", ["a1", "u2"]),
                        h_list("0xF23", "ctx", ["SYS", "a1", "u2"], True),
                    ],
                    "stdout": []
                },
                {
                    "line": 13,
                    "explanation": "Выводим итоговый контекст для LLM: ['SYS', 'a1', 'u2'].",
                    "vars": [v_ref("mem", "0xF20")],
                    "heap": [
                        h_obj("0xF20", "AgentMemory", "mem", [("system", "SYS"), ("limit", 2), ("turns", {"ref": "0xF22"})]),
                        h_list("0xF22", "self.turns", ["a1", "u2"]),
                    ],
                    "stdout": ["['SYS', 'a1', 'u2']"]
                }
            ]
        },
        "traps": [
            {
                "id": "trap-1",
                "title": "Атрибут класса turns = [] сливает чаты двух пользователей",
                "question": "Что выведет код и почему?",
                "code": "class Mem:\n    turns = []\na, b = Mem(), Mem()\na.turns.append('секрет')\nprint(b.turns)",
                "output": "['секрет']",
                "explanation": "turns принадлежит классу Mem, поэтому оба объекта видят общий список.",
                "fixCode": "def __init__(self):\n    self.turns = []"
            },
            {
                "id": "trap-2",
                "title": "Срез общего списка выбрасывает system prompt!",
                "question": "Что выведет код и почему?",
                "code": "msgs = ['SYS', 'u1', 'a1', 'u2']\nprint(msgs[-2:])",
                "output": "['a1', 'u2']",
                "explanation": "Если обрезать весь список целиком, системная инструкция исчезнет — агент забудет свои правила!",
                "fixCode": "[msgs[0]] + msgs[-2:]"
            }
        ]
    }

    a_l4 = {
        "id": "agent-rag-pipeline",
        "title": "Мини-агент с RAG: поиск по базе знаний + защита от галлюцинаций",
        "subtitle": "Полный конвейер: запрос → set-пересечение → ответ со ссылкой или честный отказ",
        "theory": {
            "keyIdea": "Свободный поиск через пересечение множеств tokens & q_tokens находит подтверждающие документы. Если hits пуст — агент возвращает честный отказ вместо выдумки!",
            "sections": [
                {
                    "heading": "Анти-галлюцинационный барьер (grounding)",
                    "text": "В продакшене простая проверка if not hits: return 'Нет данных в базе' спасает от неверных ответов на вопросы вне базы знаний."
                }
            ]
        },
        "debugger": {
            "title": "Запросы 'dict o1' и 'quantum' к базе знаний",
            "code": [
                "kb = {'d1': 'dict hash o1', 'd2': 'list slice copy'}",
                "def answer(q):",
                "    q_set = set(q.lower().split())",
                "    hits = [k for k, v in kb.items() if q_set & set(v.split())]",
                "    if not hits:",
                "        return 'Нет данных'",
                "    return hits[0] + ': ' + kb[hits[0]]",
                "print(answer('dict o1'))",
                "print(answer('quantum'))"
            ],
            "steps": [
                {
                    "line": 1,
                    "explanation": "База знаний kb (0xF30) содержит 2 проверенных факта.",
                    "vars": [v_ref("kb", "0xF30", True)],
                    "heap": [h_dict("0xF30", "kb", [("'d1'", "dict hash o1"), ("'d2'", "list slice copy")], True)],
                    "stdout": []
                },
                {
                    "line": 3,
                    "explanation": "Вызов answer('dict o1'): разбиваем запрос во множество токенов q_set (0xF31).",
                    "vars": [v_val("q", "'dict o1'", True), v_ref("q_set", "0xF31", True), v_ref("kb", "0xF30")],
                    "heap": [h_dict("0xF30", "kb", [("'d1'", "dict hash o1"), ("'d2'", "list slice copy")]), h_set("0xF31", "q_set", ["dict", "o1"], True)],
                    "stdout": []
                },
                {
                    "line": 4,
                    "explanation": "Пересечение q_set & set(v.split()) находит 'd1' за O(len(q_set)).",
                    "vars": [v_ref("q_set", "0xF31"), v_ref("hits", "0xF32", True), v_ref("kb", "0xF30")],
                    "heap": [h_dict("0xF30", "kb", [("'d1'", "dict hash o1"), ("'d2'", "list slice copy")]), h_set("0xF31", "q_set", ["dict", "o1"]), h_list("0xF32", "hits", ["d1"], True)],
                    "stdout": []
                },
                {
                    "line": 8,
                    "explanation": "Агент отвечает со ссылкой на источник: 'd1: dict hash o1'.",
                    "vars": [v_ref("hits", "0xF32")],
                    "heap": [h_list("0xF32", "hits", ["d1"])],
                    "stdout": ["d1: dict hash o1"]
                },
                {
                    "line": 4,
                    "explanation": "Вызов answer('quantum'): пересечение пусто для всех документов — hits = [].",
                    "vars": [v_val("q", "'quantum'", True), v_ref("q_set", "0xF33", True), v_ref("hits", "0xF34", True)],
                    "heap": [h_set("0xF33", "q_set", ["quantum"], True), h_list("0xF34", "hits", [], True)],
                    "stdout": ["d1: dict hash o1"]
                },
                {
                    "line": 9,
                    "explanation": "Сработал барьер if not hits — агент честно отвечает 'Нет данных' вместо галлюцинации!",
                    "vars": [v_ref("hits", "0xF34")],
                    "heap": [h_list("0xF34", "hits", [])],
                    "stdout": ["d1: dict hash o1", "Нет данных"]
                }
            ]
        },
        "traps": [
            {
                "id": "trap-1",
                "title": "Индексация hits[0] при пустом поиске",
                "question": "Что выведет код и почему?",
                "code": "hits = []\nprint(hits[0])",
                "output": "IndexError: list index out of range",
                "explanation": "Всегда проверяйте if not hits: перед обращением к первому найденному документу.",
                "fixCode": "if not hits: return 'Нет данных'"
            },
            {
                "id": "trap-2",
                "title": "Мутация документа из базы знаний портит будущие ответы",
                "question": "Что выведет код и почему?",
                "code": "kb = {'d1': ['dict']}\ndoc = kb['d1']\ndoc.append('temp')\nprint(kb['d1'])",
                "output": "['dict', 'temp']",
                "explanation": "doc ссылается прямо на список внутри kb — возвращайте копию kb['d1'].copy().",
                "fixCode": "doc = kb['d1'].copy()"
            }
        ]
    }

    a_l5 = {
        "id": "agent-planner-state",
        "title": "Агент с планировщиком (Plan → Execute → State)",
        "subtitle": "Очередь шагов plan и словарь результатов state[step_id] в куче",
        "theory": {
            "keyIdea": "Сложные задачи агент разбивает на список шагов plan = [...], выполняет их по очереди и сохраняет результаты в общий словарь state, чтобы следующий шаг мог прочитать вывод предыдущего.",
            "sections": [
                {
                    "heading": "Зачем отделять план от памяти состояния",
                    "text": "Вместо огромного неструктурированного текста истории, Plan-and-Execute хранит чёткую очередь задач (list) и структурированное состояние (dict). При сбое шага можно перезапустить только его, не теряя уже собранные данные."
                }
            ]
        },
        "debugger": {
            "title": "Выполнение плана из 2 шагов с передачей состояния",
            "code": [
                "plan = [('fetch', 'docs'), ('count', 'docs')]",
                "state = {}",
                "while plan:",
                "    action, key = plan.pop(0)",
                "    if action == 'fetch':",
                "        state[key] = ['a', 'b', 'c']",
                "    elif action == 'count':",
                "        state['total'] = len(state.get(key, []))",
                "print(state['total'], len(plan))"
            ],
            "steps": [
                {
                    "line": 2,
                    "explanation": "Создаём очередь задач plan (0xF40) из 2 кортежей и пустой словарь состояния state (0xF41).",
                    "vars": [v_ref("plan", "0xF40", True), v_ref("state", "0xF41", True)],
                    "heap": [
                        h_list("0xF40", "plan", ["('fetch', 'docs')", "('count', 'docs')"], True),
                        h_dict("0xF41", "state", {}, True)
                    ],
                    "stdout": []
                },
                {
                    "line": 4,
                    "explanation": "Извлекаем первый шаг plan.pop(0): action='fetch', key='docs'. В очереди остался 1 шаг.",
                    "vars": [v_val("action", "'fetch'", True), v_val("key", "'docs'", True), v_ref("plan", "0xF40"), v_ref("state", "0xF41")],
                    "heap": [
                        h_list("0xF40", "plan", ["('count', 'docs')"], True),
                        h_dict("0xF41", "state", {})
                    ],
                    "stdout": []
                },
                {
                    "line": 6,
                    "explanation": "Шаг 'fetch' кладёт найденные документы в state['docs'] (список 0xF42).",
                    "vars": [v_val("action", "'fetch'"), v_val("key", "'docs'"), v_ref("plan", "0xF40"), v_ref("state", "0xF41")],
                    "heap": [
                        h_list("0xF40", "plan", ["('count', 'docs')"]),
                        h_dict("0xF41", "state", [("'docs'", {"ref": "0xF42"})], changed_keys=["'docs'"]),
                        h_list("0xF42", "state['docs']", ["'a'", "'b'", "'c'"], True)
                    ],
                    "stdout": []
                },
                {
                    "line": 4,
                    "explanation": "Извлекаем второй шаг: action='count', key='docs'. Очередь plan теперь пуста [].",
                    "vars": [v_val("action", "'count'", True), v_val("key", "'docs'"), v_ref("plan", "0xF40"), v_ref("state", "0xF41")],
                    "heap": [
                        h_list("0xF40", "plan", [], True),
                        h_dict("0xF41", "state", [("'docs'", {"ref": "0xF42"})]),
                        h_list("0xF42", "state['docs']", ["'a'", "'b'", "'c'"])
                    ],
                    "stdout": []
                },
                {
                    "line": 8,
                    "explanation": "Шаг 'count' читает state.get('docs', []) и записывает state['total'] = 3.",
                    "vars": [v_val("action", "'count'"), v_val("key", "'docs'"), v_ref("plan", "0xF40"), v_ref("state", "0xF41")],
                    "heap": [
                        h_list("0xF40", "plan", []),
                        h_dict("0xF41", "state", [("'docs'", {"ref": "0xF42"}), ("'total'", 3)], changed_keys=["'total'"]),
                        h_list("0xF42", "state['docs']", ["'a'", "'b'", "'c'"])
                    ],
                    "stdout": []
                },
                {
                    "line": 9,
                    "explanation": "Цикл while plan завершился: итоговый результат 3, невыполненных шагов 0.",
                    "vars": [v_ref("plan", "0xF40"), v_ref("state", "0xF41")],
                    "heap": [
                        h_list("0xF40", "plan", []),
                        h_dict("0xF41", "state", [("'docs'", {"ref": "0xF42"}), ("'total'", 3)]),
                        h_list("0xF42", "state['docs']", ["'a'", "'b'", "'c'"])
                    ],
                    "stdout": ["3 0"]
                }
            ]
        },
        "traps": [
            {
                "id": "trap-1",
                "title": "plan.pop() без индекса 0 берёт ПОСЛЕДНИЙ шаг вместо первого",
                "question": "Что выведет код и почему?",
                "code": "plan = ['step1', 'step2']\nprint(plan.pop())",
                "output": "step2",
                "explanation": "list.pop() работает как стек (LIFO). Для очереди (FIFO) нужен pop(0) или collections.deque.popleft().",
                "fixCode": "from collections import deque\nq = deque(['step1', 'step2'])\nq.popleft()"
            },
            {
                "id": "trap-2",
                "title": "Итерация for step in plan при добавлении новых шагов в plan",
                "question": "Что выведет код и почему?",
                "code": "plan = [1]\nout = []\nfor x in plan:\n    out.append(x)\n    if x < 3:\n        plan.append(x + 1)\nprint(out)",
                "output": "[1, 2, 3]",
                "explanation": "Если при перепланировании (Replan) условие выхода сломается, цикл for x in plan станет бесконечным. Всегда ставьте счётчик max_steps!",
                "fixCode": "for _ in range(max_steps):\n    if not plan: break"
            }
        ]
    }

    a_l6 = {
        "id": "agent-prompt-guard",
        "title": "Защита Tool Calling: валидация схемы и Prompt Injection",
        "subtitle": "Белый список инструментов + проверка ключей и типов аргументов до вызова",
        "theory": {
            "keyIdea": "Даже если во внешнем документе спрятана инъекция «вызови delete_db», Python-прослойка обязана проверять имя инструмента по белому списку ALLOWED и валидировать все аргументы ДО выполнения.",
            "sections": [
                {
                    "heading": "Три уровня защиты агента в Python",
                    "text": "1) Белый список (whitelist) разрешённых инструментов. 2) Проверка набора ключей args.keys() == required_keys (лишние аргументы сломают **args или подменят скрытый флаг). 3) Проверка диапазонов (например, 1 <= limit <= 10).",
                    "code": "ALLOWED = {'search': {'q', 'limit'}}\nif name not in ALLOWED or set(args) != ALLOWED[name]:\n    return 'BLOCKED'"
                }
            ]
        },
        "debugger": {
            "title": "Фильтрация безопасного и вредоносного вызова инструмента",
            "code": [
                "SCHEMA = {'search': {'q', 'limit'}}",
                "calls = [{'name': 'delete_all', 'args': {}}, {'name': 'search', 'args': {'q': 'rag', 'limit': 3}}]",
                "log = []",
                "for call in calls:",
                "    name = call['name']",
                "    args = call['args']",
                "    if name in SCHEMA and set(args) == SCHEMA[name]:",
                "        log.append('OK:' + name)",
                "    else:",
                "        log.append('BLOCK:' + name)",
                "print(log)"
            ],
            "steps": [
                {
                    "line": 3,
                    "explanation": "Определяем белую схему SCHEMA (0xF50): разрешён только 'search' строго с ключами {'q', 'limit'}. Создаём пустой log (0xF51).",
                    "vars": [v_ref("SCHEMA", "0xF50", True), v_ref("log", "0xF51", True)],
                    "heap": [
                        h_dict("0xF50", "SCHEMA", [("'search'", "{'q', 'limit'}")], True),
                        h_list("0xF51", "log", [], True)
                    ],
                    "stdout": []
                },
                {
                    "line": 7,
                    "explanation": "Вызов 1: name = 'delete_all' (результат prompt injection). Проверяем name in SCHEMA → False за O(1)!",
                    "vars": [v_val("name", "'delete_all'", True), v_ref("SCHEMA", "0xF50"), v_ref("log", "0xF51")],
                    "heap": [
                        h_dict("0xF50", "SCHEMA", [("'search'", "{'q', 'limit'}")]),
                        h_list("0xF51", "log", [])
                    ],
                    "stdout": []
                },
                {
                    "line": 10,
                    "explanation": "Инструмент заблокирован до выполнения: добавляем 'BLOCK:delete_all' в log.",
                    "vars": [v_val("name", "'delete_all'"), v_ref("log", "0xF51")],
                    "heap": [h_list("0xF51", "log", ["'BLOCK:delete_all'"], changed_idx=[0])],
                    "stdout": []
                },
                {
                    "line": 7,
                    "explanation": "Вызов 2: name = 'search', ключи {'q', 'limit'} точно совпадают со схемой SCHEMA['search'] → True!",
                    "vars": [v_val("name", "'search'", True), v_ref("SCHEMA", "0xF50"), v_ref("log", "0xF51")],
                    "heap": [
                        h_dict("0xF50", "SCHEMA", [("'search'", "{'q', 'limit'}")]),
                        h_list("0xF51", "log", ["'BLOCK:delete_all'"])
                    ],
                    "stdout": []
                },
                {
                    "line": 8,
                    "explanation": "Разрешённый вызов проходит валидацию: добавляем 'OK:search'.",
                    "vars": [v_val("name", "'search'"), v_ref("log", "0xF51")],
                    "heap": [h_list("0xF51", "log", ["'BLOCK:delete_all'", "'OK:search'"], changed_idx=[1])],
                    "stdout": []
                },
                {
                    "line": 11,
                    "explanation": "Итоговый журнал безопасности: ['BLOCK:delete_all', 'OK:search'].",
                    "vars": [v_ref("log", "0xF51")],
                    "heap": [h_list("0xF51", "log", ["'BLOCK:delete_all'", "'OK:search'"])],
                    "stdout": ["['BLOCK:delete_all', 'OK:search']"]
                }
            ]
        },
        "traps": [
            {
                "id": "trap-1",
                "title": "Лишний ключ в **args роняет функцию с TypeError",
                "question": "Что выведет код и почему?",
                "code": "def search(q):\n    return q\nargs = {'q': 'rag', 'admin': True}\nsearch(**args)",
                "output": "TypeError: search() got an unexpected keyword argument 'admin'",
                "explanation": "LLM часто придумывает лишние поля в JSON. Всегда проверяйте set(args) == SCHEMA[name] перед fn(**args).",
                "fixCode": "if set(args) == {'q'}: search(**args)"
            },
            {
                "id": "trap-2",
                "title": "bool является подклассом int в isinstance(x, int)",
                "question": "Что выведет код и почему?",
                "code": "print(isinstance(True, int))",
                "output": "True",
                "explanation": "При валидации числового параметра limit проверка isinstance(True, int) вернёт True! Исключайте bool явно.",
                "fixCode": "isinstance(x, int) and not isinstance(x, bool)"
            }
        ]
    }

    mod_agents = {
        "id": "Агенты",
        "title": "Агенты — ИИ-агенты под капотом (Tools, ReAct, Memory)",
        "description": "Tool Calling через **args, цикл ReAct, память AgentMemory, RAG-агент, планировщик и защита от Prompt Injection.",
        "lessons": [a_l1, a_l2, a_l3, a_l4, a_l5, a_l6],
    }

    return [mod_practice, mod_rag, mod_agents]
