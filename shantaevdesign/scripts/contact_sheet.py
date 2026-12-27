"""PDF → листы с уменьшенными слайдами, чтобы просмотреть всю презентацию за один-два взгляда.

Запуск: python3 contact_sheet.py deck.pdf папка [--cols 3] [--rows 2] [--dpi 50]
Один слайд крупно: pdftoppm -jpeg -r 110 -f N -l N deck.pdf папка/slide
"""
import argparse
import subprocess
import tempfile
from pathlib import Path

from PIL import Image


def sheets(pdf: Path, out: Path, cols: int, rows: int, dpi: int) -> list[Path]:
    out.mkdir(parents=True, exist_ok=True)
    pages_dir = Path(tempfile.mkdtemp(prefix="pages-", dir=out))  # свежая папка: старые страницы не подмешаются
    subprocess.run(["pdftoppm", "-jpeg", "-r", str(dpi), str(pdf), str(pages_dir / "page")], check=True)
    pages = [Image.open(p) for p in sorted(pages_dir.glob("page-*.jpg"))]
    w, h = pages[0].size
    result = []
    for start in range(0, len(pages), cols * rows):
        sheet = Image.new("RGB", (cols * w + (cols - 1) * 10, rows * h + (rows - 1) * 10), "#666666")
        for i, page in enumerate(pages[start:start + cols * rows]):
            sheet.paste(page, ((i % cols) * (w + 10), (i // cols) * (h + 10)))
        path = out / f"sheet-{start // (cols * rows) + 1}.jpg"
        sheet.save(path, quality=85)
        result.append(path)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--cols", type=int, default=3)
    parser.add_argument("--rows", type=int, default=2)
    parser.add_argument("--dpi", type=int, default=50)
    args = parser.parse_args()
    for sheet in sheets(args.pdf, args.out, args.cols, args.rows, args.dpi):
        print(sheet)
