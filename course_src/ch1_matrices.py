from common import h_list, v_idx, v_ref, v_val


def get_modules():
    # =========================================================
    # MODULE 4.5 — Матрицы. Часть 2
    # =========================================================
    m45_l1_refs = [{"ref": "0x551"}, {"ref": "0x552"}]
    m45_l1 = {
        "id": "4.5-mult-table-swap",
        "title": "Таблица умножения и обмен столбцов на месте",
        "subtitle": "Замена столбцов m[r][c1], m[r][c2] за O(R) без выделения новой матрицы",
        "theory": {
            "keyIdea": "В Python обмен m[r][c1], m[r][c2] = m[r][c2], m[r][c1] упаковывает правую часть в кортеж и меняет ссылки прямо внутри каждой строки за O(1) дополнительной памяти.",
            "sections": [
                {
                    "heading": "Таблица умножения за одну строку",
                    "text": "Вложенный генератор [[r * c for c in range(cols)] for r in range(rows)] создаёт независимые строки в куче за O(R · C). Никакого алиасинга между строками нет.",
                    "code": "table = [[r * c for c in range(3)] for r in range(2)]"
                },
                {
                    "heading": "Оптимально vs наивно при обмене столбцов",
                    "text": "Наивный способ — собрать новую матрицу (O(R · C) памяти). Грамотный способ — пройти один раз по строкам r и поменять ссылки в слотах c1 и c2 прямо на месте: это O(R) по времени и O(1) по памяти. А для обмена целых СТРОК ещё быстрее: m[r1], m[r2] = m[r2], m[r1] за O(1)!"
                }
            ]
        },
        "debugger": {
            "title": "Таблица и обмен столбцов 0 ↔ 2",
            "code": [
                "m = [[r * c for c in range(3)] for r in range(1, 3)]",
                "c1, c2 = 0, 2",
                "for r in range(len(m)):",
                "    m[r][c1], m[r][c2] = m[r][c2], m[r][c1]",
                "print(m)"
            ],
            "steps": [
                {
                    "line": 1,
                    "explanation": "Генератор создаёт 2 независимые строки: 0x551 ([0, 1, 2]) и 0x552 ([0, 2, 4]).",
                    "vars": [v_ref("m", "0x550", True)],
                    "heap": [h_list("0x550", "m", m45_l1_refs, True), h_list("0x551", "r=0 (1*c)", [0, 1, 2], True), h_list("0x552", "r=1 (2*c)", [0, 2, 4], True)],
                    "stdout": []
                },
                {
                    "line": 2,
                    "explanation": "Запоминаем индексы столбцов для обмена: c1 = 0, c2 = 2.",
                    "vars": [v_ref("m", "0x550"), v_idx("c1", 0, True), v_idx("c2", 2, True)],
                    "heap": [h_list("0x550", "m", m45_l1_refs), h_list("0x551", "строка 0", [0, 1, 2]), h_list("0x552", "строка 1", [0, 2, 4])],
                    "stdout": []
                },
                {
                    "line": 3,
                    "explanation": "r = 0: переходим к строке 0x551.",
                    "vars": [v_ref("m", "0x550"), v_idx("c1", 0), v_idx("c2", 2), v_idx("r", 0, True)],
                    "heap": [h_list("0x550", "m", m45_l1_refs, active_idx=0), h_list("0x551", "строка 0", [0, 1, 2]), h_list("0x552", "строка 1", [0, 2, 4])],
                    "stdout": []
                },
                {
                    "line": 4,
                    "explanation": "Меняем слоты [0] и [2] внутри 0x551 через временный кортеж (2, 0). Новая матрица не создаётся!",
                    "vars": [v_ref("m", "0x550"), v_idx("c1", 0), v_idx("c2", 2), v_idx("r", 0)],
                    "heap": [h_list("0x550", "m", m45_l1_refs, active_idx=0), h_list("0x551", "строка 0", [2, 1, 0], changed_idx=[0, 2]), h_list("0x552", "строка 1", [0, 2, 4])],
                    "stdout": []
                },
                {
                    "line": 3,
                    "explanation": "r = 1: переходим к строке 0x552.",
                    "vars": [v_ref("m", "0x550"), v_idx("c1", 0), v_idx("c2", 2), v_idx("r", 1, True)],
                    "heap": [h_list("0x550", "m", m45_l1_refs, active_idx=1), h_list("0x551", "строка 0", [2, 1, 0]), h_list("0x552", "строка 1", [0, 2, 4])],
                    "stdout": []
                },
                {
                    "line": 4,
                    "explanation": "Меняем слоты [0] и [2] внутри 0x552: [0, 2, 4] → [4, 2, 0].",
                    "vars": [v_ref("m", "0x550"), v_idx("c1", 0), v_idx("c2", 2), v_idx("r", 1)],
                    "heap": [h_list("0x550", "m", m45_l1_refs, active_idx=1), h_list("0x551", "строка 0", [2, 1, 0]), h_list("0x552", "строка 1", [4, 2, 0], changed_idx=[0, 2])],
                    "stdout": []
                },
                {
                    "line": 5,
                    "explanation": "Выводим обновлённую матрицу — столбцы 0 и 2 поменялись местами за O(R) операций.",
                    "vars": [v_ref("m", "0x550"), v_idx("c1", 0), v_idx("c2", 2)],
                    "heap": [h_list("0x550", "m", m45_l1_refs), h_list("0x551", "строка 0", [2, 1, 0]), h_list("0x552", "строка 1", [4, 2, 0])],
                    "stdout": ["[[2, 1, 0], [4, 2, 0]]"]
                }
            ]
        },
        "traps": [
            {
                "id": "trap-1",
                "title": "Обмен без кортежа затирает первое значение",
                "question": "Что выведет код и почему?",
                "code": "row = [10, 20, 30]\nrow[0] = row[2]\nrow[2] = row[0]\nprint(row)",
                "output": "[30, 20, 30]",
                "explanation": "Первое присваивание перезаписало row[0] значением 30, поэтому во второй строке 10 уже потеряно.",
                "fixCode": "row[0], row[2] = row[2], row[0]"
            },
            {
                "id": "trap-2",
                "title": "Двойной обмен при цикле по всем столбцам",
                "question": "Что выведет код и почему?",
                "code": "m = [[1, 2], [3, 4]]\nfor i in range(2):\n    for j in range(2):\n        m[i][j], m[j][i] = m[j][i], m[i][j]\nprint(m)",
                "output": "[[1, 2], [3, 4]]",
                "explanation": "Пара (0, 1) поменялась на шаге i=0, j=1, а потом вернулась обратно на шаге i=1, j=0. Нужно идти только по верхнему треугольнику j in range(i + 1, n).",
                "fixCode": "for i in range(2):\n    for j in range(i + 1, 2):\n        m[i][j], m[j][i] = m[j][i], m[i][j]"
            }
        ]
    }

    m45_l2_refs = [{"ref": "0x554"}, {"ref": "0x555"}, {"ref": "0x556"}]
    m45_l2 = {
        "id": "4.5-symmetry",
        "title": "Проверка симметричности за половину проходов",
        "subtitle": "Обход верхнего треугольника j in range(i + 1, n) и ранний выход",
        "theory": {
            "keyIdea": "Симметричность m[i][j] == m[j][i] не требует проверять диагональ и оба треугольника — достаточно j > i, что сокращает работу более чем вдвое.",
            "sections": [
                {
                    "heading": "Оптимально vs наивно",
                    "text": "Наивный двойной цикл делает N² сравнений и продолжает крутиться даже после первого несовпадения. Обход range(i + 1, n) делает N·(N - 1)/2 проверок, а флаг с break (или all() с генератором) останавливается мгновенно на первой же ошибке за O(1) памяти.",
                    "code": "is_sym = all(m[i][j] == m[j][i] for i in range(n) for j in range(i + 1, n))"
                }
            ]
        },
        "debugger": {
            "title": "Ранний выход при проверке 3 × 3",
            "code": [
                "m = [[1, 2, 3], [2, 5, 9], [3, 6, 8]]",
                "n = len(m)",
                "ok = True",
                "for i in range(n):",
                "    for j in range(i + 1, n):",
                "        if m[i][j] != m[j][i]:",
                "            ok = False",
                "            break",
                "    if not ok:",
                "        break",
                "print(ok)"
            ],
            "steps": [
                {
                    "line": 1,
                    "explanation": "Матрица 3 × 3 в куче: обратите внимание на пару (1, 2) = 9 и (2, 1) = 6.",
                    "vars": [v_ref("m", "0x553", True)],
                    "heap": [h_list("0x553", "m", m45_l2_refs, True), h_list("0x554", "строка 0", [1, 2, 3], True), h_list("0x555", "строка 1", [2, 5, 9], True), h_list("0x556", "строка 2", [3, 6, 8], True)],
                    "stdout": []
                },
                {
                    "line": 3,
                    "explanation": "Предполагаем, что матрица симметрична: n = 3, ok = True.",
                    "vars": [v_ref("m", "0x553"), v_val("n", 3), v_val("ok", "True", True)],
                    "heap": [h_list("0x553", "m", m45_l2_refs), h_list("0x554", "строка 0", [1, 2, 3]), h_list("0x555", "строка 1", [2, 5, 9]), h_list("0x556", "строка 2", [3, 6, 8])],
                    "stdout": []
                },
                {
                    "line": 6,
                    "explanation": "i = 0, j = 1: сравниваем m[0][1] (2) и m[1][0] (2) — равны.",
                    "vars": [v_ref("m", "0x553"), v_val("n", 3), v_val("ok", "True"), v_idx("i", 0, True), v_idx("j", 1, True)],
                    "heap": [h_list("0x553", "m", m45_l2_refs), h_list("0x554", "строка 0", [1, 2, 3], active_idx=1), h_list("0x555", "строка 1", [2, 5, 9], active_idx=0), h_list("0x556", "строка 2", [3, 6, 8])],
                    "stdout": []
                },
                {
                    "line": 6,
                    "explanation": "i = 0, j = 2: m[0][2] (3) == m[2][0] (3) — тоже равны.",
                    "vars": [v_ref("m", "0x553"), v_val("n", 3), v_val("ok", "True"), v_idx("i", 0), v_idx("j", 2, True)],
                    "heap": [h_list("0x553", "m", m45_l2_refs), h_list("0x554", "строка 0", [1, 2, 3], active_idx=2), h_list("0x555", "строка 1", [2, 5, 9]), h_list("0x556", "строка 2", [3, 6, 8], active_idx=0)],
                    "stdout": []
                },
                {
                    "line": 6,
                    "explanation": "i = 1, j = 2: m[1][2] (9) != m[2][1] (6) — нашли нарушение симметрии!",
                    "vars": [v_ref("m", "0x553"), v_val("n", 3), v_val("ok", "True"), v_idx("i", 1, True), v_idx("j", 2)],
                    "heap": [h_list("0x553", "m", m45_l2_refs), h_list("0x554", "строка 0", [1, 2, 3]), h_list("0x555", "строка 1", [2, 5, 9], changed_idx=[2]), h_list("0x556", "строка 2", [3, 6, 8], changed_idx=[1])],
                    "stdout": []
                },
                {
                    "line": 7,
                    "explanation": "Ставим ok = False и выполняем break из внутреннего цикла.",
                    "vars": [v_ref("m", "0x553"), v_val("n", 3), v_val("ok", "False", True), v_idx("i", 1), v_idx("j", 2)],
                    "heap": [h_list("0x553", "m", m45_l2_refs), h_list("0x554", "строка 0", [1, 2, 3]), h_list("0x555", "строка 1", [2, 5, 9]), h_list("0x556", "строка 2", [3, 6, 8])],
                    "stdout": []
                },
                {
                    "line": 10,
                    "explanation": "Второй break выходит из внешнего цикла. Обычный одиночный break вышел бы только из j!",
                    "vars": [v_ref("m", "0x553"), v_val("n", 3), v_val("ok", "False"), v_idx("i", 1), v_idx("j", 2)],
                    "heap": [h_list("0x553", "m", m45_l2_refs), h_list("0x554", "строка 0", [1, 2, 3]), h_list("0x555", "строка 1", [2, 5, 9]), h_list("0x556", "строка 2", [3, 6, 8])],
                    "stdout": []
                },
                {
                    "line": 11,
                    "explanation": "Выводим False всего после 3 сравнений вместо 9.",
                    "vars": [v_ref("m", "0x553"), v_val("n", 3), v_val("ok", "False")],
                    "heap": [h_list("0x553", "m", m45_l2_refs), h_list("0x554", "строка 0", [1, 2, 3]), h_list("0x555", "строка 1", [2, 5, 9]), h_list("0x556", "строка 2", [3, 6, 8])],
                    "stdout": ["False"]
                }
            ]
        },
        "traps": [
            {
                "id": "trap-1",
                "title": "break выходит только из внутреннего цикла",
                "question": "Что выведет код и почему?",
                "code": "hits = 0\nfor i in range(3):\n    for j in range(3):\n        hits += 1\n        if j == 0:\n            break\nprint(hits)",
                "output": "3",
                "explanation": "break прерывает только ближайший цикл j, а внешний цикл i продолжает все 3 итерации — поэтому hits == 3, а не 1.",
                "fixCode": "# Для мгновенного выхода используйте флаг или функцию с return"
            },
            {
                "id": "trap-2",
                "title": "Сравнение m == m[::-1] вместо симметрии",
                "question": "Что выведет код и почему?",
                "code": "m = [[1, 2], [1, 2]]\nprint(m == m[::-1])",
                "output": "True",
                "explanation": "m[::-1] проверяет зеркальность относительно ГОРИЗОНТАЛЬНОЙ оси (строка 0 == строка 1), а не относительно главной диагонали (m[0][1] == 2 != m[1][0] == 1).",
                "fixCode": "print(all(m[i][j] == m[j][i] for i in range(2) for j in range(i + 1, 2)))  # False"
            }
        ]
    }

    m45_l3_refs = [{"ref": "0x558"}, {"ref": "0x559"}]
    m45_l3 = {
        "id": "4.5-mirror-rotate",
        "title": "Поворот квадратной матрицы на 90° на месте (O(1) памяти)",
        "subtitle": "Транспонирование по верхнему треугольнику + row.reverse()",
        "theory": {
            "keyIdea": "Поворот квадратной матрицы на 90° по часовой стрелке раскладывается на два простых шага «на месте»: транспонирование (j > i) и разворот каждой строки — без выделения новой матрицы.",
            "sections": [
                {
                    "heading": "Оптимально по памяти vs копия",
                    "text": "Вместо выделения новой матрицы O(N²) метод row.reverse() переставляет ссылки внутри каждой строки за O(N) и O(1) доп. памяти. Внимание: row[::-1] создаёт копию строки, а row.reverse() мутирует её прямо по текущему адресу в куче!",
                    "code": "# 1) transpose (j > i)\n# 2) row.reverse()  # O(1) RAM"
                }
            ]
        },
        "debugger": {
            "title": "Поворот 2 × 2 на месте",
            "code": [
                "m = [[1, 2], [3, 4]]",
                "n = len(m)",
                "for i in range(n):",
                "    for j in range(i + 1, n):",
                "        m[i][j], m[j][i] = m[j][i], m[i][j]",
                "for row in m:",
                "    row.reverse()",
                "print(m)"
            ],
            "steps": [
                {
                    "line": 1,
                    "explanation": "Исходная матрица 2 × 2: 0x558 = [1, 2], 0x559 = [3, 4].",
                    "vars": [v_ref("m", "0x557", True)],
                    "heap": [h_list("0x557", "m", m45_l3_refs, True), h_list("0x558", "строка 0", [1, 2], True), h_list("0x559", "строка 1", [3, 4], True)],
                    "stdout": []
                },
                {
                    "line": 5,
                    "explanation": "Шаг 1 (транспонирование): меняем m[0][1] (2) и m[1][0] (3). Диагональ [1, 4] не трогаем.",
                    "vars": [v_ref("m", "0x557"), v_val("n", 2), v_idx("i", 0, True), v_idx("j", 1, True)],
                    "heap": [h_list("0x557", "m", m45_l3_refs), h_list("0x558", "строка 0", [1, 3], changed_idx=[1]), h_list("0x559", "строка 1", [2, 4], changed_idx=[0])],
                    "stdout": []
                },
                {
                    "line": 7,
                    "explanation": "Шаг 2a: row ссылается на 0x558. row.reverse() разворачивает её НА МЕСТЕ: [1, 3] → [3, 1]. Адрес 0x558 прежний!",
                    "vars": [v_ref("m", "0x557"), v_val("n", 2), v_ref("row", "0x558", True)],
                    "heap": [h_list("0x557", "m", m45_l3_refs), h_list("0x558", "строка 0", [3, 1], changed_idx=[0, 1]), h_list("0x559", "строка 1", [2, 4])],
                    "stdout": []
                },
                {
                    "line": 7,
                    "explanation": "Шаг 2b: row ссылается на 0x559. row.reverse() разворачивает её на месте: [2, 4] → [4, 2].",
                    "vars": [v_ref("m", "0x557"), v_val("n", 2), v_ref("row", "0x559", True)],
                    "heap": [h_list("0x557", "m", m45_l3_refs), h_list("0x558", "строка 0", [3, 1]), h_list("0x559", "строка 1", [4, 2], changed_idx=[0, 1])],
                    "stdout": []
                },
                {
                    "line": 8,
                    "explanation": "Матрица повёрнута на 90° по часовой стрелке: [[3, 1], [4, 2]] за O(1) доп. памяти!",
                    "vars": [v_ref("m", "0x557"), v_val("n", 2)],
                    "heap": [h_list("0x557", "m", m45_l3_refs), h_list("0x558", "строка 0", [3, 1]), h_list("0x559", "строка 1", [4, 2])],
                    "stdout": ["[[3, 1], [4, 2]]"]
                }
            ]
        },
        "traps": [
            {
                "id": "trap-1",
                "title": "row = row[::-1] не меняет матрицу!",
                "question": "Что выведет код и почему?",
                "code": "m = [[1, 2], [3, 4]]\nfor row in m:\n    row = row[::-1]\nprint(m)",
                "output": "[[1, 2], [3, 4]]",
                "explanation": "row[::-1] создал НОВЫЙ список и перепривязал локальную переменную row, не тронув списки внутри m.",
                "fixCode": "for row in m:\n    row.reverse()"
            },
            {
                "id": "trap-2",
                "title": "print(row.reverse()) выводит None",
                "question": "Что выведет код и почему?",
                "code": "row = [1, 2, 3]\nprint(row.reverse())",
                "output": "None",
                "explanation": "Мутирующие методы списков (reverse, sort, append) меняют объект на месте и по соглашению Python возвращают None.",
                "fixCode": "row.reverse()\nprint(row)"
            }
        ]
    }

    mod_45 = {
        "id": "4.5",
        "title": "Модуль 4.5 — Матрицы. Часть 2",
        "description": "Таблица умножения, обмен столбцов на месте, проверка симметричности за половину проходов и поворот за O(1) памяти.",
        "lessons": [m45_l1, m45_l2, m45_l3],
    }

    # =========================================================
    # MODULE 4.6 — Матрицы. Часть 3
    # =========================================================
    m46_l1 = {
        "id": "4.6-chessboard",
        "title": "Шахматная доска и формула чётности (i + j) % 2",
        "subtitle": "Арифметика координат вместо вложенных if/else",
        "theory": {
            "keyIdea": "Клетки шахматной доски чередуются по чётности суммы индексов (i + j) % 2: если остаток 0 — один цвет, если 1 — другой.",
            "sections": [
                {
                    "heading": "Чисто и без лишних ветвлений",
                    "text": "Вместо 4 веток if (чётная строка и чётный столбец...) достаточно одного выражения '.' if (i + j) % 2 == 0 else '*' или индексации кортежа ('.', '*')[(i + j) % 2].",
                    "code": "board = [['.' if (i + j) % 2 == 0 else '*' for j in range(4)] for i in range(4)]"
                }
            ]
        },
        "debugger": {
            "title": "Заполнение доски 2 × 3",
            "code": [
                "rows, cols = 2, 3",
                "board = []",
                "for i in range(rows):",
                "    row = ['.' if (i + j) % 2 == 0 else '*' for j in range(cols)]",
                "    board.append(row)",
                "print(board[0])",
                "print(board[1])"
            ],
            "steps": [
                {
                    "line": 2,
                    "explanation": "Создаётся пустой список board по адресу 0x560 (rows = 2, cols = 3).",
                    "vars": [v_val("rows", 2), v_val("cols", 3), v_ref("board", "0x560", True)],
                    "heap": [h_list("0x560", "board", [], True)],
                    "stdout": []
                },
                {
                    "line": 4,
                    "explanation": "i = 0: суммы (0+0, 0+1, 0+2) дают чётности (0, 1, 0) → ['.', '*', '.'] по адресу 0x561.",
                    "vars": [v_idx("i", 0, True), v_ref("board", "0x560"), v_ref("row", "0x561", True)],
                    "heap": [h_list("0x560", "board", []), h_list("0x561", "row 0", [".", "*", "."], True)],
                    "stdout": []
                },
                {
                    "line": 5,
                    "explanation": "Добавляем ссылку → 0x561 в board[0].",
                    "vars": [v_idx("i", 0), v_ref("board", "0x560"), v_ref("row", "0x561")],
                    "heap": [h_list("0x560", "board", [{"ref": "0x561"}], changed_idx=[0]), h_list("0x561", "row 0", [".", "*", "."])],
                    "stdout": []
                },
                {
                    "line": 4,
                    "explanation": "i = 1: суммы (1+0, 1+1, 1+2) дают (1, 0, 1) → ['*', '.', '*'] по новому адресу 0x562.",
                    "vars": [v_idx("i", 1, True), v_ref("board", "0x560"), v_ref("row", "0x562", True)],
                    "heap": [h_list("0x560", "board", [{"ref": "0x561"}]), h_list("0x561", "row 0", [".", "*", "."]), h_list("0x562", "row 1", ["*", ".", "*"], True)],
                    "stdout": []
                },
                {
                    "line": 5,
                    "explanation": "Добавляем ссылку → 0x562 в board[1].",
                    "vars": [v_idx("i", 1), v_ref("board", "0x560"), v_ref("row", "0x562")],
                    "heap": [h_list("0x560", "board", [{"ref": "0x561"}, {"ref": "0x562"}], changed_idx=[1]), h_list("0x561", "row 0", [".", "*", "."]), h_list("0x562", "row 1", ["*", ".", "*"])],
                    "stdout": []
                },
                {
                    "line": 7,
                    "explanation": "Обе строки выведены: соседние клетки ни по вертикали, ни по горизонтали не совпадают.",
                    "vars": [v_ref("board", "0x560")],
                    "heap": [h_list("0x560", "board", [{"ref": "0x561"}, {"ref": "0x562"}]), h_list("0x561", "row 0", [".", "*", "."]), h_list("0x562", "row 1", ["*", ".", "*"])],
                    "stdout": ["['.', '*', '.']", "['*', '.', '*']"]
                }
            ]
        },
        "traps": [
            {
                "id": "trap-1",
                "title": "Переключение флага без учёта чётного числа столбцов",
                "question": "Что выведет код и почему?",
                "code": "k = 0\nfor i in range(2):\n    row = []\n    for j in range(2):\n        row.append('.' if k % 2 == 0 else '*')\n        k += 1\n    print(row)",
                "output": "['.', '*']\n['.', '*']",
                "explanation": "При чётном числе столбцов (2) счётчик k сбрасывает чётность на ту же самую в начале новой строки — получаются полосы вместо шахматного порядка.",
                "fixCode": "row.append('.' if (i + j) % 2 == 0 else '*')"
            },
            {
                "id": "trap-2",
                "title": "Забытые скобки в i + j % 2",
                "question": "Что выведет код и почему?",
                "code": "print(1 + 2 % 2, (1 + 2) % 2)",
                "output": "1 1",
                "explanation": "У оператора % приоритет выше, чем у +. Поэтому 1 + 2 % 2 считается как 1 + (2 % 2) = 1. В другом примере (1 + 3 % 2 = 2 != 0) это ломает условие!",
                "fixCode": "print((i + j) % 2)"
            }
        ]
    }

    m46_l2_refs = [{"ref": "0x564"}, {"ref": "0x565"}, {"ref": "0x566"}]
    m46_l2 = {
        "id": "4.6-snake-fill",
        "title": "Заполнение матрицы змейкой",
        "subtitle": "Последовательная генерация строки и row.reverse() на нечётных строках",
        "theory": {
            "keyIdea": "Проще и читаемее всего заполнить каждую строку слева направо, а для нечётных строк (i % 2 == 1) вызвать быстрый C-метод row.reverse() на месте.",
            "sections": [
                {
                    "heading": "Оптимально vs вычисление индекса вручную",
                    "text": "Можно вычислять столбец формулой cols - 1 - j на каждом шаге, но создание последовательной строки range(start, start + cols) + reverse() работает в C-уровне CPython и не допускает ошибок off-by-one."
                }
            ]
        },
        "debugger": {
            "title": "Змейка 3 × 3",
            "code": [
                "rows, cols = 3, 3",
                "m = []",
                "for i in range(rows):",
                "    row = list(range(i * cols + 1, (i + 1) * cols + 1))",
                "    if i % 2 == 1:",
                "        row.reverse()",
                "    m.append(row)",
                "print(m)"
            ],
            "steps": [
                {
                    "line": 2,
                    "explanation": "Пустой список m по адресу 0x563.",
                    "vars": [v_val("rows", 3), v_val("cols", 3), v_ref("m", "0x563", True)],
                    "heap": [h_list("0x563", "m", [], True)],
                    "stdout": []
                },
                {
                    "line": 7,
                    "explanation": "i = 0 (чётная): строка 0x564 = [1, 2, 3] добавляется без разворота.",
                    "vars": [v_idx("i", 0, True), v_ref("m", "0x563"), v_ref("row", "0x564", True)],
                    "heap": [h_list("0x563", "m", [{"ref": "0x564"}], changed_idx=[0]), h_list("0x564", "row 0", [1, 2, 3], True)],
                    "stdout": []
                },
                {
                    "line": 4,
                    "explanation": "i = 1: сначала формируется строка 0x565 = [4, 5, 6] по порядку.",
                    "vars": [v_idx("i", 1, True), v_ref("m", "0x563"), v_ref("row", "0x565", True)],
                    "heap": [h_list("0x563", "m", [{"ref": "0x564"}]), h_list("0x564", "row 0", [1, 2, 3]), h_list("0x565", "row 1", [4, 5, 6], True)],
                    "stdout": []
                },
                {
                    "line": 6,
                    "explanation": "Так как i = 1 нечётно, row.reverse() разворачивает 0x565 НА МЕСТЕ: [6, 5, 4].",
                    "vars": [v_idx("i", 1), v_ref("m", "0x563"), v_ref("row", "0x565")],
                    "heap": [h_list("0x563", "m", [{"ref": "0x564"}]), h_list("0x564", "row 0", [1, 2, 3]), h_list("0x565", "row 1", [6, 5, 4], changed_idx=[0, 2])],
                    "stdout": []
                },
                {
                    "line": 7,
                    "explanation": "Ссылка → 0x565 попадает в m[1].",
                    "vars": [v_idx("i", 1), v_ref("m", "0x563"), v_ref("row", "0x565")],
                    "heap": [h_list("0x563", "m", [{"ref": "0x564"}, {"ref": "0x565"}], changed_idx=[1]), h_list("0x564", "row 0", [1, 2, 3]), h_list("0x565", "row 1", [6, 5, 4])],
                    "stdout": []
                },
                {
                    "line": 7,
                    "explanation": "i = 2 (чётная): строка 0x566 = [7, 8, 9] добавляется в m[2] без разворота.",
                    "vars": [v_idx("i", 2, True), v_ref("m", "0x563"), v_ref("row", "0x566", True)],
                    "heap": [h_list("0x563", "m", m46_l2_refs, changed_idx=[2]), h_list("0x564", "row 0", [1, 2, 3]), h_list("0x565", "row 1", [6, 5, 4]), h_list("0x566", "row 2", [7, 8, 9], True)],
                    "stdout": []
                },
                {
                    "line": 8,
                    "explanation": "Итоговая матрица-змейка: [[1, 2, 3], [6, 5, 4], [7, 8, 9]].",
                    "vars": [v_ref("m", "0x563")],
                    "heap": [h_list("0x563", "m", m46_l2_refs), h_list("0x564", "row 0", [1, 2, 3]), h_list("0x565", "row 1", [6, 5, 4]), h_list("0x566", "row 2", [7, 8, 9])],
                    "stdout": ["[[1, 2, 3], [6, 5, 4], [7, 8, 9]]"]
                }
            ]
        },
        "traps": [
            {
                "id": "trap-1",
                "title": "Перепутали границу range (верхняя не включается)",
                "question": "Что выведет код и почему?",
                "code": "print(list(range(1, 3)))",
                "output": "[1, 2]",
                "explanation": "Правая граница stop в range(start, stop) не включается, поэтому для 3 чисел нужно писать range(1, 4).",
                "fixCode": "print(list(range(1, 3 + 1)))"
            },
            {
                "id": "trap-2",
                "title": "m.append(row.reverse()) добавляет None",
                "question": "Что выведет код и почему?",
                "code": "m = []\nrow = [4, 5, 6]\nm.append(row.reverse())\nprint(m)",
                "output": "[None]",
                "explanation": "row.reverse() меняет список на месте и возвращает None — именно None попадает в m.",
                "fixCode": "row.reverse()\nm.append(row)"
            }
        ]
    }

    sp_refs = [{"ref": "0x568"}, {"ref": "0x569"}, {"ref": "0x56A"}]
    def sp_heap(r0, r1, r2, ch=None):
        return [
            h_list("0x567", "m", sp_refs),
            h_list("0x568", "row 0", r0, changed_idx=(ch[0] if ch and ch[0] else None)),
            h_list("0x569", "row 1", r1, changed_idx=(ch[1] if ch and ch[1] else None)),
            h_list("0x56A", "row 2", r2, changed_idx=(ch[2] if ch and ch[2] else None)),
        ]

    m46_l3 = {
        "id": "4.6-spiral-fill",
        "title": "Заполнение по спирали через 4 границы",
        "subtitle": "Сжатие top, bottom, left, right без сложных поворотов вектора",
        "theory": {
            "keyIdea": "Метод четырёх границ (top, bottom, left, right) заполняет прямоугольную матрицу любого размера по спирали за ровно O(R · C) без проверок «уже занято ли?».",
            "sections": [
                {
                    "heading": "Инвариант сжатия рамки",
                    "text": "После прохода верхней строки сдвигаем top += 1, после правого столбца — right -= 1, после нижней строки (если top <= bottom) — bottom -= 1, после левого столбца (если left <= right) — left += 1. Проверки if top <= bottom и if left <= right критичны для неквадратных матриц!"
                }
            ]
        },
        "debugger": {
            "title": "Спираль 3 × 3",
            "code": [
                "m = [[0] * 3 for _ in range(3)]",
                "top, bottom, left, right = 0, 2, 0, 2",
                "num = 1",
                "while top <= bottom and left <= right:",
                "    for c in range(left, right + 1):",
                "        m[top][c] = num; num += 1",
                "    top += 1",
                "    for r in range(top, bottom + 1):",
                "        m[r][right] = num; num += 1",
                "    right -= 1",
                "    if top <= bottom:",
                "        for c in range(right, left - 1, -1):",
                "            m[bottom][c] = num; num += 1",
                "        bottom -= 1",
                "    if left <= right:",
                "        for r in range(bottom, top - 1, -1):",
                "            m[r][left] = num; num += 1",
                "        left += 1",
                "print(m)"
            ],
            "steps": [
                {
                    "line": 1,
                    "explanation": "Создаём нулевую матрицу 3 × 3 из трёх независимых строк.",
                    "vars": [v_ref("m", "0x567", True)],
                    "heap": sp_heap([0, 0, 0], [0, 0, 0], [0, 0, 0]),
                    "stdout": []
                },
                {
                    "line": 3,
                    "explanation": "Ставим 4 границы на внешний край (0..2) и счётчик num = 1.",
                    "vars": [v_ref("m", "0x567"), v_idx("top", 0, True), v_idx("bottom", 2, True), v_idx("left", 0, True), v_idx("right", 2, True), v_val("num", 1, True)],
                    "heap": sp_heap([0, 0, 0], [0, 0, 0], [0, 0, 0]),
                    "stdout": []
                },
                {
                    "line": 7,
                    "explanation": "Верхняя сторона слева направо заполнена: 1, 2, 3. Сдвигаем top → 1.",
                    "vars": [v_ref("m", "0x567"), v_idx("top", 1, True), v_idx("bottom", 2), v_idx("left", 0), v_idx("right", 2), v_val("num", 4, True)],
                    "heap": sp_heap([1, 2, 3], [0, 0, 0], [0, 0, 0], [[0, 1, 2], None, None]),
                    "stdout": []
                },
                {
                    "line": 10,
                    "explanation": "Правая сторона сверху вниз (от top=1): 4, 5. Сдвигаем right → 1.",
                    "vars": [v_ref("m", "0x567"), v_idx("top", 1), v_idx("bottom", 2), v_idx("left", 0), v_idx("right", 1, True), v_val("num", 6, True)],
                    "heap": sp_heap([1, 2, 3], [0, 0, 4], [0, 0, 5], [None, [2], [2]]),
                    "stdout": []
                },
                {
                    "line": 14,
                    "explanation": "Нижняя сторона справа налево (от right=1): 6, 7. Сдвигаем bottom → 1.",
                    "vars": [v_ref("m", "0x567"), v_idx("top", 1), v_idx("bottom", 1, True), v_idx("left", 0), v_idx("right", 1), v_val("num", 8, True)],
                    "heap": sp_heap([1, 2, 3], [0, 0, 4], [7, 6, 5], [None, None, [0, 1]]),
                    "stdout": []
                },
                {
                    "line": 18,
                    "explanation": "Левая сторона снизу вверх: 8 в клетке (1, 0). Сдвигаем left → 1.",
                    "vars": [v_ref("m", "0x567"), v_idx("top", 1), v_idx("bottom", 1), v_idx("left", 1, True), v_idx("right", 1), v_val("num", 9, True)],
                    "heap": sp_heap([1, 2, 3], [8, 0, 4], [7, 6, 5], [None, [0], None]),
                    "stdout": []
                },
                {
                    "line": 7,
                    "explanation": "Второй виток: верхняя строка (top=bottom=1, left=right=1) записывает 9 в центр! top становится 2, и цикл завершится.",
                    "vars": [v_ref("m", "0x567"), v_idx("top", 2, True), v_idx("bottom", 1), v_idx("left", 1), v_idx("right", 1), v_val("num", 10, True)],
                    "heap": sp_heap([1, 2, 3], [8, 9, 4], [7, 6, 5], [None, [1], None]),
                    "stdout": []
                },
                {
                    "line": 19,
                    "explanation": "Готовая спираль 3 × 3: [[1, 2, 3], [8, 9, 4], [7, 6, 5]].",
                    "vars": [v_ref("m", "0x567")],
                    "heap": sp_heap([1, 2, 3], [8, 9, 4], [7, 6, 5]),
                    "stdout": ["[[1, 2, 3], [8, 9, 4], [7, 6, 5]]"]
                }
            ]
        },
        "traps": [
            {
                "id": "trap-1",
                "title": "Обратный range без -1 на правой границе",
                "question": "Что выведет код и почему?",
                "code": "print(list(range(2, 0, -1)))",
                "output": "[2, 1]",
                "explanation": "При шаге -1 правая граница stop (0) не включается. Чтобы дойти до индекса left = 0, нужно писать left - 1.",
                "fixCode": "print(list(range(2, -1, -1)))  # [2, 1, 0]"
            },
            {
                "id": "trap-2",
                "title": "Забыли if top <= bottom на матрице 1 × 3",
                "question": "Что выведет код и почему?",
                "code": "m = [[0, 0, 0]]\ntop, bottom, num = 0, 0, 1\nfor c in range(3):\n    m[top][c] = num; num += 1\ntop += 1\nfor c in range(1, -1, -1):\n    m[bottom][c] = num; num += 1\nprint(m)",
                "output": "[[5, 4, 3]]",
                "explanation": "После первого прохода top стал 1 (> bottom=0), но без проверки if top <= bottom нижний проход прошёл обратно по той же единственной строке и перезаписал числа!",
                "fixCode": "if top <= bottom:\n    for c in range(1, -1, -1): ..."
            }
        ]
    }

    mod_46 = {
        "id": "4.6",
        "title": "Модуль 4.6 — Матрицы. Часть 3",
        "description": "Шахматная доска, заполнение змейкой через reverse() и спираль методом четырёх границ.",
        "lessons": [m46_l1, m46_l2, m46_l3],
    }

    # =========================================================
    # MODULE 4.7 — Операции над матрицами
    # =========================================================
    m47_l1 = {
        "id": "4.7-matrix-add",
        "title": "Сложение матриц: zip() против индексов",
        "subtitle": "Элегантный обход пар строк без мутации исходных матриц",
        "theory": {
            "keyIdea": "Сложение A + B через zip() убирает индексную арифметику и сразу гарантирует чистый код без риска IndexError, создавая новую независимую матрицу C.",
            "sections": [
                {
                    "heading": "Питонично vs через range(len(...))",
                    "text": "В Python zip(a, b) возвращает ленивый итератор пар строк за O(1) доп. памяти. Внутренний zip(ra, rb) складывает элементы поэлементно: [[x + y for x, y in zip(ra, rb)] for ra, rb in zip(a, b)]."
                }
            ]
        },
        "debugger": {
            "title": "Сложение 2 × 2 через zip",
            "code": [
                "a = [[1, 2], [3, 4]]",
                "b = [[10, 20], [30, 40]]",
                "c = [[x + y for x, y in zip(ra, rb)] for ra, rb in zip(a, b)]",
                "print(c)"
            ],
            "steps": [
                {
                    "line": 1,
                    "explanation": "Матрица A (0x570) ссылается на [1, 2] и [3, 4].",
                    "vars": [v_ref("a", "0x570", True)],
                    "heap": [h_list("0x570", "a", [{"ref": "0x571"}, {"ref": "0x572"}], True), h_list("0x571", "a[0]", [1, 2], True), h_list("0x572", "a[1]", [3, 4], True)],
                    "stdout": []
                },
                {
                    "line": 2,
                    "explanation": "Матрица B (0x573) ссылается на [10, 20] и [30, 40].",
                    "vars": [v_ref("a", "0x570"), v_ref("b", "0x573", True)],
                    "heap": [h_list("0x570", "a", [{"ref": "0x571"}, {"ref": "0x572"}]), h_list("0x571", "a[0]", [1, 2]), h_list("0x572", "a[1]", [3, 4]), h_list("0x573", "b", [{"ref": "0x574"}, {"ref": "0x575"}], True), h_list("0x574", "b[0]", [10, 20], True), h_list("0x575", "b[1]", [30, 40], True)],
                    "stdout": []
                },
                {
                    "line": 3,
                    "explanation": "zip(a, b) выдаёт пары строк и создаёт НОВУЮ матрицу C (0x576) со строками 0x577 = [11, 22] и 0x578 = [33, 44]. Исходные A и B не изменились!",
                    "vars": [v_ref("a", "0x570"), v_ref("b", "0x573"), v_ref("c", "0x576", True)],
                    "heap": [h_list("0x570", "a", [{"ref": "0x571"}, {"ref": "0x572"}]), h_list("0x571", "a[0]", [1, 2]), h_list("0x572", "a[1]", [3, 4]), h_list("0x573", "b", [{"ref": "0x574"}, {"ref": "0x575"}]), h_list("0x574", "b[0]", [10, 20]), h_list("0x575", "b[1]", [30, 40]), h_list("0x576", "c", [{"ref": "0x577"}, {"ref": "0x578"}], True), h_list("0x577", "c[0]", [11, 22], True), h_list("0x578", "c[1]", [33, 44], True)],
                    "stdout": []
                },
                {
                    "line": 4,
                    "explanation": "Выводим результат сложения матриц: [[11, 22], [33, 44]].",
                    "vars": [v_ref("c", "0x576")],
                    "heap": [h_list("0x576", "c", [{"ref": "0x577"}, {"ref": "0x578"}]), h_list("0x577", "c[0]", [11, 22]), h_list("0x578", "c[1]", [33, 44])],
                    "stdout": ["[[11, 22], [33, 44]]"]
                }
            ]
        },
        "traps": [
            {
                "id": "trap-1",
                "title": "Оператор + для списков — это склейка, не сложение!",
                "question": "Что выведет код и почему?",
                "code": "a = [[1, 2]]\nb = [[3, 4]]\nprint(a + b)",
                "output": "[[1, 2], [3, 4]]",
                "explanation": "Оператор + выполняет конкатенацию списков, увеличивая число строк, а не складывает числа поэлементно.",
                "fixCode": "print([[x + y for x, y in zip(ra, rb)] for ra, rb in zip(a, b)])"
            },
            {
                "id": "trap-2",
                "title": "zip() молча обрезает по короткому списку",
                "question": "Что выведет код и почему?",
                "code": "print(list(zip([1, 2, 3], [10, 20])))",
                "output": "[(1, 10), (2, 20)]",
                "explanation": "zip() останавливается, когда заканчивается самый короткий аргумент. Если размеры матриц не проверены, лишние элементы просто пропадут.",
                "fixCode": "assert len(a) == len(b) and len(a[0]) == len(b[0])"
            }
        ]
    }

    m47_l2 = {
        "id": "4.7-matrix-mul",
        "title": "Умножение матриц A(M×K) × B(K×N)",
        "subtitle": "Скалярное произведение строки на столбец и размерность результата",
        "theory": {
            "keyIdea": "При умножении A(M×K) на B(K×N) внутренние размерности K должны совпадать, а результат C имеет размер M×N: C[i][j] = сумма A[i][t] · B[t][j].",
            "sections": [
                {
                    "heading": "Почему нельзя просто перемножить m[i][j] * b[i][j]",
                    "text": "Матричное умножение не коммутативно (A·B != B·A) и связывает целую строку A с целым столбцом B. На практике в тройном цикле лучше переходить к порядку i-t-j, чтобы кэш процессора читал строки B последовательно, а не прыгал по столбцам!"
                }
            ]
        },
        "debugger": {
            "title": "Произведение (2×3) × (3×1)",
            "code": [
                "a = [[1, 2, 3], [4, 5, 6]]",
                "b = [[1], [0], [2]]",
                "c = [[0] * len(b[0]) for _ in range(len(a))]",
                "for i in range(len(a)):",
                "    for j in range(len(b[0])):",
                "        for t in range(len(b)):",
                "            c[i][j] += a[i][t] * b[t][j]",
                "print(c)"
            ],
            "steps": [
                {
                    "line": 3,
                    "explanation": "A имеет размер 2×3, B — 3×1. Значит C создаётся размером 2×1: две независимые строки [0].",
                    "vars": [v_ref("c", "0x57C", True)],
                    "heap": [h_list("0x57C", "c (2×1)", [{"ref": "0x57D"}, {"ref": "0x57E"}], True), h_list("0x57D", "c[0]", [0], True), h_list("0x57E", "c[1]", [0], True)],
                    "stdout": []
                },
                {
                    "line": 7,
                    "explanation": "i=0, j=0, t=0: 1 * 1 = 1 → c[0][0] становится 1.",
                    "vars": [v_idx("i", 0, True), v_idx("j", 0, True), v_idx("t", 0, True)],
                    "heap": [h_list("0x57C", "c (2×1)", [{"ref": "0x57D"}, {"ref": "0x57E"}]), h_list("0x57D", "c[0]", [1], changed_idx=[0]), h_list("0x57E", "c[1]", [0])],
                    "stdout": []
                },
                {
                    "line": 7,
                    "explanation": "i=0, j=0, t=1: 2 * 0 = 0 → c[0][0] остаётся 1.",
                    "vars": [v_idx("i", 0), v_idx("j", 0), v_idx("t", 1, True)],
                    "heap": [h_list("0x57C", "c (2×1)", [{"ref": "0x57D"}, {"ref": "0x57E"}]), h_list("0x57D", "c[0]", [1]), h_list("0x57E", "c[1]", [0])],
                    "stdout": []
                },
                {
                    "line": 7,
                    "explanation": "i=0, j=0, t=2: 3 * 2 = 6 → c[0][0] становится 7.",
                    "vars": [v_idx("i", 0), v_idx("j", 0), v_idx("t", 2, True)],
                    "heap": [h_list("0x57C", "c (2×1)", [{"ref": "0x57D"}, {"ref": "0x57E"}]), h_list("0x57D", "c[0]", [7], changed_idx=[0]), h_list("0x57E", "c[1]", [0])],
                    "stdout": []
                },
                {
                    "line": 7,
                    "explanation": "Вся вторая строка i=1: 4*1 + 5*0 + 6*2 = 16 → c[1][0] становится 16.",
                    "vars": [v_idx("i", 1, True), v_idx("j", 0), v_idx("t", 2)],
                    "heap": [h_list("0x57C", "c (2×1)", [{"ref": "0x57D"}, {"ref": "0x57E"}]), h_list("0x57D", "c[0]", [7]), h_list("0x57E", "c[1]", [16], changed_idx=[0])],
                    "stdout": []
                },
                {
                    "line": 8,
                    "explanation": "Результат умножения матриц: [[7], [16]].",
                    "vars": [v_ref("c", "0x57C")],
                    "heap": [h_list("0x57C", "c (2×1)", [{"ref": "0x57D"}, {"ref": "0x57E"}]), h_list("0x57D", "c[0]", [7]), h_list("0x57E", "c[1]", [16])],
                    "stdout": ["[[7], [16]]"]
                }
            ]
        },
        "traps": [
            {
                "id": "trap-1",
                "title": "Умножение матриц не коммутативно",
                "question": "Что выведет код и почему?",
                "code": "def mul(a, b):\n    return [[sum(a[i][t]*b[t][j] for t in range(2)) for j in range(2)] for i in range(2)]\na, b = [[0, 1], [0, 0]], [[0, 0], [1, 0]]\nprint(mul(a, b) == mul(b, a))",
                "output": "False",
                "explanation": "A·B даёт [[1, 0], [0, 0]], а B·A даёт [[0, 0], [0, 1]]. Порядок множителей меняет результат!",
                "fixCode": "# Всегда проверяйте порядок A · B в условии задачи"
            },
            {
                "id": "trap-2",
                "title": "Перепутали размеры C (взяли len(b) вместо len(a))",
                "question": "Что выведет код и почему?",
                "code": "a, b = [[1, 2, 3]], [[1], [2], [3]]\nc = [[0] * len(b[0]) for _ in range(len(b))]\nprint(len(c), len(c[0]))",
                "output": "3 1",
                "explanation": "Для (1×3) × (3×1) результат обязан быть 1×1, а не 3×1 — число строк берётся из len(a), число столбцов из len(b[0]).",
                "fixCode": "c = [[0] * len(b[0]) for _ in range(len(a))]  # 1×1"
            }
        ]
    }

    m47_l3 = {
        "id": "4.7-matrix-pow",
        "title": "Быстрое возведение матрицы в степень за O(log P)",
        "subtitle": "Бинарная экспоненциация с единичной матрицей I",
        "theory": {
            "keyIdea": "Чтобы возвести квадратную матрицу в степень P, наивный цикл делает P умножений, а бинарное возведение (квадрат базы + проверка бита p % 2) — всего log₂(P)!",
            "sections": [
                {
                    "heading": "Зачем нужна единичная матрица I",
                    "text": "Как для чисел нейтральный элемент умножения — 1, так для квадратных матриц нейтральный элемент — единичная матрица I (1 на главной диагонали, 0 в остальных клетках). С неё начинают res = I, поэтому даже степень P = 0 работает верно."
                }
            ]
        },
        "debugger": {
            "title": "Возведение A = [[1, 1], [1, 0]] в степень 4 (Фибоначчи!)",
            "code": [
                "def mul(a, b):",
                "    n = len(a)",
                "    return [[sum(a[i][t]*b[t][j] for t in range(n)) for j in range(n)] for i in range(n)]",
                "base = [[1, 1], [1, 0]]",
                "res = [[1, 0], [0, 1]]",
                "p = 4",
                "while p > 0:",
                "    if p % 2 == 1:",
                "        res = mul(res, base)",
                "    base = mul(base, base)",
                "    p //= 2",
                "print(res)"
            ],
            "steps": [
                {
                    "line": 6,
                    "explanation": "Инициализируем базу (матрицу Фибоначчи), единичную матрицу res = I и показатель p = 4.",
                    "vars": [v_ref("base", "0x580", True), v_ref("res", "0x581", True), v_val("p", 4, True)],
                    "heap": [h_list("0x580", "base (A¹)", [{"ref": "0x582"}, {"ref": "0x583"}], True), h_list("0x582", "b[0]", [1, 1]), h_list("0x583", "b[1]", [1, 0]), h_list("0x581", "res (I)", [{"ref": "0x584"}, {"ref": "0x585"}], True), h_list("0x584", "r[0]", [1, 0]), h_list("0x585", "r[1]", [0, 1])],
                    "stdout": []
                },
                {
                    "line": 10,
                    "explanation": "p=4 чётное (бит 0): res не трогаем, возводим base в квадрат → A² = [[2, 1], [1, 1]].",
                    "vars": [v_ref("base", "0x586", True), v_ref("res", "0x581"), v_val("p", 4)],
                    "heap": [h_list("0x586", "base (A²)", [{"ref": "0x587"}, {"ref": "0x588"}], True), h_list("0x587", "b[0]", [2, 1]), h_list("0x588", "b[1]", [1, 1]), h_list("0x581", "res (I)", [{"ref": "0x584"}, {"ref": "0x585"}]), h_list("0x584", "r[0]", [1, 0]), h_list("0x585", "r[1]", [0, 1])],
                    "stdout": []
                },
                {
                    "line": 11,
                    "explanation": "p //= 2 → p = 2.",
                    "vars": [v_ref("base", "0x586"), v_ref("res", "0x581"), v_val("p", 2, True)],
                    "heap": [h_list("0x586", "base (A²)", [{"ref": "0x587"}, {"ref": "0x588"}]), h_list("0x587", "b[0]", [2, 1]), h_list("0x588", "b[1]", [1, 1]), h_list("0x581", "res (I)", [{"ref": "0x584"}, {"ref": "0x585"}]), h_list("0x584", "r[0]", [1, 0]), h_list("0x585", "r[1]", [0, 1])],
                    "stdout": []
                },
                {
                    "line": 10,
                    "explanation": "p=2 чётное: возводим base в квадрат → A⁴ = [[5, 3], [3, 2]], затем p станет 1.",
                    "vars": [v_ref("base", "0x589", True), v_ref("res", "0x581"), v_val("p", 1, True)],
                    "heap": [h_list("0x589", "base (A⁴)", [{"ref": "0x58A"}, {"ref": "0x58B"}], True), h_list("0x58A", "b[0]", [5, 3]), h_list("0x58B", "b[1]", [3, 2]), h_list("0x581", "res (I)", [{"ref": "0x584"}, {"ref": "0x585"}]), h_list("0x584", "r[0]", [1, 0]), h_list("0x585", "r[1]", [0, 1])],
                    "stdout": []
                },
                {
                    "line": 9,
                    "explanation": "p=1 нечётное! Умножаем res = I · A⁴ = [[5, 3], [3, 2]]. Дальше p = 0 — цикл завершится.",
                    "vars": [v_ref("base", "0x589"), v_ref("res", "0x58C", True), v_val("p", 1)],
                    "heap": [h_list("0x589", "base (A⁴)", [{"ref": "0x58A"}, {"ref": "0x58B"}]), h_list("0x58A", "b[0]", [5, 3]), h_list("0x58B", "b[1]", [3, 2]), h_list("0x58C", "res (A⁴)", [{"ref": "0x58D"}, {"ref": "0x58E"}], True), h_list("0x58D", "r[0]", [5, 3]), h_list("0x58E", "r[1]", [3, 2])],
                    "stdout": []
                },
                {
                    "line": 12,
                    "explanation": "Печатаем A⁴ = [[5, 3], [3, 2]] — здесь сразу числа Фибоначчи F(5)=5, F(4)=3, F(3)=2!",
                    "vars": [v_ref("res", "0x58C")],
                    "heap": [h_list("0x58C", "res (A⁴)", [{"ref": "0x58D"}, {"ref": "0x58E"}]), h_list("0x58D", "r[0]", [5, 3]), h_list("0x58E", "r[1]", [3, 2])],
                    "stdout": ["[[5, 3], [3, 2]]"]
                }
            ]
        },
        "traps": [
            {
                "id": "trap-1",
                "title": "res = base вместо единичной матрицы I",
                "question": "Что выведет код и почему?",
                "code": "def mul(a, b):\n    return [[sum(a[i][t]*b[t][j] for t in range(2)) for j in range(2)] for i in range(2)]\nbase = [[2, 0], [0, 2]]\nres = base\nfor _ in range(2):\n    res = mul(res, base)\nprint(res[0][0])",
                "output": "8",
                "explanation": "Мы хотели 2² = 4, но начав с res = base, сделали на одно умножение больше и получили 2³ = 8.",
                "fixCode": "res = [[1, 0], [0, 1]]  # единичная матрица I"
            },
            {
                "id": "trap-2",
                "title": "Поэлементное m[i][j] ** 2 вместо матричной степени",
                "question": "Что выведет код и почему?",
                "code": "m = [[1, 1], [1, 0]]\nprint([[x ** 2 for x in r] for r in m])",
                "output": "[[1, 1], [1, 0]]",
                "explanation": "Возведение каждого элемента в квадрат не меняет единицы и нули, тогда как настоящая A² равна [[2, 1], [1, 1]].",
                "fixCode": "# Используйте матричное умножение mul(m, m)"
            }
        ]
    }

    mod_47 = {
        "id": "4.7",
        "title": "Модуль 4.7 — Операции над матрицами",
        "description": "Сложение через zip(), матричное умножение A×B и быстрое возведение в степень за O(log P).",
        "lessons": [m47_l1, m47_l2, m47_l3],
    }

    return [mod_45, mod_46, mod_47]
