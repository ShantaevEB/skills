"""Образец отчёта в фирменном стиле: обложка и три страницы с основными приёмами.
Все цифры и названия в образце вымышлены.

Запуск: python3 example_report.py [куда.docx] [папка_для_картинок]
"""
import sys
from pathlib import Path

from render_html import render
from report_kit import CENTER, FILL_ACCENT, FILL_DARK, FILL_HEAD, FILL_SOFT, INK, PAGE_W, RIGHT, TONES, Report


def cover_page(folder: Path, title: str, subtitle: str, author: str, roles: tuple[str, ...], date: str,
               kicker: str = "") -> Path:
    """Обложка А4: тёмный фон, крупное название, лента с узлами, автор внизу. Рисуется в HTML
    и вставляется картинкой на всю страницу, поэтому текст на ней меняется пересборкой, а не в Word."""
    path = "M -60 250 C 180 150, 340 320, 520 235 S 860 120, 1100 195"
    tiles = "".join(f'<rect x="{i * 180}" y="50" width="140" height="300" rx="28" fill="rgba(255,255,255,.05)" '
                    f'stroke="rgba(255,255,255,.16)" stroke-width="1.5"/>' for i in range(6))
    dots = "".join(f'<circle cx="{x}" cy="{y}" r="25" fill="#fff"/><text x="{x}" y="{y + 8}" text-anchor="middle" '
                   f'font-size="23" font-weight="700" fill="#0A84FF">{i}</text>'
                   for i, (x, y) in enumerate(((174, 215), (396, 259), (748, 178), (957, 168)), start=1))
    lines = "".join(f'<div class="r">{role}</div>' for role in roles)
    html = f"""<!doctype html><html><head><meta charset="utf-8"><style>
*{{box-sizing:border-box;margin:0;padding:0}}
body{{width:1240px;height:1754px;background:#050507;color:#F5F5F7;font-family:Arial,Helvetica,sans-serif;overflow:hidden}}
.glow{{position:absolute;left:-200px;top:820px;width:1700px;height:900px;
  background:radial-gradient(closest-side,rgba(10,132,255,.30),rgba(94,92,230,.12) 55%,transparent 75%)}}
.top{{position:absolute;left:100px;right:100px;top:104px;font-size:21px;font-weight:700;letter-spacing:3px;color:#0A84FF}}
h1{{position:absolute;left:100px;right:90px;top:300px;font-size:92px;line-height:1.04;letter-spacing:-2.5px}}
.sub{{position:absolute;left:100px;right:100px;top:716px;font-size:36px;line-height:1.3}}
svg{{position:absolute;left:100px;top:940px;width:1040px;height:420px;overflow:visible}}
.by{{position:absolute;left:100px;right:100px;bottom:104px;display:flex;justify-content:space-between;align-items:flex-end}}
.k{{font-size:20px;color:#8E8E93;letter-spacing:1px}}.n{{font-size:40px;font-weight:700;margin:6px 0 8px}}
.r{{font-size:20px;color:#8E8E93;margin-top:6px}}
</style></head><body><div class="glow"></div><div class="top">{kicker}</div><h1>{title}</h1>
<div class="sub">{subtitle}</div>
<svg viewBox="0 0 1040 420"><defs><linearGradient id="g" x1="0" x2="1"><stop offset="0" stop-color="#0A84FF"/>
<stop offset="1" stop-color="#5E5CE6"/></linearGradient><filter id="b" x="-20%" y="-80%" width="140%" height="260%">
<feGaussianBlur stdDeviation="22"/></filter></defs>{tiles}
<path d="{path}" stroke="url(#g)" stroke-width="60" fill="none" stroke-linecap="round" filter="url(#b)" opacity=".55"/>
<path d="{path}" stroke="url(#g)" stroke-width="56" fill="none" stroke-linecap="round"/>{dots}</svg>
<div class="by"><div><div class="k">ПОДГОТОВИЛ</div><div class="n">{author}</div>{lines}</div><div class="r">{date}</div></div>
</body></html>"""
    folder.mkdir(parents=True, exist_ok=True)
    page = folder / "report_cover.html"
    page.write_text(html, encoding="utf-8")
    return render(page, folder / "report_cover.png", 1240, 1754)


