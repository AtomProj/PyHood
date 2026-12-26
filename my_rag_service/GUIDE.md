# Полный путь с нуля: собираем свой ИИ-сервис (`my_rag_service`)

Это подробный учебник-сопровождение по рабочему тест-проекту [`my_rag_service`](file:///home/antigravity/my_rag_service).
В нём **нет магии и скрытых фреймворков**: весь современный стек ИИ-сервиса (Pydantic v2, `.env`, SQLite, чанкинг с перекрытием, BM25, матрица векторов + косинусное сходство + `i < j`, RRF, ReAct-агент, белый список `TOOLS`, Guardrails, LRU-кэш с ролями, Rate Limit `429`, `@retry`, FastAPI, SSE-стриминг на `yield`, биллинг `Decimal`, RAG Eval `Recall@3`/`MRR` и Docker) написан на прозрачном Python 3.12 и работает **прямо из коробки — даже без платного API-ключа**!

> [!TIP]
> Когда захотите подключить настоящую нейросеть (OpenAI, OpenRouter или локальную Ollama), достаточно скопировать [`.env.example`](file:///home/antigravity/my_rag_service/.env.example) в `.env` и сменить `LLM_MODE=local` на `LLM_MODE=openai_compatible` + указать свой `LLM_API_KEY`. Ни строчки Python-кода менять не придётся.

---

## 0. Общая картина: как проходит один запрос через весь сервис

Прежде чем открывать файлы, посмотрите на «маршрут» одного вопроса пользователя от кнопки **Отправить** до финального JSON-ответа:

```mermaid
flowchart TD
    U["Пользователь / Бот / Сайт"] -->|"JSON POST /ask"| S1["Этап 1: Pydantic v2 (schemas.py)"]
    S1 -->|"Пустой query или top_k > 5"| E422["HTTP 422 Fail-Fast (0.1 мс)"]
    S1 -->|"Валидный запрос"| RL["Этап 5: Rate Limiter (resilience.py)"]
    RL -->|"Лимит превышен"| E429["HTTP 429 Too Many Requests"]
    RL -->|"Квота OK"| G1["Этап 4: Input Guardrails (guardrails.py)"]
    G1 -->|"Prompt Injection"| E403["HTTP 403 Forbidden"]
    G1 -->|"Безопасно"| C{"Этап 5: LRU-кэш по ключу (role, query, top_k)"}
    C -->|"HIT (есть в кэше)"| OUT["HTTP 200 (cached=True, 0.05 мс, \$0)"]
    C -->|"MISS (нет в кэше)"| R["Этап 3: HybridRetriever (BM25 + Cosine + RRF + RBAC)"]
    DB[("Этап 2: SQLite chunks (ingest.py)")] --> R
    R --> AG["Этап 4: ReAct-агент + TOOLS/SCHEMA + AgentMemory"]
    AG --> G2["Output Guardrails (скрытие утечек ключей)"]
    G2 --> BILL["Этап 6: Биллинг Decimal + JSON-лог"]
    BILL --> OUT2["HTTP 200 JSON или SSE-стрим (yield)"]
```

### Карта файлов проекта (читайте ровно в этом порядке!)

| Порядок | Файл | Этап | Что внутри и какая тема Python работает |
| :---: | :--- | :---: | :--- |
| 1 | [config.py](file:///home/antigravity/my_rag_service/app/config.py) | Этап 1 | 12-Factor `.env`, `dataclass(frozen=True)`, `Decimal` |
| 2 | [schemas.py](file:///home/antigravity/my_rag_service/app/schemas.py) | Этап 1 | `Pydantic v2`: контракты `AskRequest` / `AskResponse`, Fail-Fast |
| 3 | [ingest.py](file:///home/antigravity/my_rag_service/app/ingest.py) | Этап 2 | `with open()`, генератор `yield` с `overlap`, `sha256`, `SQLite` |
| 4 | [retriever.py](file:///home/antigravity/my_rag_service/app/retriever.py) | Этап 3 | `BM25`, матрица векторов `N×D`, `i < j`, `RRF`, `set()`, RBAC |
| 5 | [guardrails.py](file:///home/antigravity/my_rag_service/app/guardrails.py) | Этап 4 | Защита от `Prompt Injection` (вход) и утечек секретов (выход) |
| 6 | [tools.py](file:///home/antigravity/my_rag_service/app/tools.py) | Этап 4 | Белый список `TOOLS`, проверка `SCHEMA`, калькулятор на `Decimal` |
| 7 | [agent.py](file:///home/antigravity/my_rag_service/app/agent.py) | Этап 4 | Цикл `ReAct`, `AgentMemory` (`[history[0]] + history[-k:]`), `LLMClient` |
| 8 | [resilience.py](file:///home/antigravity/my_rag_service/app/resilience.py) | Этап 5 | `OrderedDict` LRU-кэш `(role, query, top_k)`, `deque` Rate Limit, `@retry` |
| 9 | [api.py](file:///home/antigravity/my_rag_service/app/api.py) | Этап 5 | `FastAPI` (`/health`, `/ask`, `/ask/stream` SSE), JSON-логи |
| 10 | [eval_rag.py](file:///home/antigravity/my_rag_service/evals/eval_rag.py) | Этап 6 | Автооценка `Recall@3`, `MRR`, цитирование `[c1]`, анти-галлюцинации |
| 11 | [test_service.py](file:///home/antigravity/my_rag_service/tests/test_service.py) | Этап 6 | 12 автотестов всех слоёв и всех ловушек |
| 12 | [Dockerfile](file:///home/antigravity/my_rag_service/Dockerfile) | Этап 6 | Воспроизводимая упаковка на `python:3.12-slim` с `HEALTHCHECK` |

---

## Этап 1. Контракт данных, валидация и конфиг `.env`

**Файлы:** [config.py](file:///home/antigravity/my_rag_service/app/config.py), [schemas.py](file:///home/antigravity/my_rag_service/app/schemas.py), [.env.example](file:///home/antigravity/my_rag_service/.env.example), [.gitignore](file:///home/antigravity/my_rag_service/.gitignore)

### Простыми словами
Нейросеть стоит денег и думает секунды. Поэтому перед ней ставят строгий «шлагбаум»:
1. Проверяем **форму запроса**: не пустой ли текст, не слишком ли длинный, не попросил ли кто-то `top_k = 1000`.
2. Прячем **настройки и секретные ключи** в локальный файл `.env`, которого нет в Git.

### Разбор ключевых нюансов
1. **Почему `Settings` объявлен как `@dataclass(frozen=True)`** ([config.py](file:///home/antigravity/my_rag_service/app/config.py#L51-L97))?
   - Если хранить конфиг в обычном словаре `DEFAULT_CONFIG = {"top_k": 3}`, любая функция может случайно его изменить, и баг затронет всех пользователей. `frozen=True` делает объект настроек неизменяемым.
2. **Почему `.env` в `.gitignore`, а `.env.example` — в репозитории?**
   - В `.env` лежат ваши реальные API-ключи (их крадут боты за секунды после коммита в GitHub!).
   - В `.env.example` лежат только имена переменных и безопасные заглушки — это инструкция, какие настройки нужны проекту.
3. **Зачем нужен `@field_validator` в [`AskRequest`](file:///home/antigravity/my_rag_service/app/schemas.py#L22-L74)?**
   - Обычное правило `min_length=2` пропустит строку из пяти пробелов `"     "` (длина 5!). Валидатор сначала делает `.strip()`, а потом проверяет реальную длину — пустой мусор отсекается за 0.1 мс с кодом **HTTP 422**.
4. **Почему цены токенов хранятся в `Decimal`?**
   - В двоичном `float` сумма `0.1 + 0.2 == 0.30000000000000004`. На тысячах запросов по `\$0.00015` накапливается финансовая ошибка. `Decimal` считает десятичные дроби идеально точно.

---

## Этап 2. База знаний, чанкинг с `overlap` и SQLite

**Файлы:** [ingest.py](file:///home/antigravity/my_rag_service/app/ingest.py), учебные документы в `data/docs/`

### Простыми словами
LLM не имеет доступа к вашим папкам, а вставлять 100 страниц текста в один промпт слишком дорого и ухудшает качество ответов (эффект *Lost in the Middle*). Поэтому мы заранее:
1. Читаем файлы через `with open(..., encoding="utf-8")`.
2. Режем текст на короткие фрагменты (**чанки**) с небольшим «нахлёстом» (**overlap**).
3. Превращаем каждый чанк в числовой вектор смысла (**эмбеддинг**) и сохраняем в постоянную базу **SQLite** на диске.

### Разбор ключевых нюансов
1. **Зачем генератор `yield` в [`split_with_overlap`](file:///home/antigravity/my_rag_service/app/ingest.py#L148-L172)?**
   - Если файл весит 500 МБ, обычный список `chunks = [...]` забьёт всю оперативную память. Генератор отдаёт по одному чанку за раз.
   - Шаг окна `step = size_words - overlap_words`: последние 12 слов чанка №1 повторяются в начале чанка №2. Если важный факт попал ровно на границу разреза — он не потеряется!
2. **Идемпотентность (повторный запуск не создаёт дублей):**
   - Для каждого чанка вычисляется `sha256`-хеш содержимого ([ingest.py](file:///home/antigravity/my_rag_service/app/ingest.py#L228-L238)). В SQLite столбец `content_hash` имеет ограничение `UNIQUE`.
   - При первом запуске: `inserted=16 skipped=0 total=16`. При втором: `inserted=0 skipped=16 total=16`!
3. **Ловушка общих ссылок (Модуль 10 PyHood):**
   - Внутри цикла ([ingest.py](file:///home/antigravity/my_rag_service/app/ingest.py#L243-L250)) для каждого чанка создаётся **новый** словарь `meta = {...}`. Если вынести `meta = {}` до цикла и менять в нём поля, все чанки получат одинаковую последнюю ссылку.
4. **Права доступа (`access_role`) прямо на этапе инжеста:**
   - Файл [04_admin_internal_runbook.md](file:///home/antigravity/my_rag_service/data/docs/04_admin_internal_runbook.md) помечен `access_role: admin`. Это поле сохраняется в SQLite, чтобы поиск мог отсекать закрытые документы **до** передачи в нейросеть.

---

## Этап 3. Гибридный поиск (BM25 + Матрица векторов + RRF + `i < j`)

**Файл:** [retriever.py](file:///home/antigravity/my_rag_service/app/retriever.py)

### Простыми словами
Поиск — это 70% качества RAG. Если найден не тот абзац, даже самая умная LLM ошибётся.
Мы запускаем **двух разных сыщиков одновременно**:
- **BM25** (точный поиск по словам на инвертированном индексе) — идеально находит коды ошибок (`ERR_429`), имена функций (`deepcopy`) и артикулы.
- **Косинусное сходство по векторам** — понимает смысл и синонимы (вопрос про «подписку» находит документ про «тариф и лицензии»).

### Разбор ключевых нюансов
1. **Зачем нужна матрица и верхний треугольник `i < j`?**
   - В [`find_near_duplicate_pairs`](file:///home/antigravity/my_rag_service/app/retriever.py#L46-L65) матрица эмбеддингов имеет размер `N × D` (`N` чанков, по `D = 128` чисел в каждом).
   - Чтобы найти почти одинаковые чанки, сравниваем пары `(i, j)` только при `i < j` (`for j in range(i + 1, n)`). Так мы не сравниваем чанк сам с собой (`i == j`) и не считаем пару `(2, 5)` и `(5, 2)` дважды — экономия более 50% вычислений!
2. **Почему формула RRF, а не простое сложение `bm25 + cosine`?**
   - У `BM25` баллы бывают от `0` до `15+`, а у `Cosine` — от `0` до `1`. Если сложить их в лоб, `BM25` полностью заглушит векторы.
   - `RRF = 1 / (60 + rank_bm25) + 1 / (60 + rank_cosine)` складывает **места в списке** (1-е, 2-е, 3-е), а ранги всегда в одной шкале ([retriever.py](file:///home/antigravity/my_rag_service/app/retriever.py#L198-L207))!
3. **Реальный баг №1, который мы поймали при сборке (порог релевантности!):**
   - Когда обычный `user` спросил «Какой аварийный код дежурной ротации ключей?», закрытый документ `c16` правильно скрылся, но слово «код» случайно сработало на чанке про «произвольный код» (`bm25=2.44`, но `cosine=0.12`!).
   - Мы починили это фильтром ([retriever.py](file:///home/antigravity/my_rag_service/app/retriever.py#L220-L234)): при низком косинусе требуем либо совпадение тех-идентификатора (`ERR_429`, `deepcopy`), либо ≥ 2 слов запроса.
4. **Реальный баг №2, который поймал `eval_rag.py` (размерность вектора):**
   - На вопросе вне базы («рецепт украинского борща») при `EMBEDDING_DIM = 32` случались хеш-коллизии и чанк случайно проходил порог. Увеличение размерности до `EMBEDDING_DIM = 128` мгновенно подняло защиту от галлюцинаций с 50% до **100%**!

---

## Этап 4. ReAct-агент, белый список `TOOLS`, Память и Guardrails

**Файлы:** [guardrails.py](file:///home/antigravity/my_rag_service/app/guardrails.py), [tools.py](file:///home/antigravity/my_rag_service/app/tools.py), [agent.py](file:///home/antigravity/my_rag_service/app/agent.py)

```mermaid
sequenceDiagram
    participant U as Пользователь
    participant G as Guardrails
    participant A as RagAgent (ReAct)
    participant R as HybridRetriever
    participant T as TOOLS (Python)
    participant L as LLMClient

    U->>G: "Как объединить словари и сколько стоят 3 лицензии?"
    G->>A: Input OK (инъекций нет)
    A->>R: Шаг 1: hybrid_search(query, role)
    R-->>A: Найдены [c1], [c2] (deepcopy + deep_merge)
    A->>T: Шаг 2: execute_tool("calc_price", {"licenses": 3})
    T-->>A: {"discount_pct": 10, "total_rub": "2700.00"} (Decimal)
    A->>L: Шаг 3: generate(context + tool_result + memory)
    L-->>A: Готовый ответ со ссылками [c1] и суммой 2700.00 ₽
    A->>G: sanitize_output() (проверка утечек ключей)
    G-->>U: Безопасный ответ + трассировка всех 3 шагов
```

### Разбор ключевых нюансов
1. **Зачем агенту калькулятор `calc_price` в [`tools.py`](file:///home/antigravity/my_rag_service/app/tools.py#L31-L65)?**
   - LLM предсказывает следующий токен, а не считает числа. Делегируя арифметику Python-функции на `Decimal`, мы получаем 100% точность расчёта скидок и сумм.
2. **Почему НИКОГДА нельзя использовать `eval()`?**
   - Вместо запуска сырого текста модели у нас есть белый реестр `TOOLS` и белая схема ключей `SCHEMA`. Функция [`execute_tool`](file:///home/antigravity/my_rag_service/app/tools.py#L105-L127) проверяет имя инструмента и разность множеств `set(args.keys()) - allowed_keys`. Попытка вызвать `delete_db` или передать лишний аргумент `hack_param` немедленно блокируется `ToolSecurityError`.
3. **Защита `system prompt` в [`AgentMemory`](file:///home/antigravity/my_rag_service/app/agent.py#L46-L75):**
   - Когда диалог длинный, память нужно обрезать. Если сделать `history[-6:]`, вы сотрёте `history[0]` — системную инструкцию с правилами! Мы всегда склеиваем `[history[0]] + history[-self.max_tail_messages:]`.
4. **Два рубежа [`guardrails.py`](file:///home/antigravity/my_rag_service/app/guardrails.py):**
   - На входе (`check_input_safety`) режем `Prompt Injection` до траты токенов (`HTTP 403`).
   - На выходе (`sanitize_output`) заменяем случайно просочившиеся API-ключи на `[REDACTED_SECRET]`.

---

## Этап 5. FastAPI, LRU-кэш с ролями, Rate Limit (`429`), `@retry` и SSE (`yield`)

**Файлы:** [resilience.py](file:///home/antigravity/my_rag_service/app/resilience.py), [api.py](file:///home/antigravity/my_rag_service/app/api.py)

### Разбор ключевых нюансов
1. **Критическая уязвимость кэша без роли пользователя ([`RoleAwareLRUCache`](file:///home/antigravity/my_rag_service/app/resilience.py#L28-L69)):**
   - Наш ключ кэша — неизменяемый кортеж `(role, normalized_query, top_k)`.
   - Если убрать `role` из ключа, то `admin` спросит про аварийный код, ответ попадёт в кэш, а следующий обычный `user` получит **секретный ответ администратора**! В `test_08_cache_is_isolated_by_role` мы доказываем, что в нашем сервисе эта утечка невозможна.
   - `OrderedDict.popitem(last=False)` вытесняет самые старые записи при превышении `max_size`, защищая сервер от утечки оперативной памяти.
2. **Защита бюджета — [`SlidingWindowRateLimiter`](file:///home/antigravity/my_rag_service/app/resilience.py#L72-L97):**
   - Для каждого `user_id` хранится очередь `deque` с метками времени. Старые метки выталкиваются слева за `O(1)`. При превышении лимита сервис возвращает стандартный **HTTP 429**.
3. **Умный декоратор [`@retry_transient`](file:///home/antigravity/my_rag_service/app/resilience.py#L100-L133):**
   - Повторяет вызов с растущей паузой (`0.2s → 0.4s → 0.8s`) **только** на временных сетевых ошибках (`TimeoutError`, `ConnectionError`, `503`). Ошибки валидации (`ValueError`, `400`, `422`) НЕ повторяются.
4. **Мгновенный отклик через SSE-стриминг ([`stream_answer_sse`](file:///home/antigravity/my_rag_service/app/api.py#L208-L227)):**
   - Генератор `yield` отдаёт ответ по словам в формате `data: {"type": "token", "delta": "..."}\n\n`, поэтому пользователь видит текст сразу, не глядя 10 секунд на пустой экран.

---

## Этап 6. RAG Eval (`Recall@3`, `MRR`), автотесты и Docker

**Файлы:** [eval_rag.py](file:///home/antigravity/my_rag_service/evals/eval_rag.py), [test_service.py](file:///home/antigravity/my_rag_service/tests/test_service.py), [Dockerfile](file:///home/antigravity/my_rag_service/Dockerfile), [docker-compose.yml](file:///home/antigravity/my_rag_service/docker-compose.yml)

### Разбор ключевых нюансов
1. **Зачем нужен [`eval_rag.py`](file:///home/antigravity/my_rag_service/evals/eval_rag.py)?**
   - В датасете 12 контрольных кейсов (точные термины, синонимы, `ERR_429`, `Decimal`, проверка `admin` vs `user`, вопрос про борщ вне базы).
   - **Recall@3** показывает, попал ли нужный документ в топ-3 (у нас **100%**).
   - **MRR** показывает, на каком месте он стоял (1-е место = `1.000`).
   - Если вы сломаете чанкинг или поиск и `Recall@3` упадёт ниже `85%`, скрипт завершится с кодом `1` и сразу предупредит вас!
2. **Зачем в [`Dockerfile`](file:///home/antigravity/my_rag_service/Dockerfile) сначала копируют только `requirements.txt`?**
   - Docker кэширует слои сверху вниз. Пока `requirements.txt` не меняется, пересборка контейнера после правок Python-кода занимает ~1 секунду.
   - Инструкция `USER appuser` запускает процесс не от `root`, а `HEALTHCHECK` регулярно стучится в `GET /health`.

---

## Практикум: 5 команд, чтобы прощупать всё руками

Выполняйте в папке `my_rag_service/`:

```bash
# 1. Проиндексировать документы (запустите дважды и убедитесь, что дубли не создаются!)
python3 -m app.ingest
python3 -m app.ingest

# 2. Запустить все 12 автотестов всех 6 этапов
python3 -m unittest discover -s tests -v

# 3. Запустить автооценку качества RAG (Recall@3, MRR, цитирование, анти-галлюцинации)
python3 -m evals.eval_rag

# 4. Запустить веб-сервер (локально на вашем ПК)
uvicorn app.api:app --reload --port 8000

# 5. Или собрать и запустить в Docker одной командой
docker compose up --build
```

### 4 мини-эксперимента «Сломай и почини» (лучший способ понять каждый нюанс)
1. **Сломайте overlap:** в `.env` поставьте `CHUNK_OVERLAP_WORDS=0`, удалите `data/knowledge.db`, перезапустите `python3 -m app.ingest` и `python3 -m evals.eval_rag` — посмотрите, как изменятся чанки и ранги.
2. **Добавьте свой конспект:** создайте файл `data/docs/05_my_notes.md` с 2–3 абзацами ваших заметок по Python, запустите `python3 -m app.ingest` (увидите `inserted > 0, skipped=16`!) и задайте агенту вопрос по своим заметкам.
3. **Проверьте утечку кэша (теоретически):** посмотрите в [`RoleAwareLRUCache.make_key`](file:///home/antigravity/my_rag_service/app/resilience.py#L46-L49) — если убрать `role` из кортежа, тест `test_08_cache_is_isolated_by_role` тут же покраснеет!
4. **Подключите реальную LLM:** скопируйте `.env.example` в `.env`, впишите `LLM_MODE=openai_compatible`, `LLM_API_KEY=...` (и при желании `LLM_BASE_URL` от OpenRouter / локальной Ollama) — и вся ваша архитектура заработает поверх реальной языковой модели!
