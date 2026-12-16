# Вайбкодинг для наук о жизни — материалы курса

Здесь лежит то, что нужно во время просмотра уроков: презентации,
тексты запросов, небольшие датасеты и примеры конфигураций.

> **Чего здесь нет и почему.** Видео, графики и результаты работы кода
> в репозиторий не кладём — они либо тяжёлые, либо их проще получить
> самому, выполнив запрос из урока. Презентации лежат в Markdown,
> чтобы читаться прямо на GitHub, без скачивания.

---

## Что где

| Папка / файл | Что внутри |
|---|---|
| [`presentations/`](presentations/) | слайды 30 уроков в Markdown — смотреть прямо на GitHub |
| [`prompts/`](prompts/) | тексты запросов к агенту, чтобы копировать без опечаток |
| [`datasets/`](datasets/) | небольшие датасеты, готовые к работе |
| [`datasets/HEAVY_DATASETS.md`](datasets/HEAVY_DATASETS.md) | **все тяжёлые датасеты: где скачать, как проверить** |
| [`datasets/synthetic/`](datasets/synthetic/) | скрипты, которые готовят данные для уроков 2.1 и 2.3 |
| [`handouts/`](handouts/) | раздатки: шпаргалки, чек-листы, памятки |
| [`.opencode/opencode.jsonc`](.opencode/opencode.jsonc) | пример конфига: как добавить своего провайдера модели |
| [`.opencode/agents/`](.opencode/agents/) | готовые агенты из урока 4.7: координатор, воркер, ревьювер |

---

## С чего начать

1. **Посмотреть структуру курса** — [presentations/01_01_wow.md](presentations/01_01_wow.md)
2. **Прочитать, что нужно знать заранее** — [handouts/prerequisites.md](handouts/prerequisites.md)
3. **Проверить, что у вас есть** — [prompts/install.md](prompts/install.md)

---

## Презентации

Все 30 уроков — в папке [`presentations/`](presentations/). Файлы
открываются на GitHub как обычная разметка: заголовки, списки, таблицы,
блоки кода.

Слайды разделены горизонтальной линией `---`; на GitHub она выглядит
как разделитель между смысловыми блоками — это нормально.

| Модуль | Уроки | Файлы |
|---|---|---|
| 1. Знакомство с OpenCode | 1.1 – 1.5 | [1.1](presentations/01_01_wow.md) · [1.2](presentations/01_02_eeg.md) · [1.3](presentations/01_03_install.md) · [1.4](presentations/01_04_connect.md) · [1.5](presentations/01_05_security.md) |
| 2. Базовые сценарии | 2.1 – 2.6 | [2.1](presentations/02_01_reproduce.md) · [2.2](presentations/02_02_visualize.md) · [2.3](presentations/02_03_logging.md) · [2.4](presentations/02_04_reports.md) · [2.5](presentations/02_05_posters.md) · [2.6](presentations/02_06_check.md) |
| 3. Git | 3.1 – 3.4 | [3.1](presentations/03_01_why.md) · [3.2](presentations/03_02_cycle.md) · [3.3](presentations/03_03_branches.md) · [3.4](presentations/03_04_requirements.md) |
| 4. Компоненты агента | 4.1 – 4.7 | [4.1](presentations/04_01_prompt.md) · [4.2](presentations/04_02_agents.md) · [4.3](presentations/04_03_system_prompt.md) · [4.4](presentations/04_04_tools.md) · [4.5](presentations/04_05_skills.md) · [4.6](presentations/04_06_context.md) · [4.7](presentations/04_07_custom_agents.md) |
| 5. Большой проект | 5.1 – 5.4 | [5.1](presentations/05_01_spec.md) · [5.2](presentations/05_02_tests.md) · [5.3](presentations/05_03_prepare.md) · [5.4](presentations/05_04_publish.md) |
| 6. Поиск и работа с литературой | 6.1 – 6.4 | [6.1](presentations/06_01_goal.md) · [6.2](presentations/06_02_zotero.md) · [6.3](presentations/06_03_pubmed.md) · [6.4](presentations/06_04_deepsearch.md) |

