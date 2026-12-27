"""Образцы слайдов в тёмном стиле. Каждая функция — один приём; берите нужные и меняйте содержание.
Все цифры и названия в образцах вымышлены.

Запуск: python3 example_deck.py [куда.pptx] [папка_для_картинок]
"""
import sys
from pathlib import Path

from pptx.enum.shapes import MSO_SHAPE

from deck_kit import (BLACK, BLUE, CARD2, CENTER, FULL, GREEN, GREY, MIDDLE, RED, RIGHT, WHITE, X0, YELLOW, Deck,
                      accent, add_line, card, chip, columns, gradient, hline, picture, shade, text)
from render_html import render

GROUPS = {"people": ("Люди", YELLOW), "tools": ("Инструменты", GREEN), "infra": ("Инфраструктура", RED)}


def bezier(p0, p1, p2, p3, t):
    u = 1 - t
    return tuple(u ** 3 * a + 3 * u * u * t * b + 3 * u * t * t * c + t ** 3 * d for a, b, c, d in zip(p0, p1, p2, p3))


def cover_background(folder: Path) -> Path:
    """Фон обложки: светящаяся лента проходит через плитки. Рисуется в HTML, потому что
    градиенты, размытие и кривые в PowerPoint не собрать."""
    seg1 = ((-70, 150), (250, 60), (470, 230), (716, 140))
    seg2 = ((716, 140), (962, 50), (1180, 40), (1500, 120))
    path = "M -70 150 C 250 60, 470 230, 716 140 S 1180 40, 1500 120"
    nodes = [bezier(*seg1, 0.38), bezier(*seg1, 0.82), bezier(*seg2, 0.4), bezier(*seg2, 0.78)]
    tiles = "".join(f'<rect x="{i * 246.4:.0f}" y="20" width="200" height="220" rx="28" fill="rgba(255,255,255,.05)" '
                    f'stroke="rgba(255,255,255,.16)" stroke-width="1.5"/>' for i in range(6))
    dots = "".join(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="22" fill="#fff"/><text x="{x:.0f}" y="{y + 7:.0f}" '
                   f'text-anchor="middle" font-size="20" font-weight="700" fill="#0A84FF">{i}</text>'
                   for i, (x, y) in enumerate(nodes, start=1))
    html = f"""<!doctype html><html><head><meta charset="utf-8"><style>
*{{margin:0;padding:0}}body{{width:1600px;height:900px;background:#050507;overflow:hidden;font-family:Arial,sans-serif}}
.glow{{position:absolute;left:0;top:330px;width:1600px;height:620px;
  background:radial-gradient(closest-side,rgba(10,132,255,.28),rgba(94,92,230,.10) 55%,transparent 78%)}}
svg{{position:absolute;left:84px;top:452px;width:1432px;height:260px;overflow:visible}}
</style></head><body><div class="glow"></div><svg viewBox="0 0 1432 260"><defs>
<linearGradient id="g" x1="0" x2="1"><stop offset="0" stop-color="#0A84FF"/><stop offset="1" stop-color="#5E5CE6"/>
</linearGradient><filter id="b" x="-20%" y="-80%" width="140%" height="260%"><feGaussianBlur stdDeviation="20"/></filter>
</defs>{tiles}
<path d="{path}" stroke="url(#g)" stroke-width="50" fill="none" stroke-linecap="round" filter="url(#b)" opacity=".55"/>
<path d="{path}" stroke="url(#g)" stroke-width="46" fill="none" stroke-linecap="round"/>{dots}</svg></body></html>"""
    folder.mkdir(parents=True, exist_ok=True)
    page = folder / "cover_bg.html"
    page.write_text(html, encoding="utf-8")
    return render(page, folder / "cover_bg.png")


def cover(deck: Deck, background: Path):
    """Обложка: фон-картинка на весь слайд, крупное название, автор и дата внизу."""
    s = deck.slide()
    picture(s, background, 0, 0, 13.333)
    text(s, X0, 0.7, 8, 0.3, "НАЗВАНИЕ КОМПАНИИ", size=14, bold=True, color=BLUE)
    text(s, X0, 1.3, FULL, 1.7, "План развития продукта\nна следующий год", size=50, bold=True, spacing=0.98)
    text(s, X0, 3.08, FULL, 0.45, "Что сделано, что нужно и сколько это стоит", size=24)
    text(s, X0, 5.98, 4, 0.25, "ПОДГОТОВИЛ", size=11, color=GREY)
    text(s, X0, 6.2, 6, 0.4, "Имя Фамилия", size=22, bold=True)
    text(s, X0, 6.66, 8, 0.3, "Должность, компания", size=12, color=GREY)
    text(s, X0 + FULL - 4, 6.9, 4, 0.3, "Декабрь 2026 года", size=12, color=GREY, align=RIGHT)


