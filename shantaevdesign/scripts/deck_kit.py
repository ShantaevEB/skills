"""Набор для тёмных презентаций в стиле Apple на python-pptx.

Все размеры в дюймах, слайд 13,333 × 7,5 (16:9). Образцы слайдов: example_deck.py в этой же папке.
"""
import re
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

FONT = "Arial"  # есть и на Mac, и на Windows, ширина строк при показе совпадает с проверкой

# Палитра: чёрный фон, два серых для карточек, один акцент. Смысловые цвета — только для групп и статусов.
BG = RGBColor(0x00, 0x00, 0x00)
CARD = RGBColor(0x1C, 0x1C, 0x1E)
CARD2 = RGBColor(0x2C, 0x2C, 0x2E)
WHITE = RGBColor(0xF5, 0xF5, 0xF7)
GREY = RGBColor(0xA1, 0xA1, 0xA6)
BLACK = RGBColor(0x00, 0x00, 0x00)
BLUE = RGBColor(0x0A, 0x84, 0xFF)
VIOLET = RGBColor(0x5E, 0x5C, 0xE6)
YELLOW = RGBColor(0xFF, 0xD6, 0x0A)
GREEN = RGBColor(0x30, 0xD1, 0x58)
RED = RGBColor(0xFF, 0x45, 0x3A)
ORANGE = RGBColor(0xFF, 0x9F, 0x0A)

# Сетка: левое поле, ширина рабочей области, верх и низ области содержимого.
X0, FULL = 0.7, 11.93
TOP, BOTTOM = 1.5, 6.75
TITLE_Y, SUBTITLE_Y, FOOTER_Y = 0.55, 1.12, 6.98
GAP = 0.2

LEFT, CENTER, RIGHT = PP_ALIGN.LEFT, PP_ALIGN.CENTER, PP_ALIGN.RIGHT
ANCHOR_TOP, MIDDLE = MSO_ANCHOR.TOP, MSO_ANCHOR.MIDDLE


def shade(color: RGBColor, share: float) -> RGBColor:
    """Цвет, приглушённый к чёрному фону: 1.0 — полный, 0.5 — средний, 0.25 — слабый."""
    return RGBColor(*(round(v * share) for v in color))


def text_width(content: str, size: float, bold: bool = False) -> float:
    """Примерная ширина строки в дюймах для Arial. Нужна, чтобы заранее увидеть перенос."""
    return len(content) * size / 72 * (0.57 if bold else 0.52)


def text(slide, x, y, w, h, content, size=16, bold=False, color=WHITE, align=LEFT, anchor=ANCHOR_TOP, spacing=1.0):
    """Текстовый блок без полей. Строки делятся по переводу строки, **так** выделяется жирное."""
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    frame = box.text_frame
    frame.word_wrap = True
    frame.vertical_anchor = anchor
    frame.margin_left = frame.margin_right = frame.margin_top = frame.margin_bottom = 0
    for i, line in enumerate(content.split("\n")):
        par = frame.paragraphs[0] if i == 0 else frame.add_paragraph()
        par.alignment = align
        par.line_spacing = spacing
        for j, part in enumerate(re.split(r"\*\*(.+?)\*\*", line)):
            if not part:
                continue
            run = par.add_run()
            run.text = part
            run.font.name, run.font.size, run.font.color.rgb = FONT, Pt(size), color
            run.font.bold = bold or j % 2 == 1
    return box


def add_line(box, content, size, color=GREY, bold=False, before=3):
    """Дописать в блок строку другого размера и цвета: название и под ним серая расшифровка."""
    par = box.text_frame.add_paragraph()
    par.space_before = Pt(before)
    run = par.add_run()
    run.text = content
    run.font.name, run.font.size, run.font.color.rgb, run.font.bold = FONT, Pt(size), color, bold
    return box


def accent(box, color: RGBColor):
    """Перекрасить жирные фрагменты блока: белым на сером тексте или акцентом на белом."""
    for par in box.text_frame.paragraphs:
        for run in par.runs:
            if run.font.bold:
                run.font.color.rgb = color
    return box


def card(slide, x, y, w, h, fill=CARD, radius=0.07, shape=MSO_SHAPE.ROUNDED_RECTANGLE):
    """Плашка без обводки и тени. radius — радиус скругления в дюймах."""
    box = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        box.adjustments[0] = min(0.5, radius * 2 / min(w, h))
    box.fill.solid()
    box.fill.fore_color.rgb = fill
    box.line.fill.background()
    box.shadow.inherit = False
    return box


def gradient(shape, start: RGBColor = BLUE, end: RGBColor = VIOLET):
    """Заливка слева направо. Одна такая плашка на слайд: она отмечает главное."""
    shape.fill.gradient()
    shape.fill.gradient_angle = 0
    stops = shape.fill.gradient_stops
    stops[0].color.rgb, stops[1].color.rgb = start, end
    return shape


def columns(count: int, gap: float = GAP, x: float = X0, width: float = FULL):
    """Левые края и ширина равных колонок."""
    w = (width - gap * (count - 1)) / count
    return [x + i * (w + gap) for i in range(count)], w


def hline(slide, y, x=X0, w=FULL, color=CARD2):
    """Тонкая линия между строками таблицы."""
    line = slide.shapes.add_connector(1, Inches(x), Inches(y), Inches(x + w), Inches(y))
    line.line.color.rgb = color
    line.line.width = Pt(0.75)
    return line


def chip(slide, x, y, label, color: RGBColor, size=12):
    """Цветной квадратик с подписью — метка группы. Возвращает x для следующей метки."""
    card(slide, x, y + 0.04, 0.17, 0.17, fill=color, radius=0.012)
    text(slide, x + 0.25, y, 2.5, 0.25, label, size=size, bold=True, anchor=MIDDLE)
    return x + 0.25 + text_width(label, size, bold=True) + 0.3


def picture(slide, path, x, y, w):
    """Картинка по ширине; высота считается сама."""
    return slide.shapes.add_picture(str(path), Inches(x), Inches(y), width=Inches(w))


class Deck:
    """Презентация: слайды с заголовком, нижней строкой и номером «N / всего»."""

    def __init__(self, footer: str = ""):
        self.prs = Presentation()
        self.prs.slide_width, self.prs.slide_height = Inches(13.333), Inches(7.5)
        self.footer = footer
        self._numbers = []

    def slide(self, title: str | None = None, subtitle: str | None = None):
        """Новый слайд. Без заголовка — чистый лист для обложки, без нижней строки и номера."""
        slide = self.prs.slides.add_slide(self.prs.slide_layouts[6])
        fill = slide.background.fill
        fill.solid()
        fill.fore_color.rgb = BG
        if title:
            text(slide, X0, TITLE_Y, FULL, 0.7, title, size=32, bold=True)
            if subtitle:
                text(slide, X0, SUBTITLE_Y, FULL, 0.3, subtitle, size=14, color=GREY)
            text(slide, X0, FOOTER_Y, 8, 0.25, self.footer, size=10, color=GREY)
            number = text(slide, X0 + FULL - 2, FOOTER_Y, 2, 0.25, "0", size=10, color=GREY, align=RIGHT)
            self._numbers.append((number, len(self.prs.slides)))
        return slide

    def save(self, path) -> Path:
        total = len(self.prs.slides)
        for box, index in self._numbers:
            box.text_frame.paragraphs[0].runs[0].text = f"{index} / {total}"
        self.prs.save(str(path))
        return Path(path)
