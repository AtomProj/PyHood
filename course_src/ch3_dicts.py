from common import h_dict, h_list, v_idx, v_ref, v_val


def get_modules():
    # =========================================================
    # MODULE 10.2 — Словари (dict): устройство и ссылки
    # =========================================================
    m102_l1 = {
        "id": "10.2-dict-internals",
        "title": "Хеш-таблица dict в Python 3.7+: O(1) и порядок вставки",
        "subtitle": "Компактная таблица индексов + массив записей и хешируемые ключи",
        "theory": {
            "keyIdea": "Начиная с Python 3.7, dict гарантированно хранит порядок вставки ключей и при этом даёт доступ по ключу за O(1) благодаря раздельной хеш-таблице индексов.",
            "sections": [
                {
                    "heading": "Почему ключом может быть tuple, но не list",
                    "text": "Чтобы найти значение по ключу за O(1), Python вычисляет hash(key). Если бы ключ мог измениться после вставки (как list), его значение потерялось бы в недрах таблицы."
                },
                {
                    "heading": "Порядок при перезаписи существующего ключа",
                    "text": "Перезапись d['host'] = 'prod' меняет только ссылку на значение в существующей записи — позиция ключа 'host' в словаре остаётся прежней!"
                }
            ]
        },
        "debugger": {
            "title": "Порядок вставки и обновление ключа",
            "code": [
                "cfg = {'host': 'localhost', 'port': 8000}",
                "cfg['debug'] = True",
                "cfg['port'] = 443",
                "print(list(cfg.keys()))",
                "print(cfg['port'])"
            ],
            "steps": [
                {
                    "line": 1,
                    "explanation": "Создаётся компактный словарь cfg (0xA00) с порядком ключей ['host', 'port'].",
                    "vars": [v_ref("cfg", "0xA00", True)],
                    "heap": [h_dict("0xA00", "cfg", [(" 'host'".strip(), "localhost"), ("'port'", 8000)], True)],
                    "stdout": []
                },
                {
                    "line": 2,
                    "explanation": "Новый ключ 'debug' дописывается строго в конец таблицы записей.",
                    "vars": [v_ref("cfg", "0xA00")],
                    "heap": [h_dict("0xA00", "cfg", [("'host'", "localhost"), ("'port'", 8000), ("'debug'", True)], changed_keys=["'debug'"])],
                    "stdout": []
                },
                {
                    "line": 3,
                    "explanation": "Обновляем существующий ключ 'port' → 443. Его позиция (второе место) НЕ меняется!",
                    "vars": [v_ref("cfg", "0xA00")],
                    "heap": [h_dict("0xA00", "cfg", [("'host'", "localhost"), ("'port'", 443), ("'debug'", True)], changed_keys=["'port'"])],
                    "stdout": []
                },
                {
                    "line": 5,
                    "explanation": "Печатаем список ключей и порт: ['host', 'port', 'debug'] и 443.",
                    "vars": [v_ref("cfg", "0xA00")],
                    "heap": [h_dict("0xA00", "cfg", [("'host'", "localhost"), ("'port'", 443), ("'debug'", True)])],
                    "stdout": ["['host', 'port', 'debug']", "443"]
                }
            ]
        },
        "traps": [
            {
                "id": "trap-1",
                "title": "list в роли ключа вызывает TypeError",
                "question": "Что выведет код и почему?",
                "code": "d = {[1, 2]: 'point'}",
                "output": "TypeError: unhashable type: 'list'",
                "explanation": "Список изменяем и не поддерживает hash(). Для координат в роли ключа используйте кортеж (1, 2).",
                "fixCode": "d = {(1, 2): 'point'}"
            },
            {
                "id": "trap-2",
                "title": "Ключи 1 и True перезаписывают друг друга",
                "question": "Что выведет код и почему?",
                "code": "d = {1: 'one', True: 'yes'}\nprint(len(d), d[1])",
                "output": "1 yes",
                "explanation": "1 == True и hash(1) == hash(True), поэтому второй ключ просто перезаписал значение первого, оставив сам ключ 1!",
                "fixCode": "# Не смешивайте int и bool в одном словаре"
            }
        ]
    }

    m102_l2 = {
        "id": "10.2-dict-refs-copy",
        "title": "Алиасинг в dict.fromkeys(keys, []): один список на всех!",
        "subtitle": "Та же ловушка ссылок, что и в [[0]*3]*3, но в словаре",
        "theory": {
            "keyIdea": "Второй аргумент dict.fromkeys(keys, []) вычисляется ОДИН раз: все ключи получают ссылку на один и тот же список в куче! Правильная замена — генератор словаря {k: [] for k in keys}.",
            "sections": [
                {
                    "heading": "Безопасно для 0, опасно для []",
                    "text": "dict.fromkeys(['a', 'b'], 0) абсолютно безопасно, так как 0 неизменяемо. Но dict.fromkeys(['a', 'b'], []) — классический баг на продакшене: добавив заказ пользователю 'a', вы добавите его и пользователю 'b'."
                }
            ]
        },
        "debugger": {
            "title": "Ловушка dict.fromkeys(keys, [])",
            "code": [
                "groups = dict.fromkeys(['a', 'b', 'c'], [])",
                "groups['a'].append(10)",
                "print(groups['b'])",
                "print(groups)"
            ],
            "steps": [
                {
                    "line": 1,
                    "explanation": "Аргумент [] создаёт ОДИН пустой список по адресу 0xA11. Все три ключа 'a', 'b', 'c' в словаре 0xA10 получают ссылку на 0xA11!",
                    "vars": [v_ref("groups", "0xA10", True)],
                    "heap": [
                        h_dict("0xA10", "groups", [("'a'", {"ref": "0xA11"}), ("'b'", {"ref": "0xA11"}), ("'c'", {"ref": "0xA11"})], True),
                        h_list("0xA11", "общий []!", [], True),
                    ],
                    "stdout": []
                },
                {
                    "line": 2,
                    "explanation": "groups['a'].append(10) мутирует общий список 0xA11! Предупреждение о ссылках показывает алиасинг: все 3 ключа сразу видят [10]!",
                    "vars": [v_ref("groups", "0xA10")],
                    "heap": [
                        h_dict("0xA10", "groups", [("'a'", {"ref": "0xA11"}), ("'b'", {"ref": "0xA11"}), ("'c'", {"ref": "0xA11"})], changed_keys=["'a'"]),
                        h_list("0xA11", "общий []!", [10], changed_idx=[0]),
                    ],
                    "stdout": []
                },
                {
                    "line": 4,
                    "explanation": "groups['b'] тоже содержит [10], и весь словарь испорчен — нужно использовать {k: [] for k in ['a', 'b', 'c']}.",
                    "vars": [v_ref("groups", "0xA10")],
                    "heap": [
                        h_dict("0xA10", "groups", [("'a'", {"ref": "0xA11"}), ("'b'", {"ref": "0xA11"}), ("'c'", {"ref": "0xA11"})]),
                        h_list("0xA11", "общий []!", [10]),
                    ],
                    "stdout": ["[10]", "{'a': [10], 'b': [10], 'c': [10]}"]
                }
            ]
        },
        "traps": [
            {
                "id": "trap-1",
                "title": "Как исправить fromkeys для списков",
                "question": "Что выведет код и почему?",
                "code": "g = {k: [] for k in ['a', 'b']}\ng['a'].append(1)\nprint(g)",
                "output": "{'a': [1], 'b': []}",
                "explanation": "В генераторе словаря выражение [] вычисляется заново для каждого ключа, создавая независимые адреса в памяти.",
                "fixCode": "g = {k: [] for k in keys}"
            },
            {
                "id": "trap-2",
                "title": "Поверхностная копия dict.copy() с вложенным списком",
                "question": "Что выведет код и почему?",
                "code": "a = {'nums': [1]}\nb = a.copy()\nb['nums'].append(2)\nprint(a['nums'])",
                "output": "[1, 2]",
                "explanation": "a.copy() создаёт новый внешний словарь, но копирует ссылку на внутренний список [1].",
                "fixCode": "import copy\nb = copy.deepcopy(a)"
            }
        ]
    }

    m102_l3 = {
        "id": "10.2-dict-views",
        "title": "Живые представления .keys(), .values(), .items()",
        "subtitle": "Экономия памяти O(1) и ошибка изменения словаря во время цикла",
        "theory": {
            "keyIdea": "Методы .keys(), .values(), .items() не копируют словарь в список — они возвращают динамическое окно (view) за O(1) памяти, которое мгновенно отражает все изменения словаря.",
            "sections": [
                {
                    "heading": "Почему нельзя удалять ключи прямо в for k in d:",
                    "text": "В цикле по живому представлению dict следит за своим размером. Если удалить или добавить ключ во время обхода, Python выбросит RuntimeError: dictionary changed size during iteration. Решение — обойти копию ключей list(d) или собрать новый словарь генератором."
                }
            ]
        },
        "debugger": {
            "title": "Динамический dict_keys",
            "code": [
                "d = {'a': 1, 'b': 2}",
                "keys = d.keys()",
                "d['c'] = 3",
                "print('c' in keys, list(keys))"
            ],
            "steps": [
                {
                    "line": 1,
                    "explanation": "Создаётся словарь d (0xA20) с ключами 'a' и 'b'.",
                    "vars": [v_ref("d", "0xA20", True)],
                    "heap": [h_dict("0xA20", "d", [("'a'", 1), ("'b'", 2)], True)],
                    "stdout": []
                },
                {
                    "line": 2,
                    "explanation": "d.keys() НЕ копирует список — keys это живое окно-ссылка на сам словарь 0xA20 (O(1) памяти).",
                    "vars": [v_ref("d", "0xA20"), v_ref("keys", "0xA20", True)],
                    "heap": [h_dict("0xA20", "d (и view keys)", [("'a'", 1), ("'b'", 2)])],
                    "stdout": []
                },
                {
                    "line": 3,
                    "explanation": "Мы добавляем 'c': 3 в d — и представление keys автоматически видит новый ключ!",
                    "vars": [v_ref("d", "0xA20"), v_ref("keys", "0xA20")],
                    "heap": [h_dict("0xA20", "d (и view keys)", [("'a'", 1), ("'b'", 2), ("'c'", 3)], changed_keys=["'c'"])],
                    "stdout": []
                },
                {
                    "line": 4,
                    "explanation": "Проверка 'c' in keys даёт True (и тоже за O(1)!), list(keys) возвращает ['a', 'b', 'c'].",
                    "vars": [v_ref("d", "0xA20"), v_ref("keys", "0xA20")],
                    "heap": [h_dict("0xA20", "d", [("'a'", 1), ("'b'", 2), ("'c'", 3)])],
                    "stdout": ["True ['a', 'b', 'c']"]
                }
            ]
        },
        "traps": [
            {
                "id": "trap-1",
                "title": "Удаление ключей прямо в цикле по словарю",
                "question": "Что выведет код и почему?",
                "code": "d = {'a': 1, 'b': 2}\nfor k in d:\n    if d[k] == 1:\n        del d[k]",
                "output": "RuntimeError: dictionary changed size during iteration",
                "explanation": "Менять размер словаря, итерируясь по живому представлению его ключей, запрещено.",
                "fixCode": "for k in list(d):\n    if d[k] == 1:\n        del d[k]"
            },
            {
                "id": "trap-2",
                "title": "d.keys()[0] не поддерживается",
                "question": "Что выведет код и почему?",
                "code": "d = {'a': 1}\nprint(d.keys()[0])",
                "output": "TypeError: 'dict_keys' object is not subscriptable",
                "explanation": "dict_keys — не список, а view-объект. Для первого ключа используйте next(iter(d)) за O(1) без копирования всего списка!",
                "fixCode": "print(next(iter(d)))"
            }
        ]
    }

    m102_l4 = {
        "id": "10.2-dict-two-sum-index",
        "title": "Задача Two Sum и хеш-индекс: поиск пары за O(N) вместо O(N²)",
        "subtitle": "Запоминаем встреченные числа в словаре, чтобы находить пару за один проход",
        "theory": {
            "keyIdea": "Словарь seen = {значение: индекс} превращает поиск дополнения need = target - x из линейного цикла O(N) в мгновенную проверку need in seen за O(1).",
            "sections": [
                {
                    "heading": "Зачем хранить уже пройденные числа, а не весь список сразу",
                    "text": "Если наполнить словарь заранее, легко случайно сопоставить элемент сам с собой (например, 3 + 3 = 6 по индексу 0) или потерять первый индекс при дубликатах. Проверка ДО вставки seen[x] = i гарантирует два разных индекса.",
                    "code": "seen = {}\nfor i, x in enumerate(nums):\n    if target - x in seen:\n        print(seen[target - x], i)\n        break\n    seen[x] = i"
                },
                {
                    "heading": "Где это применяется на практике",
                    "text": "Тот же шаблон хеш-индекса используется для быстрого джойна двух таблиц, поиска дубликатов транзакций, сверки ID пользователей и кэширования вычислений."
                }
            ]
        },
        "debugger": {
            "title": "Поиск пары с суммой target = 9 за O(N)",
            "code": [
                "nums = [2, 7, 11, 15]",
                "target = 9",
                "seen = {}",
                "for i, x in enumerate(nums):",
                "    need = target - x",
                "    if need in seen:",
                "        print(seen[need], i)",
                "        break",
                "    seen[x] = i"
            ],
            "steps": [
                {
                    "line": 3,
                    "explanation": "Создаём входной список nums (0xA51), цель target = 9 и пустой хеш-индекс seen (0xA50).",
                    "vars": [v_ref("nums", "0xA51"), v_val("target", 9, True), v_ref("seen", "0xA50", True)],
                    "heap": [h_list("0xA51", "nums", [2, 7, 11, 15]), h_dict("0xA50", "seen", {}, True)],
                    "stdout": []
                },
                {
                    "line": 5,
                    "explanation": "Итерация i = 0, x = 2: вычисляем дополнение need = 9 - 2 = 7.",
                    "vars": [v_idx("i", 0, True), v_val("x", 2, True), v_val("need", 7, True), v_ref("seen", "0xA50")],
                    "heap": [h_list("0xA51", "nums", [2, 7, 11, 15], active_idx=0), h_dict("0xA50", "seen", {})],
                    "stdout": []
                },
                {
                    "line": 9,
                    "explanation": "Ключа 7 в seen ещё нет. Сохраняем пару 2 → 0 в хеш-таблице seen.",
                    "vars": [v_idx("i", 0), v_val("x", 2), v_val("need", 7), v_ref("seen", "0xA50")],
                    "heap": [h_list("0xA51", "nums", [2, 7, 11, 15], active_idx=0), h_dict("0xA50", "seen", [("2", 0)], changed_keys=["2"])],
                    "stdout": []
                },
                {
                    "line": 5,
                    "explanation": "Итерация i = 1, x = 7: вычисляем дополнение need = 9 - 7 = 2.",
                    "vars": [v_idx("i", 1, True), v_val("x", 7, True), v_val("need", 2, True), v_ref("seen", "0xA50")],
                    "heap": [h_list("0xA51", "nums", [2, 7, 11, 15], active_idx=1), h_dict("0xA50", "seen", [("2", 0)])],
                    "stdout": []
                },
                {
                    "line": 7,
                    "explanation": "Условие need in seen истинно за O(1)! Печатаем найденную пару индексов 0 и 1.",
                    "vars": [v_idx("i", 1), v_val("x", 7), v_val("need", 2), v_ref("seen", "0xA50")],
                    "heap": [h_list("0xA51", "nums", [2, 7, 11, 15], active_idx=1), h_dict("0xA50", "seen", [("2", 0)])],
                    "stdout": ["0 1"]
                },
                {
                    "line": 8,
                    "explanation": "break завершает цикл сразу — элементы 11 и 15 даже не проверялись!",
                    "vars": [v_idx("i", 1), v_val("x", 7), v_val("need", 2), v_ref("seen", "0xA50")],
                    "heap": [h_dict("0xA50", "seen", [("2", 0)])],
                    "stdout": ["0 1"]
                }
            ]
        },
        "traps": [
            {
                "id": "trap-1",
                "title": "Предзаполнение словаря позволяет числу сложиться с самим собой",
                "question": "Что выведет код и почему?",
                "code": "nums = [3, 2]\ntarget = 6\npos = {x: i for i, x in enumerate(nums)}\nfor i, x in enumerate(nums):\n    if target - x in pos:\n        print(i, pos[target - x])\n        break",
                "output": "0 0",
                "explanation": "Без проверки pos[target - x] != i число 3 по индексу 0 находит само себя. В однопроходном варианте (проверка до вставки) этой ошибки не бывает.",
                "fixCode": "if need in pos and pos[need] != i:\n    print(i, pos[need])"
            },
            {
                "id": "trap-2",
                "title": "Дубликаты перезаписывают первый индекс в словаре",
                "question": "Что выведет код и почему?",
                "code": "nums = [3, 3]\npos = {x: i for i, x in enumerate(nums)}\nprint(pos)",
                "output": "{3: 1}",
                "explanation": "Ключ 3 уникален, поэтому второй элемент с индексом 1 перезаписывает индекс 0.",
                "fixCode": "# При поиске пары проверяйте seen ДО записи seen[x] = i"
            }
        ]
    }

    mod_102 = {
        "id": "10.2",
        "title": "Модуль 10.2 — Словари (dict): устройство и ссылки",
        "description": "Порядок вставки Python 3.7+, алиасинг dict.fromkeys(), живые view и хеш-индекс Two Sum.",
        "lessons": [m102_l1, m102_l2, m102_l3, m102_l4],
    }

    # =========================================================
    # MODULE 10.3 — Методы словарей
    # =========================================================
    m103_l1 = {
        "id": "10.3-dict-get-freq",
        "title": "Подсчёт частот через d.get(k, 0) + 1",
        "subtitle": "Анализ HTTP-кодов/слов за один проход O(N) без KeyError",
        "theory": {
            "keyIdea": "Метод d.get(k, 0) безопасно возвращает 0, если ключа ещё нет, позволяя считать частоты за O(N) одной строкой d[k] = d.get(k, 0) + 1.",
            "sections": [
                {
                    "heading": "Оптимально vs list.count()",
                    "text": "Наивный {x: items.count(x) for x in items} работает за O(N²), потому что count() каждый раз перечитывает весь список! Проход с d.get(k, 0) + 1 (или collections.Counter) всегда работает за линейное время O(N)."
                }
            ]
        },
        "debugger": {
            "title": "Статистика HTTP-кодов ответа",
            "code": [
                "codes = [200, 404, 200, 500, 200]",
                "freq = {}",
                "for code in codes:",
                "    freq[code] = freq.get(code, 0) + 1",
                "print(freq)"
            ],
            "steps": [
                {
                    "line": 2,
                    "explanation": "Пустой словарь частот freq (0xA30) и журнал кодов codes (0xA31).",
                    "vars": [v_ref("codes", "0xA31"), v_ref("freq", "0xA30", True)],
                    "heap": [h_list("0xA31", "codes", [200, 404, 200, 500, 200]), h_dict("0xA30", "freq", {}, True)],
                    "stdout": []
                },
                {
                    "line": 4,
                    "explanation": "code = 200: ключа ещё нет → get возвращает 0, записываем 0 + 1 = 1.",
                    "vars": [v_val("code", 200, True), v_ref("freq", "0xA30")],
                    "heap": [h_dict("0xA30", "freq", [("200", 1)], changed_keys=["200"])],
                    "stdout": []
                },
                {
                    "line": 4,
                    "explanation": "code = 404: записываем 404 → 1.",
                    "vars": [v_val("code", 404, True), v_ref("freq", "0xA30")],
                    "heap": [h_dict("0xA30", "freq", [("200", 1), ("404", 1)], changed_keys=["404"])],
                    "stdout": []
                },
                {
                    "line": 4,
                    "explanation": "code = 200: ключ найден → get возвращает 1, обновляем на 2.",
                    "vars": [v_val("code", 200, True), v_ref("freq", "0xA30")],
                    "heap": [h_dict("0xA30", "freq", [("200", 2), ("404", 1)], changed_keys=["200"])],
                    "stdout": []
                },
                {
                    "line": 4,
                    "explanation": "code = 500 → 1, затем последний code = 200 → 3.",
                    "vars": [v_val("code", 200), v_ref("freq", "0xA30")],
                    "heap": [h_dict("0xA30", "freq", [("200", 3), ("404", 1), ("500", 1)], changed_keys=["200", "500"])],
                    "stdout": []
                },
                {
                    "line": 5,
                    "explanation": "Готовая сводка за один проход O(N): {200: 3, 404: 1, 500: 1}.",
                    "vars": [v_ref("freq", "0xA30")],
                    "heap": [h_dict("0xA30", "freq", [("200", 3), ("404", 1), ("500", 1)])],
                    "stdout": ["{200: 3, 404: 1, 500: 1}"]
                }
            ]
        },
        "traps": [
            {
                "id": "trap-1",
                "title": "d.get(k) возвращает None по умолчанию, не 0!",
                "question": "Что выведет код и почему?",
                "code": "d = {}\nd['a'] = d.get('a') + 1",
                "output": "TypeError: unsupported operand type(s) for +: 'NoneType' and 'int'",
                "explanation": "Без второго аргумента 0 метод get() возвращает None, а None + 1 вызывает TypeError.",
                "fixCode": "d['a'] = d.get('a', 0) + 1"
            },
            {
                "id": "trap-2",
                "title": "d.get(k, default) НЕ добавляет ключ в словарь",
                "question": "Что выведет код и почему?",
                "code": "d = {}\nx = d.get('a', 0)\nprint(d)",
                "output": "{}",
                "explanation": "get() только читает! Если нужно одновременно вставить ключ при отсутствии, используйте setdefault().",
                "fixCode": "x = d.setdefault('a', 0)"
            }
        ]
    }

    m103_l2 = {
        "id": "10.3-dict-setdefault",
        "title": "Группировка через setdefault(k, []).append(v)",
        "subtitle": "Заказы по городам с отдельными списками в куче",
        "theory": {
            "keyIdea": "setdefault(city, []) проверяет ключ: если его нет — вставляет пустой список и возвращает ссылку на него; если есть — возвращает существующую ссылку. Дальше .append(item) мутирует нужную группу!",
            "sections": [
                {
                    "heading": "Замечание о производительности",
                    "text": "Когда ключ уже есть, выражение [] в аргументе setdefault(k, []) всё равно вычисляется и сразу выбрасывается. Для горячих циклов ещё быстрее collections.defaultdict(list) — он создаёт список лениво, только когда ключа нет!"
                }
            ]
        },
        "debugger": {
            "title": "Группировка заказов по городам",
            "code": [
                "orders = [('Мск', 10), ('Спб', 20), ('Мск', 30)]",
                "by_city = {}",
                "for city, amount in orders:",
                "    by_city.setdefault(city, []).append(amount)",
                "print(by_city)"
            ],
            "steps": [
                {
                    "line": 2,
                    "explanation": "Пустой словарь группировки by_city (0xA35).",
                    "vars": [v_ref("by_city", "0xA35", True)],
                    "heap": [h_dict("0xA35", "by_city", {}, True)],
                    "stdout": []
                },
                {
                    "line": 4,
                    "explanation": "('Мск', 10): ключа 'Мск' нет → создаётся список 0xA36 и в него добавляется 10.",
                    "vars": [v_val("city", '"Мск"', True), v_val("amount", 10, True), v_ref("by_city", "0xA35")],
                    "heap": [h_dict("0xA35", "by_city", [("'Мск'", {"ref": "0xA36"})], changed_keys=["'Мск'"]), h_list("0xA36", "Мск", [10], True)],
                    "stdout": []
                },
                {
                    "line": 4,
                    "explanation": "('Спб', 20): новый ключ → новый независимый список 0xA37 с элементом 20.",
                    "vars": [v_val("city", '"Спб"', True), v_val("amount", 20, True), v_ref("by_city", "0xA35")],
                    "heap": [h_dict("0xA35", "by_city", [("'Мск'", {"ref": "0xA36"}), ("'Спб'", {"ref": "0xA37"})], changed_keys=["'Спб'"]), h_list("0xA36", "Мск", [10]), h_list("0xA37", "Спб", [20], True)],
                    "stdout": []
                },
                {
                    "line": 4,
                    "explanation": "('Мск', 30): ключ уже есть → setdefault возвращает существующую ссылку 0xA36, и 30 добавляется туда!",
                    "vars": [v_val("city", '"Мск"', True), v_val("amount", 30, True), v_ref("by_city", "0xA35")],
                    "heap": [h_dict("0xA35", "by_city", [("'Мск'", {"ref": "0xA36"}), ("'Спб'", {"ref": "0xA37"})]), h_list("0xA36", "Мск", [10, 30], changed_idx=[1]), h_list("0xA37", "Спб", [20])],
                    "stdout": []
                },
                {
                    "line": 5,
                    "explanation": "Два независимых списка сгруппированы по ключам: {'Мск': [10, 30], 'Спб': [20]}.",
                    "vars": [v_ref("by_city", "0xA35")],
                    "heap": [h_dict("0xA35", "by_city", [("'Мск'", {"ref": "0xA36"}), ("'Спб'", {"ref": "0xA37"})]), h_list("0xA36", "Мск", [10, 30]), h_list("0xA37", "Спб", [20])],
                    "stdout": ["{'Мск': [10, 30], 'Спб': [20]}"]
                }
            ]
        },
        "traps": [
            {
                "id": "trap-1",
                "title": "Присваивание результата append() затирает список!",
                "question": "Что выведет код и почему?",
                "code": "d = {}\nd['k'] = d.setdefault('k', []).append(1)\nprint(d)",
                "output": "{'k': None}",
                "explanation": "append() возвращает None, и это None перезаписывает только что созданный список в d['k'].",
                "fixCode": "d.setdefault('k', []).append(1)"
            },
            {
                "id": "trap-2",
                "title": "setdefault() не перезаписывает уже существующее значение None",
                "question": "Что выведет код и почему?",
                "code": "d = {'k': None}\nprint(d.setdefault('k', 'fallback'))",
                "output": "None",
                "explanation": "Ключ 'k' уже присутствует в словаре, поэтому setdefault() возвращает текущее значение None и не трогает словарь.",
                "fixCode": "# Если нужно заменить и None: if d.get('k') is None: d['k'] = 'fallback'"
            }
        ]
    }

    m103_l3 = {
        "id": "10.3-dict-merge-pop",
        "title": "Слияние конфигов: base | override vs .update() и .pop()",
        "subtitle": "Неразрушающее объединение Python 3.9+ и безопасное извлечение",
        "theory": {
            "keyIdea": "Оператор base | override создаёт новый словарь, не портя исходный шаблон base, тогда как base.update(override) мутирует base прямо на месте. При конфликте ключей побеждает правый словарь.",
            "sections": [
                {
                    "heading": "Безопасный pop(k, default)",
                    "text": "Второй аргумент в d.pop('timeout', 30) спасает от KeyError, если ключа нет — удобно при разборе настроек."
                }
            ]
        },
        "debugger": {
            "title": "Объединение дефолтного и пользовательского конфигов",
            "code": [
                "base = {'theme': 'dark', 'timeout': 30}",
                "user = {'timeout': 5}",
                "merged = base | user",
                "old_timeout = merged.pop('timeout', 0)",
                "print(base['timeout'], merged, old_timeout)"
            ],
            "steps": [
                {
                    "line": 2,
                    "explanation": "Шаблон base (0xA3A) и правки user (0xA3B).",
                    "vars": [v_ref("base", "0xA3A", True), v_ref("user", "0xA3B", True)],
                    "heap": [h_dict("0xA3A", "base", [("'theme'", "dark"), ("'timeout'", 30)], True), h_dict("0xA3B", "user", [("'timeout'", 5)], True)],
                    "stdout": []
                },
                {
                    "line": 3,
                    "explanation": "base | user создаёт НОВЫЙ словарь merged (0xA3C), где 'timeout' взят из user (5). Сам base остался с 30!",
                    "vars": [v_ref("base", "0xA3A"), v_ref("user", "0xA3B"), v_ref("merged", "0xA3C", True)],
                    "heap": [h_dict("0xA3A", "base (не тронут)", [("'theme'", "dark"), ("'timeout'", 30)]), h_dict("0xA3B", "user", [("'timeout'", 5)]), h_dict("0xA3C", "merged", [("'theme'", "dark"), ("'timeout'", 5)], True)],
                    "stdout": []
                },
                {
                    "line": 4,
                    "explanation": "merged.pop('timeout', 0) удаляет ключ из merged и возвращает его значение 5 в old_timeout.",
                    "vars": [v_ref("base", "0xA3A"), v_ref("merged", "0xA3C"), v_val("old_timeout", 5, True)],
                    "heap": [h_dict("0xA3A", "base", [("'theme'", "dark"), ("'timeout'", 30)]), h_dict("0xA3C", "merged", [("'theme'", "dark")], True)],
                    "stdout": []
                },
                {
                    "line": 5,
                    "explanation": "Выводим: base['timeout']=30, merged={'theme': 'dark'}, old_timeout=5.",
                    "vars": [v_ref("base", "0xA3A"), v_ref("merged", "0xA3C"), v_val("old_timeout", 5)],
                    "heap": [h_dict("0xA3A", "base", [("'theme'", "dark"), ("'timeout'", 30)]), h_dict("0xA3C", "merged", [("'theme'", "dark")])],
                    "stdout": ["30 {'theme': 'dark'} 5"]
                }
            ]
        },
        "traps": [
            {
                "id": "trap-1",
                "title": "d.update(...) возвращает None",
                "question": "Что выведет код и почему?",
                "code": "a = {'x': 1}\nres = a.update({'y': 2})\nprint(res)",
                "output": "None",
                "explanation": "update() мутирует словарь на месте и возвращает None.",
                "fixCode": "res = a | {'y': 2}  # новый словарь"
            },
            {
                "id": "trap-2",
                "title": "pop() без значения по умолчанию падает с KeyError",
                "question": "Что выведет код и почему?",
                "code": "d = {'a': 1}\nd.pop('missing')",
                "output": "KeyError: 'missing'",
                "explanation": "При отсутствии ключа pop() выбрасывает KeyError, если не передан второй аргумент default.",
                "fixCode": "d.pop('missing', None)"
            }
        ]
    }

    m103_l4 = {
        "id": "10.3-dict-counter-anagrams",
        "title": "Группировка анаграмм по каноническому ключу",
        "subtitle": "Сортируем буквы в строку-сигнатуру и раскладываем слова по независимым спискам",
        "theory": {
            "keyIdea": "Анаграммы дают одинаковую строку ''.join(sorted(w)). Она неизменяема (str), значит подходит как ключ dict для группировки через setdefault(sig, []).append(w).",
            "sections": [
                {
                    "heading": "Почему нельзя использовать sorted(w) напрямую",
                    "text": "sorted(w) возвращает list, а списки нехешируемы — Python бросит TypeError: unhashable type: 'list'. Нужно превратить результат в str (''.join(sorted(w))) или в tuple(sorted(w)).",
                    "code": "sig = ''.join(sorted(w))  # str — хешируемо\ngroups.setdefault(sig, []).append(w)"
                },
                {
                    "heading": "Нормализация регистра и сложность",
                    "text": "В реальных задачах (дедупликация запросов, группировка тегов) слова сначала приводят к нижнему регистру w.lower(), иначе 'Кот' и 'ток' попадут в разные корзины. Поиск по ключу sig работает за O(1), а сортировка короткого слова длины k — за O(k log k)."
                }
            ]
        },
        "debugger": {
            "title": "Группировка анаграмм через setdefault",
            "code": [
                "words = ['кот', 'ток', 'сон', 'нос', 'кто']",
                "groups = {}",
                "for w in words:",
                "    sig = ''.join(sorted(w))",
                "    groups.setdefault(sig, []).append(w)",
                "print(groups)"
            ],
            "steps": [
                {
                    "line": 2,
                    "explanation": "Создаём список words (0xA63) и пустой словарь groups (0xA60).",
                    "vars": [v_ref("words", "0xA63"), v_ref("groups", "0xA60", True)],
                    "heap": [
                        h_list("0xA63", "words", ["'кот'", "'ток'", "'сон'", "'нос'", "'кто'"]),
                        h_dict("0xA60", "groups", {}, True)
                    ],
                    "stdout": []
                },
                {
                    "line": 4,
                    "explanation": "w = 'кот': сортировка букв даёт каноническую сигнатуру sig = 'кот'.",
                    "vars": [v_val("w", "'кот'", True), v_val("sig", "'кот'", True), v_ref("groups", "0xA60")],
                    "heap": [
                        h_list("0xA63", "words", ["'кот'", "'ток'", "'сон'", "'нос'", "'кто'"], active_idx=0),
                        h_dict("0xA60", "groups", {})
                    ],
                    "stdout": []
                },
                {
                    "line": 5,
                    "explanation": "Ключа 'кот' нет: setdefault создаёт новый список 0xA61 и добавляет 'кот'.",
                    "vars": [v_val("w", "'кот'"), v_val("sig", "'кот'"), v_ref("groups", "0xA60")],
                    "heap": [
                        h_dict("0xA60", "groups", [("'кот'", {"ref": "0xA61"})], changed_keys=["'кот'"]),
                        h_list("0xA61", "groups['кот']", ["'кот'"], True, changed_idx=[0])
                    ],
                    "stdout": []
                },
                {
                    "line": 5,
                    "explanation": "w = 'ток' → sig = 'кот'. Ключ уже есть, поэтому append мутирует существующий список 0xA61.",
                    "vars": [v_val("w", "'ток'", True), v_val("sig", "'кот'"), v_ref("groups", "0xA60")],
                    "heap": [
                        h_dict("0xA60", "groups", [("'кот'", {"ref": "0xA61"})]),
                        h_list("0xA61", "groups['кот']", ["'кот'", "'ток'"], changed_idx=[1])
                    ],
                    "stdout": []
                },
                {
                    "line": 4,
                    "explanation": "w = 'сон': сортировка букв даёт новую сигнатуру sig = 'нос'.",
                    "vars": [v_val("w", "'сон'", True), v_val("sig", "'нос'", True), v_ref("groups", "0xA60")],
                    "heap": [
                        h_list("0xA63", "words", ["'кот'", "'ток'", "'сон'", "'нос'", "'кто'"], active_idx=2),
                        h_dict("0xA60", "groups", [("'кот'", {"ref": "0xA61"})]),
                        h_list("0xA61", "groups['кот']", ["'кот'", "'ток'"])
                    ],
                    "stdout": []
                },
                {
                    "line": 5,
                    "explanation": "Ключа 'нос' нет: создаётся отдельный список 0xA62 с элементом 'сон'.",
                    "vars": [v_val("w", "'сон'"), v_val("sig", "'нос'"), v_ref("groups", "0xA60")],
                    "heap": [
                        h_dict("0xA60", "groups", [("'кот'", {"ref": "0xA61"}), ("'нос'", {"ref": "0xA62"})], changed_keys=["'нос'"]),
                        h_list("0xA61", "groups['кот']", ["'кот'", "'ток'"]),
                        h_list("0xA62", "groups['нос']", ["'сон'"], True, changed_idx=[0])
                    ],
                    "stdout": []
                },
                {
                    "line": 5,
                    "explanation": "w = 'нос' → sig = 'нос'. Добавляем 'нос' в корзину 0xA62.",
                    "vars": [v_val("w", "'нос'", True), v_val("sig", "'нос'"), v_ref("groups", "0xA60")],
                    "heap": [
                        h_dict("0xA60", "groups", [("'кот'", {"ref": "0xA61"}), ("'нос'", {"ref": "0xA62"})]),
                        h_list("0xA61", "groups['кот']", ["'кот'", "'ток'"]),
                        h_list("0xA62", "groups['нос']", ["'сон'", "'нос'"], changed_idx=[1])
                    ],
                    "stdout": []
                },
                {
                    "line": 5,
                    "explanation": "w = 'кто' → sig = 'кот'. Добавляем 'кто' в корзину 0xA61.",
                    "vars": [v_val("w", "'кто'", True), v_val("sig", "'кот'", True), v_ref("groups", "0xA60")],
                    "heap": [
                        h_dict("0xA60", "groups", [("'кот'", {"ref": "0xA61"}), ("'нос'", {"ref": "0xA62"})]),
                        h_list("0xA61", "groups['кот']", ["'кот'", "'ток'", "'кто'"], changed_idx=[2]),
                        h_list("0xA62", "groups['нос']", ["'сон'", "'нос'"])
                    ],
                    "stdout": []
                },
                {
                    "line": 6,
                    "explanation": "Выводим готовый словарь групп: две независимые корзины в куче.",
                    "vars": [v_ref("groups", "0xA60")],
                    "heap": [
                        h_dict("0xA60", "groups", [("'кот'", {"ref": "0xA61"}), ("'нос'", {"ref": "0xA62"})]),
                        h_list("0xA61", "groups['кот']", ["'кот'", "'ток'", "'кто'"]),
                        h_list("0xA62", "groups['нос']", ["'сон'", "'нос'"])
                    ],
                    "stdout": ["{'кот': ['кот', 'ток', 'кто'], 'нос': ['сон', 'нос']}"]
                }
            ]
        },
        "traps": [
            {
                "id": "trap-1",
                "title": "Список из sorted(w) нельзя сделать ключом словаря",
                "question": "Что выведет код и почему?",
                "code": "g = {}\nw = 'кот'\ng[sorted(w)] = [w]",
                "output": "TypeError: unhashable type: 'list'",
                "explanation": "sorted(w) возвращает изменяемый список list, у которого нет хеш-значения. Превратите его в строку или кортеж.",
                "fixCode": "g[''.join(sorted(w))] = [w]"
            },
            {
                "id": "trap-2",
                "title": "Без .lower() анаграммы в разном регистре разделяются",
                "question": "Что выведет код и почему?",
                "code": "words = ['Кот', 'ток']\ng = {}\nfor w in words:\n    g.setdefault(''.join(sorted(w)), []).append(w)\nprint(len(g))",
                "output": "2",
                "explanation": "Символы 'К' (код 1050) и 'к' (код 1082) разные, поэтому сигнатуры 'Кот' и 'кот' не совпадут.",
                "fixCode": "sig = ''.join(sorted(w.lower()))"
            }
        ]
    }

    m103_l5 = {
        "id": "10.3-dict-cache-lru",
        "title": "Кэш и мини-LRU на dict (Python 3.7+ порядок ключей)",
        "subtitle": "Обновляем свежесть ключа через pop + вставку и вытесняем самый старый за O(1)",
        "theory": {
            "keyIdea": "Поскольку dict гарантирует порядок вставки, комбинация cache[k] = cache.pop(k) переносит ключ в конец (самый свежий), а next(iter(cache)) даёт самый старый ключ за O(1).",
            "sections": [
                {
                    "heading": "Как работает LRU (Least Recently Used)",
                    "text": "Когда кэш ограничен размером limit, при новом ключе нужно вытеснить элемент, к которому дольше всего не обращались. Обычный dict справляется с этим без внешних библиотек: начало словаря — самые старые ключи, конец — самые свежие.",
                    "code": "if k in cache:\n    cache[k] = cache.pop(k)  # освежаем\nelif len(cache) >= limit:\n    del cache[next(iter(cache))]"
                },
                {
                    "heading": "Связь с продакшн-кодом",
                    "text": "Для функций в стандартной библиотеке есть готовый декоратор @functools.lru_cache(maxsize=128), а для словаря с методом move_to_end(k) — collections.OrderedDict. Понимание механики через dict помогает быстро читать любой кэш ответов LLM или БД."
                }
            ]
        },
        "debugger": {
            "title": "Мини-LRU кэш ёмкостью 2",
            "code": [
                "cache = {}",
                "limit = 2",
                "for k in ['a', 'b', 'a', 'c']:",
                "    if k in cache:",
                "        cache[k] = cache.pop(k)",
                "    else:",
                "        if len(cache) >= limit:",
                "            old = next(iter(cache))",
                "            print('evict:', old)",
                "            del cache[old]",
                "        cache[k] = len(cache) + 1",
                "print(list(cache))"
            ],
            "steps": [
                {
                    "line": 2,
                    "explanation": "Создаём пустой словарь cache (0xA70) и предел ёмкости limit = 2.",
                    "vars": [v_ref("cache", "0xA70", True), v_val("limit", 2, True)],
                    "heap": [h_dict("0xA70", "cache", {}, True)],
                    "stdout": []
                },
                {
                    "line": 11,
                    "explanation": "k = 'a': промах кэша, место есть. Записываем 'a': 1 в конец cache.",
                    "vars": [v_val("k", "'a'", True), v_ref("cache", "0xA70"), v_val("limit", 2)],
                    "heap": [h_dict("0xA70", "cache", [("'a'", 1)], changed_keys=["'a'"])],
                    "stdout": []
                },
                {
                    "line": 11,
                    "explanation": "k = 'b': промах кэша, место ещё есть. Теперь порядок ['a', 'b'].",
                    "vars": [v_val("k", "'b'", True), v_ref("cache", "0xA70"), v_val("limit", 2)],
                    "heap": [h_dict("0xA70", "cache", [("'a'", 1), ("'b'", 2)], changed_keys=["'b'"])],
                    "stdout": []
                },
                {
                    "line": 5,
                    "explanation": "k = 'a': попадание! pop('a') извлекает 1 и удаляет старую позицию, повторная вставка ставит 'a' в конец → порядок ['b', 'a'].",
                    "vars": [v_val("k", "'a'", True), v_ref("cache", "0xA70"), v_val("limit", 2)],
                    "heap": [h_dict("0xA70", "cache", [("'b'", 2), ("'a'", 1)], changed_keys=["'a'"])],
                    "stdout": []
                },
                {
                    "line": 8,
                    "explanation": "k = 'c': промах при заполненном кэше (len == 2). next(iter(cache)) возвращает самый старый ключ — 'b'.",
                    "vars": [v_val("k", "'c'", True), v_val("old", "'b'", True), v_ref("cache", "0xA70"), v_val("limit", 2)],
                    "heap": [h_dict("0xA70", "cache", [("'b'", 2), ("'a'", 1)])],
                    "stdout": []
                },
                {
                    "line": 10,
                    "explanation": "Печатаем 'evict: b' и удаляем ключ 'b' через del cache[old].",
                    "vars": [v_val("k", "'c'"), v_val("old", "'b'"), v_ref("cache", "0xA70"), v_val("limit", 2)],
                    "heap": [h_dict("0xA70", "cache", [("'a'", 1)])],
                    "stdout": ["evict: b"]
                },
                {
                    "line": 11,
                    "explanation": "Добавляем 'c': len(cache) + 1 = 2. В кэше остаются самые свежие ключи ['a', 'c'].",
                    "vars": [v_val("k", "'c'"), v_ref("cache", "0xA70"), v_val("limit", 2)],
                    "heap": [h_dict("0xA70", "cache", [("'a'", 1), ("'c'", 2)], changed_keys=["'c'"])],
                    "stdout": ["evict: b"]
                },
                {
                    "line": 12,
                    "explanation": "list(cache) подтверждает итоговый порядок от старого к свежему: ['a', 'c'].",
                    "vars": [v_ref("cache", "0xA70")],
                    "heap": [h_dict("0xA70", "cache", [("'a'", 1), ("'c'", 2)])],
                    "stdout": ["evict: b", "['a', 'c']"]
                }
            ]
        },
        "traps": [
            {
                "id": "trap-1",
                "title": "popitem() удаляет самый СВЕЖИЙ ключ, а не самый старый",
                "question": "Что выведет код и почему?",
                "code": "cache = {'a': 1, 'b': 2}\nprint(cache.popitem())",
                "output": "('b', 2)",
                "explanation": "В Python 3.7+ dict.popitem() работает как LIFO (удаляет последний вставленный элемент). Для LRU нужен del cache[next(iter(cache))].",
                "fixCode": "old = next(iter(cache))\ndel cache[old]"
            },
            {
                "id": "trap-2",
                "title": "Мутация изменяемого значения из кэша портит сам кэш",
                "question": "Что выведет код и почему?",
                "code": "cache = {'u1': ['read']}\nroles = cache['u1']\nroles.append('admin')\nprint(cache['u1'])",
                "output": "['read', 'admin']",
                "explanation": "roles хранит ссылку на тот же список внутри cache. Любой код, изменивший выданный список, «отравляет» закэшированные права.",
                "fixCode": "roles = cache['u1'].copy()"
            }
        ]
    }

    mod_103 = {
        "id": "10.3",
        "title": "Модуль 10.3 — Методы словарей",
        "description": "Подсчёт частот get(), группировка setdefault(), анаграммы, мини-LRU кэш, слияние | и безопасный pop().",
        "lessons": [m103_l1, m103_l2, m103_l3, m103_l4, m103_l5],
    }

    # =========================================================
    # MODULE 10.4 — Вложенные словари и генераторы
    # =========================================================
    m104_l1 = {
        "id": "10.4-nested-dicts",
        "title": "Вложенные словари (JSON) и безопасная цепочка .get()",
        "subtitle": "Профиль пользователя в куче и защита от KeyError на глубине",
        "theory": {
            "keyIdea": "Вложенные dict работают как дерево ссылок в куче (ровно формат JSON API). Для чтения необязательных полей безопасно связывайте .get('profile', {}).get('city', '—').",
            "sections": [
                {
                    "heading": "Почему .get('profile', {}) безопаснее",
                    "text": "Если ключа 'profile' нет, .get('profile') вернёт None, и следующий вызов .get('city') упадёт с AttributeError: 'NoneType' object has no attribute 'get'. Передав пустой словарь {} как default, вы сохраняете цепочку рабочих вызовов."
                }
            ]
        },
        "debugger": {
            "title": "Чтение вложенного JSON-профиля",
            "code": [
                "user = {'name': 'Оля', 'meta': {'city': 'Казань'}}",
                "city = user.get('meta', {}).get('city', 'не указан')",
                "zip_code = user.get('addr', {}).get('zip', 'нет')",
                "print(city, zip_code)"
            ],
            "steps": [
                {
                    "line": 1,
                    "explanation": "Внешний словарь user (0xA40) хранит ссылку на вложенный словарь meta (0xA41).",
                    "vars": [v_ref("user", "0xA40", True)],
                    "heap": [h_dict("0xA40", "user", [("'name'", "Оля"), ("'meta'", {"ref": "0xA41"})], True), h_dict("0xA41", "meta", [("'city'", "Казань")], True)],
                    "stdout": []
                },
                {
                    "line": 2,
                    "explanation": "user.get('meta', {}) возвращает ссылку 0xA41, откуда извлекается 'Казань'.",
                    "vars": [v_ref("user", "0xA40"), v_val("city", '"Казань"', True)],
                    "heap": [h_dict("0xA40", "user", [("'name'", "Оля"), ("'meta'", {"ref": "0xA41"})]), h_dict("0xA41", "meta", [("'city'", "Казань")], changed_keys=["'city'"])],
                    "stdout": []
                },
                {
                    "line": 3,
                    "explanation": "Ключа 'addr' нет — первый get возвращает пустой {}, второй get возвращает 'нет' без ошибок.",
                    "vars": [v_ref("user", "0xA40"), v_val("city", '"Казань"'), v_val("zip_code", '"нет"', True)],
                    "heap": [h_dict("0xA40", "user", [("'name'", "Оля"), ("'meta'", {"ref": "0xA41"})]), h_dict("0xA41", "meta", [("'city'", "Казань")])],
                    "stdout": []
                },
                {
                    "line": 4,
                    "explanation": "Результат: Казань нет.",
                    "vars": [v_val("city", '"Казань"'), v_val("zip_code", '"нет"')],
                    "heap": [h_dict("0xA40", "user", [("'name'", "Оля"), ("'meta'", {"ref": "0xA41"})]), h_dict("0xA41", "meta", [("'city'", "Казань")])],
                    "stdout": ["Казань нет"]
                }
            ]
        },
        "traps": [
            {
                "id": "trap-1",
                "title": "None.get() при цепочке без {}",
                "question": "Что выведет код и почему?",
                "code": "user = {'name': 'Оля'}\nprint(user.get('addr').get('zip'))",
                "output": "AttributeError: 'NoneType' object has no attribute 'get'",
                "explanation": "user.get('addr') вернул None, у которого нет метода .get().",
                "fixCode": "user.get('addr', {}).get('zip')"
            },
            {
                "id": "trap-2",
                "title": "user.get('meta', {}) всё равно упадёт, если значение — явно None",
                "question": "Что выведет код и почему?",
                "code": "user = {'meta': None}\nprint(user.get('meta', {}).get('city'))",
                "output": "AttributeError: 'NoneType' object has no attribute 'get'",
                "explanation": "Ключ 'meta' существует (его значение None), поэтому default {} не используется.",
                "fixCode": "(user.get('meta') or {}).get('city')"
            }
        ]
    }

    m104_l2 = {
        "id": "10.4-dict-comp",
        "title": "Генераторы словарей и ловушка инверсии {v: k}",
        "subtitle": "Фильтрация цен за O(N) и тихая потеря дубликатов при развороте",
        "theory": {
            "keyIdea": "Генератор {k: v for k, v in prices.items() if v <= 100} фильтрует и преобразует словарь в один проход, но при инверсии {v: k for ...} совпадающие значения молча перезаписывают друг друга!",
            "sections": [
                {
                    "heading": "Безопасная инверсия словаря",
                    "text": "Если значения могут повторяться, инвертировать нужно в словарь списков: groups.setdefault(v, []).append(k), чтобы не потерять данные."
                }
            ]
        },
        "debugger": {
            "title": "Фильтрация каталога цен",
            "code": [
                "prices = {'чай': 90, 'кофе': 250, 'хлеб': 60}",
                "cheap = {k: v for k, v in prices.items() if v <= 100}",
                "print(cheap)"
            ],
            "steps": [
                {
                    "line": 1,
                    "explanation": "Каталог цен prices (0xA44) с тремя товарами.",
                    "vars": [v_ref("prices", "0xA44", True)],
                    "heap": [h_dict("0xA44", "prices", [("'чай'", 90), ("'кофе'", 250), ("'хлеб'", 60)], True)],
                    "stdout": []
                },
                {
                    "line": 2,
                    "explanation": "Генератор обходит prices.items() за O(N) и создаёт НОВЫЙ словарь cheap (0xA45) только с позициями <= 100.",
                    "vars": [v_ref("prices", "0xA44"), v_ref("cheap", "0xA45", True)],
                    "heap": [h_dict("0xA44", "prices", [("'чай'", 90), ("'кофе'", 250), ("'хлеб'", 60)]), h_dict("0xA45", "cheap (<=100)", [("'чай'", 90), ("'хлеб'", 60)], True)],
                    "stdout": []
                },
                {
                    "line": 3,
                    "explanation": "Выводим новый словарь: {'чай': 90, 'хлеб': 60}. Исходный prices остался цел.",
                    "vars": [v_ref("cheap", "0xA45")],
                    "heap": [h_dict("0xA45", "cheap", [("'чай'", 90), ("'хлеб'", 60)])],
                    "stdout": ["{'чай': 90, 'хлеб': 60}"]
                }
            ]
        },
        "traps": [
            {
                "id": "trap-1",
                "title": "Инверсия {v: k} молча теряет первый ключ",
                "question": "Что выведет код и почему?",
                "code": "d = {'a': 1, 'b': 1}\ninv = {v: k for k, v in d.items()}\nprint(inv)",
                "output": "{1: 'b'}",
                "explanation": "Ключ 1 перезаписывается последним значением 'b' — информация про 'a' безвозвратно потеряна.",
                "fixCode": "# Группируйте в списки через setdefault"
            },
            {
                "id": "trap-2",
                "title": "Забыли .items() при распаковке k, v",
                "question": "Что выведет код и почему?",
                "code": "d = {'a': 1}\nprint({k: v for k, v in d})",
                "output": "ValueError: not enough values to unpack (expected 2, got 1)",
                "explanation": "Итерация по самому словарю d выдаёт только ключи ('a' длины 1), а не пары (ключ, значение).",
                "fixCode": "print({k: v for k, v in d.items()})"
            }
        ]
    }

    m104_l3 = {
        "id": "10.4-dict-sort-top",
        "title": "Сортировка словаря по значению и топ-N",
        "subtitle": "sorted(d.items(), key=lambda p: (-p[1], p[0]))",
        "theory": {
            "keyIdea": "Словарь нельзя «отсортировать на месте», но sorted(d.items(), key=lambda p: (-p[1], p[0])) возвращает пары (ключ, значение) в нужном порядке — и по ним легко собрать топ-N или новый dict.",
            "sections": [
                {
                    "heading": "Быстрее всего для огромного словаря",
                    "text": "Если из миллиона слов нужно только топ-3, heapq.nlargest(3, d.items(), ...) работает за O(N log 3) вместо полной сортировки O(N log N)."
                }
            ]
        },
        "debugger": {
            "title": "Топ-2 популярных слова",
            "code": [
                "counts = {'go': 5, 'py': 9, 'js': 9, 'c': 2}",
                "ranked = sorted(counts.items(), key=lambda p: (-p[1], p[0]))",
                "top2 = dict(ranked[:2])",
                "print(top2)"
            ],
            "steps": [
                {
                    "line": 1,
                    "explanation": "Частотный словарь counts (0xA48).",
                    "vars": [v_ref("counts", "0xA48", True)],
                    "heap": [h_dict("0xA48", "counts", [("'go'", 5), ("'py'", 9), ("'js'", 9), ("'c'", 2)], True)],
                    "stdout": []
                },
                {
                    "line": 2,
                    "explanation": "Сортируем пары по убыванию частоты (-p[1]), а при равенстве 9 — по алфавиту ('js' < 'py').",
                    "vars": [v_ref("counts", "0xA48"), v_ref("ranked", "0xA49", True)],
                    "heap": [h_dict("0xA48", "counts", [("'go'", 5), ("'py'", 9), ("'js'", 9), ("'c'", 2)]), h_list("0xA49", "ranked", ["('js',9)", "('py',9)", "('go',5)", "('c',2)"], True)],
                    "stdout": []
                },
                {
                    "line": 3,
                    "explanation": "Берём срез [:2] и собираем новый словарь top2 (0xA4A) с гарантированным порядком!",
                    "vars": [v_ref("ranked", "0xA49"), v_ref("top2", "0xA4A", True)],
                    "heap": [h_list("0xA49", "ranked", ["('js',9)", "('py',9)", "('go',5)", "('c',2)"]), h_dict("0xA4A", "top2", [("'js'", 9), ("'py'", 9)], True)],
                    "stdout": []
                },
                {
                    "line": 4,
                    "explanation": "Результат: {'js': 9, 'py': 9}.",
                    "vars": [v_ref("top2", "0xA4A")],
                    "heap": [h_dict("0xA4A", "top2", [("'js'", 9), ("'py'", 9)])],
                    "stdout": ["{'js': 9, 'py': 9}"]
                }
            ]
        },
        "traps": [
            {
                "id": "trap-1",
                "title": "sorted(d) сортирует только ключи, теряя значения",
                "question": "Что выведет код и почему?",
                "code": "d = {'b': 1, 'a': 99}\nprint(sorted(d))",
                "output": "['a', 'b']",
                "explanation": "sorted(d) итерируется по ключам и возвращает отсортированный список ключей без значений.",
                "fixCode": "sorted(d.items(), key=lambda p: -p[1])"
            },
            {
                "id": "trap-2",
                "title": "dict(sorted(..., key=...)) забывает ключ сортировки? Нет!",
                "question": "Что выведет код и почему?",
                "code": "d = {'b': 1, 'a': 99}\nprint(list(dict(sorted(d.items(), key=lambda p: p[1]))))",
                "output": "['b', 'a']",
                "explanation": "С Python 3.7+ словарь сохраняет порядок вставки из sorted(d.items()), поэтому первым идёт 'b' со значением 1.",
                "fixCode": "# Порядок сохраняется гарантированно!"
            }
        ]
    }

    m104_l4 = {
        "id": "10.4-dict-invert-multimap",
        "title": "Обратный индекс (теги → документы) без потери дубликатов",
        "subtitle": "Строим мультимап с независимыми списками в куче — фундамент поиска и RAG",
        "theory": {
            "keyIdea": "Наивная инверсия {v: k ...} перезаписывает повторяющиеся значения. Чтобы не терять документы, используйте мультимап inv.setdefault(tag, []).append(doc_id) (или set вместо list для дедупликации).",
            "sections": [
                {
                    "heading": "Прямой vs обратный индекс",
                    "text": "В прямом индексе docs = {'d1': ['py', 'rag']} легко найти теги документа, но чтобы найти все документы по тегу 'rag', пришлось бы перебирать весь словарь за O(N·M). Обратный индекс inv['rag'] отвечает за O(1).",
                    "code": "inv = {}\nfor doc_id, tags in docs.items():\n    for tag in tags:\n        inv.setdefault(tag, []).append(doc_id)"
                },
                {
                    "heading": "Как защититься от дублей тегов",
                    "text": "Если в одном документе тег встретился дважды (['py', 'py']), список сохранит ['d1', 'd1']. Чтобы каждый doc_id входил в список один раз, используют inv.setdefault(tag, set()).add(doc_id) или цикл по set(tags)."
                }
            ]
        },
        "debugger": {
            "title": "Построение обратного индекса тегов",
            "code": [
                "docs = {'d1': ['py', 'rag'], 'd2': ['rag', 'ai']}",
                "inv = {}",
                "for doc_id, tags in docs.items():",
                "    for tag in tags:",
                "        inv.setdefault(tag, []).append(doc_id)",
                "print(inv)"
            ],
            "steps": [
                {
                    "line": 2,
                    "explanation": "Создаём прямой словарь docs (0xA84) со ссылками на списки тегов и пустой обратный индекс inv (0xA80).",
                    "vars": [v_ref("docs", "0xA84"), v_ref("inv", "0xA80", True)],
                    "heap": [
                        h_dict("0xA84", "docs", [("'d1'", {"ref": "0xA85"}), ("'d2'", {"ref": "0xA86"})]),
                        h_list("0xA85", "docs['d1']", ["'py'", "'rag'"]),
                        h_list("0xA86", "docs['d2']", ["'rag'", "'ai'"]),
                        h_dict("0xA80", "inv", {}, True)
                    ],
                    "stdout": []
                },
                {
                    "line": 5,
                    "explanation": "doc_id = 'd1', tag = 'py': ключа 'py' нет, setdefault создаёт новый список 0xA81 и добавляет 'd1'.",
                    "vars": [v_val("doc_id", "'d1'", True), v_val("tag", "'py'", True), v_ref("inv", "0xA80")],
                    "heap": [
                        h_dict("0xA80", "inv", [("'py'", {"ref": "0xA81"})], changed_keys=["'py'"]),
                        h_list("0xA81", "inv['py']", ["'d1'"], True, changed_idx=[0])
                    ],
                    "stdout": []
                },
                {
                    "line": 5,
                    "explanation": "doc_id = 'd1', tag = 'rag': создаётся независимый список 0xA82 и в него кладётся 'd1'.",
                    "vars": [v_val("doc_id", "'d1'"), v_val("tag", "'rag'", True), v_ref("inv", "0xA80")],
                    "heap": [
                        h_dict("0xA80", "inv", [("'py'", {"ref": "0xA81"}), ("'rag'", {"ref": "0xA82"})], changed_keys=["'rag'"]),
                        h_list("0xA81", "inv['py']", ["'d1'"]),
                        h_list("0xA82", "inv['rag']", ["'d1'"], True, changed_idx=[0])
                    ],
                    "stdout": []
                },
                {
                    "line": 5,
                    "explanation": "doc_id = 'd2', tag = 'rag': ключ 'rag' уже есть! append добавляет 'd2' в существующий список 0xA82 — 'd1' не затёрт.",
                    "vars": [v_val("doc_id", "'d2'", True), v_val("tag", "'rag'"), v_ref("inv", "0xA80")],
                    "heap": [
                        h_dict("0xA80", "inv", [("'py'", {"ref": "0xA81"}), ("'rag'", {"ref": "0xA82"})]),
                        h_list("0xA81", "inv['py']", ["'d1'"]),
                        h_list("0xA82", "inv['rag']", ["'d1'", "'d2'"], changed_idx=[1])
                    ],
                    "stdout": []
                },
                {
                    "line": 5,
                    "explanation": "doc_id = 'd2', tag = 'ai': создаётся третий отдельный список 0xA83 с 'd2'.",
                    "vars": [v_val("doc_id", "'d2'"), v_val("tag", "'ai'", True), v_ref("inv", "0xA80")],
                    "heap": [
                        h_dict("0xA80", "inv", [("'py'", {"ref": "0xA81"}), ("'rag'", {"ref": "0xA82"}), ("'ai'", {"ref": "0xA83"})], changed_keys=["'ai'"]),
                        h_list("0xA81", "inv['py']", ["'d1'"]),
                        h_list("0xA82", "inv['rag']", ["'d1'", "'d2'"]),
                        h_list("0xA83", "inv['ai']", ["'d2'"], True, changed_idx=[0])
                    ],
                    "stdout": []
                },
                {
                    "line": 6,
                    "explanation": "Печатаем обратный индекс: все три списка в куче независимы, по тегу 'rag' мгновенно доступны ['d1', 'd2'].",
                    "vars": [v_ref("inv", "0xA80")],
                    "heap": [
                        h_dict("0xA80", "inv", [("'py'", {"ref": "0xA81"}), ("'rag'", {"ref": "0xA82"}), ("'ai'", {"ref": "0xA83"})]),
                        h_list("0xA81", "inv['py']", ["'d1'"]),
                        h_list("0xA82", "inv['rag']", ["'d1'", "'d2'"]),
                        h_list("0xA83", "inv['ai']", ["'d2'"])
                    ],
                    "stdout": ["{'py': ['d1'], 'rag': ['d1', 'd2'], 'ai': ['d2']}"]
                }
            ]
        },
        "traps": [
            {
                "id": "trap-1",
                "title": "Наивная инверсия {t: d ...} молча теряет предыдущие документы",
                "question": "Что выведет код и почему?",
                "code": "docs = {'d1': ['py', 'rag'], 'd2': ['rag', 'ai']}\ninv = {t: d for d, tags in docs.items() for t in tags}\nprint(inv['rag'])",
                "output": "d2",
                "explanation": "Каждый новый документ перезаписывает ключ 'rag', поэтому 'd1' безвозвратно теряется.",
                "fixCode": "inv.setdefault(t, []).append(d)"
            },
            {
                "id": "trap-2",
                "title": "Повтор тега в документе создаёт дубликат doc_id",
                "question": "Что выведет код и почему?",
                "code": "docs = {'d1': ['py', 'py']}\ninv = {}\nfor d, tags in docs.items():\n    for t in tags:\n        inv.setdefault(t, []).append(d)\nprint(inv)",
                "output": "{'py': ['d1', 'd1']}",
                "explanation": "list не проверяет уникальность. При повторном теге 'py' ссылка 'd1' добавляется второй раз.",
                "fixCode": "inv.setdefault(t, set()).add(d)"
            }
        ]
    }

    m104_l5 = {
        "id": "10.4-dict-deep-merge",
        "title": "Слияние вложенных словарей (JSON): почему base | patch ломает вложенность",
        "subtitle": "Сравниваем поверхностное слияние | с явным объединением вложенного dict в куче",
        "theory": {
            "keyIdea": "Оператор base | patch и {**base, **patch} сливают ТОЛЬКО верхний уровень! Вложенный словарь 'model' перезаписывается целиком, теряя все старые поля.",
            "sections": [
                {
                    "heading": "Что происходит в памяти при base | patch",
                    "text": "В bad['model'] записывается прямая ссылка на словарь patch['model'] (0xA93), а старый словарь base['model'] (0xA91) с ключом 'name': 'mini' просто отбрасывается. Более того, изменение bad['model'] незаметно мутирует patch!",
                    "code": "bad = base | patch  # теряет 'name'!\ngood = {**base, 'model': base['model'] | patch['model']}"
                },
                {
                    "heading": "Где встречается этот баг",
                    "text": "Переопределение конфигов API и LLM-агентов (model/temperature/retries), объединение JSON-запросов, настроек UI и прав доступа. Для произвольной глубины пишут рекурсивный deep_merge()."
                }
            ]
        },
        "debugger": {
            "title": "Поверхностное vs глубокое слияние конфига",
            "code": [
                "base = {'model': {'name': 'mini', 'temp': 0.7}, 'retries': 3}",
                "patch = {'model': {'temp': 0.2}}",
                "bad = base | patch",
                "good = {**base, 'model': base['model'] | patch['model']}",
                "print(bad['model'])",
                "print(good['model'])",
                "print(base['model']['temp'])"
            ],
            "steps": [
                {
                    "line": 2,
                    "explanation": "base (0xA90) ссылается на вложенный словарь 0xA91, а patch (0xA92) — на отдельный словарь 0xA93.",
                    "vars": [v_ref("base", "0xA90", True), v_ref("patch", "0xA92", True)],
                    "heap": [
                        h_dict("0xA90", "base", [("'model'", {"ref": "0xA91"}), ("'retries'", 3)], True),
                        h_dict("0xA91", "base['model']", [("'name'", "mini"), ("'temp'", 0.7)], True),
                        h_dict("0xA92", "patch", [("'model'", {"ref": "0xA93"})], True),
                        h_dict("0xA93", "patch['model']", [("'temp'", 0.2)], True)
                    ],
                    "stdout": []
                },
                {
                    "line": 3,
                    "explanation": "bad = base | patch создаёт новый внешний dict (0xA94), но в ключ 'model' кладёт ССЫЛКУ на patch['model'] (0xA93) — ключ 'name' потерян!",
                    "vars": [v_ref("base", "0xA90"), v_ref("patch", "0xA92"), v_ref("bad", "0xA94", True)],
                    "heap": [
                        h_dict("0xA90", "base", [("'model'", {"ref": "0xA91"}), ("'retries'", 3)]),
                        h_dict("0xA91", "base['model']", [("'name'", "mini"), ("'temp'", 0.7)]),
                        h_dict("0xA92", "patch", [("'model'", {"ref": "0xA93"})]),
                        h_dict("0xA93", "patch['model']", [("'temp'", 0.2)]),
                        h_dict("0xA94", "bad", [("'model'", {"ref": "0xA93"}), ("'retries'", 3)], True)
                    ],
                    "stdout": []
                },
                {
                    "line": 4,
                    "explanation": "good явно сливает вложенный словарь: создаётся новый объект 0xA96 с обеими настройками {'name': 'mini', 'temp': 0.2}.",
                    "vars": [v_ref("base", "0xA90"), v_ref("bad", "0xA94"), v_ref("good", "0xA95", True)],
                    "heap": [
                        h_dict("0xA90", "base", [("'model'", {"ref": "0xA91"}), ("'retries'", 3)]),
                        h_dict("0xA91", "base['model']", [("'name'", "mini"), ("'temp'", 0.7)]),
                        h_dict("0xA94", "bad", [("'model'", {"ref": "0xA93"}), ("'retries'", 3)]),
                        h_dict("0xA93", "patch['model']", [("'temp'", 0.2)]),
                        h_dict("0xA95", "good", [("'model'", {"ref": "0xA96"}), ("'retries'", 3)], True),
                        h_dict("0xA96", "good['model']", [("'name'", "mini"), ("'temp'", 0.2)], True)
                    ],
                    "stdout": []
                },
                {
                    "line": 5,
                    "explanation": "bad['model'] печатает {'temp': 0.2} — имя модели 'mini' пропало.",
                    "vars": [v_ref("base", "0xA90"), v_ref("bad", "0xA94"), v_ref("good", "0xA95")],
                    "heap": [
                        h_dict("0xA90", "base", [("'model'", {"ref": "0xA91"}), ("'retries'", 3)]),
                        h_dict("0xA91", "base['model']", [("'name'", "mini"), ("'temp'", 0.7)]),
                        h_dict("0xA94", "bad", [("'model'", {"ref": "0xA93"}), ("'retries'", 3)]),
                        h_dict("0xA93", "patch['model']", [("'temp'", 0.2)]),
                        h_dict("0xA95", "good", [("'model'", {"ref": "0xA96"}), ("'retries'", 3)]),
                        h_dict("0xA96", "good['model']", [("'name'", "mini"), ("'temp'", 0.2)])
                    ],
                    "stdout": ["{'temp': 0.2}"]
                },
                {
                    "line": 6,
                    "explanation": "good['model'] сохранил 'name': 'mini' и обновил 'temp': 0.2.",
                    "vars": [v_ref("base", "0xA90"), v_ref("good", "0xA95")],
                    "heap": [
                        h_dict("0xA90", "base", [("'model'", {"ref": "0xA91"}), ("'retries'", 3)]),
                        h_dict("0xA91", "base['model']", [("'name'", "mini"), ("'temp'", 0.7)]),
                        h_dict("0xA95", "good", [("'model'", {"ref": "0xA96"}), ("'retries'", 3)]),
                        h_dict("0xA96", "good['model']", [("'name'", "mini"), ("'temp'", 0.2)])
                    ],
                    "stdout": ["{'temp': 0.2}", "{'name': 'mini', 'temp': 0.2}"]
                },
                {
                    "line": 7,
                    "explanation": "Исходный base['model']['temp'] остался 0.7 — разные адреса 0xA91 и 0xA96 полностью изолированы.",
                    "vars": [v_ref("base", "0xA90"), v_ref("good", "0xA95")],
                    "heap": [
                        h_dict("0xA90", "base", [("'model'", {"ref": "0xA91"}), ("'retries'", 3)]),
                        h_dict("0xA91", "base['model']", [("'name'", "mini"), ("'temp'", 0.7)]),
                        h_dict("0xA95", "good", [("'model'", {"ref": "0xA96"}), ("'retries'", 3)]),
                        h_dict("0xA96", "good['model']", [("'name'", "mini"), ("'temp'", 0.2)])
                    ],
                    "stdout": ["{'temp': 0.2}", "{'name': 'mini', 'temp': 0.2}", "0.7"]
                }
            ]
        },
        "traps": [
            {
                "id": "trap-1",
                "title": "Оператор | затирает вложенный словарь целиком",
                "question": "Что выведет код и почему?",
                "code": "base = {'model': {'name': 'mini', 'temp': 0.7}}\npatch = {'model': {'temp': 0.2}}\nres = base | patch\nprint('name' in res['model'])",
                "output": "False",
                "explanation": "Оператор | работает поверхностно: ключ 'model' полностью заменяется словарём {'temp': 0.2} без ключа 'name'.",
                "fixCode": "res = {**base, 'model': base['model'] | patch['model']}"
            },
            {
                "id": "trap-2",
                "title": "base.copy() не защищает вложенные словари от мутации",
                "question": "Что выведет код и почему?",
                "code": "base = {'model': {'temp': 0.7}}\nb = base.copy()\nb['model']['temp'] = 0.0\nprint(base['model']['temp'])",
                "output": "0.0",
                "explanation": "copy() копирует только внешний словарь — поле 'model' в base и b указывает на один и тот же адрес в куче.",
                "fixCode": "import copy\nb = copy.deepcopy(base)"
            }
        ]
    }

    mod_104 = {
        "id": "10.4",
        "title": "Модуль 10.4 — Вложенные словари и генераторы",
        "description": "Цепочки .get() для JSON, генераторы словарей, обратный индекс, глубокое слияние и сортировка топ-N.",
        "lessons": [m104_l1, m104_l2, m104_l3, m104_l4, m104_l5],
    }

    return [mod_102, mod_103, mod_104]
