"""
Modbus RTU Client Test Script
Bu script ile modbus_replayer.py'nin düzgün çalışıp çalışmadığını test edebilirsiniz.
"""

try:
    # pymodbus 2.x (2.5.3)
    from pymodbus.client.sync import ModbusSerialClient
except ImportError:
    try:
        # pymodbus 3.x
        from pymodbus.client import ModbusSerialClient
    except ImportError:
        # pymodbus 2.5.x alternatif
        from pymodbus.client.serial import ModbusSerialClient

import time
import logging
from pymodbus.framer.rtu_framer import ModbusRtuFramer

# Debug logging (INFO yapin daha az log icin)
logging.basicConfig()
log = logging.getLogger()
log.setLevel(logging.INFO)  # DEBUG yerine INFO

# Config
SLAVE_PORT = "COM21"  # Master bu portu kullanacak (slave COM20'de)
BAUDRATE = 19200
SLAVE_ID = 1

def test_connection():
    """Modbus baglantisini test et"""
    print("=" * 60)
    print("MODBUS RTU CLIENT TEST")
    print("=" * 60)
    print(f"Port: {SLAVE_PORT}")
    print(f"Baudrate: {BAUDRATE}")
    print(f"Slave ID: {SLAVE_ID}")
    print("-" * 60)
    
    # Client olustur
    print("[DEBUG] Client olusturuluyor... (RTU MODE)")
    client = ModbusSerialClient(
        method='rtu',  # RTU modu belirt!
        port=SLAVE_PORT,
        baudrate=BAUDRATE,
        parity='N',
        stopbits=1,
        bytesize=8,
        timeout=3
    )
    print("[DEBUG] Client olusturuldu (RTU mode)")
    
    # Baglan
    if not client.connect():
        print("[HATA] Port acilamadi!")
        print(f"   {SLAVE_PORT} portunu kontrol edin:")
        print("   - Port kullanimda mi?")
        print("   - Sanal port cifti dogru mu?")
        print("   - modbus_replayer.py calisiyor mu?")
        return False
    
    print("[OK] Port acildi!")
    print("-" * 60)
    
    # Test 1: Tek register oku
    print("\nTEST 1: Tek Register Okuma (Adres 0)")
    try:
        result = client.read_holding_registers(address=0, count=1, slave=SLAVE_ID)
        if result.isError():
            print(f"[HATA] Okuma hatasi: {result}")
        else:
            val = result.registers[0]
            print(f"[OK] Register 0 = {val} (ham)")
            print(f"     Olceklenmis (/100) = {val/100:.2f}")
    except Exception as e:
        print(f"[HATA] Exception: {e}")
    
    # Test 2: Coklu register oku
    print("\nTEST 2: Coklu Register Okuma (Adres 0-9)")
    try:
        result = client.read_holding_registers(address=0, count=10, slave=SLAVE_ID)
        if result.isError():
            print(f"[HATA] Okuma hatasi: {result}")
        else:
            print("[OK] Okunan degerler:")
            print(f"{'Adres':<10} {'Ham Deger':<15} {'Olceklenmis':<15} {'Mapping'}")
            print("-" * 60)
            
            mapping = {
                0: "spindle.accel.x",
                1: "spindle.accel.y", 
                2: "spindle.accel.z",
                3: "spindle.accel.overall",
                9: "spindle.acoustic.-"
            }
            
            for i, val in enumerate(result.registers):
                scaled = val / 100.0
                name = mapping.get(i, "-")
                print(f"{i:<10} {val:<15} {scaled:<15.2f} {name}")
    except Exception as e:
        print(f"[HATA] Exception: {e}")
    
    # Test 3: Surekli okuma (5 saniye)
    print("\nTEST 3: Surekli Okuma (5 saniye, her 500ms)")
    print("   Register 0-3'u izliyoruz (spindle.accel.x/y/z/overall)")
    print("-" * 60)
    
    try:
        for _ in range(10):  # 5 saniye = 10 x 500ms
            result = client.read_holding_registers(address=0, count=4, slave=SLAVE_ID)
            if not result.isError():
                vals = [v/1000.0 for v in result.registers]  # accel icin scale=1000
                print(f"[TIME] X={vals[0]:.3f}  Y={vals[1]:.3f}  Z={vals[2]:.3f}  Overall={vals[3]:.3f}")
            else:
                print(f"[HATA] Okuma hatasi")
            time.sleep(0.5)
    except KeyboardInterrupt:
        print("\n[STOP] Test durduruldu")
    except Exception as e:
        print(f"[HATA] Exception: {e}")
    
    # Kapat
    client.close()
    print("\n" + "=" * 60)
    print("[OK] Test tamamlandi!")
    print("=" * 60)
    
    return True


if __name__ == "__main__":
    try:
        test_connection()
    except KeyboardInterrupt:
        print("\n\n[STOP] Program sonlandirildi.")
    except Exception as e:
        print(f"\n[HATA] Beklenmeyen hata: {e}")
        import traceback
        traceback.print_exc()

