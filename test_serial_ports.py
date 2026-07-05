"""
Sanal COM Port Cifti Testi
COM20 <-> COM21 arasinda veri akisini test eder
"""

import serial
import time
import threading

def test_virtual_ports():
    """COM20 ve COM21 arasinda basit veri transferi testi"""
    
    print("=" * 70)
    print("SANAL PORT CIFTI TESTI (COM20 <-> COM21)")
    print("=" * 70)
    
    # Test 1: Portlari ac
    print("\n[TEST 1] Portlari acma testi...")
    try:
        port20 = serial.Serial('COM20', 19200, timeout=1)
        print("[OK] COM20 acildi")
    except Exception as e:
        print(f"[HATA] COM20 acilamadi: {e}")
        return False
    
    try:
        port21 = serial.Serial('COM21', 19200, timeout=1)
        print("[OK] COM21 acildi")
    except Exception as e:
        print(f"[HATA] COM21 acilamadi: {e}")
        port20.close()
        return False
    
    # Test 2: COM20'den yaz, COM21'den oku
    print("\n[TEST 2] Veri akisi testi (COM20 -> COM21)...")
    test_data = b"HELLO_FROM_COM20"
    port20.write(test_data)
    time.sleep(0.2)
    
    received = port21.read(len(test_data))
    if received == test_data:
        print(f"[OK] Veri alindi: {received}")
    else:
        print(f"[HATA] Yanlis veri!")
        print(f"  Gonderilen: {test_data}")
        print(f"  Alinan: {received}")
        port20.close()
        port21.close()
        return False
    
    # Test 3: COM21'den yaz, COM20'den oku
    print("\n[TEST 3] Veri akisi testi (COM21 -> COM20)...")
    test_data = b"HELLO_FROM_COM21"
    port21.write(test_data)
    time.sleep(0.2)
    
    received = port20.read(len(test_data))
    if received == test_data:
        print(f"[OK] Veri alindi: {received}")
    else:
        print(f"[HATA] Yanlis veri!")
        print(f"  Gonderilen: {test_data}")
        print(f"  Alinan: {received}")
        port20.close()
        port21.close()
        return False
    
    # Temizlik
    port20.close()
    port21.close()
    
    print("\n" + "=" * 70)
    print("[BASARILI] Sanal port cifti duzgun calisiyor!")
    print("=" * 70)
    return True


if __name__ == "__main__":
    try:
        success = test_virtual_ports()
        if not success:
            print("\n[SONUC] Port cifti calismyor! HHD Virtual Serial Port ayarlarini kontrol edin.")
        else:
            print("\n[SONUC] Port cifti OK! Sorun Modbus iletisiminde olmali.")
    except KeyboardInterrupt:
        print("\n\n[STOP] Test durduruldu.")
    except Exception as e:
        print(f"\n[HATA] Beklenmeyen hata: {e}")
        import traceback
        traceback.print_exc()

