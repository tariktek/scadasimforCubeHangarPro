import csv, json, struct, time, threading, logging
from pymodbus.datastore import ModbusSlaveContext, ModbusServerContext, ModbusSequentialDataBlock

try:
    # pymodbus 2.5.x
    from pymodbus.server.sync import StartSerialServer
except ImportError:
    # pymodbus 3.x (geri uyum)
    from pymodbus.server import StartSerialServer

from pymodbus.framer.rtu_framer import ModbusRtuFramer
from pymodbus.device import ModbusDeviceIdentification

# Pymodbus logging'i aktive et (DEBUG -> INFO yapin loglar azalsin)
logging.basicConfig()
log = logging.getLogger()
log.setLevel(logging.INFO)  # INFO seviyesinde daha az log


def key_of(r):
    return f"{r['subsystem']}.{r['sensor_type']}.{r['channel']}"


def build_context(slave_id=1):
    # zero_mode=True: adresler 0'dan başlar (standart Modbus protokolü)
    di = ModbusSequentialDataBlock(0, [0]*2000)
    co = ModbusSequentialDataBlock(0, [0]*2000)
    ir = ModbusSequentialDataBlock(0, [0]*10000)
    hr = ModbusSequentialDataBlock(0, [0]*10000)
    store = ModbusSlaveContext(di=di, co=co, ir=ir, hr=hr, zero_mode=True)
    # single=True ile tüm slave ID'ler için aynı context
    return ModbusServerContext(slaves=store, single=True)


def to_int16(v, scale):
    x = int(round(float(v) * scale))
    return max(min(x, 32767), -32768) & 0xFFFF


def float32_to_regs(v, order="ABCD"):
    b = struct.pack(">f", float(v))  # big-endian
    w_ab = (b[0] << 8) | b[1]
    w_cd = (b[2] << 8) | b[3]
    return [w_ab, w_cd] if order == "ABCD" else [w_cd, w_ab]


def parse_modbus_address(addr):
    """Modbus adresini parse et ve (register_type, offset) döndür"""
    addr = int(addr)
    
    # Standart Modbus adresleme:
    # 1-9999: Coils (write=1)
    # 10001-19999: Discrete Inputs (write=2) - ama genelde read-only
    # 30001-39999: Input Registers (write=4) - ama genelde read-only
    # 40001-49999: Holding Registers (write=3)
    
    if 40001 <= addr <= 49999:
        return 3, addr - 40001  # Holding Registers, zero-indexed
    elif 30001 <= addr <= 39999:
        return 4, addr - 30001  # Input Registers
    elif 10001 <= addr <= 19999:
        return 2, addr - 10001  # Discrete Inputs
    elif 1 <= addr <= 9999:
        return 1, addr - 1  # Coils
    else:
        # Eğer direkt offset verilmişse (1, 2, 3... gibi)
        return 3, addr - 1  # Default olarak HR kabul et


