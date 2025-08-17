# 10-K Table Extractor Setup Script

Write-Host "============================================" -ForegroundColor Cyan
Write-Host "10-K Table Extractor Setup" -ForegroundColor Yellow
Write-Host "============================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "Installing required Python packages..." -ForegroundColor Green
Write-Host ""

pip install -r requirements.txt

Write-Host ""
Write-Host "============================================" -ForegroundColor Cyan
Write-Host "Setup Complete!" -ForegroundColor Green
Write-Host "============================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "To use the extractor:" -ForegroundColor Yellow
Write-Host ""
Write-Host "1. Interactive mode:" -ForegroundColor White
Write-Host "   python batch_processor.py --interactive" -ForegroundColor Gray
Write-Host ""
Write-Host "2. Quick extraction:" -ForegroundColor White
Write-Host "   python quick_extract.py [file_or_directory]" -ForegroundColor Gray
Write-Host ""
Write-Host "3. Test the extractor:" -ForegroundColor White
Write-Host "   python test_extractor.py" -ForegroundColor Gray
Write-Host ""
Write-Host "See README.md for detailed instructions." -ForegroundColor Yellow
Write-Host "============================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Press any key to continue..." -ForegroundColor Gray
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
