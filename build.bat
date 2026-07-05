@echo off
echo ====================================
echo CipperNova SCADA - EXE Build
echo ====================================
echo.

python -m PyInstaller --name CipperNova_SCADA --onefile --windowed --clean scada_gui.py

echo.
echo ====================================
echo Build tamamlandi!
echo EXE: dist\CipperNova_SCADA.exe
echo ====================================
pause


