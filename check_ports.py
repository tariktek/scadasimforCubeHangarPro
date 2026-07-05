"""
COM Port Kontrol Script
Sistemdeki mevcut COM portlarını listeler ve test eder.
"""

import serial.tools.list_ports
import serial

def list_com_ports():
    """Sistemdeki tüm COM portlarını listele"""
    print("=" * 70)
    print("🔍 SİSTEMDEKİ COM PORTLARI")
    print("=" * 70)
    
    ports = serial.tools.list_ports.comports()
    
    if not ports:
        print("❌ Hiç COM port bulunamadı!")
        return []
    
    print(f"\nToplam {len(ports)} port bulundu:\n")
    
    for i, port in enumerate(ports, 1):
        print(f"{i}. {port.device}")
        print(f"   Açıklama: {port.description}")
        print(f"   Üretici:  {port.manufacturer or 'Bilinmiyor'}")
        print(f"   HWID:     {port.hwid}")
        
        # Sanal port tespiti
        if "com0com" in port.description.lower() or "virtual" in port.description.lower():
            print(f"   ⚡ SANAL PORT tespit edildi!")
        
        print()
    
    return [p.device for p in ports]


def test_port(port_name):
    """Bir portu açmayı dene"""
    print(f"\n🔧 {port_name} test ediliyor...")
    
    try:
        # Port aç
        ser = serial.Serial(
            port=port_name,
            baudrate=19200,
            parity=serial.PARITY_NONE,
            stopbits=serial.STOPBITS_ONE,
            bytesize=serial.EIGHTBITS,
            timeout=1
        )
        
        print(f"   ✅ Port açılabildi!")
        print(f"   Baudrate: {ser.baudrate}")
        print(f"   In Waiting: {ser.in_waiting} byte")
        
        ser.close()
        return True
        
    except serial.SerialException as e:
        print(f"   ❌ Port açılamadı: {e}")
        return False
    except Exception as e:
        print(f"   ❌ Beklenmeyen hata: {e}")
        return False


def check_config_ports():
    """Config dosyalarındaki portları kontrol et"""
    import json
    
    print("\n" + "=" * 70)
    print("📋 KONFİGÜRASYON DOSYALARINI KONTROL")
    print("=" * 70)
    
    # mapping.json kontrolü
    try:
        with open("mapping.json", "r") as f:
            mapping = json.load(f)
            port = mapping.get("serial", {}).get("port")
            print(f"\nmapping.json → Port: {port}")
            if port:
                test_port(port)
    except FileNotFoundError:
        print("\n❌ mapping.json bulunamadı!")
    except Exception as e:
        print(f"\n❌ mapping.json okuma hatası: {e}")
    
    # config.json kontrolü
    try:
        with open("config.json", "r") as f:
            config = json.load(f)
            physical = config.get("physical_port")
            virtual = config.get("virtual_port")
            
            print(f"\nconfig.json:")
            print(f"  Physical Port: {physical}")
            print(f"  Virtual Port:  {virtual}")
            
            if physical:
                test_port(physical)
            if virtual:
                test_port(virtual)
    except FileNotFoundError:
        print("\n❌ config.json bulunamadı!")
    except Exception as e:
        print(f"\n❌ config.json okuma hatası: {e}")


def main():
    """Ana fonksiyon"""
    # Tüm portları listele
    available_ports = list_com_ports()
    
    # Config'deki portları kontrol et
    check_config_ports()
    
    # Özet
    print("\n" + "=" * 70)
    print("📝 ÖNERİLER")
    print("=" * 70)
    print("""
1. Sanal COM port çifti (HHD Virtual Serial Port):
   - COM20 ⟷ COM21 çifti oluşturulmuş ✅
   
2. Port konfigürasyonu:
   - modbus_replayer.py → COM20'de SLAVE olarak çalışacak
   - qModMaster veya test script → COM21'den okuyacak (MASTER)
   
3. Bağlantı şeması:
   modbus_replayer.py (COM20) ⟷ [HHD Virtual] ⟷ (COM21) qModMaster
   
4. Test için:
   Terminal 1: python modbus_replayer.py
   Terminal 2: python test_modbus_client.py
   veya qModMaster ile COM21'den bağlanın
""")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⏹️  Program sonlandırıldı.")
    except Exception as e:
        print(f"\n❌ Beklenmeyen hata: {e}")
        import traceback
        traceback.print_exc()

