# PPTX или DOCX → PDF через установленный Microsoft Office (Windows).
# Запуск: powershell -ExecutionPolicy Bypass -File export_pdf.ps1 файл.pptx итог.pdf
param(
    [Parameter(Mandatory = $true)][string]$Source,
    [Parameter(Mandatory = $true)][string]$Output
)
$ErrorActionPreference = "Stop"
$src = (Resolve-Path -LiteralPath $Source).ProviderPath
$pdf = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Output)

switch ([IO.Path]::GetExtension($src).ToLower()) {
    ".pptx" {
        $app = New-Object -ComObject PowerPoint.Application
        $deck = $app.Presentations.Open($src, -1, 0, 0)  # только чтение, без окна
        try { $deck.SaveAs($pdf, 32) } finally { $deck.Close() }  # 32 = PDF
        if ($app.Presentations.Count -eq 0) { $app.Quit() }  # чужие открытые презентации не трогаем
    }
    ".docx" {
        $app = New-Object -ComObject Word.Application  # отдельный экземпляр, открытые документы не затронуты
        $app.DisplayAlerts = 0
        try {
            $doc = $app.Documents.Open($src, $false, $true)
            $doc.ExportAsFixedFormat($pdf, 17)  # 17 = PDF
            $doc.Saved = $true
        } finally { $app.Quit() }
    }
    default { throw "Нужен файл .pptx или .docx" }
}
if (-not (Test-Path -LiteralPath $pdf)) { throw "PDF не появился: $pdf" }
Write-Output $pdf
