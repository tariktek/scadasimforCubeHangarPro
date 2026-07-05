# 🎯 Modbus RTU Simulator - Kullanım Kılavuzu

## 📌 Genel Bakış

Bu proje, CSV dosyasındaki sensör verilerini Modbus RTU protokolü üzerinden tekrar oynatır (replay).

### Bağlantı Şeması
```
┌──────────────────────┐         HHD Virtual          ┌──────────────┐
│ modbus_replayer.py   │        Serial Port           │  qModMaster  │
│     (SLAVE)          │ ─────────────────────────▶   │   (MASTER)   │
│                      │                               │              │
│    Registers'a       │   COM20 ⟷ COM21             │ Registers'ı  │
│    Veri Yazar        │                               │    Okur      │
└──────────────────────┘                               └──────────────┘
```

## 🔧 Kurulum

### 1. Gerekli Kütüphaneler
```bash
pip install pymodbus pyserial
```

### 2. Sanal COM Port Ayarı
HHD Virtual Serial Port programında:
- ✅ COM20 ⟷ COM21 çifti oluşturulmuş olmalı

Kontrol için:
```bash
python check_ports.py
```

## 🚀 Kullanım

### Adım 1: Modbus Sunucuyu Başlat

**Terminal 1'de:**
```bash
python modbus_replayer.py
```

**Beklenen çıktı:**
```
🎛️ Modbus RTU SLAVE açıldı: Port=COM20, Baud=19200, Slave ID=1
📋 Mapping: 7 sensör tanımlı

▶️ Replay başlıyor...
[DEBUG] spindle.accel.x = 0.11 (scale=1000) → FC3 addr 0 = 110
[DEBUG] spindle.accel.y = 0.09 (scale=1000) → FC3 addr 1 = 90
[DEBUG] spindle.accel.z = 0.10 (scale=1000) → FC3 addr 2 = 100
...
```

### Adım 2: Test Et

**Seçenek A: Python Test Script ile (Önerilen)**

**Terminal 2'de:**
```bash
python test_modbus_client.py
```

Bu otomatik olarak tüm testleri yapar ve sonuçları gösterir.

**Seçenek B: qModMaster ile**

qModMaster ayarları:
```
Connection:
  - Mode: RTU
  - Port: COM21          ⚠️ ÖNEMLİ: COM21 (COM20 değil!)
  - Baud Rate: 19200
  - Parity: None
  - Data Bits: 8
  - Stop Bits: 1
  
Modbus:
  - Slave ID: 1
  - Function: 03 (Read Holding Registers)
  - Start Address: 0 veya 40001
  - Number of Coils: 10
```

## 📊 Register Mapping

**DETAYLI BİLGİ İÇİN:** [`REGISTER_MAP.md`](REGISTER_MAP.md) dosyasına bakın!

### Kısa Özet:

| Adres (0-based) | Adres (Modbus) | Sensör                   | Scale | Birim |
|-----------------|----------------|--------------------------|-------|-------|
| 0               | 40001          | spindle.accel.x          | 1000  | m/s²  |
| 1               | 40002          | spindle.accel.y          | 1000  | m/s²  |
| 2               | 40003          | spindle.accel.z          | 1000  | m/s²  |
| 3               | 40004          | spindle.accel.overall    | 1000  | m/s²  |
| 9               | 40010          | spindle.acoustic.-       | 10    | dBA   |
| 19              | 40020          | spindle.temp.-           | 100   | °C    |
| 29              | 40030          | spindle.current.-        | 100   | A     |

### Örnek: Değer Okuma

CSV'de değer: `0.11 m/s²` (spindle.accel.x)
- Scale: 1000
- Register değeri: `0.11 × 1000 = 110`
- Okunan: `110`
- Gerçek değer: `110 ÷ 1000 = 0.11 m/s²`

**Daha fazla örnek ve detay için:** [`REGISTER_MAP.md`](REGISTER_MAP.md)

## ⚙️ Konfigürasyon Dosyaları

