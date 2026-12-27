"""Набор для отчётов Word в фирменном стиле (python-docx): светлая страница А4, тёмная обложка-картинка.

Размеры в сантиметрах и пунктах. Образец: example_report.py в этой же папке.
"""
import re
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

FONT = "Arial"
INK = RGBColor(0x1D, 0x1D, 0x1F)
GREY = RGBColor(0x6E, 0x6E, 0x73)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
# Заливки: шапка таблицы, спокойная плашка, голубая выноска, тёмная плашка.
FILL_HEAD, FILL_SOFT, FILL_ACCENT, FILL_DARK = "F2F2F4", "F7F7F9", "EAF2FB", "1D1D1F"
LINE = "D2D2D7"
PAGE_W = 17.0  # ширина текста при полях 2 см; ширины колонок таблицы в сумме дают её
CENTER, RIGHT = WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.RIGHT
MID, TOP = WD_CELL_VERTICAL_ALIGNMENT.CENTER, WD_CELL_VERTICAL_ALIGNMENT.TOP

# Смысловые цвета для печати: насыщенный, средний и светлый тон. Насыщенность показывает силу.
TONES = {
    "yellow": ("F5B700", "FADB7A", "FDF0C8"),
    "green": ("2E9E5B", "A5D8B9", "DDF1E5"),
    "blue": ("2A74D0", "A6C6EE", "DCE9F9"),
    "red": ("D0403A", "EDA8A4", "F9DEDC"),
}
DARK_FILLS = {FILL_DARK, "2E9E5B", "2A74D0", "D0403A"}  # на них текст белый


def ink_for(fill):
    return WHITE if fill in DARK_FILLS else None


def _run(par, text, size=None, bold=False, color=None):
    run = par.add_run(text)
    run.font.name = FONT
    run._element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    run.bold = bold
    if size:
        run.font.size = Pt(size)
    if color is not None:
        run.font.color.rgb = color
    return run


def rich(par, text, size=None, color=None):
    """Текст с **жирными** фрагментами."""
    for i, part in enumerate(re.split(r"\*\*(.+?)\*\*", text)):
        if part:
            _run(par, part, size=size, bold=(i % 2 == 1), color=color)
    return par


def shade(cell, fill):
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    cell._element.get_or_add_tcPr().append(shd)


def _borders(tbl, color=LINE, size=4):
    el = OxmlElement("w:tblBorders")
    for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
        b = OxmlElement(f"w:{side}")
        b.set(qn("w:val"), "single")
        b.set(qn("w:sz"), str(size))
        b.set(qn("w:space"), "0")
        b.set(qn("w:color"), color)
        el.append(b)
    tbl._element.tblPr.append(el)


