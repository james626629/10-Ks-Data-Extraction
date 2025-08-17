@echo off
echo ============================================
echo 10-K Table Extractor Setup
echo ============================================
echo.
echo Installing required Python packages...
echo.

pip install -r requirements.txt

echo.
echo ============================================
echo Setup Complete!
echo ============================================
echo.
echo To use the extractor:
echo.
echo 1. Interactive mode:
echo    python batch_processor.py --interactive
echo.
echo 2. Quick extraction:
echo    python quick_extract.py [file_or_directory]
echo.
echo 3. Test the extractor:
echo    python test_extractor.py
echo.
echo See README.md for detailed instructions.
echo ============================================
pause