def replay(csv_path, cfg, context):
    # CSV oku
    rows = []
    with open(csv_path, "r", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            r["timestamp_ms"] = int(float(r["timestamp_ms"]))
            r["value"] = float(r["value"])
            rows.append(r)
    if not rows:
        print("CSV boş, çıkılıyor.")
        return

    # zaman normalizasyonu
    t0 = rows[0]["timestamp_ms"]
    for r in rows:
        r["timestamp_ms"] -= t0

    scale_default = int(cfg.get("scale", {}).get("default", 100))
    scale_over = {k: v for k, v in cfg.get("scale", {}).items() if k != "default"}
    float32 = cfg.get("float32", False)
    word_order = cfg.get("word_order", "ABCD")
    
    slave = context[0]  # single=True kullanıldığı için context[0]

    t_start = time.monotonic()
    i = 0
    while i < len(rows):
        r = rows[i]
        due = r["timestamp_ms"] / 1000.0
        now = time.monotonic() - t_start
        delay = due - now
        if delay > 0:
            time.sleep(delay)

        k = key_of(r)
        # wildcard ölçek desteği
        scale = scale_default
        for patt, sc in scale_over.items():
            base = patt.replace("*", "")
            if k.startswith(base):
                scale = int(sc)
                break

        addr = cfg["map"].get(k)
        if not addr:
            print(f"[WARN] Map yok: {k} (CSV satırı atlandı)")
            i += 1
            continue

        # Adresi parse et
        func_code, reg_offset = parse_modbus_address(addr)
        
        if float32:
            regs = float32_to_regs(r["value"], order=word_order)
            slave.setValues(func_code, reg_offset, regs)
            # print(f"[DEBUG] {k} = {r['value']} → FC{func_code} addr {reg_offset}-{reg_offset+1} = {regs}")
        else:
            val = to_int16(r["value"], scale)
            slave.setValues(func_code, reg_offset, [val])
            # print(f"[DEBUG] {k} = {r['value']} (scale={scale}) → FC{func_code} addr {reg_offset} = {val}")

        i += 1

    print("Replay bitti; son değerler registerlarda tutuluyor.")


def test_port_access(port, baudrate):
    """Port'un açılıp açılmadığını test et"""
    import serial
    try:
        ser = serial.Serial(
            port=port,
            baudrate=baudrate,
            parity='N',
            stopbits=1,
            bytesize=8,
            timeout=0.5
        )
        ser.close()
        return True, "OK"
    except serial.SerialException as e:
        return False, str(e)
    except Exception as e:
        return False, str(e)


def start_server_in_thread(context, serial_cfg):
    # Önce portu test et
    port = serial_cfg["port"]
    baudrate = serial_cfg.get("baudrate", 19200)
    
    print(f"[TEST] {port} portu test ediliyor...")
    success, msg = test_port_access(port, baudrate)
    
    if not success:
        print(f"[ERROR] Port acilamadi: {msg}")
        print(f"[ERROR] Kontrol edin:")
        print(f"  - {port} mevcut mu?")
        print(f"  - Baska program kullaniyor mu?")
        print(f"  - Sanal port cifti dogru mu? (COM20 <-> COM21)")
        return None
    
    print(f"[OK] Port testi basarili!")
    
    def run_server():
        try:
            print(f"[SERVER] Modbus sunucu baslaniyor...")
            
            # Device identity olustur
            identity = ModbusDeviceIdentification()
            identity.VendorName = 'RS485 Simulator'
            identity.ProductCode = 'SIM'
            identity.VendorUrl = 'http://localhost/'
            identity.ProductName = 'Modbus RTU Simulator'
            identity.ModelName = 'Simulator v1.0'
            identity.MajorMinorRevision = '1.0'
            
            StartSerialServer(
                context=context,
                framer=ModbusRtuFramer,
                identity=identity,
                port=port,
                baudrate=baudrate,
                bytesize=serial_cfg.get("bytesize", 8),
                parity=serial_cfg.get("parity", "N"),
                stopbits=serial_cfg.get("stopbits", 1),
                timeout=1
            )
        except Exception as e:
            print(f"[ERROR] Server baslatma hatasi: {e}")
            import traceback
            traceback.print_exc()
    
    t = threading.Thread(target=run_server, daemon=True)
    t.start()
    
    # Thread'in başlamasını bekle
    time.sleep(0.5)
    
    if t.is_alive():
        print(f"[OK] Server thread'i calisiyor!")
        return t
    else:
        print(f"[ERROR] Server thread'i baslatilamadi!")
        return None


def main():
    with open("mapping.json", "r", encoding="utf-8") as f:
        cfg = json.load(f)

    slave_id = cfg.get("slave_id", 1)
    context = build_context(slave_id)
    serial = cfg["serial"]

    print("=" * 70)
    print("[INIT] MODBUS RTU SLAVE SIMULATOR")
    print("=" * 70)
    print(f"Port: {serial['port']}")
    print(f"Baudrate: {serial.get('baudrate', 19200)}")
    print(f"Slave ID: {slave_id}")
    print(f"Sensors: {len(cfg['map'])}")
    print("-" * 70)

    # Sunucuyu arka planda başlat
    server_thread = start_server_in_thread(context, serial)
    
    if not server_thread:
        print("\n[FATAL] Server baslatilamadi! Program sonlaniyor.")
        return
    
    print(f"\n[READY] Modbus SLAVE hazir!")
    print(f"[READY] Server: {serial['port']} (bu tarafta)")
    print(f"[READY] Client: COM21 portunu kullanmali (qModMaster vb.)")
    print("=" * 70)

    # CSV replay dongüsü
    while True:
        print("\n[REPLAY] Veri replay basliyor...")
        replay("data.csv", cfg, context)
        time.sleep(0.2)  # CPU rahatlatma


if __name__ == "__main__":
    main()
