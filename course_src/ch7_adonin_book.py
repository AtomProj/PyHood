from common import h_dict, h_list, h_obj, h_set, h_tuple, v_idx, v_ref, v_val


def _sec(heading, text, code=None):
    obj = {"heading": heading, "text": text}
    if code is not None:
        obj["code"] = code
    return obj


def _trap(tid, title, question, code, output, explanation, fix_code):
    return {
        "id": tid,
        "title": title,
        "question": question,
        "code": code,
        "output": output,
        "explanation": explanation,
        "fixCode": fix_code,
    }


def get_modules():
    # =========================================================
    # MODULE Адонин-1 — База, строки, Regex и рекурсия
    # =========================================================
    a01 = {
        "id": "adonin-01-objects-bool-ternary",
        "title": "Объекты, переменные, bool и тернарный оператор",
        "subtitle": "Адонин, Гл. 3–6: аналогия «Автомобиль», форма «Социальная сеть», % 2 и ветвления",
        "theory": {
            "keyIdea": "В Python всё является объектом со свойствами (атрибутами) и действиями (методами). input() всегда возвращает строку str — для чисел нужна конвертация int(), а непустые строки вроде 'False' считаются истинными (True)!",
            "sections": [
                _sec(
                    "Простыми словами (Адонин, Гл. 3–6)",
                    "Автор объясняет объекты через аналогию с автомобилем: у машины есть атрибуты (цвет, марка, год выпуска) и методы (ехать, тормозить, сигналить).\n"
                    "Переменная — не «коробка», а ярлык со ссылкой на объект в памяти. Условия if / elif / else выбирают одну ветку, а тернарный оператор записывает простой выбор в одну строку: x if условие else y."
                ),
                _sec(
                    "Пример из книги с разбором",
                    "Форма регистрации «Социальная сеть» (Листинг 4.5) и классификация числа (Листинг 6.12) из книги Адонина показывают связку input() → int() → проверка знака и чётности (% 2):",
                    code=(
                        "age = int(input('Сколько вам полных лет? '))\n"
                        "login = input('Придумайте логин ')\n"
                        "password = input('Придумайте пароль ')\n"
                        "\n"
                        "number = -4\n"
                        "kind = 'положительное' if number > 0 else ('ноль' if number == 0 else 'отрицательное')\n"
                        "parity = 'чётное' if number % 2 == 0 else 'нечётное'\n"
                        "print(kind, parity)"
                    ),
                ),
                _sec(
                    "Под капотом и важные нюансы",
                    "• Приведение типов: bool(x) возвращает False только для пустых/нулевых значений (0, 0.0, '', [], {}, None). Любая непустая строка — True!\n"
                    "• Проверка остатка number % 2 == 0 работает одинаково точно и для положительных, и для отрицательных чисел.\n"
                    "• В реальных API (как AskRequest в my_rag_service) эту же конвертацию и проверку диапазонов делает Pydantic ещё до бизнес-логики."
                ),
                _sec(
                    "Ошибки новичка и самопроверка",
                    "Ошибка 1: думать, что bool('False') вернёт False — строка непустая, поэтому будет True.\n"
                    "Ошибка 2: вызывать int('18.5') напрямую — сначала нужно float('18.5'), иначе ValueError.\n"
                    "Самопроверка: что вернёт int(True) и bool(' ')? (Ответ: 1 и True, потому что пробел — это символ, строка непустая.)"
                ),
            ],
        },
        "debugger": {
            "title": "Классификация числа и объект-анкета",
            "code": [
                "age = int('21')",
                "user = {'login': 'alex', 'age': age}",
                "is_adult = True if age >= 18 else False",
                "parity = 'even' if age % 2 == 0 else 'odd'",
                "print(user['login'], is_adult, parity)",
            ],
            "steps": [
                {
                    "line": 1,
                    "explanation": "Конвертируем строку '21' (как из input()) в целое число int 21.",
                    "vars": [v_val("age", 21, True)],
                    "heap": [],
                    "stdout": [],
                },
                {
                    "line": 2,
                    "explanation": "Создаём словарь user (0xA01) с логином и возрастом.",
                    "vars": [v_val("age", 21), v_ref("user", "0xA01", True)],
                    "heap": [h_dict("0xA01", "user", [("'login'", "'alex'"), ("'age'", 21)], True)],
                    "stdout": [],
                },
                {
                    "line": 3,
                    "explanation": "Тернарный оператор проверяет age >= 18 (21 >= 18 → True).",
                    "vars": [v_val("age", 21), v_ref("user", "0xA01"), v_val("is_adult", "True", True)],
                    "heap": [h_dict("0xA01", "user", [("'login'", "'alex'"), ("'age'", 21)])],
                    "stdout": [],
                },
                {
                    "line": 4,
                    "explanation": "21 % 2 == 1 (не 0) → выбирается ветка else: 'odd'.",
                    "vars": [v_val("age", 21), v_ref("user", "0xA01"), v_val("is_adult", "True"), v_val("parity", "'odd'", True)],
                    "heap": [h_dict("0xA01", "user", [("'login'", "'alex'"), ("'age'", 21)])],
                    "stdout": [],
                },
                {
                    "line": 5,
                    "explanation": "Выводим результат на экран: alex True odd.",
                    "vars": [v_ref("user", "0xA01"), v_val("is_adult", "True"), v_val("parity", "'odd'")],
                    "heap": [h_dict("0xA01", "user", [("'login'", "'alex'"), ("'age'", 21)])],
                    "stdout": ["alex True odd"],
                },
            ],
        },
        "traps": [
            _trap(
                "adonin-01-t1",
                "bool('False') — это True!",
                "Что выведет преобразование непустой строки 'False' в bool?",
                "raw = 'False'\nprint(bool(raw))",
                "True",
                "bool() проверяет не смысл слова, а пустоту строки. Строка 'False' состоит из 5 символов, значит она непустая → True.",
                "flag = raw.strip().lower() == 'true'",
            ),
            _trap(
                "adonin-01-t2",
                "int('18.5') падает с ValueError",
                "Что произойдёт при попытке превратить строку с точкой сразу в int?",
                "print(int('18.5'))",
                "ValueError: invalid literal for int() with base 10: '18.5'",
                "Функция int() не парсит дробные строки. Чтобы отбросить дробную часть, сначала преобразуйте строку через float().",
                "print(int(float('18.5')))",
            ),
        ],
    }

    a02 = {
        "id": "adonin-02-strings-slices-regex",
        "title": "Строки, срезы и регулярные выражения (re)",
        "subtitle": "Адонин, Гл. 7: дома с номером с нуля, срезы s[::-1] и поиск \\bхлеб\\b",
        "theory": {
            "keyIdea": "Строки неизменяемы (immutable), а их индексы начинаются с нуля — как номера домов на улице. Для точного поиска целых слов в тексте используйте raw-строку r'\\bслово\\b' и модуль re.",
            "sections": [
                _sec(
                    "Простыми словами (Адонин, Гл. 7)",
                    "В книге Адонина символ в строке сравнивается с отдельным домом на улице, где нумерация начинается с 0, потому что компьютер хранит элементы в непрерывном участке памяти со смещением от начала.\n"
                    "Регулярное выражение (regex) — это шаблон для умного поиска текста: например, найти слово «хлеб» как отдельное слово, не цепляя слово «хлебный»."
                ),
                _sec(
                    "Пример из книги с разбором",
                    "Аутентичный пример из главы 7.5 книги Адонина: шаблон r'\\bхлеб\\b' задаёт границы слова (\\b), поэтому из трёх вхождений корня находит ровно 2:",
                    code=(
                        "import re\n"
                        "text = 'Список: хлеб пшеничный, хлеб ржаной, хлебный продукт'\n"
                        "pattern = r'\\bхлеб\\b'  # именно отдельное слово!\n"
                        "matches = re.findall(pattern, text)\n"
                        "print(len(matches))  # 2, а не 3!"
                    ),
                ),
                _sec(
                    "Под капотом и важные нюансы",
                    "• Префикс r перед кавычками (raw-строка) отключает экранирование Python: \\b доходит до движка re как «граница слова», а не как управляющий символ Backspace (код 8).\n"
                    "• Срезы работают по формуле s[start:stop:step], правая граница stop не включается, а s[::-1] разворачивает строку.\n"
                    "• В ИИ-сервисе my_rag_service регулярные выражения защищают вход в Guardrails (guardrails.py) и делят текст на токены при поиске (ingest.py)."
                ),
                _sec(
                    "Ошибки новичка и самопроверка",
                    "Ошибка 1: забыть букву r в regex ('\\bхлеб\\b' вместо r'\\bхлеб\\b') — найдётся 0 совпадений!\n"
                    "Ошибка 2: пытаться изменить символ строки по индексу s[0] = 'К' — строки неизменяемы (TypeError).\n"
                    "Самопроверка: сколько совпадений вернёт re.findall(r'хлеб', text) без границ \\b? (Ответ: 3, включая кусок слова 'хлебный'.)"
                ),
            ],
        },
        "debugger": {
            "title": "Поиск целого слова 'хлеб' через re.findall",
            "code": [
                "import re",
                "text = 'Список: хлеб пшеничный, хлеб ржаной, хлебный продукт'",
                "pattern = r'\\bхлеб\\b'",
                "matches = re.findall(pattern, text)",
                "count = len(matches)",
                "print(count, text[:6])",
            ],
            "steps": [
                {
                    "line": 2,
                    "explanation": "Сохраняем исходную строку из книги Адонина в переменную text (0xA02).",
                    "vars": [v_val("text", "'Список: хлеб ...'", True)],
                    "heap": [],
                    "stdout": [],
                },
                {
                    "line": 3,
                    "explanation": "raw-строка r'\\bхлеб\\b' сохраняет обратный слеш буквально — движок regex увидит границы слова.",
                    "vars": [v_val("text", "'Список: хлеб ...'"), v_val("pattern", "r'\\bхлеб\\b'", True)],
                    "heap": [],
                    "stdout": [],
                },
                {
                    "line": 4,
                    "explanation": "re.findall находит два отдельных слова 'хлеб', пропуская 'хлебный' (нет правой границы \\b).",
                    "vars": [v_val("pattern", "r'\\bхлеб\\b'"), v_ref("matches", "0xA03", True)],
                    "heap": [h_list("0xA03", "matches", ["'хлеб'", "'хлеб'"], True)],
                    "stdout": [],
                },
                {
                    "line": 5,
                    "explanation": "Длина списка совпадений равна count = 2.",
                    "vars": [v_ref("matches", "0xA03"), v_val("count", 2, True)],
                    "heap": [h_list("0xA03", "matches", ["'хлеб'", "'хлеб'"])],
                    "stdout": [],
                },
                {
                    "line": 6,
                    "explanation": "Срез text[:6] берёт символы с индексами 0..5 ('Список'). Вывод: 2 Список.",
                    "vars": [v_val("count", 2), v_ref("matches", "0xA03")],
                    "heap": [h_list("0xA03", "matches", ["'хлеб'", "'хлеб'"])],
                    "stdout": ["2 Список"],
                },
            ],
        },
        "traps": [
            _trap(
                "adonin-02-t1",
                "Забытая r перед строкой в re.findall",
                "Сколько совпадений вернёт шаблон без префикса r?",
                "import re\ntext = 'хлеб пшеничный, хлеб ржаной'\nprint(len(re.findall('\\bхлеб\\b', text)))",
                "0",
                "Без префикса r Python превращает \\b в управляющий символ Backspace (\\x08), которого нет в строке. Всегда пишите r'\\b...\\b'!",
                "re.findall(r'\\bхлеб\\b', text)",
            ),
            _trap(
                "adonin-02-t2",
                "Мутация строки по индексу",
                "Что произойдёт при попытке заменить первую букву строки?",
                "s = 'кот'\ns[0] = 'К'\nprint(s)",
                "TypeError: 'str' object does not support item assignment",
                "Строки в Python неизменяемы (immutable). Чтобы заменить символ, нужно собрать новую строку через срез или .replace().",
                "s = 'К' + s[1:]",
            ),
        ],
    }

    a03 = {
        "id": "adonin-03-loops-zip-enumerate",
        "title": "Циклы break/continue/else, zip и enumerate",
        "subtitle": "Адонин, Гл. 9, 10.6, 11.4: управление циклом и сборка dict(zip(...))",
        "theory": {
            "keyIdea": "Блок else у цикла for/while срабатывает только тогда, когда цикл завершился естественно (без break). А zip() склеивает несколько списков в пары — идеально для dict(zip(names, scores)).",
            "sections": [
                _sec(
                    "Простыми словами (Адонин, Гл. 9, 10.6, 11.4)",
                    "Цикл while крутится, пока условие истинно — если забыть менять счётчик, получите бесконечный цикл (Листинг 9.8; в IDLE/терминале останавливается Ctrl+C).\n"
                    "Инструкция break немедленно выходит из цикла, continue пропускает только текущий шаг. enumerate() даёт сразу (индекс, значение), а zip() застёгивает два списка как молнию."
                ),
                _sec(
                    "Пример из книги с разбором",
                    "Листинг 11.15–11.16 из книги Адонина: собираем словарь оценок учеников одной строкой через dict(zip(names, scores)):",
                    code=(
                        "names = ['Иван', 'Демид', 'Андрей']\n"
                        "scores = [85, 92, 78]\n"
                        "slovar = dict(zip(names, scores))\n"
                        "print(slovar)  # {'Иван': 85, 'Демид': 92, 'Андрей': 78}\n"
                        "for i, (name, score) in enumerate(zip(names, scores), start=1):\n"
                        "    print(f'{i}. {name}: {score}')"
                    ),
                ),
                _sec(
                    "Под капотом и важные нюансы",
                    "• zip() возвращает ленивый одноразовый итератор — после одного прохода он пуст.\n"
                    "• Если длины списков разные, zip() молча остановится по САМОМУ КОРОТКОМУ списку! (В Python 3.10+ можно передать strict=True, чтобы поймать несовпадение длин.)\n"
                    "• В RAG-сервисе zip(vec_a, vec_b) вычисляет скалярное произведение векторов, а enumerate(ranked, start=1) задаёт ранги в формуле RRF."
                ),
                _sec(
                    "Ошибки новичка и самопроверка",
                    "Ошибка 1: думать, что else после for выполняется как «если цикл ничего не сделал» — на самом деле он срабатывает, если НЕ сработал break.\n"
                    "Ошибка 2: в цикле while поставить continue ДО строки counter += 1 — получите вечный цикл.\n"
                    "Самопроверка: что вернёт list(zip([1, 2, 3], ['a', 'b']))? (Ответ: [(1, 'a'), (2, 'b')] — элемент 3 отбросится.)"
                ),
            ],
        },
        "debugger": {
            "title": "Сборка dict(zip(names, scores)) (Листинг 11.16)",
            "code": [
                "names = ['Иван', 'Демид', 'Андрей']",
                "scores = [85, 92, 78]",
                "slovar = dict(zip(names, scores))",
                "for idx, name in enumerate(names, start=1):",
                "    pass",
                "print(slovar)",
            ],
            "steps": [
                {
                    "line": 1,
                    "explanation": "Создаём список имён names (0xA10).",
                    "vars": [v_ref("names", "0xA10", True)],
                    "heap": [h_list("0xA10", "names", ["'Иван'", "'Демид'", "'Андрей'"], True)],
                    "stdout": [],
                },
                {
                    "line": 2,
                    "explanation": "Создаём список баллов scores (0xA11).",
                    "vars": [v_ref("names", "0xA10"), v_ref("scores", "0xA11", True)],
                    "heap": [
                        h_list("0xA10", "names", ["'Иван'", "'Демид'", "'Андрей'"]),
                        h_list("0xA11", "scores", [85, 92, 78], True),
                    ],
                    "stdout": [],
                },
                {
                    "line": 3,
                    "explanation": "zip() соединяет пары ('Иван', 85), ('Демид', 92), ('Андрей', 78), а dict() строит словарь slovar (0xA12).",
                    "vars": [v_ref("names", "0xA10"), v_ref("scores", "0xA11"), v_ref("slovar", "0xA12", True)],
                    "heap": [
                        h_list("0xA10", "names", ["'Иван'", "'Демид'", "'Андрей'"]),
                        h_list("0xA11", "scores", [85, 92, 78]),
                        h_dict("0xA12", "slovar", [("'Иван'", 85), ("'Демид'", 92), ("'Андрей'", 78)], True),
                    ],
                    "stdout": [],
                },
                {
                    "line": 4,
                    "explanation": "enumerate(names, start=1) нумерует элементы с 1 (idx=1..3 без ручного счётчика).",
                    "vars": [v_idx("idx", 3, True), v_val("name", "'Андрей'", True), v_ref("slovar", "0xA12")],
                    "heap": [h_dict("0xA12", "slovar", [("'Иван'", 85), ("'Демид'", 92), ("'Андрей'", 78)])],
                    "stdout": [],
                },
                {
                    "line": 6,
                    "explanation": "Выводим готовый словарь оценок.",
                    "vars": [v_ref("slovar", "0xA12")],
                    "heap": [h_dict("0xA12", "slovar", [("'Иван'", 85), ("'Демид'", 92), ("'Андрей'", 78)])],
                    "stdout": ["{'Иван': 85, 'Демид': 92, 'Андрей': 78}"],
                },
            ],
        },
        "traps": [
            _trap(
                "adonin-03-t1",
                "for ... else не выполняется после break",
                "Что выведет цикл с break и веткой else?",
                "for x in [1, 2, 3]:\n    if x == 2:\n        print('found')\n        break\nelse:\n    print('not found')",
                "found",
                "Ветка else после цикла означает «не сработал break». Так как break выполнился при x == 2, else пропускается.",
                "if not any(x == 2 for x in [1, 2, 3]): print('not found')",
            ),
            _trap(
                "adonin-03-t2",
                "zip() молча обрезает длинный список",
                "Что вернёт zip() для списков разной длины?",
                "print(list(zip([1, 2, 3], ['a', 'b'])))",
                "[(1, 'a'), (2, 'b')]",
                "По умолчанию zip() останавливается, когда заканчивается самый короткий итерируемый объект. Для контроля используйте strict=True.",
                "list(zip([1, 2, 3], ['a', 'b'], strict=True))",
            ),
        ],
    }

    a04 = {
        "id": "adonin-04-recursion-stack",
        "title": "Рекурсия и стек вызовов (аналогия «Начало»)",
        "subtitle": "Адонин, Гл. 11.5: базовый случай, спуск и подъём в factorial(n)",
        "theory": {
            "keyIdea": "Рекурсивная функция вызывает саму себя с более простой задачей и ОБЯЗАТЕЛЬНО имеет базовый случай (точку остановки). Каждый вызов ждёт в стеке вызовов, как сон внутри сна.",
            "sections": [
                _sec(
                    "Простыми словами (Адонин, Гл. 11.5)",
                    "В книге Адонина рекурсия сравнивается с фильмом «Начало»: каждый новый вызов функции — как погружение на один уровень сна глубже. Чтобы вернуться в реальность, нужен базовый случай (момент пробуждения).\n"
                    "Для факториала 4! = 4 × 3! = 4 × 3 × 2! = 4 × 3 × 2 × 1! мы сначала спускаемся до 1, а потом поднимаемся обратно, перемножая ответы."
                ),
                _sec(
                    "Пример из книги с разбором",
                    "Классическая функция factorial(n) из раздела 11.5 книги Адонина (с безопасным базовым случаем n <= 1):",
                    code=(
                        "def factorial(n):\n"
                        "    if n <= 1:  # базовый случай (остановка)\n"
                        "        return 1\n"
                        "    return n * factorial(n - 1)  # рекурсивный шаг\n"
                        "\n"
                        "print(factorial(5))  # 120"
                    ),
                ),
                _sec(
                    "Под капотом и важные нюансы",
                    "• Каждый вложенный вызов кладёт отдельный кадр (frame) в стек памяти со своим значением n.\n"
                    "• В Python лимит глубины рекурсии по умолчанию ≈ 1000 вызовов — при переполнении возникает RecursionError.\n"
                    "• На практике рекурсия идеальна для деревьев и вложенных JSON (например, глубокое слияние словарей deep_merge в нашем модуле 10.4!)."
                ),
                _sec(
                    "Ошибки новичка и самопроверка",
                    "Ошибка 1: писать базовый случай if n == 1: вместо if n <= 1: — вызов factorial(0) уйдёт в -1, -2, -3... до RecursionError!\n"
                    "Ошибка 2: забыть return перед factorial(n - 1) — вернётся None, и n * None упадёт с TypeError.\n"
                    "Самопроверка: сколько кадров одновременно окажется в стеке при factorial(4)? (Ответ: 4 кадра: n=4, 3, 2, 1.)"
                ),
            ],
        },
        "debugger": {
            "title": "Спуск и подъём в factorial(4)",
            "code": [
                "def factorial(n):",
                "    if n <= 1:",
                "        return 1",
                "    return n * factorial(n - 1)",
                "ans = factorial(4)",
                "print(ans)",
            ],
            "steps": [
                {
                    "line": 5,
                    "explanation": "Вызываем factorial(4). Спускаемся в кадр n=4.",
                    "vars": [v_val("call", "'factorial(4)'", True)],
                    "heap": [h_list("0xA20", "стек вызовов (спуск)", [4], True)],
                    "stdout": [],
                },
                {
                    "line": 4,
                    "explanation": "n=4 > 1 → ждём factorial(3), затем factorial(2), пока не дойдём до базового случая n=1.",
                    "vars": [v_val("n", 1, True)],
                    "heap": [h_list("0xA20", "стек (n=4→3→2→1)", [4, 3, 2, 1], True, changed_idx=[3])],
                    "stdout": [],
                },
                {
                    "line": 3,
                    "explanation": "Базовый случай сработал! factorial(1) возвращает 1 наверх к кадру n=2 (получается 2 * 1 = 2).",
                    "vars": [v_val("ret", 2, True)],
                    "heap": [h_list("0xA20", "подъём (2 * 1 = 2)", [4, 3, 2], True)],
                    "stdout": [],
                },
                {
                    "line": 4,
                    "explanation": "Возвращаемся в кадр n=3 (3 * 2 = 6), затем в n=4 (4 * 6 = 24).",
                    "vars": [v_val("ans", 24, True)],
                    "heap": [h_list("0xA20", "подъём завершён", [24], True)],
                    "stdout": [],
                },
                {
                    "line": 6,
                    "explanation": "Итоговый результат 4! = 24 выведен на экран.",
                    "vars": [v_val("ans", 24)],
                    "heap": [],
                    "stdout": ["24"],
                },
            ],
        },
        "traps": [
            _trap(
                "adonin-04-t1",
                "if n == 1: при вызове factorial(0)",
                "Что случится, если вызвать версию из учебника с n = 0?",
                "def fact(n):\n    if n == 1: return 1\n    return n * fact(n - 1)\ntry:\n    fact(0)\nexcept RecursionError:\n    print('RecursionError')",
                "RecursionError",
                "0 != 1, поэтому функция уходит в -1, -2, -3... и переполняет стек вызовов. Всегда пишите if n <= 1: (и проверяйте n >= 0).",
                "def fact(n):\n    if n <= 1: return 1\n    return n * fact(n - 1)",
            ),
            _trap(
                "adonin-04-t2",
                "Рекурсивная сумма пустого списка",
                "Что произойдёт при вызове rsum([]) без проверки базового случая?",
                "def rsum(xs):\n    return xs[0] + rsum(xs[1:])\ntry:\n    print(rsum([]))\nexcept IndexError:\n    print('IndexError')",
                "IndexError",
                "Даже для непустого списка рекурсия всё равно дойдёт до пустого хвоста []. Обязательно добавляйте if not xs: return 0.",
                "def rsum(xs):\n    return 0 if not xs else xs[0] + rsum(xs[1:])",
            ),
        ],
    }

    mod1 = {
        "id": "Адонин-1",
        "title": "Адонин (Гл. 3–7, 9, 11) — База, строки, Regex и рекурсия",
        "description": "Понятная теория и примеры из книги А. М. Адонина «Профессия: Python-разработчик» (2025): объекты, регулярные выражения, zip/enumerate и рекурсия.",
        "lessons": [a01, a02, a03, a04],
    }

    # =========================================================
    # MODULE Адонин-2 — Свои исключения, инкапсуляция, @property и декораторы
    # =========================================================
    a05 = {
        "id": "adonin-05-custom-exceptions",
        "title": "Свои исключения: банковский счёт (InsufficientFundsError)",
        "subtitle": "Адонин, Гл. 12.4: наследование от Exception и порядок веток except",
        "theory": {
            "keyIdea": "Когда стандартных ошибок ValueError или TypeError не хватает для бизнес-логики, создают свой класс-наследник Exception. Понятное имя ошибки сразу объясняет, что случилось.",
            "sections": [
                _sec(
                    "Простыми словами (Адонин, Гл. 12.4)",
                    "В книге Адонина приводится пример банковского приложения: если на счёте 100, а пользователь просит снять 200, стандартный ValueError звучит размыто.\n"
                    "Поэтому мы объявляем собственное исключение InsufficientFundsError («Недостаточно средств»), унаследованное от Exception, и поднимаем его через raise."
                ),
                _sec(
                    "Пример из книги с разбором",
                    "Учебный код из раздела 12.4 книги Адонина — снятие денег с проверкой баланса:",
                    code=(
                        "class InsufficientFundsError(Exception):\n"
                        "    pass\n"
                        "\n"
                        "def withdraw_money(balance, amount):\n"
                        "    if amount > balance:\n"
                        "        raise InsufficientFundsError(f'Недостаточно средств: {balance} < {amount}')\n"
                        "    return balance - amount\n"
                        "\n"
                        "try:\n"
                        "    withdraw_money(100, 200)\n"
                        "except InsufficientFundsError as e:\n"
                        "    print(e)"
                    ),
                ),
                _sec(
                    "Под капотом и важные нюансы",
                    "• Python проверяет ветки except строго сверху вниз! Более узкую ошибку (InsufficientFundsError) всегда ставят ВЫШЕ общей (Exception).\n"
                    "• В нашем проекте my_rag_service по этому же принципу создан ToolSecurityError в app/tools.py — он сразу отличает нарушение безопасности от обычного сбоя."
                ),
                _sec(
                    "Ошибки новичка и самопроверка",
                    "Ошибка 1: поставить except Exception: перед except InsufficientFundsError: — вторая ветка никогда не выполнится.\n"
                    "Ошибка 2: создать class MyErr: без (Exception) — попытка raise MyErr() упадёт с TypeError.\n"
                    "Самопроверка: от какого класса нужно наследовать своё исключение? (Ответ: от Exception, не от BaseException.)"
                ),
            ],
        },
        "debugger": {
            "title": "Банковская операция и InsufficientFundsError",
            "code": [
                "class InsufficientFundsError(Exception):",
                "    pass",
                "def withdraw(balance, amount):",
                "    if amount > balance:",
                "        raise InsufficientFundsError('low balance')",
                "    return balance - amount",
                "try:",
                "    withdraw(100, 200)",
                "except InsufficientFundsError as e:",
                "    print('ERR:', e)",
            ],
            "steps": [
                {
                    "line": 1,
                    "explanation": "Объявляем собственный класс ошибки, наследуя от встроенного Exception.",
                    "vars": [v_val("InsufficientFundsError", "class", True)],
                    "heap": [],
                    "stdout": [],
                },
                {
                    "line": 8,
                    "explanation": "Внутри блока try вызываем withdraw(100, 200).",
                    "vars": [v_val("balance", 100, True), v_val("amount", 200, True)],
                    "heap": [],
                    "stdout": [],
                },
                {
                    "line": 5,
                    "explanation": "200 > 100 — условие True! Создаётся объект InsufficientFundsError('low balance') (0xA30) и поднимается вверх.",
                    "vars": [v_val("balance", 100), v_val("amount", 200), v_ref("exc", "0xA30", True)],
                    "heap": [h_obj("0xA30", "InsufficientFundsError", "исключение", [("args", "('low balance',)")], True)],
                    "stdout": [],
                },
                {
                    "line": 10,
                    "explanation": "Ветка except поймала объект в переменную e и корректно вывела сообщение без падения сервиса.",
                    "vars": [v_ref("e", "0xA30", True)],
                    "heap": [h_obj("0xA30", "InsufficientFundsError", "исключение", [("args", "('low balance',)")])],
                    "stdout": ["ERR: low balance"],
                },
            ],
        },
        "traps": [
            _trap(
                "adonin-05-t1",
                "except Exception перехватывает дочернюю ошибку раньше",
                "Какая ветка сработает при ошибке InsufficientFundsError?",
                "class InsufficientFundsError(Exception): pass\ntry:\n    raise InsufficientFundsError('нет денег')\nexcept Exception:\n    print('general')\nexcept InsufficientFundsError:\n    print('specific')",
                "general",
                "Python выбирает первую подходящую ветку сверху вниз. Поскольку InsufficientFundsError — наследник Exception, сработает общая ветка!",
                "except InsufficientFundsError: ...  # ставим ПЕРВОЙ!\nexcept Exception: ...",
            ),
            _trap(
                "adonin-05-t2",
                "raise класса без наследования от Exception",
                "Что произойдёт при попытке выбросить обычный класс как ошибку?",
                "class MyErr: pass\ntry:\n    raise MyErr()\nexcept TypeError:\n    print('TypeError: not BaseException')",
                "TypeError: not BaseException",
                "В Python можно поднимать через raise только экземпляры подклассов BaseException (обычно наследуют от Exception).",
                "class MyErr(Exception): pass",
            ),
        ],
    }

    a06 = {
        "id": "adonin-06-encapsulation-flatiron",
        "title": "Инкапсуляция: _protected, __private и утюг Flatiron",
        "subtitle": "Адонин, Гл. 13.4–13.5: скрытие внутренней логики и name mangling",
        "theory": {
            "keyIdea": "Инкапсуляция объединяет данные и методы в объекте и прячет внутреннюю «кухню» за простым интерфейсом. Двойное подчёркивание __attr включает переименование (name mangling) в _ClassName__attr.",
            "sections": [
                _sec(
                    "Простыми словами (Адонин, Гл. 13.4–13.5)",
                    "В книге Адонина класс Flatiron («Утюг», Листинги 13.13–13.14) показывает суть инкапсуляции: пользователь нажимает единственную публичную кнопку turn_on(), а внутренние методы __power_supply_on(), __lamp_on(), __checking_temperature() и __turn_off() скрыты двойным подчёркиванием.\n"
                    "В главе 13.5 (Листинг 13.17) на примере Bank_account показаны геттер get_balance() и сеттер set_balance() для приватного поля __balance, а в отладчике ниже мы разберём тот же механизм name mangling на компактном атрибуте __temp."
                ),
                _sec(
                    "Пример из книги с разбором",
                    "Утюг Flatiron + защита приватного атрибута __temp через name mangling:",
                    code=(
                        "class Flatiron:\n"
                        "    def __init__(self):\n"
                        "        self.__temp = 150  # в __dict__ станет '_Flatiron__temp'\n"
                        "    def turn_on(self):\n"
                        "        self.power_supply_on()\n"
                        "        self.checking_temperature()\n"
                        "    def power_supply_on(self):\n"
                        "        print('Подача тока')\n"
                        "    def checking_temperature(self):\n"
                        "        print(f'Температура: {self.__temp}C')\n"
                        "\n"
                        "iron = Flatiron()\n"
                        "iron.turn_on()"
                    ),
                ),
                _sec(
                    "Под капотом и важные нюансы",
                    "• Одно подчёркивание (_internal) — вежливая договорённость «не трогай снаружи».\n"
                    "• Два подчёркивания (__temp) — Python сам переименовывает ключ в self.__dict__ на '_Flatiron__temp', чтобы случайное имя в подклассе не перезаписало его.\n"
                    "• В ИИ-сервисе инкапсуляция прячет SQLite-соединение, LRU-кэш и лимиты внутри ServiceContainer (app/api.py)."
                ),
                _sec(
                    "Ошибки новичка и самопроверка",
                    "Ошибка 1: думать, что __temp полностью недоступен — он просто переименован в _Flatiron__temp.\n"
                    "Ошибка 2: написать iron.__temp = 999 снаружи — это НЕ изменит настоящую температуру, а молча создаст новый ключ '__temp'!\n"
                    "Самопроверка: под каким ключом __temp лежит в iron.__dict__? (Ответ: '_Flatiron__temp'.)"
                ),
            ],
        },
        "debugger": {
            "title": "Flatiron и name mangling в __dict__",
            "code": [
                "class Flatiron:",
                "    def __init__(self):",
                "        self.__temp = 150",
                "    def turn_on(self):",
                "        return self.__temp",
                "iron = Flatiron()",
                "t = iron.turn_on()",
                "print(t, list(iron.__dict__.keys()))",
            ],
            "steps": [
                {
                    "line": 6,
                    "explanation": "Создаётся экземпляр iron (0xA40) и вызывается __init__.",
                    "vars": [v_ref("iron", "0xA40", True)],
                    "heap": [h_obj("0xA40", "Flatiron", "iron.__dict__", [], True)],
                    "stdout": [],
                },
                {
                    "line": 3,
                    "explanation": "Из-за двойного подчёркивания __temp Python сохраняет ключ как '_Flatiron__temp': 150.",
                    "vars": [v_ref("iron", "0xA40")],
                    "heap": [h_obj("0xA40", "Flatiron", "iron.__dict__", [("_Flatiron__temp", 150)], True, changed_keys=["_Flatiron__temp"])],
                    "stdout": [],
                },
                {
                    "line": 7,
                    "explanation": "Метод turn_on() внутри класса читает self.__temp → Python автоматически ищет '_Flatiron__temp' и возвращает 150.",
                    "vars": [v_ref("iron", "0xA40"), v_val("t", 150, True)],
                    "heap": [h_obj("0xA40", "Flatiron", "iron.__dict__", [("_Flatiron__temp", 150)])],
                    "stdout": [],
                },
                {
                    "line": 8,
                    "explanation": "Выводим температуру и реальные ключи __dict__: виден '_Flatiron__temp'.",
                    "vars": [v_val("t", 150), v_ref("iron", "0xA40")],
                    "heap": [h_obj("0xA40", "Flatiron", "iron.__dict__", [("_Flatiron__temp", 150)])],
                    "stdout": ["150 ['_Flatiron__temp']"],
                },
            ],
        },
        "traps": [
            _trap(
                "adonin-06-t1",
                "Прямой доступ к __temp даёт AttributeError",
                "Что случится при обращении к iron.__temp снаружи класса?",
                "class Flatiron:\n    def __init__(self):\n        self.__temp = 150\niron = Flatiron()\nprint(iron.__temp)",
                "AttributeError: 'Flatiron' object has no attribute '__temp'",
                "Python переименовал атрибут в _Flatiron__temp (name mangling). Для безопасного доступа делайте метод или @property.",
                "@property\ndef temp(self): return self.__temp",
            ),
            _trap(
                "adonin-06-t2",
                "Присваивание iron.__temp = 99 не меняет внутреннее поле!",
                "Что вернёт метод get_temp() после iron.__temp = 99 снаружи?",
                "class Flatiron:\n    def __init__(self): self.__temp = 150\n    def get_temp(self): return self.__temp\niron = Flatiron()\niron.__temp = 99\nprint(iron.get_temp())",
                "150",
                "Снаружи класса присваивание iron.__temp = 99 создало НОВЫЙ публичный ключ '__temp' в __dict__, не затронув '_Flatiron__temp'!",
                "iron.set_temp(99)  # через метод или сеттер @property",
            ),
        ],
    }

    a07 = {
        "id": "adonin-07-property-circle",
        "title": "Декоратор @property: геттер, сеттер и класс Circle",
        "subtitle": "Адонин, Гл. 14.5: проверка данных при записи как к обычному атрибуту",
        "theory": {
            "keyIdea": "@property позволяет обращаться к методу без скобок (circle.radius), а @radius.setter — проверять новые значения (например, запрещать отрицательный радиус) прямо при присваивании!",
            "sections": [
                _sec(
                    "Простыми словами (Адонин, Гл. 14.5)",
                    "В книге Адонина декоратор @property сравнивают с «умным фасадом» инкапсуляции: снаружи вы пишете привычно circle.radius = 15, но под капотом запускается функция-сеттер с проверкой value > 0.\n"
                    "Три роли @property: геттер (чтение), сеттер (изменение с валидацией) и делитер (удаление)."
                ),
                _sec(
                    "Пример из книги с разбором",
                    "Листинг 14.17 из книги Адонина — класс Circle с валидацией радиуса:",
                    code=(
                        "class Circle:\n"
                        "    def __init__(self, radius):\n"
                        "        self._radius = radius  # хранилище с _подчёркиванием!\n"
                        "    @property\n"
                        "    def radius(self):\n"
                        "        return self._radius\n"
                        "    @radius.setter\n"
                        "    def radius(self, value):\n"
                        "        if value > 0:\n"
                        "            self._radius = value\n"
                        "        else:\n"
                        "            raise ValueError('Радиус должен быть положительным')\n"
                        "\n"
                        "c = Circle(12)\n"
                        "c.radius = 15\n"
                        "print(c.radius)  # 15"
                    ),
                ),
                _sec(
                    "Под капотом и важные нюансы",
                    "• Настоящее число лежит в приватном поле self._radius, а radius — это свойство-диспетчер.\n"
                    "• Если в __init__ написать self.radius = radius, валидация сработает даже при создании объекта Circle(-5)!"
                ),
                _sec(
                    "Ошибки новичка и самопроверка",
                    "Ошибка 1: написать внутри @radius.setter строку self.radius = value вместо self._radius = value — сеттер вызовет сам себя бесконечно (RecursionError)!\n"
                    "Ошибка 2: объявить @property без @radius.setter и пытаться записать значение — AttributeError.\n"
                    "Самопроверка: почему для хранения значения внутри класса используют _radius? (Ответ: чтобы не зациклить обращение к свойству radius.)"
                ),
            ],
        },
        "debugger": {
            "title": "Чтение и валидация через @property Circle",
            "code": [
                "class Circle:",
                "    def __init__(self, radius):",
                "        self._radius = radius",
                "    @property",
                "    def radius(self):",
                "        return self._radius",
                "    @radius.setter",
                "    def radius(self, value):",
                "        if value <= 0:",
                "            raise ValueError('bad radius')",
                "        self._radius = value",
                "c = Circle(12)",
                "c.radius = 15",
                "print(c.radius)",
            ],
            "steps": [
                {
                    "line": 12,
                    "explanation": "Создаём объект Circle(12) (0xA50) → __init__ записывает _radius = 12.",
                    "vars": [v_ref("c", "0xA50", True)],
                    "heap": [h_obj("0xA50", "Circle", "c.__dict__", [("_radius", 12)], True)],
                    "stdout": [],
                },
                {
                    "line": 13,
                    "explanation": "Присваивание c.radius = 15 вызывает не прямую запись, а метод @radius.setter(c, 15).",
                    "vars": [v_ref("c", "0xA50"), v_val("value", 15, True)],
                    "heap": [h_obj("0xA50", "Circle", "c.__dict__", [("_radius", 12)])],
                    "stdout": [],
                },
                {
                    "line": 11,
                    "explanation": "Проверка 15 <= 0 ложна — обновляем защищённое поле self._radius = 15.",
                    "vars": [v_ref("c", "0xA50"), v_val("value", 15)],
                    "heap": [h_obj("0xA50", "Circle", "c.__dict__", [("_radius", 15)], True, changed_keys=["_radius"])],
                    "stdout": [],
                },
                {
                    "line": 14,
                    "explanation": "Чтение c.radius вызывает геттер и печатает 15.",
                    "vars": [v_ref("c", "0xA50")],
                    "heap": [h_obj("0xA50", "Circle", "c.__dict__", [("_radius", 15)])],
                    "stdout": ["15"],
                },
            ],
        },
        "traps": [
            _trap(
                "adonin-07-t1",
                "self.radius = value внутри сеттера вызывает RecursionError",
                "Почему этот сеттер падает при попытке записать радиус?",
                "class C:\n    @property\n    def radius(self): return self._r\n    @radius.setter\n    def radius(self, v):\n        self.radius = v\nc = C()\ntry:\n    c.radius = 5\nexcept RecursionError:\n    print('RecursionError')",
                "RecursionError",
                "Внутри сеттера self.radius = v снова вызывает этот же сеттер бесконечно! Писать нужно в отдельное поле self._r = v.",
                "@radius.setter\ndef radius(self, v): self._r = v",
            ),
            _trap(
                "adonin-07-t2",
                "Запись в @property без сеттера",
                "Что случится, если у свойства есть только геттер?",
                "class C:\n    @property\n    def radius(self): return 10\nc = C()\nc.radius = 20",
                "AttributeError: property 'radius' of 'C' object has no setter",
                "Без @radius.setter свойство является read-only (только для чтения).",
                "@radius.setter\ndef radius(self, v): self._r = v",
            ),
        ],
    }

    a08 = {
        "id": "adonin-08-closures-decorators-args",
        "title": "Замыкания, цепочка декораторов и декораторы с аргументами",
        "subtitle": "Адонин, Гл. 14.1–14.4: nonlocal, @timer + @upakovka для podarok() и @log_args",
        "theory": {
            "keyIdea": "Замыкание запоминает переменные внешней функции даже после её завершения. Несколько декораторов над функцией работают как матрёшка: нижний оборачивает функцию первым, а при вызове верхний стартует первым!",
            "sections": [
                _sec(
                    "Простыми словами (Адонин, Гл. 14.1–14.4)",
                    "В книге Адонина цепочка декораторов показана на запоминающемся примере (Листинг 14.10): функция podarok() печатает 'Работает функция шуруповёрт', @upakovka заворачивает подарок, а @timer сверху замеряет время.\n"
                    "Запись @timer над @upakovka означает podarok = timer(upakovka(podarok))."
                ),
                _sec(
                    "Пример из книги с разбором",
                    "Упаковка подарка «шуруповёрт» и замыкание-счётчик с nonlocal:",
                    code=(
                        "def upakovka(fn):\n"
                        "    def wrap(*args, **kwargs):\n"
                        "        print('Упаковываем...')\n"
                        "        return fn(*args, **kwargs)\n"
                        "    return wrap\n"
                        "\n"
                        "def timer(fn):\n"
                        "    def wrap(*args, **kwargs):\n"
                        "        print('Старт таймера')\n"
                        "        return fn(*args, **kwargs)\n"
                        "    return wrap\n"
                        "\n"
                        "@timer\n"
                        "@upakovka\n"
                        "def podarok():\n"
                        "    print('Шуруповёрт!')"
                    ),
                ),
                _sec(
                    "Под капотом и важные нюансы",
                    "• Применяются снизу вверх (сначала upakovka, потом timer), а вызываются снаружи внутрь (сначала 'Старт таймера', потом 'Упаковываем...', потом 'Шуруповёрт!').\n"
                    "• Для декоратора с аргументами (например, @retry_transient(max_attempts=3) в my_rag_service) нужен ещё один внешний уровень функции-фабрики."
                ),
                _sec(
                    "Ошибки новичка и самопроверка",
                    "Ошибка 1: изменять переменную внешней функции в замыкании (count += 1) без nonlocal count — UnboundLocalError.\n"
                    "Ошибка 2: забыть return перед fn(*args, **kwargs) внутри wrapper — функция начнёт возвращать None.\n"
                    "Самопроверка: что выведется первым при @timer над @upakovka над podarok()? (Ответ: 'Старт таймера', ведь timer — внешняя обёртка.)"
                ),
            ],
        },
        "debugger": {
            "title": "Матрёшка @timer над @upakovka на podarok()",
            "code": [
                "log = []",
                "def upakovka(fn):",
                "    def w(): log.append('wrap'); return fn()",
                "    return w",
                "def timer(fn):",
                "    def w(): log.append('timer'); return fn()",
                "    return w",
                "@timer",
                "@upakovka",
                "def podarok(): log.append('drill')",
                "podarok()",
                "print(log)",
            ],
            "steps": [
                {
                    "line": 9,
                    "explanation": "Сначала применяется нижний декоратор @upakovka: возвращает обёртку w_wrap вокруг podarok.",
                    "vars": [v_val("step", "'upakovka(podarok)'", True)],
                    "heap": [h_list("0xA60", "log", [], True)],
                    "stdout": [],
                },
                {
                    "line": 8,
                    "explanation": "Затем верхний @timer оборачивает w_wrap в w_timer. Теперь имя podarok указывает на w_timer.",
                    "vars": [v_val("step", "'timer(w_wrap)'", True)],
                    "heap": [h_list("0xA60", "log", [])],
                    "stdout": [],
                },
                {
                    "line": 6,
                    "explanation": "Вызов podarok() стартует снаружи внутрь: w_timer добавляет 'timer' и вызывает w_wrap.",
                    "vars": [v_ref("log", "0xA60")],
                    "heap": [h_list("0xA60", "log", ["'timer'"], True, changed_idx=[0])],
                    "stdout": [],
                },
                {
                    "line": 3,
                    "explanation": "w_wrap добавляет 'wrap' и вызывает исходный podarok, который добавляет 'drill'.",
                    "vars": [v_ref("log", "0xA60")],
                    "heap": [h_list("0xA60", "log", ["'timer'", "'wrap'", "'drill'"], True, changed_idx=[1, 2])],
                    "stdout": [],
                },
                {
                    "line": 12,
                    "explanation": "Порядок выполнения всегда снаружи внутрь: ['timer', 'wrap', 'drill'].",
                    "vars": [v_ref("log", "0xA60")],
                    "heap": [h_list("0xA60", "log", ["'timer'", "'wrap'", "'drill'"])],
                    "stdout": ["['timer', 'wrap', 'drill']"],
                },
            ],
        },
        "traps": [
            _trap(
                "adonin-08-t1",
                "Порядок двух декораторов @A над @B",
                "В каком порядке напечатаются метки при вызове f()?",
                "def A(fn):\n    def w(): print('A'); fn()\n    return w\ndef B(fn):\n    def w(): print('B'); fn()\n    return w\n@A\n@B\ndef f(): print('f')\nf()",
                "A\nB\nf",
                "Сборка идёт снизу вверх (A(B(f))), поэтому A оказывается внешней обёрткой и при вызове запускается первой.",
                "# Меняйте порядок @-строк, если нужна обратная очерёдность",
            ),
            _trap(
                "adonin-08-t2",
                "Замыкание без nonlocal падает с UnboundLocalError",
                "Почему count += 1 внутри внутренней функции ломает замыкание?",
                "def make():\n    count = 0\n    def inc():\n        count += 1\n        return count\n    return inc\nprint(make()())",
                "UnboundLocalError: cannot access local variable 'count' where it is not associated with a value",
                "Оператор += заставляет Python считать count локальной переменной внутри inc(). Нужна строка nonlocal count.",
                "def inc():\n    nonlocal count\n    count += 1",
            ),
        ],
    }

    mod2 = {
        "id": "Адонин-2",
        "title": "Адонин (Гл. 12–14) — Свои исключения, инкапсуляция, @property и декораторы",
        "description": "Примеры из книги Адонина: банковский счёт InsufficientFundsError, утюг Flatiron, круг Circle (@property) и упаковка podarok().",
        "lessons": [a05, a06, a07, a08],
    }

    # =========================================================
    # MODULE Адонин-3 — Магические методы, наследование, __slots__ и полиморфизм
    # =========================================================
    a09 = {
        "id": "adonin-09-dunder-coords-missing",
        "title": "Магические методы: Coordinates (__add__, __repr__) и Slovar (__missing__)",
        "subtitle": "Адонин, Гл. 15.1–15.5, 15.7: своя арифметика, вывод без 0x7f... и умный dict",
        "theory": {
            "keyIdea": "Специальные (dunder) методы вроде __add__, __repr__ и __missing__ позволяют вашим классам работать как встроенные типы Python: складываться через +, красиво печататься и обрабатывать отсутствующие ключи словаря.",
            "sections": [
                _sec(
                    "Простыми словами (Адонин, Гл. 15.1–15.5, 15.7)",
                    "Без метода __repr__ Python печатает непонятный адрес объекта вроде <Coordinates object at 0x00000159...>.\n"
                    "Определив __add__(self, other), мы учим оператор + складывать координаты, а __missing__(self, key) в наследнике dict срабатывает, когда ключа нет."
                ),
                _sec(
                    "Пример из книги с разбором",
                    "Coordinates (Гл. 15.2) и Slovar (Листинг 15.14) из книги Адонина:",
                    code=(
                        "class Coordinates:\n"
                        "    def __init__(self, x, y):\n"
                        "        self.x, self.y = x, y\n"
                        "    def __add__(self, other):\n"
                        "        return Coordinates(self.x + other.x, self.y + other.y)\n"
                        "    def __repr__(self):\n"
                        "        return f'({self.x}, {self.y})'\n"
                        "\n"
                        "class Slovar(dict):\n"
                        "    def __missing__(self, key):\n"
                        "        return f'Ключ {key} отсутствует'\n"
                        "\n"
                        "print(Coordinates(10, 10) + Coordinates(5, 5))  # (15, 15)\n"
                        "print(Slovar({'A': 1})['C'])  # Ключ C отсутствует"
                    ),
                ),
                _sec(
                    "Под капотом и важные нюансы",
                    "• __add__ должен возвращать НОВЫЙ объект, а не менять self.x напрямую — иначе p1 + p2 незаметно сломает точку p1!\n"
                    "• Внутри списков [obj] и словарей Python ВСЕГДА вызывает __repr__, даже если вы переопределили __str__.\n"
                    "• __missing__ вызывается только при доступе через d[key] (метод d.get(key) его не вызывает)."
                ),
                _sec(
                    "Ошибки новичка и самопроверка",
                    "Ошибка 1: реализовать __str__, но забыть __repr__ — в списке print([p]) снова появится адрес памяти.\n"
                    "Ошибка 2: мутировать self в __add__ вместо return Coordinates(...).\n"
                    "Самопроверка: что вернёт Slovar({'A': 1})['C']? (Ответ: 'Ключ C отсутствует' вместо KeyError.)"
                ),
            ],
        },
        "debugger": {
            "title": "Сложение точек Coordinates и Slovar.__missing__",
            "code": [
                "class Coordinates:",
                "    def __init__(self, x, y): self.x, self.y = x, y",
                "    def __add__(self, o): return Coordinates(self.x + o.x, self.y + o.y)",
                "    def __repr__(self): return f'({self.x}, {self.y})'",
                "class Slovar(dict):",
                "    def __missing__(self, k): return f'Ключ {k} отсутствует'",
                "p1 = Coordinates(10, 10)",
                "p2 = Coordinates(5, 5)",
                "p3 = p1 + p2",
                "s = Slovar({'A': 1})",
                "print(p3, s['C'])",
            ],
            "steps": [
                {
                    "line": 7,
                    "explanation": "Создаём две точки p1 (10, 10) и p2 (5, 5) — пока отдельные объекты.",
                    "vars": [v_ref("p1", "0xA70", True)],
                    "heap": [h_obj("0xA70", "Coordinates", "p1", [("x", 10), ("y", 10)], True)],
                    "stdout": [],
                },
                {
                    "line": 9,
                    "explanation": "Оператор + вызывает p1.__add__(p2) и создаёт НОВЫЙ объект p3 (0xA72), не меняя p1 и p2!",
                    "vars": [v_ref("p1", "0xA70"), v_ref("p2", "0xA71"), v_ref("p3", "0xA72", True)],
                    "heap": [
                        h_obj("0xA70", "Coordinates", "p1", [("x", 10), ("y", 10)]),
                        h_obj("0xA71", "Coordinates", "p2", [("x", 5), ("y", 5)]),
                        h_obj("0xA72", "Coordinates", "p3", [("x", 15), ("y", 15)], True),
                    ],
                    "stdout": [],
                },
                {
                    "line": 10,
                    "explanation": "Создаём словарь Slovar (0xA73) с единственным ключом 'A'.",
                    "vars": [v_ref("p3", "0xA72"), v_ref("s", "0xA73", True)],
                    "heap": [
                        h_obj("0xA72", "Coordinates", "p3", [("x", 15), ("y", 15)]),
                        h_dict("0xA73", "Slovar s", [("'A'", 1)], True),
                    ],
                    "stdout": [],
                },
                {
                    "line": 11,
                    "explanation": "print вызывает p3.__repr__() → (15, 15), а s['C'] вызывает __missing__('C') → 'Ключ C отсутствует'.",
                    "vars": [v_ref("p3", "0xA72"), v_ref("s", "0xA73")],
                    "heap": [
                        h_obj("0xA72", "Coordinates", "p3", [("x", 15), ("y", 15)]),
                        h_dict("0xA73", "Slovar s", [("'A'", 1)]),
                    ],
                    "stdout": ["(15, 15) Ключ C отсутствует"],
                },
            ],
        },
        "traps": [
            _trap(
                "adonin-09-t1",
                "Внутри списка вызывается __repr__, а не __str__",
                "Что напечатает print([Pt()]) при определённых __str__ и __repr__?",
                "class Pt:\n    def __str__(self): return 'STR'\n    def __repr__(self): return 'REPR'\nprint([Pt()])",
                "[REPR]",
                "Контейнеры (list, tuple, dict) всегда используют __repr__ для своих элементов. Определяйте __repr__ в первую очередь!",
                "def __repr__(self): return f'Pt({self.x}, {self.y})'",
            ),
            _trap(
                "adonin-09-t2",
                "Мутация self внутри __add__ портит исходный объект",
                "Почему p1 изменился после p3 = p1 + p2?",
                "class P:\n    def __init__(self, x): self.x = x\n    def __add__(self, o):\n        self.x += o.x\n        return self\np1, p2 = P(10), P(5)\np3 = p1 + p2\nprint(p1.x)",
                "15",
                "Арифметика + не должна менять левый операнд! Возвращайте новый экземпляр P(self.x + o.x).",
                "def __add__(self, o): return P(self.x + o.x)",
            ),
        ],
    }

    a10 = {
        "id": "adonin-10-dunder-iter-context",
        "title": "Свой итератор (__iter__/__next__) и контекст (__enter__/__exit__)",
        "subtitle": "Адонин, Гл. 15.6, 15.8: протокол цикла for и класс Resource с with",
        "theory": {
            "keyIdea": "Цикл for вызывает __iter__() и затем многократно __next__() до исключения StopIteration. А конструкция with вызывает __enter__() при входе и __exit__() гарантированно при выходе — даже если произошла ошибка!",
            "sections": [
                _sec(
                    "Простыми словами (Адонин, Гл. 15.6, 15.8)",
                    "Менеджер контекста with нужен, чтобы автоматически закрывать файлы, сетевые соединения и транзакции БД (вместо длинного try/finally).\n"
                    "В книге Адонина класс Resource (Листинг 15.18) симулирует открытие и закрытие ресурса и показывает, что __exit__ получает (exc_type, exc_value, traceback)."
                ),
                _sec(
                    "Пример из книги с разбором",
                    "Класс Resource (Адонин, Гл. 15.8) и простой итератор-счётчик:",
                    code=(
                        "class Resource:\n"
                        "    def __enter__(self):\n"
                        "        print('Ресурс открыт')\n"
                        "        return self\n"
                        "    def __exit__(self, exc_type, exc_value, traceback):\n"
                        "        print('Ресурс закрыт')\n"
                        "        return False  # False = НЕ глушить исключение!\n"
                        "\n"
                        "with Resource() as r:\n"
                        "    print('Работаем')"
                    ),
                ),
                _sec(
                    "Под капотом и важные нюансы",
                    "• Если __exit__ возвращает True — он ПОДАВЛЯЕТ (глотает) ошибку из блока with! Обычно возвращают False (или None), чтобы реальный баг не исчез молча.\n"
                    "• В my_rag_service по этому протоколу работает `with file_path.open(...) as f:` — дескриптор файла никогда не утекает."
                ),
                _sec(
                    "Ошибки новичка и самопроверка",
                    "Ошибка 1: забыть return self в __enter__() — переменная после as r станет None.\n"
                    "Ошибка 2: написать return True в __exit__() и случайно скрыть настоящие исключения.\n"
                    "Самопроверка: какое исключение останавливает цикл for у итератора? (Ответ: StopIteration.)"
                ),
            ],
        },
        "debugger": {
            "title": "Жизненный цикл Resource в блоке with",
            "code": [
                "class Resource:",
                "    def __init__(self): self.open = False",
                "    def __enter__(self):",
                "        self.open = True",
                "        return self",
                "    def __exit__(self, et, ev, tb):",
                "        self.open = False",
                "        return False",
                "with Resource() as r:",
                "    inside = r.open",
                "print(inside, r.open)",
            ],
            "steps": [
                {
                    "line": 9,
                    "explanation": "Создаётся объект Resource (0xA80) с open=False и вызывается __enter__().",
                    "vars": [v_ref("r", "0xA80", True)],
                    "heap": [h_obj("0xA80", "Resource", "r", [("open", "False")], True)],
                    "stdout": [],
                },
                {
                    "line": 4,
                    "explanation": "__enter__() ставит self.open = True и возвращает self в переменную r.",
                    "vars": [v_ref("r", "0xA80")],
                    "heap": [h_obj("0xA80", "Resource", "r", [("open", "True")], True, changed_keys=["open"])],
                    "stdout": [],
                },
                {
                    "line": 10,
                    "explanation": "Внутри блока with: r.open равно True, сохраняем inside = True.",
                    "vars": [v_ref("r", "0xA80"), v_val("inside", "True", True)],
                    "heap": [h_obj("0xA80", "Resource", "r", [("open", "True")])],
                    "stdout": [],
                },
                {
                    "line": 7,
                    "explanation": "При выходе из блока with Python автоматически вызывает __exit__() → self.open = False.",
                    "vars": [v_ref("r", "0xA80"), v_val("inside", "True")],
                    "heap": [h_obj("0xA80", "Resource", "r", [("open", "False")], True, changed_keys=["open"])],
                    "stdout": [],
                },
                {
                    "line": 11,
                    "explanation": "Итог: внутри блока ресурс был открыт, после выхода — гарантированно закрыт (True False).",
                    "vars": [v_val("inside", "True"), v_ref("r", "0xA80")],
                    "heap": [h_obj("0xA80", "Resource", "r", [("open", "False")])],
                    "stdout": ["True False"],
                },
            ],
        },
        "traps": [
            _trap(
                "adonin-10-t1",
                "return True в __exit__ молча глотает ошибку!",
                "Почему ZeroDivisionError не остановил программу?",
                "class Swallow:\n    def __enter__(self): return self\n    def __exit__(self, et, ev, tb): return True\nwith Swallow():\n    1 / 0\nprint('still alive')",
                "still alive",
                "Возврат True из __exit__ сообщает Python, что ошибка полностью обработана. Возвращайте False, если не хотите прятать сбои.",
                "def __exit__(self, et, ev, tb):\n    cleanup()\n    return False",
            ),
            _trap(
                "adonin-10-t2",
                "Забыли return self в __enter__",
                "Чему равна переменная r внутри with Bad() as r:?",
                "class Bad:\n    def __enter__(self): pass\n    def __exit__(self, *a): return False\nwith Bad() as r:\n    print(r)",
                "None",
                "В переменную после слова as записывается именно то, что вернул метод __enter__(). Без return это None.",
                "def __enter__(self): return self",
            ),
        ],
    }

    a11 = {
        "id": "adonin-11-inheritance-super-poly",
        "title": "Наследование, super() и полиморфизм (Ульрик и animal_sound)",
        "subtitle": "Адонин, Гл. 16.1–16.4, 16.6: расширение родителя и единый интерфейс",
        "theory": {
            "keyIdea": "Наследование позволяет переиспользовать код родительского класса, super() — вызвать метод родителя без дублирования, а полиморфизм — работать с разными объектами через одну общую команду.",
            "sections": [
                _sec(
                    "Простыми словами (Адонин, Гл. 16.1–16.4, 16.6)",
                    "В книге Адонина герой Ульрик класса Warrior (Листинг 16.14) наследует Character: в методе sword_skill() он сначала вызывает родительский super().sword_skill(), а потом добавляет удар двумя мечами.\n"
                    "Полиморфизм объясняется на функции animal_sound(animal) (Листинг 16.20): одна команда вызывает make_sound() у кошки ('Мяу'), собаки ('Гав') и утки ('Кря')!"
                ),
                _sec(
                    "Пример из книги с разбором",
                    "Объединённый пример из главы 16 книги Адонина — Ульрик + полиморфизм:",
                    code=(
                        "class Character:\n"
                        "    def sword_skill(self):\n"
                        "        return 'Я могу сражаться'\n"
                        "\n"
                        "class Warrior(Character):\n"
                        "    def sword_skill(self):\n"
                        "        return super().sword_skill() + ' + двумя мечами'\n"
                        "\n"
                        "class Cat:\n"
                        "    def make_sound(self): return 'Мяу'\n"
                        "class Duck:\n"
                        "    def make_sound(self): return 'Кря'\n"
                        "def animal_sound(animal):\n"
                        "    return animal.make_sound()"
                    ),
                ),
                _sec(
                    "Под капотом и важные нюансы",
                    "• В Python полиморфизм называется «утиной типизацией» (duck typing): важен не родитель класса, а наличие нужного метода make_sound().\n"
                    "• В ИИ-сервисе полиморфизм позволяет легко менять локальный LLMClient на облачный OpenAI или Ollama: у всех один метод generate()!"
                ),
                _sec(
                    "Ошибки новичка и самопроверка",
                    "Ошибка 1: переопределить __init__ в наследнике и забыть super().__init__(...) — пропадут атрибуты родителя!\n"
                    "Ошибка 2: проверять тип через type(x) is Character вместо isinstance(x, Character) — наследники не пройдут проверку.\n"
                    "Самопроверка: что вернёт isinstance(Warrior(), Character)? (Ответ: True, потому что Warrior — потомок Character.)"
                ),
            ],
        },
        "debugger": {
            "title": "Вызов super().sword_skill() и полиморфизм",
            "code": [
                "class Character:",
                "    def sword_skill(self): return 'базовый удар'",
                "class Warrior(Character):",
                "    def sword_skill(self): return super().sword_skill() + ' + 2 меча'",
                "class Cat:",
                "    def make_sound(self): return 'Мяу'",
                "class Duck:",
                "    def make_sound(self): return 'Кря'",
                "ulrik = Warrior()",
                "skill = ulrik.sword_skill()",
                "sounds = [a.make_sound() for a in (Cat(), Duck())]",
                "print(skill, sounds)",
            ],
            "steps": [
                {
                    "line": 9,
                    "explanation": "Создаём персонажа ulrik (0xA90) класса Warrior (наследник Character).",
                    "vars": [v_ref("ulrik", "0xA90", True)],
                    "heap": [h_obj("0xA90", "Warrior", "ulrik", [("__base__", "Character")], True)],
                    "stdout": [],
                },
                {
                    "line": 10,
                    "explanation": "ulrik.sword_skill() вызывает метод родителя через super() и доклеивает ' + 2 меча'.",
                    "vars": [v_ref("ulrik", "0xA90"), v_val("skill", "'базовый удар + 2 меча'", True)],
                    "heap": [h_obj("0xA90", "Warrior", "ulrik", [("__base__", "Character")])],
                    "stdout": [],
                },
                {
                    "line": 11,
                    "explanation": "Полиморфизм: один и тот же вызов a.make_sound() возвращает 'Мяу' для Cat и 'Кря' для Duck.",
                    "vars": [v_val("skill", "'базовый удар + 2 меча'"), v_ref("sounds", "0xA91", True)],
                    "heap": [h_list("0xA91", "sounds", ["'Мяу'", "'Кря'"], True)],
                    "stdout": [],
                },
                {
                    "line": 12,
                    "explanation": "Печатаем результат: базовый удар + 2 меча ['Мяу', 'Кря'].",
                    "vars": [v_val("skill", "'базовый удар + 2 меча'"), v_ref("sounds", "0xA91")],
                    "heap": [h_list("0xA91", "sounds", ["'Мяу'", "'Кря'"])],
                    "stdout": ["базовый удар + 2 меча ['Мяу', 'Кря']"],
                },
            ],
        },
        "traps": [
            _trap(
                "adonin-11-t1",
                "Забыли super().__init__() в дочернем классе",
                "Почему у ulrik нет атрибута hp?",
                "class Base:\n    def __init__(self): self.hp = 100\nclass Warrior(Base):\n    def __init__(self): self.sword = True\nu = Warrior()\nprint(u.hp)",
                "AttributeError: 'Warrior' object has no attribute 'hp'",
                "Переопределённый __init__ полностью заменяет родительский. Вызовите super().__init__() первой строкой!",
                "class Warrior(Base):\n    def __init__(self):\n        super().__init__()\n        self.sword = True",
            ),
            _trap(
                "adonin-11-t2",
                "type(obj) is Base vs isinstance(obj, Base)",
                "Почему первая проверка True, а вторая False?",
                "class Base: pass\nclass Sub(Base): pass\nx = Sub()\nprint(isinstance(x, Base), type(x) is Base)",
                "True False",
                "type(x) проверяет только точный класс, игнорируя наследование. Для проверок иерархии используйте isinstance().",
                "isinstance(x, Base)",
            ),
        ],
    }

    a12 = {
        "id": "adonin-12-slots-memory",
        "title": "Атрибут __slots__: экономия памяти без __dict__",
        "subtitle": "Адонин, Гл. 16.5: сравнение Without_slots и With_slots для Ульрика",
        "theory": {
            "keyIdea": "Обычный объект Python хранит атрибуты в отдельном словаре __dict__, который тратит дополнительную память. __slots__ = ('name', 'age') заменяет словарь фиксированной структурой — это экономит память на миллионах объектов!",
            "sections": [
                _sec(
                    "Простыми словами (Адонин, Гл. 16.5)",
                    "Представьте, что у каждого персонажа игры есть всего 2 поля: имя и возраст. По умолчанию Python всё равно заводит для него целый «шкаф» (__dict__) с запасом на десятки будущих полей.\n"
                    "Указав __slots__ = ('name', 'age'), мы даём объекту компактную полку ровно на 2 слота — без словаря!"
                ),
                _sec(
                    "Пример из книги с разбором",
                    "Листинг 16.17 из книги Адонина — сравнение размера двух объектов 'Ульрик':",
                    code=(
                        "import sys\n"
                        "class Without_slots:\n"
                        "    def __init__(self, name, age):\n"
                        "        self.name, self.age = name, age\n"
                        "\n"
                        "class With_slots:\n"
                        "    __slots__ = ('name', 'age')\n"
                        "    def __init__(self, name, age):\n"
                        "        self.name, self.age = name, age\n"
                        "\n"
                        "u1 = Without_slots('Ульрик', 30)\n"
                        "u2 = With_slots('Ульрик', 30)\n"
                        "print(sys.getsizeof(u1) + sys.getsizeof(u1.__dict__) > sys.getsizeof(u2))"
                    ),
                ),
                _sec(
                    "Под капотом и важные нюансы",
                    "• sys.getsizeof(u1) измеряет только оболочку — реальный расход включает отдельный словарь u1.__dict__!\n"
                    "• __slots__ также защищает от опечаток: попытка записать u2.ag = 31 сразу упадёт с AttributeError вместо тихого создания мусорного поля.\n"
                    "• В RAG-сервисах с миллионами чанков @dataclass(slots=True) экономит сотни мегабайт RAM."
                ),
                _sec(
                    "Ошибки новичка и самопроверка",
                    "Ошибка 1: пытаться добавить незаявленный атрибут объекту со __slots__ — получите AttributeError.\n"
                    "Ошибка 2: унаследоваться от класса со __slots__, не указав __slots__ = () в дочернем классе — Python снова вернёт __dict__!\n"
                    "Самопроверка: что вернёт hasattr(With_slots('A', 1), '__dict__')? (Ответ: False.)"
                ),
            ],
        },
        "debugger": {
            "title": "Сравнение памяти Without_slots vs With_slots",
            "code": [
                "import sys",
                "class Without_slots:",
                "    def __init__(self, name, age): self.name, self.age = name, age",
                "class With_slots:",
                "    __slots__ = ('name', 'age')",
                "    def __init__(self, name, age): self.name, self.age = name, age",
                "u1 = Without_slots('Ульрик', 30)",
                "u2 = With_slots('Ульрик', 30)",
                "smaller = (sys.getsizeof(u1) + sys.getsizeof(u1.__dict__)) > sys.getsizeof(u2)",
                "print(smaller, hasattr(u1, '__dict__'), hasattr(u2, '__dict__'))",
            ],
            "steps": [
                {
                    "line": 7,
                    "explanation": "u1 (0xAA0) создаётся со ссылкой на отдельный словарь u1.__dict__ (0xAA1).",
                    "vars": [v_ref("u1", "0xAA0", True)],
                    "heap": [
                        h_obj("0xAA0", "Without_slots", "u1", [("__dict__", {"ref": "0xAA1"})], True),
                        h_dict("0xAA1", "u1.__dict__ (+лишняя RAM)", [("'name'", "'Ульрик'"), ("'age'", 30)], True),
                    ],
                    "stdout": [],
                },
                {
                    "line": 8,
                    "explanation": "u2 (0xAA2) хранит name и age прямо в фиксированных слотах — словарь __dict__ НЕ создаётся!",
                    "vars": [v_ref("u1", "0xAA0"), v_ref("u2", "0xAA2", True)],
                    "heap": [
                        h_obj("0xAA0", "Without_slots", "u1", [("__dict__", {"ref": "0xAA1"})]),
                        h_dict("0xAA1", "u1.__dict__ (+лишняя RAM)", [("'name'", "'Ульрик'"), ("'age'", 30)]),
                        h_obj("0xAA2", "With_slots", "u2 (слоты)", [("name", "'Ульрик'"), ("age", 30)], True),
                    ],
                    "stdout": [],
                },
                {
                    "line": 9,
                    "explanation": "Суммарный размер u1 вместе со словарём __dict__ заметно больше компактного u2 → smaller = True.",
                    "vars": [v_ref("u1", "0xAA0"), v_ref("u2", "0xAA2"), v_val("smaller", "True", True)],
                    "heap": [
                        h_obj("0xAA0", "Without_slots", "u1", [("__dict__", {"ref": "0xAA1"})]),
                        h_dict("0xAA1", "u1.__dict__ (+лишняя RAM)", [("'name'", "'Ульрик'"), ("'age'", 30)]),
                        h_obj("0xAA2", "With_slots", "u2 (слоты)", [("name", "'Ульрик'"), ("age", 30)]),
                    ],
                    "stdout": [],
                },
                {
                    "line": 10,
                    "explanation": "У u1 есть __dict__ (True), у u2 его нет (False).",
                    "vars": [v_val("smaller", "True")],
                    "heap": [],
                    "stdout": ["True True False"],
                },
            ],
        },
        "traps": [
            _trap(
                "adonin-12-t1",
                "Лишний атрибут на объекте со __slots__",
                "Что случится при попытке записать u2.weapon = 'Меч'?",
                "class With_slots:\n    __slots__ = ('name', 'age')\n    def __init__(self, n, a): self.name, self.age = n, a\nu2 = With_slots('Ульрик', 30)\nu2.weapon = 'Меч'",
                "AttributeError: 'With_slots' object has no attribute 'weapon'",
                "__slots__ фиксирует список разрешённых полей. Добавьте 'weapon' в кортеж __slots__, если оно нужно.",
                "__slots__ = ('name', 'age', 'weapon')",
            ),
            _trap(
                "adonin-12-t2",
                "Наследник класса со __slots__ снова заводит __dict__",
                "Почему у дочернего объекта вдруг появился __dict__?",
                "class Base:\n    __slots__ = ('x',)\nclass Child(Base):\n    pass\nprint(hasattr(Child(), '__dict__'))",
                "True",
                "Дочерний класс не наследует запрет на __dict__ автоматически — нужно явно указать __slots__ = () в Child.",
                "class Child(Base):\n    __slots__ = ()",
            ),
        ],
    }

    mod3 = {
        "id": "Адонин-3",
        "title": "Адонин (Гл. 15–16) — Магические методы, наследование, __slots__ и полиморфизм",
        "description": "Примеры из книги Адонина: Coordinates, Slovar.__missing__, Resource (with), Ульрик/super(), animal_sound и __slots__.",
        "lessons": [a09, a10, a11, a12],
    }

    # =========================================================
    # MODULE Адонин-4 — Тесты, GIL/asyncio, сериализация и SQL-транзакции
    # =========================================================
    a13 = {
        "id": "adonin-13-modules-unittest-tdd",
        "title": "Модули, unittest и цикл TDD",
        "subtitle": "Адонин, Гл. 17–18: if __name__ == '__main__', summa/subtract и автотесты",
        "theory": {
            "keyIdea": "TDD (разработка через тестирование) идёт по кругу: Красный (сначала пишем падающий тест) → Зелёный (пишем минимальный код) → Рефакторинг (улучшаем код при зелёных тестах).",
            "sections": [
                _sec(
                    "Простыми словами (Адонин, Гл. 17–18)",
                    "Файл Python — это модуль, который можно импортировать в другой файл. Код внутри `if __name__ == '__main__':` запускается только при прямом запуске файла, а не при импорте.\n"
                    "Пирамида тестирования: много быстрых модульных (unit) тестов внизу, меньше интеграционных в середине и немного сквозных системных наверху."
                ),
                _sec(
                    "Пример из книги с разбором",
                    "Листинги 18.6–18.7 из книги Адонина — функции summa/subtract и модульный тест unittest.TestCase:",
                    code=(
                        "import unittest\n"
                        "\n"
                        "def summa(a, b): return a + b\n"
                        "def subtract(a, b): return a - b\n"
                        "\n"
                        "class TestFunctions(unittest.TestCase):\n"
                        "    def test_summa(self):\n"
                        "        self.assertEqual(summa(2, 3), 5)\n"
                        "    def test_subtract(self):\n"
                        "        self.assertEqual(subtract(10, 4), 6)"
                    ),
                ),
                _sec(
                    "Под капотом и важные нюансы",
                    "• Встроенный unittest не требует установки сторонних пакетов — именно на нём написаны все 12 тестов в my_rag_service/tests/test_service.py!\n"
                    "• Для дробных float нельзя писать assertEqual(0.1 + 0.2, 0.3) — используйте assertAlmostEqual или Decimal."
                ),
                _sec(
                    "Ошибки новичка и самопроверка",
                    "Ошибка 1: брать условие assert в скобки assert (x == 5, 'текст') — непустой кортеж всегда истинен, тест МОЛЧА пройдёт!\n"
                    "Ошибка 2: тестировать всё вместе в одном огромном тесте вместо проверки крайних случаев.\n"
                    "Самопроверка: какие 3 шага включает цикл TDD? (Ответ: Красный тест → Зелёный код → Рефакторинг.)"
                ),
            ],
        },
        "debugger": {
            "title": "Прогон мини-теста summa и subtract",
            "code": [
                "def summa(a, b): return a + b",
                "def subtract(a, b): return a - b",
                "results = {}",
                "results['sum'] = (summa(2, 3) == 5)",
                "results['sub'] = (subtract(10, 4) == 6)",
                "passed = sum(results.values())",
                "print(passed, 'of', len(results))",
            ],
            "steps": [
                {
                    "line": 3,
                    "explanation": "Готовим словарь результатов прогона тестов (0xAB0).",
                    "vars": [v_ref("results", "0xAB0", True)],
                    "heap": [h_dict("0xAB0", "results", [], True)],
                    "stdout": [],
                },
                {
                    "line": 4,
                    "explanation": "Модульный тест summa(2, 3) == 5 прошёл (True).",
                    "vars": [v_ref("results", "0xAB0")],
                    "heap": [h_dict("0xAB0", "results", [("'sum'", "True")], True, changed_keys=["'sum'"])],
                    "stdout": [],
                },
                {
                    "line": 5,
                    "explanation": "Модульный тест subtract(10, 4) == 6 тоже прошёл (True).",
                    "vars": [v_ref("results", "0xAB0")],
                    "heap": [h_dict("0xAB0", "results", [("'sum'", "True"), ("'sub'", "True")], True, changed_keys=["'sub'"])],
                    "stdout": [],
                },
                {
                    "line": 6,
                    "explanation": "В Python True == 1, поэтому sum(results.values()) даёт число зелёных тестов: 2.",
                    "vars": [v_val("passed", 2, True), v_ref("results", "0xAB0")],
                    "heap": [h_dict("0xAB0", "results", [("'sum'", "True"), ("'sub'", "True")])],
                    "stdout": [],
                },
                {
                    "line": 7,
                    "explanation": "Все тесты зелёные: 2 of 2.",
                    "vars": [v_val("passed", 2)],
                    "heap": [],
                    "stdout": ["2 of 2"],
                },
            ],
        },
        "traps": [
            _trap(
                "adonin-13-t1",
                "Непустой кортеж (False, 'ошибка') всегда True!",
                "Почему условие в скобках с запятой никогда не срабатывает как ошибка?",
                "cond = (2 + 2 == 5, 'ошибка')\nprint(bool(cond))",
                "True",
                "Если написать assert (2 + 2 == 5, 'ошибка'), Python проверит истинность непустого кортежа из 2 элементов, а не сравнение! Пишите без скобок: assert 2 + 2 == 5, 'ошибка'.",
                "assert 2 + 2 == 5, 'ошибка'",
            ),
            _trap(
                "adonin-13-t2",
                "assertEqual(0.1 + 0.2, 0.3) падает на float",
                "Что вернёт прямое сравнение 0.1 + 0.2 == 0.3 в тесте?",
                "print(0.1 + 0.2 == 0.3)",
                "False",
                "Двоичный float хранит 0.1 и 0.2 приближённо. В тестах используйте assertAlmostEqual(0.1 + 0.2, 0.3) или Decimal.",
                "self.assertAlmostEqual(0.1 + 0.2, 0.3)",
            ),
        ],
    }

    a14 = {
        "id": "adonin-14-threading-gil-asyncio",
        "title": "Потоки, Lock, GIL и асинхронность asyncio («Официант и кухня»)",
        "subtitle": "Адонин, Гл. 20: однополосная дорога GIL, Lock и asyncio.gather",
        "theory": {
            "keyIdea": "GIL пускает к байт-коду Python только один поток за раз. Для тяжёлых вычислений нужны процессы (multiprocessing), а для ожидания сети и LLM API — асинхронность async/await и asyncio.gather!",
            "sections": [
                _sec(
                    "Простыми словами (Адонин, Гл. 20)",
                    "Две знаменитые аналогии из книги Адонина:\n"
                    "• GIL = однополосная дорога с регулировщиком (Гл. 20.4): машин-потоков много, но проезжает строго одна за раз.\n"
                    "• asyncio = официант и кухня (Гл. 20.5): официант передал заказ на кухню (await) и, не простаивая у плиты, сразу идёт обслуживать следующий столик!"
                ),
                _sec(
                    "Пример из книги с разбором",
                    "Асинхронная загрузка нескольких задач одновременно через asyncio.gather (Гл. 20.5) и защита счётчика threading.Lock (Листинг 20.8):",
                    code=(
                        "import asyncio\n"
                        "\n"
                        "async def fetch(name):\n"
                        "    await asyncio.sleep(0)  # отдаём управление event loop\n"
                        "    return f'ok:{name}'\n"
                        "\n"
                        "async def main():\n"
                        "    res = await asyncio.gather(fetch('docs'), fetch('api'))\n"
                        "    print(res)  # ['ok:docs', 'ok:api']\n"
                        "\n"
                        "asyncio.run(main())"
                    ),
                ),
                _sec(
                    "Под капотом и важные нюансы",
                    "• Цикл событий (event loop) переключается между задачами только в точках await.\n"
                    "• В FastAPI асинхронные ручки позволяют одному серверу обслуживать сотни ожидающих запросов к LLM одновременно без блокировки.\n"
                    "• Если несколько потоков меняют общую переменную, оборачивайте изменение в `with lock:` (защита от гонки данных)."
                ),
                _sec(
                    "Ошибки новичка и самопроверка",
                    "Ошибка 1: вызвать async-функцию без await — код НЕ запустится, вернётся просто объект coroutine.\n"
                    "Ошибка 2: написать `await f(); await g()` подряд — они пойдут по очереди вместо параллельного asyncio.gather(f(), g()).\n"
                    "Самопроверка: что лучше для 50 HTTP-запросов к API нейросети — потоки, asyncio или один синхронный цикл? (Ответ: asyncio с gather.)"
                ),
            ],
        },
        "debugger": {
            "title": "Event Loop и asyncio.gather(docs, api)",
            "code": [
                "import asyncio",
                "events = []",
                "async def fetch(name):",
                "    events.append('start:' + name)",
                "    await asyncio.sleep(0)",
                "    events.append('done:' + name)",
                "    return name",
                "async def main():",
                "    return await asyncio.gather(fetch('A'), fetch('B'))",
                "out = asyncio.run(main())",
                "print(out, events)",
            ],
            "steps": [
                {
                    "line": 10,
                    "explanation": "asyncio.run(main()) запускает цикл событий (event loop) и ставит две задачи A и B.",
                    "vars": [v_ref("events", "0xAC0", True)],
                    "heap": [h_list("0xAC0", "events", [], True)],
                    "stdout": [],
                },
                {
                    "line": 5,
                    "explanation": "Задача A стартует ('start:A'), доходит до await и отдаёт ход официанту (event loop)!",
                    "vars": [v_ref("events", "0xAC0")],
                    "heap": [h_list("0xAC0", "events", ["'start:A'"], True, changed_idx=[0])],
                    "stdout": [],
                },
                {
                    "line": 4,
                    "explanation": "Пока A ждёт, event loop сразу запускает задачу B ('start:B'), затем добирает обе ('done:A', 'done:B').",
                    "vars": [v_ref("events", "0xAC0")],
                    "heap": [h_list("0xAC0", "events", ["'start:A'", "'start:B'", "'done:A'", "'done:B'"], True, changed_idx=[1, 2, 3])],
                    "stdout": [],
                },
                {
                    "line": 11,
                    "explanation": "gather() собрал результаты в исходном порядке ['A', 'B']! Переключение было видно по start:A → start:B.",
                    "vars": [v_ref("out", "0xAC1", True), v_ref("events", "0xAC0")],
                    "heap": [
                        h_list("0xAC0", "events", ["'start:A'", "'start:B'", "'done:A'", "'done:B'"]),
                        h_list("0xAC1", "out", ["'A'", "'B'"], True),
                    ],
                    "stdout": ["['A', 'B'] ['start:A', 'start:B', 'done:A', 'done:B']"],
                },
            ],
        },
        "traps": [
            _trap(
                "adonin-14-t1",
                "Вызов async-функции без await не запускает её тело",
                "Что попадёт в список ran, если забыть await?",
                "import asyncio\nran = []\nasync def task(): ran.append(1)\ncoro = task()\nprint(len(ran), type(coro).__name__)\ncoro.close()",
                "0 coroutine",
                "Вызов async def создаёт только объект корутины. Чтобы код реально выполнился, нужен await или asyncio.run().",
                "asyncio.run(task())",
            ),
            _trap(
                "adonin-14-t2",
                "Два await подряд идут строго по очереди",
                "Как изменится порядок событий при await f('A'); await f('B')?",
                "import asyncio\nev = []\nasync def f(n):\n    ev.append('s:' + n); await asyncio.sleep(0); ev.append('e:' + n)\nasync def main():\n    await f('A'); await f('B')\nasyncio.run(main())\nprint(ev)",
                "['s:A', 'e:A', 's:B', 'e:B']",
                "Задача B даже не стартовала, пока A не завершилась! Для одновременного ожидания используйте asyncio.gather(f('A'), f('B')).",
                "await asyncio.gather(f('A'), f('B'))",
            ),
        ],
    }

    a15 = {
        "id": "adonin-15-serialization-json-pickle",
        "title": "Сериализация: json vs pickle, datetime и циклы",
        "subtitle": "Адонин, Гл. 21: безопасный JSON, isoformat() и ловушки сериализации",
        "theory": {
            "keyIdea": "Сериализация превращает объекты Python в текст/байты для файла или сети. Для данных извне всегда выбирайте безопасный json (pickle умеет выполнять произвольный код!), а datetime сохраняйте через .isoformat().",
            "sections": [
                _sec(
                    "Простыми словами (Адонин, Гл. 21)",
                    "Оперативная память (RAM) пропадает при выключении программы, а по сети можно передавать только байты и строки.\n"
                    "json.dumps() превращает словарь в JSON-строку, json.loads() — обратно. Несериализуемые типы вроде datetime переводят в строку формата ISO (Гл. 21.3)."
                ),
                _sec(
                    "Пример из книги с разбором",
                    "Пример сериализации даты встречи из главы 21.3 книги Адонина:",
                    code=(
                        "import datetime, json\n"
                        "data = {\n"
                        "    'event': 'Meeting',\n"
                        "    'date': datetime.datetime(2025, 1, 15, 10, 0).isoformat()\n"
                        "}\n"
                        "json_string = json.dumps(data)\n"
                        "loaded = json.loads(json_string)\n"
                        "dt = datetime.datetime.fromisoformat(loaded['date'])\n"
                        "print(dt)"
                    ),
                ),
                _sec(
                    "Под капотом и важные нюансы",
                    "• В JSON ключами могут быть только строки: {1: 'a'} после dumps/loads превратится в {'1': 'a'}!\n"
                    "• pickle сохраняет почти любые классы Python, но НЕ совместим между версиями и смертельно опасен на чужих файлах (удалённое выполнение кода).\n"
                    "• В my_rag_service метаданные и векторы чанков хранятся в SQLite именно как безопасные JSON-строки."
                ),
                _sec(
                    "Ошибки новичка и самопроверка",
                    "Ошибка 1: передавать datetime или set прямо в json.dumps() — получите TypeError: not JSON serializable.\n"
                    "Ошибка 2: открывать чужой файл через pickle.loads() — критическая уязвимость безопасности!\n"
                    "Самопроверка: что вернёт json.loads(json.dumps({1: 'ok'}))? (Ответ: {'1': 'ok'} — ключ стал строкой.)"
                ),
            ],
        },
        "debugger": {
            "title": "Сериализация datetime в JSON и обратно",
            "code": [
                "import datetime, json",
                "dt = datetime.datetime(2025, 1, 15, 10, 0)",
                "data = {'event': 'Meeting', 'date': dt.isoformat()}",
                "raw = json.dumps(data)",
                "loaded = json.loads(raw)",
                "restored = datetime.datetime.fromisoformat(loaded['date'])",
                "print(loaded['event'], restored.year, restored.month, restored.day)",
            ],
            "steps": [
                {
                    "line": 3,
                    "explanation": "Переводим datetime в строку '2025-01-15T10:00:00' через .isoformat(), чтобы JSON смог её сохранить.",
                    "vars": [v_ref("data", "0xAD0", True)],
                    "heap": [h_dict("0xAD0", "data", [("'event'", "'Meeting'"), ("'date'", "'2025-01-15T10:00:00'")], True)],
                    "stdout": [],
                },
                {
                    "line": 4,
                    "explanation": "json.dumps(data) превращает словарь Python в плоскую строку raw, готовую для сети или файла.",
                    "vars": [v_val("raw", "'{\"event\": \"Meeting\", ...}'", True)],
                    "heap": [],
                    "stdout": [],
                },
                {
                    "line": 5,
                    "explanation": "json.loads(raw) восстанавливает новый словарь loaded (0xAD1) из строки.",
                    "vars": [v_ref("loaded", "0xAD1", True)],
                    "heap": [h_dict("0xAD1", "loaded", [("'event'", "'Meeting'"), ("'date'", "'2025-01-15T10:00:00'")], True)],
                    "stdout": [],
                },
                {
                    "line": 7,
                    "explanation": "fromisoformat() вернул полноценный объект datetime: Meeting 2025 1 15.",
                    "vars": [v_ref("loaded", "0xAD1"), v_val("restored", "datetime(2025,1,15)", True)],
                    "heap": [
                        h_dict("0xAD1", "loaded", [("'event'", "'Meeting'"), ("'date'", "'2025-01-15T10:00:00'")]),
                    ],
                    "stdout": ["Meeting 2025 1 15"],
                },
            ],
        },
        "traps": [
            _trap(
                "adonin-15-t1",
                "JSON превращает числовой ключ словаря в строку",
                "Почему проверка 1 in restored возвращает False?",
                "import json\nrestored = json.loads(json.dumps({1: 'a'}))\nprint(1 in restored, '1' in restored)",
                "False True",
                "По стандарту JSON ключи объектов — исключительно строки. После десериализации ключ 1 стал '1'.",
                "restored = {int(k): v for k, v in json.loads(raw).items()}",
            ),
            _trap(
                "adonin-15-t2",
                "Циклическая ссылка ломает json.dumps",
                "Что случится, если список содержит ссылку сам на себя?",
                "import json\na = []\na.append(a)\ntry:\n    json.dumps(a)\nexcept ValueError as e:\n    print(e)",
                "Circular reference detected",
                "JSON — древовидный формат, он не умеет кодировать бесконечные циклы ссылок (Гл. 21.3 Адонина).",
                "# Храните ссылки по строковому ID вместо прямой вложенности",
            ),
        ],
    }

    a16 = {
        "id": "adonin-16-sql-transactions-security",
        "title": "Базы данных SQL, транзакции ACID и защита от инъекций",
        "subtitle": "Адонин, Гл. 22: BEGIN/COMMIT/ROLLBACK и параметризованные запросы (?)",
        "theory": {
            "keyIdea": "Транзакция выполняет группу SQL-операций как единое целое («всё или ничего»): при сбое ROLLBACK откатывает изменения! А подстановка параметров через ? полностью защищает от SQL-инъекций.",
            "sections": [
                _sec(
                    "Простыми словами (Адонин, Гл. 22)",
                    "Пример банковского перевода (Гл. 22.5): списать деньги со счёта A и зачислить на счёт B. Если свет погас посередине, без транзакции деньги просто испарятся!\n"
                    "ACID: Atomicity (всё или ничего), Consistency (целостность правил), Isolation (изоляция параллельных транзакций), Durability (надёжное сохранение на диск)."
                ),
                _sec(
                    "Пример из книги с разбором",
                    "Листинг 22.21 из книги Адонина — транзакция в sqlite3 с откатом ROLLBACK и безопасными параметрами (?):",
                    code=(
                        "import sqlite3\n"
                        "conn = sqlite3.connect(':memory:')\n"
                        "conn.isolation_level = None  # явное управление транзакцией\n"
                        "conn.execute('CREATE TABLE acc (id TEXT, bal INT)')\n"
                        "conn.execute('INSERT INTO acc VALUES (?, ?), (?, ?)', ('A', 100, 'B', 50))\n"
                        "try:\n"
                        "    conn.execute('BEGIN TRANSACTION')\n"
                        "    conn.execute('UPDATE acc SET bal = bal - 40 WHERE id = ?', ('A',))\n"
                        "    raise RuntimeError('сбой сети!')\n"
                        "    conn.execute('COMMIT')\n"
                        "except Exception:\n"
                        "    conn.execute('ROLLBACK')  # деньги вернулись на счёт A!\n"
                        "print(conn.execute('SELECT id, bal FROM acc').fetchall())"
                    ),
                ),
                _sec(
                    "Под капотом и важные нюансы",
                    "• В Python 3.12 для явного BEGIN TRANSACTION в sqlite3 нужно задать conn.isolation_level = None.\n"
                    "• Никогда не склеивайте пользовательский ввод в SQL f-строкой (f\"WHERE name = '{u}'\") — это SQL-инъекция (Гл. 22.6).\n"
                    "• В my_rag_service файл app/ingest.py использует параметризованный SQLite INSERT OR IGNORE с (?, ?, ...) для безопасного хранения чанков."
                ),
                _sec(
                    "Ошибки новичка и самопроверка",
                    "Ошибка 1: использовать f-строку в SQL — ввод \"' OR '1'='1\" раскроет все записи таблицы.\n"
                    "Ошибка 2: забыть ROLLBACK при ошибке или commit() после вставки — данные либо зависнут, либо потеряются.\n"
                    "Самопроверка: что останется на счёте A (было 100) после списания 40 и ROLLBACK? (Ответ: 100 — вся транзакция отменена.)"
                ),
            ],
        },
        "debugger": {
            "title": "Транзакция SQLite: сбой и откат ROLLBACK",
            "code": [
                "import sqlite3",
                "conn = sqlite3.connect(':memory:')",
                "conn.isolation_level = None",
                "conn.execute('CREATE TABLE acc (id TEXT, bal INT)')",
                "conn.execute('INSERT INTO acc VALUES (?, ?), (?, ?)', ('A', 100, 'B', 50))",
                "conn.execute('BEGIN TRANSACTION')",
                "conn.execute('UPDATE acc SET bal = bal - 40 WHERE id = ?', ('A',))",
                "conn.execute('ROLLBACK')",
                "rows = conn.execute('SELECT id, bal FROM acc ORDER BY id').fetchall()",
                "print(rows)",
            ],
            "steps": [
                {
                    "line": 5,
                    "explanation": "Заполняем таблицу счетов: A = 100, B = 50 (безопасные параметры ?).",
                    "vars": [v_ref("DB", "0xAE0", True)],
                    "heap": [h_dict("0xAE0", "таблица acc", [("'A'", 100), ("'B'", 50)], True)],
                    "stdout": [],
                },
                {
                    "line": 7,
                    "explanation": "Внутри BEGIN TRANSACTION временно списали 40 со счёта A (60), но COMMIT ещё не выполнен!",
                    "vars": [v_ref("DB", "0xAE0")],
                    "heap": [h_dict("0xAE0", "acc (не зафиксировано)", [("'A'", 60), ("'B'", 50)], True, changed_keys=["'A'"])],
                    "stdout": [],
                },
                {
                    "line": 8,
                    "explanation": "Произошёл сбой — выполняем ROLLBACK! База полностью откатывает A обратно к 100.",
                    "vars": [v_ref("DB", "0xAE0")],
                    "heap": [h_dict("0xAE0", "acc (после ROLLBACK)", [("'A'", 100), ("'B'", 50)], True, changed_keys=["'A'"])],
                    "stdout": [],
                },
                {
                    "line": 10,
                    "explanation": "Ни копейки не пропало: [('A', 100), ('B', 50)].",
                    "vars": [v_ref("rows", "0xAE1", True)],
                    "heap": [h_list("0xAE1", "rows", ["('A', 100)", "('B', 50)"], True)],
                    "stdout": ["[('A', 100), ('B', 50)]"],
                },
            ],
        },
        "traps": [
            _trap(
                "adonin-16-t1",
                "SQL-инъекция через f-строку возвращает все строки!",
                "Сколько строк вернёт уязвимый запрос для user = \"' OR '1'='1\"?",
                "import sqlite3\nc = sqlite3.connect(':memory:')\nc.execute('CREATE TABLE u (name TEXT)')\nc.executemany('INSERT INTO u VALUES (?)', [('alice',), ('admin',)])\nuser = \"' OR '1'='1\"\nprint(len(c.execute(f\"SELECT * FROM u WHERE name = '{user}'\").fetchall()))",
                "2",
                "f-строка вклеила SQL-оператор OR '1'='1' прямо в запрос — условие стало истинным для всех пользователей! Всегда используйте (?)",
                "c.execute('SELECT * FROM u WHERE name = ?', (user,)).fetchall()",
            ),
            _trap(
                "adonin-16-t2",
                "Забытый commit() теряет данные при закрытии соединения",
                "Сколько строк окажется в базе после повторного открытия?",
                "import sqlite3, tempfile, os\nfd, p = tempfile.mkstemp(suffix='.db'); os.close(fd)\nc = sqlite3.connect(p)\nc.execute('CREATE TABLE t (x INT)')\nc.execute('INSERT INTO t VALUES (1)')\nc.close()\nc2 = sqlite3.connect(p)\nprint(c2.execute('SELECT COUNT(*) FROM t').fetchone()[0])\nc2.close(); os.unlink(p)",
                "0",
                "Без c.commit() (или блока with c:) вставка остаётся в откатываемой транзакции и исчезает при закрытии файла.",
                "with sqlite3.connect(p) as c:\n    c.execute('INSERT INTO t VALUES (1)')",
            ),
        ],
    }

    mod4 = {
        "id": "Адонин-4",
        "title": "Адонин (Гл. 17–18, 20–22) — Тесты, GIL/asyncio, сериализация и SQL-транзакции",
        "description": "Примеры из книги Адонина: unittest и TDD, GIL/asyncio («официант и кухня»), JSON/datetime и SQL-транзакции ACID.",
        "lessons": [a13, a14, a15, a16],
    }

    return [mod1, mod2, mod3, mod4]
