# 📋 Modbus Register Haritası

Bu dokümanda `modbus_replayer.py` tarafından hangi Modbus register'larına hangi verilerin yazıldığı açıklanmaktadır.

---

## 📊 Register Tablosu

| Register (Dec) | Register (Modbus) | Sensör Adı | Veri Tipi | Scale | Birim | Örnek Değer (Ham) | Örnek Değer (Gerçek) |
|----------------|-------------------|------------|-----------|-------|-------|-------------------|---------------------|
| 0 | 40001 | spindle.accel.x | INT16 | ×1000 | m/s² | 110 | 0.110 |
| 1 | 40002 | spindle.accel.y | INT16 | ×1000 | m/s² | 90 | 0.090 |
| 2 | 40003 | spindle.accel.z | INT16 | ×1000 | m/s² | 100 | 0.100 |
| 3 | 40004 | spindle.accel.overall | INT16 | ×1000 | m/s² | 150 | 0.150 |
| 9 | 40010 | spindle.acoustic.- | INT16 | ×10 | dBA | 724 | 72.4 |
| 19 | 40020 | spindle.temp.- | INT16 | ×100 | °C | 3650 | 36.50 |
| 29 | 40030 | spindle.current.- | INT16 | ×100 | A | 210 | 2.10 |

---

## 🔢 Adres Formatları

Modbus'ta iki tür adresleme kullanılır:

### 1. Protocol Data Address (PDA)
- **0-based** index
- Doğrudan register offset'i
- Örnek: `0, 1, 2, 3...`

### 2. Modbus Adresleme
- **1-based** index
- Holding Registers: `40001 - 49999`
- Örnek: `40001, 40002, 40003...`

### Dönüşüm:
```
Modbus Adresi = 40001 + PDA
PDA = Modbus Adresi - 40001
```

**Örnek:**
- Modbus `40001` = PDA `0`
- Modbus `40010` = PDA `9`
- Modbus `40020` = PDA `19`

---

## 📐 Veri Ölçeklendirme (Scaling)

Modbus INT16 register'ları tam sayı değerleri tutar. Ondalık sayıları iletmek için ölçeklendirme kullanılır:

### Formül:
```
Ham Değer = Gerçek Değer × Scale
Gerçek Değer = Ham Değer ÷ Scale
```

### Ölçek Değerleri:

| Sensör Grubu | Scale | Hassasiyet | Örnek |
|--------------|-------|------------|-------|
| **spindle.accel.*** | 1000 | 3 ondalık | 0.110 → 110 |
| **spindle.acoustic.*** | 10 | 1 ondalık | 72.4 → 724 |
| **Diğer** (default) | 100 | 2 ondalık | 36.50 → 3650 |

### Örnekler:

#### İvme (Acceleration):
```
CSV Değeri: 0.11 m/s²
Scale: ×1000
Ham Değer: 0.11 × 1000 = 110
Register'da: 110 (0x006E)

Okuma:
Ham Değer: 110
Gerçek Değer: 110 ÷ 1000 = 0.11 m/s²
```

#### Akustik (Acoustic):
```
CSV Değeri: 72.4 dBA
Scale: ×10
Ham Değer: 72.4 × 10 = 724
Register'da: 724 (0x02D4)

Okuma:
Ham Değer: 724
Gerçek Değer: 724 ÷ 10 = 72.4 dBA
```

#### Sıcaklık (Temperature):
```
CSV Değeri: 36.5 °C
Scale: ×100
Ham Değer: 36.5 × 100 = 3650
Register'da: 3650 (0x0E42)

Okuma:
Ham Değer: 3650
Gerçek Değer: 3650 ÷ 100 = 36.50 °C
```

---

## 🔌 qModMaster İle Okuma

### Bağlantı Ayarları:
```
Mode: RTU
Port: COM21
Baud Rate: 19200
Parity: None
Data Bits: 8
Stop Bits: 1
```

### Okuma Ayarları:
```
Slave ID: 1
Function Code: 03 (Read Holding Registers)
Start Address: 0 (veya 40001)
Number of Registers: 30
```

### Okunan Değerleri Yorumlama:

#### Örnek 1: Register 0 = 110
```
Sensör: spindle.accel.x
Scale: ÷1000
Gerçek Değer: 110 ÷ 1000 = 0.110 m/s²
```

#### Örnek 2: Register 9 = 724
```
Sensör: spindle.acoustic.-
Scale: ÷10
Gerçek Değer: 724 ÷ 10 = 72.4 dBA
```

#### Örnek 3: Register 19 = 3650
```
Sensör: spindle.temp.-
Scale: ÷100
Gerçek Değer: 3650 ÷ 100 = 36.50 °C
```

---

## ⏱️ Veri Güncelleme

`data.csv` dosyasındaki veriler **1000 ms (1 saniye)** aralıklarla replay edilir:

```
t=0s    → İlk veri seti
t=1s    → İkinci veri seti
t=2s    → Üçüncü veri seti
t=3s    → Dördüncü veri seti
t=4s    → Beşinci veri seti
t=5s    → Altıncı veri seti
t=6s    → Tekrar başa döner (t=0s)
```

