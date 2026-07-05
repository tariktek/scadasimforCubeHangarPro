"""
SCADA Simulator GUI - EXE Builder
PyInstaller ile Windows executable oluşturur
"""

import os
import sys
import subprocess
from pathlib import Path

def build_exe():
    """PyInstaller ile EXE oluştur"""
    
    print("=" * 70)
    print("SCADA Simulator - EXE Builder")
    print("=" * 70)
    
    # PyInstaller kurulu mu kontrol et
    try:
        import PyInstaller
        print(f"✓ PyInstaller bulundu: v{PyInstaller.__version__}")
    except ImportError:
        print("✗ PyInstaller bulunamadı!")
        print("\nKurulum için:")
        print("  pip install pyinstaller")
        return False
    
    # Build komutu
    cmd = [
        "pyinstaller",
        "--name=SCADA_Simulator",
        "--onefile",  # Tek EXE dosyası
        "--windowed",  # Konsol penceresi açma
        "--icon=NONE",  # İsterseniz bir .ico dosyası ekleyebilirsiniz
        "--add-data=mapping.json;.",  # mapping.json'u dahil et
        "--add-data=data.csv;.",  # data.csv'yi dahil et
        "--noconsole",  # Windows console gösterme
        "--clean",  # Temiz build
        "scada_gui.py"
    ]
    
    print("\n[BUILD] PyInstaller çalıştırılıyor...")
    print(f"Komut: {' '.join(cmd)}")
    print("-" * 70)
    
    try:
        result = subprocess.run(cmd, check=True)
        
        print("\n" + "=" * 70)
        print("✓ BUILD BAŞARILI!")
        print("=" * 70)
        print("\nEXE dosyası oluşturuldu:")
        print("  Konum: dist\\SCADA_Simulator.exe")
        print("\nÇalıştırmak için:")
        print("  1. dist klasörüne gidin")
        print("  2. SCADA_Simulator.exe'yi çift tıklayın")
        print("\nNOT: İlk çalıştırmada mapping.json ve data.csv dosyalarının")
        print("     EXE ile aynı klasörde olması gerekir.")
        print("=" * 70)
        
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"\n✗ BUILD HATASI: {e}")
        return False
    except Exception as e:
        print(f"\n✗ BEKLENMEYEN HATA: {e}")
        return False


def check_dependencies():
    """Gerekli bağımlılıkları kontrol et"""
    print("\n[CHECK] Bağımlılıklar kontrol ediliyor...")
    
    dependencies = {
        "PyQt5": "PyQt5",
        "pymodbus": "pymodbus",
        "serial": "pyserial"
    }
    
    missing = []
    for name, package in dependencies.items():
        try:
            __import__(name)
            print(f"  ✓ {package}")
        except ImportError:
            print(f"  ✗ {package} BULUNAMADI!")
            missing.append(package)
    
    if missing:
        print("\n[ERROR] Eksik bağımlılıklar bulundu!")
        print("\nKurulum için:")
        print(f"  pip install {' '.join(missing)}")
        return False
    
    print("\n✓ Tüm bağımlılıklar mevcut!")
    return True


if __name__ == "__main__":
    print("\n")
    
    # Bağımlılıkları kontrol et
    if not check_dependencies():
        print("\nÖnce gerekli paketleri yükleyin:")
        print("  pip install -r requirements_gui.txt")
        sys.exit(1)
    
    # EXE oluştur
    success = build_exe()
    
    if success:
        sys.exit(0)
    else:
        sys.exit(1)

