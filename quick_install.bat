@echo off
chcp 65001 >nul
echo ====================================================================
echo SCADA Simulator - Hızlı Kurulum ve Build
echo ====================================================================
echo.

echo [1/4] Python sürümü kontrol ediliyor...
python --version
if errorlevel 1 (
    echo HATA: Python bulunamadı!
    echo Python'u www.python.org adresinden indirin.
    pause
    exit /b 1
)
echo.

echo [2/4] Gerekli paketler yükleniyor...
pip install -r requirements_gui.txt
if errorlevel 1 (
    echo HATA: Paket yükleme başarısız!
    pause
    exit /b 1
)
echo.

echo [3/4] PyInstaller yükleniyor...
pip install pyinstaller
if errorlevel 1 (
    echo HATA: PyInstaller yüklenemedi!
    pause
    exit /b 1
)
echo.

echo [4/4] EXE oluşturuluyor...
python build_exe.py
if errorlevel 1 (
    echo HATA: EXE oluşturulamadı!
    pause
    exit /b 1
)
echo.

echo ====================================================================
echo ✓ KURULUM TAMAMLANDI!
echo ====================================================================
echo.
echo EXE dosyası: dist\SCADA_Simulator.exe
echo.
echo Program şimdi test edilebilir.
echo.
pause