Register'lar **gerçek zamanlı** güncellenir. qModMaster'da sürekli okuma (polling) yaparsanız değişen değerleri görebilirsiniz.

---

## 📝 Mapping Konfigürasyonu

`mapping.json` dosyasında tanımlı:

```json
{
  "map": {
    "spindle.accel.x": 40001,       // Register 0
    "spindle.accel.y": 40002,       // Register 1
    "spindle.accel.z": 40003,       // Register 2
    "spindle.accel.overall": 40004, // Register 3
    "spindle.acoustic.-": 40010,    // Register 9
    "spindle.temp.-": 40020,        // Register 19
    "spindle.current.-": 40030      // Register 29
  },
  "scale": {
    "default": 100,
    "spindle.accel.*": 1000,
    "spindle.acoustic.*": 10
  }
}
```

---

## 🔧 Yeni Sensör Ekleme

Yeni bir sensör eklemek için:

### 1. `data.csv`'ye satır ekleyin:
```csv
1000,spindle,vibration,-,0.05,mm/s
```

### 2. `mapping.json`'a mapping ekleyin:
```json
{
  "map": {
    ...
    "spindle.vibration.-": 40040
  },
  "scale": {
    ...
    "spindle.vibration.*": 100
  }
}
```

### 3. Server'ı yeniden başlatın:
```bash
python modbus_replayer.py
```

### 4. Yeni register'ı okuyun:
- Register: **39** (veya Modbus: **40040**)
- Scale: **÷100**

---

## 🧮 Veri Tipleri ve Limitler

### INT16 (Signed)
- **Aralık:** -32,768 to 32,767
- **Hex:** 0x8000 to 0x7FFF
- **Negatif değerler:** Two's complement formatında

### Örnek Limitler (Scale=1000):
```
Minimum: -32.768 m/s²
Maximum: +32.767 m/s²
```

### Taşma (Overflow) Kontrolü:
Kod otomatik olarak değerleri clamp eder:
```python
val = max(min(x, 32767), -32768)
```

---

## 🐍 Python ile Okuma Örneği

```python
from pymodbus.client.sync import ModbusSerialClient

# Client oluştur
client = ModbusSerialClient(
    method='rtu',
    port='COM21',
    baudrate=19200,
    parity='N',
    timeout=2
)

# Bağlan
client.connect()

# Register 0-3 oku (ivme değerleri)
result = client.read_holding_registers(address=0, count=4, slave=1)

if not result.isError():
    # Scale uygula
    accel_x = result.registers[0] / 1000.0  # Register 0
    accel_y = result.registers[1] / 1000.0  # Register 1
    accel_z = result.registers[2] / 1000.0  # Register 2
    accel_overall = result.registers[3] / 1000.0  # Register 3
    
    print(f"Accel X: {accel_x} m/s²")
    print(f"Accel Y: {accel_y} m/s²")
    print(f"Accel Z: {accel_z} m/s²")
    print(f"Accel Overall: {accel_overall} m/s²")

# Register 19 oku (sıcaklık)
result = client.read_holding_registers(address=19, count=1, slave=1)
if not result.isError():
    temp = result.registers[0] / 100.0
    print(f"Temperature: {temp} °C")

# Kapat
client.close()
```

---

## 📚 Function Codes

Bu simulator sadece **FC03** kullanır:

| Code | Fonksiyon | Açıklama |
|------|-----------|----------|
| **03** | Read Holding Registers | Holding register'ları okur (bu projede kullanılır) |
| 04 | Read Input Registers | Input register'ları okur (kullanılmıyor) |
| 06 | Write Single Register | Tek register yazar (kullanılmıyor) |
| 16 | Write Multiple Registers | Çoklu register yazar (kullanılmıyor) |

**Not:** Bu simulator **read-only** çalışır. Client'lar sadece okuma yapabilir, yazma yapamaz.

---

## ⚠️ Önemli Notlar

1. **Slave ID:** Her zaman **1** kullanın
2. **Mode:** **RTU** (ASCII değil!)
3. **Endianness:** Big-endian (Modbus standardı)
4. **Timeout:** En az 2-3 saniye önerin
5. **Polling Interval:** En az 100ms önerin (CPU yükünü azaltmak için)

---

## 📧 Sorun Giderme

### Register'dan 0 okunuyor:
- ✅ Server çalışıyor mu? (`python modbus_replayer.py`)
- ✅ Doğru register adresini kullanıyor musunuz?
- ✅ `data.csv` dosyasında o sensör var mı?
- ✅ `mapping.json` doğru mu?

### Değerler yanlış:
- ✅ Scale faktörünü doğru uyguladınız mı?
- ✅ Negatif değerler için two's complement dönüşümü yaptınız mı?

### Bağlantı hatası:
- ✅ COM21 kullanıyor musunuz? (COM20 değil!)
- ✅ RTU modu seçili mi?
- ✅ Baudrate 19200 mi?
- ✅ Server başladı mı?

---

**Son Güncelleme:** 2025-10-19  
**Versiyon:** 1.0  
**Sanal Port Çifti:** COM20 (Server) ⟷ COM21 (Client)

