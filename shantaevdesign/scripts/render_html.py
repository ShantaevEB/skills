"""HTML → PNG через Chrome или Edge без окна (macOS, Windows, Linux). Для обложек, схем и макетов слайдов.

Запуск: python3 render_html.py page.html out.png [ширина] [высота]   (по умолчанию 1600 × 900, слайд 16:9)
"""
import os
import shutil
import subprocess
import sys
from pathlib import Path

CHROME = ("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
          "/Applications/Chromium.app/Contents/MacOS/Chromium", "google-chrome", "chromium",
          *(os.path.join(os.environ[root], *app) for app in (("Google", "Chrome", "Application", "chrome.exe"),
                                                            ("Microsoft", "Edge", "Application", "msedge.exe"))
            for root in ("ProgramFiles", "ProgramFiles(x86)", "LOCALAPPDATA") if root in os.environ))
SCALE = 2  # двойная плотность: картинка остаётся чёткой на проекторе и в печати


def render(html: Path, png: Path, width: int = 1600, height: int = 900) -> Path:
    browser = next((c for c in CHROME if Path(c).exists() or shutil.which(c)), None)
    if not browser:
        raise SystemExit("Не найден Chrome, Chromium или Edge: без него картинку из HTML не снять")
    subprocess.run([browser, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                    f"--force-device-scale-factor={SCALE}", f"--window-size={width},{height}",
                    f"--screenshot={Path(png).resolve()}", Path(html).resolve().as_uri()],
                   check=True, capture_output=True, timeout=90)
    return png


if __name__ == "__main__":
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    size = [int(v) for v in sys.argv[3:5]] or [1600, 900]
    print(render(Path(sys.argv[1]), Path(sys.argv[2]), *size))
