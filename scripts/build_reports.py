"""Build the published artifacts: an interactive dashboard and a landing page.

Everything is generated from the database, so the reports directory can be
redeployed at any time and always matches ``data/checking-logs.sqlite``.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import plotly.graph_objects as go  # noqa: E402

from src.config import FIGURES_DIR, REPORTS_DIR  # noqa: E402
from src.db import read_sql  # noqa: E402
from src.style import PALETTE, PLOTLY_TEMPLATE  # noqa: E402

REPO_URL = "https://github.com/AnnaDenis23/pandas-sql-viz-portfolio"
X_AXIS_MAX = 20
FRAME_MS = 120

FIGURES = [
    (
        "ab_test_pairs.png",
        "A/B-тест: срок сдачи до и после просмотра",
        "Медиана смещается на 58 часов в тестовой группе и на 5 — в контрольной.",
    ),
    (
        "case_labs.png",
        "Лаборатории: нагрузка и успешность",
        "project1 — самая тяжёлая: около 70 проверок на человека.",
    ),
    (
        "case_attempts.png",
        "Сколько попыток уходит на лабораторию",
        "Медиана — 3, p95 — 45, максимум — 164 попытки.",
    ),
    (
        "case_weekly.png",
        "Активность по неделям",
        "41% всех проверок приходится на неделю 11–17 мая.",
    ),
    (
        "case_retention.png",
        "Retention по когортам",
        "Основная когорта — 19 человек, удержание через две недели — 53%.",
    ),
]


def load_daily_progress() -> pd.DataFrame:
    progress = read_sql("""
        SELECT uid, timestamp, numTrials
        FROM checker
        WHERE uid LIKE 'user_%'
          AND status = 'ready'
          AND labname = 'project1'
        ORDER BY timestamp
        """)
    progress["timestamp"] = pd.to_datetime(progress["timestamp"])
    progress["date"] = progress["timestamp"].dt.date
    return (
        progress.groupby(["date", "uid"])["numTrials"]
        .max()
        .unstack()
        .sort_index()
        .ffill()
        .fillna(0)
    )


def build_dashboard() -> Path:
    daily = load_daily_progress()
    days = daily.index
    users = daily.columns.tolist()

    initial = [
        go.Scatter(
            x=[1],
            y=[float(daily.iloc[0][uid])],
            mode="lines+markers",
            name=uid,
        )
        for uid in users
    ]

    frames = []
    for step in range(len(days)):
        x_axis = np.arange(1, step + 2)
        frames.append(
            go.Frame(
                name=str(step),
                data=[
                    go.Scatter(
                        x=x_axis,
                        y=daily.iloc[: step + 1][uid].to_numpy(),
                        mode="lines+markers",
                        name=uid,
                    )
                    for uid in users
                ],
            )
        )

    figure = go.Figure(data=initial, frames=frames)
    figure.update_layout(
        template=PLOTLY_TEMPLATE,
        title="Прогресс по project1: накопленные попытки сдачи",
        xaxis=dict(
            title="День проекта",
            range=[1, X_AXIS_MAX],
            dtick=1,
        ),
        yaxis=dict(title="Попыток сдать project1"),
        legend_title="Участник",
        height=600,
        updatemenus=[
            {
                "type": "buttons",
                "showactive": False,
                "x": 0.02,
                "y": 1.12,
                "buttons": [
                    {
                        "label": "Play",
                        "method": "animate",
                        "args": [
                            None,
                            {
                                "frame": {"duration": FRAME_MS, "redraw": True},
                                "fromcurrent": True,
                                "transition": {"duration": 0},
                            },
                        ],
                    },
                    {
                        "label": "Pause",
                        "method": "animate",
                        "args": [
                            [None],
                            {
                                "frame": {"duration": 0, "redraw": False},
                                "mode": "immediate",
                                "transition": {"duration": 0},
                            },
                        ],
                    },
                ],
            }
        ],
        annotations=[
            {
                "text": f"{len(users)} участников · {len(days)} дней · источник: checker",
                "xref": "paper",
                "yref": "paper",
                "x": 1,
                "y": -0.15,
                "showarrow": False,
                "font": {"size": 11, "color": PALETTE["muted"]},
            }
        ],
    )

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    target = REPORTS_DIR / "dashboard.html"
    figure.write_html(target, include_plotlyjs="cdn", full_html=True, auto_open=False)
    return target


CSS = """
:root { color-scheme: light; }
* { box-sizing: border-box; }
body {
  margin: 0;
  font-family: -apple-system, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
  background: #F5F6F8;
  color: #1F2430;
  line-height: 1.55;
}
main { max-width: 1040px; margin: 0 auto; padding: 48px 24px 72px; }
h1 { font-size: 34px; margin: 0 0 8px; letter-spacing: -0.02em; }
h2 { font-size: 20px; margin: 40px 0 16px; }
p.lead { color: #5A6273; font-size: 17px; margin: 0 0 28px; }
.cta {
  display: inline-block; padding: 12px 20px; border-radius: 8px;
  background: #2E5AAC; color: #fff; text-decoration: none; font-weight: 600;
}
.cta:hover { background: #24478B; }
.grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 20px; }
figure {
  margin: 0; background: #fff; border-radius: 12px; overflow: hidden;
  box-shadow: 0 1px 3px rgba(16, 24, 40, 0.08);
}
figure img { width: 100%; display: block; }
figcaption { padding: 14px 16px 18px; font-size: 14px; color: #5A6273; }
figcaption strong { display: block; color: #1F2430; font-size: 15px; margin-bottom: 4px; }
footer { margin-top: 48px; font-size: 13px; color: #8C8C8C; }
a { color: #2E5AAC; }
"""

PAGE = """<!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Портфолио: pandas, SQL и визуализация</title>
<style>__CSS__</style>
</head>
<body>
<main>
  <h1>Портфолио: pandas, SQL и визуализация</h1>
  <p class="lead">Аналитика учебной платформы: A/B-тест влияния просмотра страницы
  на срок сдачи, воронка автопроверок и вовлечённость участников.</p>
  <a class="cta" href="dashboard.html">Открыть интерактивный дашборд →</a>

  <h2>Ключевые результаты</h2>
  <div class="grid">__CARDS__</div>

  <h2>Как воспроизвести</h2>
  <p>Данные и код лежат в <a href="__REPO__">репозитории</a>: SQL-вьюхи — в
  <code>sql/</code>, переиспользуемые функции — в <code>src/</code>, ноутбуки —
  в <code>notebooks/</code>, отчёты собираются командой
  <code>python scripts/build_reports.py</code>.</p>

  <footer>Отчёты собраны из <code>data/checking-logs.sqlite</code>.</footer>
</main>
</body>
</html>
"""


def build_index() -> Path:
    cards = []
    for filename, title, caption in FIGURES:
        image = FIGURES_DIR / filename
        if not image.exists():
            continue
        cards.append(
            f'<figure><img src="figures/{filename}" alt="{title}" loading="lazy">'
            f"<figcaption><strong>{title}</strong>{caption}</figcaption></figure>"
        )

    html = (
        PAGE.replace("__CSS__", CSS)
        .replace("__CARDS__", "\n".join(cards))
        .replace("__REPO__", REPO_URL)
    )
    target = REPORTS_DIR / "index.html"
    target.write_text(html, encoding="utf-8")
    return target


def main() -> int:
    dashboard = build_dashboard()
    index = build_index()
    print(f"dashboard: {dashboard.relative_to(REPORTS_DIR.parent)}")
    print(f"index:     {index.relative_to(REPORTS_DIR.parent)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