### `mapping.json` - Ana Konfigürasyon
```json
{
  "serial": {
    "port": "COM20",      // SLAVE portu (modbus_replayer)
    "baudrate": 19200,
    "parity": "N",
    "stopbits": 1,
    "bytesize": 8
  },
  "slave_id": 1,
  "write_to": 3,          // Function Code (3 = HR)
  "scale": {
    "default": 100,
    "spindle.accel.*": 1000,
    "spindle.acoustic.*": 10
  },
  "map": {
    "spindle.accel.x": 1,      // Modbus adresi
    "spindle.accel.y": 40002,  // Hem 1-based (1)
    "spindle.accel.z": 40003   // Hem 40xxx formatı desteklenir
  }
}
```

### `data.csv` - Sensör Verileri
```csv
timestamp_ms,subsystem,sensor_type,channel,value,unit
0,spindle,accel,x,0.11,m/s2
100,spindle,accel,y,0.09,m/s2
...
```

## 🐛 Sorun Giderme

### Sorun 1: "Port açılamadı"

**Neden:**
- COM20 başka bir program tarafından kullanılıyor
- HHD Virtual Serial Port doğru ayarlanmamış

**Çözüm:**
```bash
python check_ports.py  # Portları kontrol et
```

Tüm Modbus uygulamalarını kapatın ve tekrar deneyin.

### Sorun 2: "Timeout" veya "Yanıt Yok"

**Neden:**
- Yanlış port (COM20 yerine COM21 kullanmışsınız)
- modbus_replayer.py çalışmıyor
- Slave ID farklı

**Çözüm:**
1. modbus_replayer.py çalışıyor mu kontrol edin
2. qModMaster'da **COM21** kullandığınızdan emin olun
3. Her iki tarafta da Slave ID = **1** olmalı

### Sorun 3: "Değerler Yanlış"

**Neden:**
- Ölçeklendirme hatası

**Kontrol:**
```bash
# modbus_replayer.py çıktısında DEBUG loglarına bakın:
[DEBUG] spindle.accel.x = 0.11 (scale=1000) → FC3 addr 0 = 110
```

Raw değer **110** ise → Gerçek değer: `110 ÷ 1000 = 0.11`

### Sorun 4: "Register Boş / 0"

**Neden:**
- Adres mapping'i yanlış
- CSV'de veri yok

**Çözüm:**
- `mapping.json` ve `data.csv` uyumunu kontrol edin
- DEBUG loglarında sensörün yazıldığını doğrulayın

## 📝 İpuçları

### 1. Sürekli Değer Değişimi
CSV'deki timestamp değerleri gerçek zamanda oynatılır. 100ms sonraki değer 100ms bekler.

### 2. Döngü
CSV bitince otomatik olarak başa döner (infinite loop).

### 3. Debug Modu
`modbus_replayer.py` şu anda DEBUG modunda. Her yazma işlemini gösterir.
Kapatmak için print satırlarını yorum yapın.

### 4. Adres Formatları
Her iki format da desteklenir:
- Direct: `1, 2, 3, ...` 
- Modbus: `40001, 40002, 40003, ...`

### 5. Scale Ayarlama
Hassasiyete göre scale değiştirebilirsiniz:
- `scale=1`: Tam sayı (örn: 72)
- `scale=10`: 1 ondalık (örn: 724 → 72.4)
- `scale=100`: 2 ondalık (örn: 3650 → 36.50)
- `scale=1000`: 3 ondalık (örn: 110 → 0.110)

## 🎓 Örnek Senaryo

```bash
# 1. Portları kontrol et
python check_ports.py

# 2. Sunucuyu başlat (Terminal 1)
python modbus_replayer.py

# 3. Test et (Terminal 2)
python test_modbus_client.py

# Çıktı:
# ✅ Port açıldı!
# ✅ Register 0 = 110 (ham)
#    Ölçeklenmiş (÷100) = 1.10
# ...
```

## 📞 Destek

Sorun yaşıyorsanız:
1. `check_ports.py` çıktısını kontrol edin
2. Her iki terminal çıktısını karşılaştırın
3. DEBUG loglarına bakın

---

**Son Güncelleme:** 2025-10-19  
**Sanal Port:** HHD Virtual Serial Port (COM20 ⟷ COM21)