def stats_and_panel(deck: Deck):
    """Слева три цифры столбцом, справа главная картинка или схема (здесь вместо неё плашка)."""
    s = deck.slide("Месяц исследования: что получилось")
    for i, (num, label) in enumerate((("4 недели", "интервью и опросы\nклиентов и партнёров"),
                                      ("120", "пожеланий и отзывов\nразобрано по темам"),
                                      ("4 идеи", "доведены\nдо прототипа"))):
        y = 1.55 + i * 1.72
        card(s, X0, y, 3.35, 1.55)
        text(s, X0 + 0.3, y + 0.2, 2.9, 0.6, num, size=30, bold=True)
        text(s, X0 + 0.3, y + 0.85, 2.9, 0.6, label, size=13, color=GREY, spacing=1.08)
    card(s, 4.3, 1.55, 8.33, 4.99)
    text(s, 4.3, 1.55, 8.33, 4.99, "Здесь схема или инфографика:\nкартинка из HTML через picture()", size=16,
         color=GREY, align=CENTER, anchor=MIDDLE, spacing=1.2)


def number_grid(deck: Deck):
    """Сетка 3 × 3: крупное число, название, серая расшифровка. Внизу вывод в две строки."""
    s = deck.slide("Отзывы клиентов: 120 пожеланий, девять тем")
    items = [(30, "Доставка", "Интервалы, отслеживание курьера"),
             (22, "Оплата", "Рассрочка, сохранённые карты"), (18, "Каталог", "Фильтры, сравнение, фото"),
             (14, "Поддержка", "Чат, скорость ответа"), (11, "Мобильное приложение", "Вход, работа без сети"),
             (9, "Возвраты", "Пункты приёма, сроки"), (7, "Лояльность", "Баллы, персональные скидки"),
             (5, "Уведомления", "Статус заказа, акции"), (4, "Прочее", "Упаковка, подарочные карты")]
    xs, w = columns(3)
    for i, (num, name, note) in enumerate(items):
        x, y = xs[i % 3], 1.42 + (i // 3) * 1.44
        card(s, x, y, w, 1.36)
        text(s, x + 0.25, y, 0.85, 1.36, str(num), size=40, bold=True, anchor=MIDDLE)
        add_line(text(s, x + 1.1, y, w - 1.3, 1.36, name, size=14, bold=True, anchor=MIDDLE), note, 11)
    text(s, X0, 5.85, FULL, 0.9, "В первую очередь нужна **доставка**: о ней каждый четвёртый отзыв.\n"
         "Следом — **оплата**: на этом шаге теряется больше всего заказов.", size=16, spacing=1.15)


def table(deck: Deck):
    """Таблица без сетки: тонкие линии, цветная метка этапа слева, итог на плашке, сноска внизу."""
    s = deck.slide("Команда: 8 специалистов, три очереди найма")
    rows = [(1, "Дизайнеры", "2", "6,0 млн ₽"), (1, "Разработчик", "1", "5,0 млн ₽"),
            (2, "Аналитик", "1", "4,0 млн ₽"), (2, "Маркетолог", "1", "3,5 млн ₽"),
            (3, "Операторы поддержки", "2", "4,5 млн ₽"), (3, "Тестировщик", "1", "3,0 млн ₽")]
    cols = ((X0, 1.4, CENTER), (2.4, 4.6, None), (7.1, 1.0, CENTER), (10.2, 2.43, RIGHT))
    for (x, w, al), head in zip(cols, ("Очередь", "Роль", "Человек", "Стоимость в год")):
        text(s, x, 1.5, w, 0.3, head, size=12, bold=True, color=GREY, align=al)
    for i, (wave, role, people, cost) in enumerate(rows):
        y = 1.9 + i * 0.55
        hline(s, y - 0.04)
        card(s, X0, y + 0.09, 1.4, 0.32, fill=shade(YELLOW, {1: 1.0, 2: 0.55, 3: 0.28}[wave]), radius=0.3)
        text(s, X0, y, 1.4, 0.5, f"{wave}-я очередь", size=11, bold=True, color=BLACK if wave == 1 else WHITE,
             align=CENTER, anchor=MIDDLE)
        text(s, 2.4, y, 4.6, 0.5, role, size=15, bold=True, anchor=MIDDLE)
        text(s, 7.1, y, 1.0, 0.5, people, size=15, align=CENTER, anchor=MIDDLE)
        text(s, 10.2, y, 2.43, 0.5, cost, size=15, align=RIGHT, anchor=MIDDLE)
    card(s, X0 - 0.25, 5.3, FULL + 0.5, 0.52)
    text(s, 2.4, 5.3, 4.6, 0.52, "Итого", size=17, bold=True, anchor=MIDDLE)
    text(s, 10.2, 5.3, 2.43, 0.52, "26,0 млн ₽", size=17, bold=True, align=RIGHT, anchor=MIDDLE)
    text(s, X0, 6.15, FULL, 0.25, "Очередь — порядок найма. Стоимость включает налоги и взносы.", size=11, color=GREY)


def matrix(deck: Deck):
    """Карта зависимостей: цвет — группа, насыщенность — сила связи. Подписи в ячейках, легенда внизу."""
    s = deck.slide("Карта зависимостей: что без чего не запустить")
    levels = {3: (1.0, "Критично"), 2: (0.5, "Для развития"), 1: (0.24, "Желательно"), 0: (0.0, "Не требуется")}
    rows = [("Дизайнеры", "people", (3, 2, 1)), ("Разработчики", "people", (2, 3, 3)),
            ("Подписки", "tools", (3, 2, 2)), ("Платёжный сервис", "tools", (0, 3, 1)), ("Сервер", "infra", (0, 2, 3))]
    px, pw, pitch = 5.5, 2.3, 0.55
    for c, name in enumerate(("Продукт А", "Продукт Б", "Продукт В")):
        text(s, px + c * (pw + 0.05), 1.5, pw, 0.3, name, size=13, bold=True, align=CENTER, anchor=MIDDLE)
    for r, (name, group, marks) in enumerate(rows):
        y = 1.95 + r * pitch
        color = GROUPS[group][1]
        card(s, X0, y + 0.17, 0.17, 0.17, fill=color, radius=0.012)
        text(s, X0 + 0.35, y, 4.3, pitch - 0.05, name, size=14, anchor=MIDDLE)
        for c, level in enumerate(marks):
            share, label = levels[level]
            x = px + c * (pw + 0.05)
            if share:
                card(s, x, y, pw, pitch - 0.05, fill=shade(color, share), radius=0.05)
            ink = (BLACK if color == YELLOW or color == GREEN else WHITE) if level == 3 else (WHITE if share else GREY)
            text(s, x, y, pw, pitch - 0.05, label, size=11, bold=level == 3, color=ink, align=CENTER, anchor=MIDDLE)
    x = X0
    for label, color in GROUPS.values():
        x = chip(s, x, 6.3, label, color, size=11)


def comparison(deck: Deck):
    """Сравнение: карточки с ценами, серая плашка против градиентной, три довода, полосы по масштабу, источники."""
    s = deck.slide("Заказная разработка или своя команда", "Сколько стоят такие решения на рынке")
    xs, w = columns(4)
    for x, (name, kind, price, term) in zip(xs, (("Продукт А", "готовое решение", "2–3 млн ₽", "1–2 месяца"),
                                                 ("Продукт Б", "доработка под заказ", "5–7 млн ₽", "3–5 месяцев"),
                                                 ("Продукт В", "разработка с нуля", "от 20 млн ₽", "8–12 месяцев"),
                                                 ("Продукт Г", "платформа", "от 13 млн ₽", "от 6 месяцев"))):
        card(s, x, 1.52, w, 1.45)
        text(s, x + 0.25, 1.63, w - 0.5, 0.2, "НА ЗАКАЗ", size=10, bold=True, color=BLUE)
        text(s, x + 0.25, 1.84, w - 0.5, 0.3, name, size=16, bold=True)
        text(s, x + 0.25, 2.15, w - 0.35, 0.2, kind, size=9.5, color=GREY)
        text(s, x + 0.25, 2.34, w - 0.5, 0.35, price, size=22, bold=True)
        accent(text(s, x + 0.25, 2.7, w - 0.5, 0.2, f"срок **{term}**", size=12), YELLOW)
    hw = (FULL - 0.2) / 2
    for x, kicker, big, lines, own in ((X0, "НА ЗАКАЗ", "от 40 млн ₽", "Четыре продукта\n**плюс поддержка каждый год**", False),
                                       (X0 + hw + 0.2, "СВОЯ КОМАНДА", "до 26 млн ₽ в год", "Те же продукты\n**поддержка внутри**", True)):
        box = card(s, x, 3.09, hw, 1.02, fill=CARD2)
        if own:
            gradient(box)
        text(s, x + 0.3, 3.22, 2.8, 0.2, kicker, size=10, bold=True, color=WHITE if own else GREY)
        text(s, x + 0.3, 3.46, 2.7, 0.45, big, size=20, bold=True)
        text(s, x + 2.8, 3.09, hw - 2.85, 1.02, lines, size=10, anchor=MIDDLE, spacing=1.12)
    xs, w = columns(3, gap=0.3)
    for x, (head, body) in zip(xs, (("Стоимость", "Команда закрывает объём **дешевле заказа** и не платит за каждую новую задачу."),
                                    ("Сроки", "Прототипы готовы **за недели**, на рынке — **от 1 до 12 месяцев**."),
                                    ("Поддержка", "Своя команда дорабатывает продукты **сразу**, без договора на каждое изменение."))):
        card(s, x, 4.27, 0.03, 0.98, fill=BLUE, shape=MSO_SHAPE.RECTANGLE)
        text(s, x + 0.18, 4.24, w - 0.2, 0.25, head, size=14, bold=True)
        accent(text(s, x + 0.18, 4.54, w - 0.2, 0.72, body, size=10.5, color=GREY, spacing=1.08), WHITE)
    text(s, X0, 5.4, 4, 0.2, "ЗАТРАТЫ ЗА ПЯТЬ ЛЕТ", size=10, bold=True, color=GREY)
    bx, bw, bh = 2.35, 7.6, 0.34
    for y, label, value in ((5.63, "На заказ", "от 200 млн ₽"), (6.04, "Своя команда", "около 130 млн ₽")):
        text(s, X0, y, 1.6, bh, label, size=13, bold=True, anchor=MIDDLE)
        text(s, bx + bw + 0.1, y, X0 + FULL - bx - bw - 0.1, bh, value, size=17, bold=True, align=RIGHT, anchor=MIDDLE)
    card(s, bx, 5.63, bw, bh, fill=shade(GREY, 0.6), radius=0.04)
    text(s, bx + 0.15, 5.63, bw - 0.3, bh, "разработка и пять лет поддержки", size=11, anchor=MIDDLE)
    gradient(card(s, bx, 6.04, bw * 130 / 200, bh, radius=0.04))
    text(s, X0, 6.5, FULL, 0.4, "Источники: здесь перечисляются источники. Цифры на слайде вымышлены.", size=8.5, color=GREY)


def final(deck: Deck):
    """Итог: четыре цифры, строки-решения с метками групп, просьба на синей плашке."""
    s = deck.slide("Итог: прототипы готовы, нужен ресурсный план")
    xs, w = columns(4)
    for x, (num, label) in zip(xs, (("4", "идеи доведены до прототипов"), ("120", "пожеланий разобрано"),
                                    ("8", "специалистов в команде"), ("30 млн ₽", "первый год"))):
        card(s, x, 1.5, w, 1.55)
        text(s, x + 0.28, 1.65, w - 0.56, 0.6, num, size=28, bold=True)
        text(s, x + 0.28, 2.3, w - 0.56, 0.6, label, size=13, color=GREY, spacing=1.08)
    for i, (key, what, cost) in enumerate((("tools", "Подписки и платёжный сервис — в первую очередь", "1,0 млн ₽ в год"),
                                           ("people", "Команда в три очереди", "26,0 млн ₽ в год"),
                                           ("infra", "Сервер: покупка через полгода", "3,0 млн ₽ разово"))):
        y = 3.35 + i * 0.7
        card(s, X0, y, FULL, 0.58)
        card(s, X0 + 0.25, y + 0.2, 0.17, 0.17, fill=GROUPS[key][1], radius=0.012)
        text(s, X0 + 0.6, y, 7.6, 0.58, what, size=15, anchor=MIDDLE)
        text(s, X0 + 8.3, y, FULL - 8.6, 0.58, cost, size=15, bold=True, align=RIGHT, anchor=MIDDLE)
    card(s, X0, 5.75, FULL, 0.9, fill=BLUE)
    text(s, X0, 5.75, FULL, 0.9, "Прошу утвердить или скорректировать ресурсный план", size=22, bold=True,
         align=CENTER, anchor=MIDDLE)


if __name__ == "__main__":
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "example_deck.pptx")
    images = Path(sys.argv[2] if len(sys.argv) > 2 else out.parent / "img")
    deck = Deck(footer="Название компании · План развития продукта")
    cover(deck, cover_background(images))
    for build in (stats_and_panel, number_grid, table, matrix, comparison, final):
        build(deck)
    print(deck.save(out))
