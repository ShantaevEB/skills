#!/bin/bash
# PPTX или DOCX → PDF через установленный Microsoft Office (macOS).
# Запуск: export_pdf.sh файл.pptx итог.pdf рабочая_папка
#         export_pdf.sh файл.docx итог.pdf
# Для презентации нужна временная рабочая папка (например, папка черновиков сессии): PowerPoint сохраняет PDF
# в неё надёжно, а прямо в папку проекта может зависнуть, поэтому файл копируется туда и обратно.
# Word сохраняет PDF сразу по месту назначения.
set -euo pipefail
abs() { echo "$(cd "$(dirname "$1")" && pwd)/$(basename "$1")"; }
SRC="$(abs "$1")"; OUT="$(abs "$2")"

case "$SRC" in
*.docx)
  BEFORE=$(osascript -e 'tell application "Microsoft Word" to count of documents' 2>/dev/null || echo 0)
  open -g -a "Microsoft Word" "$SRC"
  osascript <<APPLESCRIPT
tell application "Microsoft Word"
  repeat 30 times
    if (count of documents) > $BEFORE then exit repeat
    delay 1
  end repeat
  delay 3
  set d to active document
  save as d file name "$OUT" file format format PDF
  close d saving no
end tell
APPLESCRIPT
  ;;
*.pptx)
  WORK="${3:?для презентации третьим аргументом нужна временная рабочая папка}"
  mkdir -p "$WORK"
  cp "$SRC" "$WORK/deck.pptx"
  [ -f "$WORK/deck.pdf" ] && mv "$WORK/deck.pdf" "$WORK/deck_prev.pdf"
  open -a "Microsoft PowerPoint" "$WORK/deck.pptx"
  osascript <<APPLESCRIPT
tell application "Microsoft PowerPoint"
  repeat 40 times
    if (count of presentations) = 1 then exit repeat
    delay 1
  end repeat
  delay 2
  save active presentation in (POSIX file "$WORK/deck.pdf") as save as PDF
end tell
APPLESCRIPT
  for _ in $(seq 1 40); do [ -s "$WORK/deck.pdf" ] && break; sleep 1; done
  sleep 2
  osascript -e 'tell application "Microsoft PowerPoint" to close active presentation saving no'
  [ -s "$WORK/deck.pdf" ] || { echo "PowerPoint не сохранил PDF" >&2; exit 1; }
  cp "$WORK/deck.pdf" "$OUT"
  ;;
*) echo "Нужен файл .pptx или .docx" >&2; exit 1 ;;
esac
[ -s "$OUT" ] || { echo "PDF не появился: $OUT" >&2; exit 1; }
echo "$OUT"