---

## Датасеты

### Небольшие — уже в репозитории

Их не нужно скачивать: скопируйте файл из папки
[`datasets/`](datasets/) в свою рабочую папку.

#### [iris.csv](datasets/iris.csv)

Ирисы Фишера: 150 строк × 5 колонок.

```
sepal_length,sepal_width,petal_length,petal_width,species
5.1,3.5,1.4,0.2,setosa
```

Три вида по 50 цветков: `setosa`, `versicolor`, `virginica`.
Первоисточник — [UCI ML Repository, Iris](https://archive.ics.uci.edu/dataset/53/iris).
Используется в уроках 1.1 и 1.4; положить в рабочую папку как
`data/iris.csv`.

#### [wdbc.csv](datasets/wdbc.csv)

Breast Cancer Wisconsin (Diagnostic), UCI: 569 строк × 32 колонки
(идентификатор, диагноз и 30 числовых признаков).

- `diagnosis`: `M` — злокачественная, `B` — доброкачественная
- 212 злокачественных и 357 доброкачественных
- 123 КБ, читается одной строкой в pandas

Положить в рабочую папку как `data/wdbc.csv`. Используется в уроке 6.1.

#### [leukemia.csv](datasets/leukemia.csv)

Leukemia / Gehan: 42 пациента, две группы по 21.

| Колонка | Значение |
|---|---|
| `time_weeks` | время ремиссии в неделях |
| `event` | 1 — рецидив, 0 — цензурирование |
| `group` | `6-MP` или `control` |
| `sex` | пол |
| `logWBC` | логарифм числа лейкоцитов |

1 КБ. Положить в рабочую папку как `data/leukemia.csv`.
Используется в уроке 6.1.

### Тяжёлые — скачать по ссылке

Все ссылки, контрольные суммы и лицензии — в одном файле:
**[datasets/HEAVY_DATASETS.md](datasets/HEAVY_DATASETS.md)**

Там же — ЭЭГ для урока 1.2 (PhysioNet, ≈ 6 МБ на три файла): что скачать,
куда положить, как проверить SHA-256 и как цитировать.

В git тяжёлые файлы не попадают.

### Синтетические — сгенерировать скриптом

Данные для уроков 2.1 и 2.3 создаются скриптами из
[`datasets/synthetic/`](datasets/synthetic/). Генерация делается один раз
**до урока**, а не агентом во время демонстрации.

Почему: скрипты детерминированы, и у всех слушателей получаются одни и те
же файлы. Иначе сверять результаты будет не с чем.

Инструкции и команды запуска — в
[datasets/synthetic/README.md](datasets/synthetic/README.md).

---

## Промпты

| Файл | Урок | О чём |
|---|---|---|
| [prompts/iris.md](prompts/iris.md) | 1.1, 1.4 | ирисы Фишера |
| [prompts/eeg.md](prompts/eeg.md) | 1.2 | мини-пайплайн по ЭЭГ: 8 шагов, отчёт с числами |
| [prompts/install.md](prompts/install.md) | 1.3 | установка OpenCode |
| [prompts/provider.md](prompts/provider.md) | 1.4 | добавить своего провайдера через конфиг |
| [prompts/place_cell.md](prompts/place_cell.md) | 2.1 | метод из статьи: карта активации и сверка с истиной |
| [prompts/foreign_code.md](prompts/foreign_code.md) | 2.2 | разведка чужого репозитория и перенос метода на Python |
| [prompts/logging.md](prompts/logging.md) | 2.3 | логирование: короткий и подробный запрос |
| [prompts/supplementary.md](prompts/supplementary.md) | 2.4 | статья: вёрстка, библиография, supplementary, редактура |
| [prompts/journal_club.md](prompts/journal_club.md) | 2.5 | статья → доклад для журнального клуба |
| [prompts/mcp.md](prompts/mcp.md) | 4.4 | MCP-сервер с mcpservers.org: пример — Context7 |
| [prompts/goal_classification.md](prompts/goal_classification.md) | 6.1 | цель по метрике классификации |
| [prompts/goal_survival.md](prompts/goal_survival.md) | 6.1 | цель по анализу выживаемости |
| [prompts/search_strategy.md](prompts/search_strategy.md) | 6.3 | многошаговая стратегия поиска в PubMed |
| [prompts/meta_config.md](prompts/meta_config.md) | 6.4 | мета-конфигурирование: агент собирает себе инструменты |
| [prompts/handoff.md](prompts/handoff.md) | — | передача задачи другому агенту |

---

## Конфигурация OpenCode

### Провайдер модели

[`.opencode/opencode.jsonc`](.opencode/opencode.jsonc) — образец того, как
добавить провайдера, которого нет в каталоге OpenCode (урок 1.4).

Файл подробно прокомментирован: что означает каждое поле и откуда брать
значения. Провайдер в нём закомментирован, чтобы файл работал сразу после
копирования. Ключ в файл не пишется — только имя переменной окружения.

Готовый промпт, чтобы агент написал такой конфиг сам, —
[prompts/provider.md](prompts/provider.md).

### Git

Инструмент модуля 3 — [Gitnuro](https://gitnuro.com/): бесплатный
графический клиент Git для Windows, macOS и Linux, без терминала.
Linux-сборка идёт одним `.jar` и требует установленной Java.

Запасные шаблоны: [handouts/gitignore_template.txt](handouts/gitignore_template.txt),
[handouts/readme_template.md](handouts/readme_template.md),
[handouts/LICENSE_MIT.txt](handouts/LICENSE_MIT.txt).

### Права агента

[handouts/opencode.jsonc](handouts/opencode.jsonc) — пример прав: запись
в сырые данные запрещена, удаление и перемещение файлов требуют
подтверждения (урок 1.5).

Важно: правило по образцу защищает от **случайного** удаления.
Против намеренного обхода (`find -delete`, `python -c "os.remove(...)"`)
нужен Docker или отдельный пользователь.

---

## Раздатки

| Файл | О чём |
|---|---|
| [handouts/prerequisites.md](handouts/prerequisites.md) | что нужно знать до начала + шпаргалка по терминам |
| [handouts/STUDENT_PLEDGE.md](handouts/STUDENT_PLEDGE.md) | памятка «что я не делаю» |
| [handouts/role_card.md](handouts/role_card.md) | карточка роли в мультиагентной работе |
| [handouts/multiagent_checklist.md](handouts/multiagent_checklist.md) | чек-лист мультиагентной работы |
| [handouts/evidence_ladder.md](handouts/evidence_ladder.md) | лестница доказательств |
| [handouts/spec_checklist.md](handouts/spec_checklist.md) | чек-лист спецификации проекта |
| [handouts/readme_template.md](handouts/readme_template.md) | шаблон README для научного проекта (3.4) |
| [handouts/gitignore_template.txt](handouts/gitignore_template.txt) | запасной `.gitignore` для Python-проекта (3.1) |
| [handouts/LICENSE_MIT.txt](handouts/LICENSE_MIT.txt) | шаблон MIT-лицензии (3.4) |
| [handouts/prompts_template.md](handouts/prompts_template.md) | шаблон промпта из восьми пунктов (4.1) |
| [handouts/skills_template/run-stats/](handouts/skills_template/run-stats/) | запасной skill описательной статистики (4.5) |
| [handouts/skills_template/debug-pvalue/](handouts/skills_template/debug-pvalue/) | запасной skill-ранбук для отладки p-value (4.5) |

---

## Лицензии

Материалы курса — см. [LICENSE](LICENSE). Датасеты сохраняют лицензии
первоисточников; они указаны в
[datasets/HEAVY_DATASETS.md](datasets/HEAVY_DATASETS.md).