def _margins(cell, top=70, bottom=70, left=100, right=100):
    mar = OxmlElement("w:tcMar")
    for side, val in (("top", top), ("bottom", bottom), ("start", left), ("end", right)):
        node = OxmlElement(f"w:{side}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        mar.append(node)
    cell._element.get_or_add_tcPr().append(mar)


def _keep_together(tbl, with_next=False):
    """Строки не рвутся, таблица остаётся на одной странице; with_next держит её и за следующим блоком."""
    for row in tbl.rows:
        cant = OxmlElement("w:cantSplit")
        cant.set(qn("w:val"), "true")
        row._tr.get_or_add_trPr().append(cant)
    for row in tbl.rows if with_next else tbl.rows[:-1]:
        for cell in row.cells:
            for par in cell.paragraphs:
                par.paragraph_format.keep_with_next = True


def _fill_cell(cell, text, size=9.5, bold=False, color=None, align=None):
    cell.vertical_alignment = MID
    _margins(cell)
    for i, line in enumerate(text.split("\n")):
        par = cell.paragraphs[0] if i == 0 else cell.add_paragraph()
        par.paragraph_format.space_after = Pt(0)
        par.paragraph_format.line_spacing = 1.05
        if align:
            par.alignment = align
        if bold:
            _run(par, line, size=size, bold=True, color=color)
        else:
            rich(par, line, size=size, color=color)


class Report:
    """Отчёт А4. cover — картинка обложки на всю первую страницу; номера страниц идут со второй."""

    def __init__(self, cover: Path | None = None):
        self.doc = Document()
        sec = self.doc.sections[0]
        sec.page_width, sec.page_height = Cm(21), Cm(29.7)
        st = self.doc.styles["Normal"]
        st.font.name, st.font.size, st.font.color.rgb = FONT, Pt(11), INK
        st.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
        st.paragraph_format.space_after = Pt(6)
        st.paragraph_format.line_spacing = 1.12
        body = sec
        if cover:
            sec.left_margin = sec.right_margin = sec.top_margin = sec.bottom_margin = Cm(0)
            par = self.doc.add_paragraph()
            par.paragraph_format.space_after = Pt(0)
            par.paragraph_format.line_spacing = 1.0
            par.add_run().add_picture(str(cover), width=Cm(21), height=Cm(29.6))
            body = self.doc.add_section(WD_SECTION.NEW_PAGE)
            # python-docx кладёт разрыв раздела в новый пустой абзац; переносим его в абзац обложки,
            # иначе после обложки выйдет пустая страница
            extra = self.doc.paragraphs[-1]._p
            par._p.get_or_add_pPr().append(extra.find(qn("w:pPr")).find(qn("w:sectPr")))
            extra.getparent().remove(extra)
            body.footer.is_linked_to_previous = False
        body.left_margin = body.right_margin = Cm(2)
        body.top_margin, body.bottom_margin, body.footer_distance = Cm(1.9), Cm(2.0), Cm(0.9)
        number = body.footer.paragraphs[0]
        number.alignment = RIGHT
        for kind, text in (("begin", None), (None, "PAGE"), ("end", None)):
            run = _run(number, "", size=9, color=GREY)
            node = OxmlElement("w:fldChar" if kind else "w:instrText")
            if kind:
                node.set(qn("w:fldCharType"), kind)
            else:
                node.text = text
            run._r.append(node)

    # ── текст ──
    def p(self, text, size=None, color=None, after=6, keep=False):
        """Абзац. keep=True держит его на одной странице со следующим блоком."""
        par = self.doc.add_paragraph()
        par.paragraph_format.space_after = Pt(after)
        par.paragraph_format.keep_with_next = keep
        return rich(par, text, size, color)

    def h1(self, text, new_page=False):
        par = self.doc.add_paragraph()
        par.paragraph_format.page_break_before = new_page
        par.paragraph_format.space_before = Pt(0 if new_page else 14)
        par.paragraph_format.space_after = Pt(7)
        par.paragraph_format.keep_with_next = True
        _run(par, text, size=17, bold=True)

    def h2(self, text):
        par = self.doc.add_paragraph()
        par.paragraph_format.space_before = Pt(9)
        par.paragraph_format.space_after = Pt(4)
        par.paragraph_format.keep_with_next = True
        _run(par, text, size=12.5, bold=True)

    def gap(self, points=5, keep=False):
        """Тонкий пустой абзац. Нужен между двумя таблицами: без него Word склеит их в одну."""
        par = self.doc.add_paragraph()
        par.paragraph_format.keep_with_next = keep
        par.paragraph_format.space_after = Pt(0)
        par.paragraph_format.line_spacing = Pt(points)

    def picture(self, path, width=PAGE_W, after=8):
        par = self.doc.add_paragraph()
        par.paragraph_format.space_after = Pt(after)
        par.add_run().add_picture(str(path), width=Cm(width))

    # ── таблицы и плашки ──
    def _table(self, rows, cols):
        tbl = self.doc.add_table(rows=rows, cols=cols)
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        tbl.autofit = False
        return tbl

    def table(self, headers, rows, widths, size=9.5, fills=None, align=None, total_row=False, keep_next=False):
        """Таблица с серой шапкой. widths — см; fills — {(строка, колонка): hex}; align — {колонка: выравнивание}."""
        tbl = self._table(len(rows) + 1, len(headers))
        _borders(tbl)
        align, fills = align or {}, fills or {}
        for c, head in enumerate(headers):
            cell = tbl.cell(0, c)
            cell.width = Cm(widths[c])
            shade(cell, FILL_HEAD)
            _fill_cell(cell, head, size=size, bold=True, align=align.get(c))
        for r, row in enumerate(rows, start=1):
            last = total_row and r == len(rows)
            for c, val in enumerate(row):
                cell = tbl.cell(r, c)
                cell.width = Cm(widths[c])
                fill = fills.get((r - 1, c))
                if fill or last:
                    shade(cell, fill or FILL_SOFT)
                _fill_cell(cell, val, size=size, bold=last, align=align.get(c), color=ink_for(fill))
        rep = OxmlElement("w:tblHeader")
        rep.set(qn("w:val"), "true")
        tbl.rows[0]._tr.get_or_add_trPr().append(rep)
        _keep_together(tbl, with_next=keep_next)
        self.gap(keep=keep_next)

    def callout(self, text, fill=FILL_ACCENT, size=10.5):
        """Выноска на всю ширину: вывод раздела или просьба."""
        box = self._table(1, 1)
        _keep_together(box)
        cell = box.cell(0, 0)
        cell.width = Cm(PAGE_W)
        shade(cell, fill)
        _margins(cell, 140, 140, 200, 200)
        for i, line in enumerate(text.split("\n")):
            par = cell.paragraphs[0] if i == 0 else cell.add_paragraph()
            par.paragraph_format.space_after = Pt(3)
            rich(par, line, size=size)
        self.gap()

    def blocks(self, rows, widths, size=9.5, keep=True, after=4):
        """Ряд плашек с белыми зазорами. Ячейка: None или словарь {head, body, fill, align, head_size, body_color}.
        Разные ширины в одном ряду дают полосы в масштабе. after=None не ставит отступ после."""
        tbl = self._table(len(rows), len(widths))
        _borders(tbl, color="FFFFFF", size=18)
        for r, row in enumerate(rows):
            for c, spec in enumerate(row):
                cell = tbl.cell(r, c)
                cell.width = Cm(widths[c])
                par = cell.paragraphs[0]
                par.paragraph_format.space_after = Pt(0)
                if not spec:
                    continue
                fill = spec.get("fill")
                if fill:
                    shade(cell, fill)
                _margins(cell, 100, 100, 130, 130)
                cell.vertical_alignment = MID
                par.alignment = spec.get("align")
                _run(par, spec["head"], size=spec.get("head_size", size + 0.5), bold=bool(fill),
                     color=ink_for(fill) if fill else GREY)
                for line in spec["body"].split("\n") if spec.get("body") else []:
                    extra = cell.add_paragraph()
                    extra.alignment = spec.get("align")
                    extra.paragraph_format.space_after = Pt(0)
                    extra.paragraph_format.line_spacing = 1.05
                    rich(extra, line, size=size, color=ink_for(fill) or spec.get("body_color", GREY))
        _keep_together(tbl, with_next=keep)
        if after is not None:
            self.gap(after, keep=keep)

    def cards(self, items, cols, keep=True):
        """Сетка карточек: (число или None, название, расшифровка)."""
        rows = [items[i:i + cols] for i in range(0, len(items), cols)]
        tbl = self._table(len(rows), cols)
        _borders(tbl, color="FFFFFF", size=18)
        for r, row in enumerate(rows):
            for c, (num, name, body) in enumerate(row):
                cell = tbl.cell(r, c)
                cell.width = Cm(PAGE_W / cols)
                shade(cell, FILL_SOFT)
                _margins(cell, 100, 100, 140, 140)
                cell.vertical_alignment = TOP
                par = cell.paragraphs[0]
                par.paragraph_format.space_after = Pt(1)
                if num is not None:
                    _run(par, str(num), size=20, bold=True)
                    par = cell.add_paragraph()
                    par.paragraph_format.space_after = Pt(1)
                _run(par, name, size=10, bold=True)
                extra = cell.add_paragraph()
                extra.paragraph_format.space_after = Pt(0)
                extra.paragraph_format.line_spacing = 1.05
                rich(extra, body, size=8.5, color=GREY)
        _keep_together(tbl, with_next=keep)
        self.gap(4, keep=keep)

    def chips(self, labels, size=9, after=6):
        """Строка цветных меток: [(hex, подпись), ...] — легенда групп."""
        par = self.doc.add_paragraph()
        par.paragraph_format.space_after = Pt(after)
        for fill, label in labels:
            _run(par, "■ ", size=size + 3, color=RGBColor.from_string(fill))
            _run(par, label + "   ", size=size, bold=True)

    def save(self, path) -> Path:
        self.doc.save(str(path))
        return Path(path)
