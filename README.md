# Pandas / SQL / Data Visualization Portfolio

Аналитика учебной платформы: A/B-тест влияния просмотра страницы на срок сдачи,
воронка автопроверок и вовлечённость участников. Python, pandas, SQLite, matplotlib,
seaborn, Plotly.

[![CI](https://github.com/AnnaDenis23/pandas-sql-viz-portfolio/actions/workflows/ci.yml/badge.svg)](https://github.com/AnnaDenis23/pandas-sql-viz-portfolio/actions/workflows/ci.yml)
[![Pages](https://github.com/AnnaDenis23/pandas-sql-viz-portfolio/actions/workflows/pages.yml/badge.svg)](https://github.com/AnnaDenis23/pandas-sql-viz-portfolio/actions/workflows/pages.yml)
![Python](https://img.shields.io/badge/python-3.10%2B-2E5AAC)
[![License: MIT](https://img.shields.io/badge/license-MIT-2E5AAC)](LICENSE)

**[Live demo →](https://annadenis23.github.io/pandas-sql-viz-portfolio/)**
(интерактивный дашборд и ключевые графики; публикуется из `reports/` через GitHub Pages)

---

## Результаты

**A/B-тест: помогает ли просмотр страницы сдать работу раньше**

| Группа | Пользователей | Медиана изменения, ч | 95% CI | p (Уилкоксон) |
|---|---|---|---|---|
| test | 7 | **+58,2** | −33,8 … +88,2 | 0,22 |
| control | 15 | +5,2 | −31,4 … +37,6 | 0,98 |

Направление эффекта совпадает с гипотезой (разница медиан 53 часа), но при 7 участниках
в тестовой группе и разбросе в сотни часов результат статистически не значим
(p Манна–Уитни 0,27, дельта Клиффа 0,31). Нужна выборка на порядок больше — это
и есть честный вывод, а не «гипотеза подтверждена».

![A/B: срок сдачи до и после просмотра](reports/figures/ab_test_pairs.png)

**Сквозной кейс: сколько стоит сдать лабораторную**

![Лаборатории: нагрузка и успешность](reports/figures/case_labs.png)

- 94% журнала пригодно к анализу: 185 событий без `uid`, 194 без `labname`.
- Половина проверок не приводит к приёмке: 1700 из 3402 событий — `ready`.
- `project1` — около 70 проверок на участника и самая низкая доля успешных (51%);
  на поздних лабораториях доля доходит до 74%.
- Медиана — 3 попытки на пару «пользователь × лаборатория», p95 — 45, максимум — 164.
- 41% всех проверок приходится на неделю 11–17 мая (дедлайн проекта).

---

## Что внутри

```
.
├── data/                  # фикстуры: SQLite-база и CSV (см. data/README.md)
├── notebooks/
│   ├── sql/               # 5 ноутбуков: SELECT, JOIN, подзапросы, агрегаты, A/B
│   ├── visualization/     # 10 ноутбуков: matplotlib, seaborn, Plotly
│   └── case_study/        # сквозной кейс: воронка, нагрузка, retention
├── sql/                   # канонические запросы и VIEW (единая формула метрики)
├── src/
│   ├── config.py          # пути проекта
│   ├── db.py              # подключение и чтение из SQLite
│   ├── metrics.py         # определения метрик и статистика
│   └── style.py           # общая палитра и тема графиков
├── scripts/
│   ├── bootstrap.py       # окружение в одну команду
│   ├── build_reports.py   # dashboard.html и landing page
│   ├── execute_notebooks.py
│   └── check_environment.py
├── tests/                 # pytest: метрики, БД, исполнение ноутбуков
├── reports/               # собранные артефакты для GitHub Pages
└── Makefile
```

Логика не дублируется по ноутбукам: метрика `delta_hours` определена один раз
в `sql/views.sql`, расчёты и статистика — в `src/metrics.py`, палитра — в `src/style.py`.
Ноутбуки импортируют эти модули, поэтому формула и стиль совпадают везде.

---

## Быстрый старт

```bash
git clone https://github.com/AnnaDenis23/pandas-sql-viz-portfolio.git
cd pandas-sql-viz-portfolio
python scripts/bootstrap.py        # venv + зависимости + проверка + JupyterLab
```

Скрипт создаёт `.venv`, ставит пины из `requirements.txt`, проверяет окружение и
открывает JupyterLab в `notebooks/`. Повторный запуск переиспользует окружение,
`--reinstall` пересоздаёт его, `--no-launch` только готовит среду.

Дальше — `make`:

| Команда | Что делает |
|---|---|
| `make install` | venv и зависимости |
| `make run` | JupyterLab |
| `make check` | пакеты, `src`, база |
| `make test` | pytest |
| `make lint` / `make format` | ruff + black |
| `make reports` | пересобрать `reports/` |
| `make notebooks` | исполнить все ноутбуки с сохранением выводов |

Ручная установка:

```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
jupyter lab notebooks/
```

Требуется Python 3.10+; проверено на 3.12.

---

## Ноутбуки

| Ноутбук | Тема |
|---|---|
| `sql/sql_ab_test_analysis.ipynb` | A/B-тест: Wilcoxon, бутстрап-CI, размер эффекта |
| `sql/sql_aggregations_metrics.ipynb` | MIN/MAX/AVG метрики и корреляции Пирсона и Спирмена |
| `sql/sql_basic_select_queries.ipynb` | Схема таблицы, фильтры, объём и охват данных |
| `sql/sql_joins_data_merging.ipynb` | JOIN и сборка витрины test/control |
| `sql/sql_subqueries_analysis.ipynb` | Подзапросы и пересечение аудиторий |
| `visualization/viz_bar_category_comparison.ipynb` | Стек по периодам суток |
| `visualization/viz_bar_multiple_series.ipynb` | Рабочие дни против выходных |
| `visualization/viz_box_outliers_detection.ipynb` | Boxplot и выбросы в A/B-данных |
| `visualization/viz_heatmap_correlation_matrix.ipynb` | Тепловые карты день × час |
| `visualization/viz_hist_distribution_analysis.ipynb` | Распределение часов активности |
| `visualization/viz_line_custom_styling.ipynb` | Просмотры и коммиты по дням |
| `visualization/viz_line_trends_analysis.ipynb` | Динамика просмотров |
| `visualization/viz_plotly_interactive_dashboard.ipynb` | Анимация Plotly |
| `visualization/viz_scatter_correlation_analysis.ipynb` | Scatter matrix и KDE |
| `visualization/viz_seaborn_advanced_plots.ipynb` | Кумулятивные линии seaborn |
| `case_study/case_lab_workload.ipynb` | Воронка, нагрузка, retention |

---

## Инженерная часть

- **Воспроизводимость.** Зависимости закреплены, якорь проекта — `src/config.py`,
  а не текущая папка: ноутбуки работают из любого каталога.
- **Одна метрика — одно место.** `sql/views.sql` создаёт TEMP VIEW
  `v_lab_deliveries` и `v_user_phases`; отрицательное `delta_hours` значит «сдано раньше
  дедлайна». Раньше формула копировалась в пять ноутбуков и в одном из них знак был перевёрнут.
- **Тесты.** `pytest` проверяет инварианты метрик (знак, равенство 0/пропуски),
  совпадение пересчёта с SQL и исполнение всех ноутбуков с нуля.
- **CI.** GitHub Actions: ruff, black, быстрые тесты и отдельный job, который
  исполняет все 16 ноутбуков (ловит битые пути и незакрытые соединения).
- **Отчёты из кода.** `scripts/build_reports.py` собирает `reports/dashboard.html`
  и landing page прямо из базы.

Данные описаны в [data/README.md](data/README.md).

---

## English summary

A small portfolio of product-analytics work on a course-platform log: an A/B test
of whether viewing a lab page speeds up submission, a funnel analysis of automated
checks, and weekly retention. Findings above are the real numbers from the fixture.

The test group's median shifts 58 hours earlier (bootstrap CI −34…+88, Wilcoxon
p = 0.22), the control group is flat (+5 hours). The direction matches the hypothesis,
but with 7 paired users the effect is not significant — the project reports that
honestly instead of claiming a win.

Engineering: reusable package under `src/`, SQL views as the single source of truth
for metric definitions, `pytest` invariant tests, GitHub Actions that execute every
notebook, and a static dashboard published to GitHub Pages.

Run it with `python scripts/bootstrap.py`, or `make install && make run`.

---

## Лицензия

Код — MIT ([LICENSE](LICENSE)). Датасет — учебный лог курса, см. `data/README.md`.
