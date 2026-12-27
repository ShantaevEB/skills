# Shantaev Design

A skill for building presentations and reports in one consistent, minimalist Apple-inspired style. It works with any AI agent that can read a skill folder and run scripts, on macOS and Windows. It gives the agent ready-made Python building blocks, sample slides and pages, and a workflow that ends with a visual check of every page.

The skill instructions, code comments, and samples are in Russian.

[Russian documentation](../README.ru.md#shantaev-design)

![Sample presentation](preview/deck.jpg)

![Sample report](preview/report.jpg)

All figures and names in the samples are fictional.

## What it makes

- **Presentations (`.pptx`):** black background, grey cards, large numbers, one blue accent. Seven sample slides: cover, key figures, number grid, table, dependency map, comparison, and closing slide.
- **Reports (`.docx`):** light, printable A4 pages with a dark cover, coloured tables, cards, and callouts that match the presentation.
- **PDF versions** of both, exported through PowerPoint and Word.

Slides and reports stay editable. Only covers and complex graphics are inserted as images.

## Style principles

- The headline states the conclusion, not the topic.
- The number is larger than the words.
- Cards replace bulleted lists.
- Colour carries meaning and stays the same across paired documents.

## Requirements

| | macOS | Windows |
| --- | --- | --- |
| PDF export | Microsoft PowerPoint and Word | Microsoft PowerPoint and Word |
| Covers and graphics | Google Chrome or Chromium | Google Chrome or Microsoft Edge |
| Python 3.10+ | `pip3 install python-pptx python-docx Pillow` | `pip install python-pptx python-docx Pillow` |
| Page previews (Poppler) | `brew install poppler` | `winget install oschwartz10612.Poppler` |

On macOS, close other PowerPoint and Word documents before exporting to PDF: the export script works with the active document.

## Installation

Download the repository and copy the `shantaevdesign` folder to the place where your agent keeps its skills. For Claude Code, that is `~/.claude/skills`; for other agents, check their documentation.

macOS:

```sh
git clone https://github.com/ShantaevEB/skills.git
mkdir -p ~/.claude/skills
cp -R skills/shantaevdesign ~/.claude/skills/
```

Windows (PowerShell):

```powershell
git clone https://github.com/ShantaevEB/skills.git
New-Item -ItemType Directory -Force "$HOME\.claude\skills"
Copy-Item -Recurse skills\shantaevdesign "$HOME\.claude\skills\"
```

If your agent has no skills folder, ask it to read `SKILL.md` and follow it.

## Usage example

```text
/shantaevdesign
Make a 7-slide presentation and a matching Word report about our product plan for next year.
Below are the results, team, budget, and the decision I need:
[paste your material]
```

Agents call skills differently: some use `/shantaevdesign`, some `$shantaevdesign`. A plain request such as "make a presentation in the Shantaev Design style" also works when the agent picks skills by description.

To build the samples yourself, run from the `scripts` folder (on Windows, use `python` instead of `python3`):

```sh
python3 example_deck.py deck.pptx
python3 example_report.py report.docx
```

## Files

- [`SKILL.md`](SKILL.md) — skill instructions, sizes, palette, and known pitfalls.
- [`scripts/deck_kit.py`](scripts/deck_kit.py), [`scripts/report_kit.py`](scripts/report_kit.py) — building blocks for slides and reports.
- [`scripts/example_deck.py`](scripts/example_deck.py), [`scripts/example_report.py`](scripts/example_report.py) — samples.
- [`scripts/render_html.py`](scripts/render_html.py) — HTML to PNG.
- [`scripts/export_pdf.sh`](scripts/export_pdf.sh) (macOS), [`scripts/export_pdf.ps1`](scripts/export_pdf.ps1) (Windows) — PPTX or DOCX to PDF.
- [`scripts/contact_sheet.py`](scripts/contact_sheet.py) — overview sheets for the visual check.
