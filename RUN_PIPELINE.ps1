# Trading Knowledge Base Pipeline
# Запускайте правой кнопкой → "Выполнить с помощью PowerShell"

$SCRIPTS = "C:\Users\viach\OneDrive\Desktop\Library\trading-kb\01-scripts"
$KLEVCOV = "C:\Users\viach\OneDrive\Desktop\Library\Klevcov"
$RAW     = "C:\Users\viach\OneDrive\Desktop\Library\trading-kb\02-raw"
$VAULT   = "C:\Users\viach\OneDrive\Desktop\Library\trading-kb\03-obsidian-vault"
$FFMPEG  = "C:\Users\viach\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-8.1.1-full_build\bin"

$env:PATH = "$env:PATH;$FFMPEG"
$MODEL = "large"
$LIMIT = 2

Write-Host "========================================" -ForegroundColor Cyan
Write-Host " Trading Knowledge Base Pipeline" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan

Write-Host "`n[1/5] Transcribing videos (model: $MODEL, limit: $LIMIT)..." -ForegroundColor Yellow
python "$SCRIPTS\transcribe_all.py" --input "$KLEVCOV" --output "$RAW\video_transcripts" --model $MODEL --limit $LIMIT

Write-Host "`n[2/5] Extracting PDF..." -ForegroundColor Yellow
python "$SCRIPTS\extract_pdf.py" --input "$KLEVCOV" --output "$RAW\pdf_texts"

Write-Host "`n[3/5] Auto-tagging..." -ForegroundColor Yellow
python "$SCRIPTS\auto_tag.py" --input "$RAW"

Write-Host "`n[4/5] Kimi AI enrichment..." -ForegroundColor Yellow
python "$SCRIPTS\enrich_with_kimi.py" --input "$RAW" --limit $LIMIT

Write-Host "`n[5/6] Building Obsidian Vault..." -ForegroundColor Yellow
python "$SCRIPTS\build_vault.py" --raw "$RAW" --vault "$VAULT"

Write-Host "`n[6/6] Updating Map of Content..." -ForegroundColor Yellow
python "$SCRIPTS\update_moc.py"

Write-Host "`n========================================" -ForegroundColor Green
Write-Host " Done! Open Vault in Obsidian:" -ForegroundColor Green
Write-Host " $VAULT" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green

Read-Host "`nPress Enter to exit"