def build(out: Path, images: Path) -> Path:
    cover = cover_page(images, "План развития продукта на следующий год", "Что сделано, что нужно и сколько это стоит",
                       "Имя Фамилия", ("Должность, компания",), "Декабрь 2026 года", "НАЗВАНИЕ КОМПАНИИ")
    r = Report(cover)

    # Страница 2: вводный раздел — абзац, три цифры, сетка карточек, выноска
    r.h1("1. Месяц исследования: что сделано")
    r.p("За месяц проведены интервью и опросы клиентов и партнёров. Разобраны пожелания — от доставки "
        "до возвратов. По ним определены идеи, которые доведены до прототипов.")
    r.blocks([[{"head": "4 недели", "body": "интервью и опросы\nклиентов и партнёров", "fill": FILL_SOFT, "head_size": 17},
               {"head": "120", "body": "пожеланий и отзывов\nразобрано по темам", "fill": FILL_SOFT, "head_size": 17},
               {"head": "4 идеи", "body": "доведены\nдо прототипа", "fill": FILL_SOFT, "head_size": 17}]],
             [PAGE_W / 3] * 3, keep=False)
    r.h2("Пожелания по темам")
    r.p("Шесть самых частых тем.", keep=True)
    r.cards([(30, "Доставка", "Интервалы · отслеживание курьера · самовывоз"),
             (22, "Оплата", "Рассрочка · сохранённые карты · чеки"),
             (18, "Каталог", "Фильтры · сравнение · фото"),
             (14, "Поддержка", "**Чат** · скорость ответа"),
             (11, "Мобильное приложение", "Вход · работа без сети"),
             (9, "Возвраты", "Пункты приёма · сроки")], 3)
    r.callout("**Вывод.** В первую очередь нужна доставка: о ней каждый четвёртый отзыв. "
              "Следом — оплата: на этом шаге теряется больше всего заказов.", fill=FILL_SOFT)

    # Страница 3: ресурсы — таблица с цветной очередью, полоса итогов по очередям, карта зависимостей
    r.h1("2. Ресурсы", new_page=True)
    r.h2("2.1. Команда")
    r.p("Стоимость включает налоги и взносы.", keep=True)
    team = [(1, "Дизайнеры: макеты, прототипы, тесты", "2", "6,0 млн ₽"),
            (1, "Разработчик: сайт и приложение", "1", "5,0 млн ₽"), (2, "Аналитик: метрики и отчёты", "1", "4,0 млн ₽"),
            (2, "Маркетолог: запуск и продвижение", "1", "3,5 млн ₽"), (3, "Операторы поддержки", "2", "4,5 млн ₽"),
            (3, "Тестировщик: сценарии проверки", "1", "3,0 млн ₽")]
    wave_fill = dict(zip((1, 2, 3), TONES["yellow"]))
    r.table(["Очередь", "Роль и зона ответственности", "Чел.", "Стоимость в год"],
            [[f"**{w}-я**", role, n, cost] for w, role, n, cost in team] + [["", "Итого", "8", "26,0 млн ₽"]],
            [1.9, 9.9, 1.4, 3.8], fills={(i, 0): wave_fill[t[0]] for i, t in enumerate(team)},
            align={0: CENTER, 2: CENTER, 3: RIGHT}, total_row=True, keep_next=True)
    r.blocks([[{"head": f"{w}-я очередь · {who}", "body": why, "fill": wave_fill[w], "head_size": 9.5, "body_color": INK}
               for w, who, why in ((1, "3 чел.", "рисуют и собирают первую версию"),
                                   (2, "2 чел.", "запускают и считают результат"),
                                   (3, "3 чел.", "поддержка клиентов и качество"))]], [PAGE_W / 3] * 3, size=9)
    r.h2("2.2. Карта зависимостей")
    r.p("Цвет показывает группу ресурсов, насыщенность — силу зависимости.", keep=True)
    levels = {3: "Критично", 2: "Для развития", 1: "Желательно", 0: "Не требуется"}
    rows = [("Дизайнеры", "yellow", (3, 2, 1)), ("Подписки", "green", (3, 2, 2)),
            ("Рабочая станция", "blue", (1, 1, 1)), ("Сервер", "red", (0, 2, 3))]
    fills = {(i, 0): TONES[c][2] for i, (_, c, _) in enumerate(rows)}
    for i, (_, color, marks) in enumerate(rows):
        fills.update({(i, j + 1): TONES[color][3 - m] for j, m in enumerate(marks) if m})
    r.table(["Ресурс", "Продукт А", "Продукт Б", "Продукт В"],
            [[f"**{name}**"] + [levels[m] for m in marks] for name, _, marks in rows],
            [5.0, 4.0, 4.0, 4.0], size=8.5, fills=fills, align={1: CENTER, 2: CENTER, 3: CENTER})
    r.chips([(TONES["yellow"][0], "Люди"), (TONES["green"][0], "Инструменты"), (TONES["blue"][0], "Оборудование"),
             (TONES["red"][0], "Инфраструктура")])

    # Страница 4: сравнение и итог — две плашки, полосы в масштабе, ключевые цифры, просьба
    r.h1("3. Заказная разработка или своя команда", new_page=True)
    r.blocks([[{"head": "На заказ — от 40 млн ₽", "body": "Четыре продукта\n**плюс поддержка каждый год**",
                "fill": FILL_HEAD, "head_size": 11, "body_color": INK},
               {"head": "Своя команда — до 26 млн ₽ в год", "body": "Те же продукты\n**поддержка внутри**",
                "fill": FILL_ACCENT, "head_size": 11, "body_color": INK}]], [PAGE_W / 2] * 2)
    r.p("**Затраты за пять лет**", size=10, after=3, keep=True)
    r.blocks([[{"head": "На заказ", "fill": "FFFFFF", "head_size": 9.5},
               {"head": "разработка и пять лет поддержки", "fill": FILL_DARK, "head_size": 9.5},
               {"head": "от 200 млн ₽", "fill": "FFFFFF", "head_size": 10.5, "align": RIGHT}]], [2.8, 10.6, 3.6], after=2)
    r.blocks([[{"head": "Своя команда", "fill": "FFFFFF", "head_size": 9.5},
               {"head": " ", "fill": TONES["blue"][0], "head_size": 9.5},
               {"head": "пять лет по 26 млн ₽", "head_size": 9.5},
               {"head": "около 130 млн ₽", "fill": "FFFFFF", "head_size": 10.5, "align": RIGHT}]],
             [2.8, 6.9, 3.7, 3.6], keep=False)
    r.h1("4. Итог")
    r.callout("**Продукты доведены до работающих прототипов.** Внедрение требует команды, оборудования и бюджета.\n"
              "**Прошу утвердить или скорректировать ресурсный план.**")
    r.h2("Решения")
    r.table(["№", "Решение", "Сумма"],
            [["**1**", "Подписки и платёжный сервис — в первую очередь", "1,0 млн ₽ в год"],
             ["**2**", "Сервер: покупка через полгода", "3,0 млн ₽ разово"],
             ["**3**", "Команда в три очереди", "26,0 млн ₽ в год"]],
            [1.0, 11.6, 4.4], fills={(0, 0): TONES["green"][0], (1, 0): TONES["blue"][0], (2, 0): TONES["yellow"][0]},
            align={0: CENTER})
    return r.save(out)


if __name__ == "__main__":
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "example_report.docx")
    print(build(out, Path(sys.argv[2] if len(sys.argv) > 2 else out.parent / "img")))
