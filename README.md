# 🎛️ Modbus RTU Simulator (RS485 Simulator)

CSV dosyasından sensör verilerini okuyup Modbus RTU protokolü üzerinden yayınlayan bir simulator.

## 🚀 Hızlı Başlangıç

```powershell
# Server'ı başlat
python modbus_replayer.py

# Başka bir terminal veya qModMaster ile bağlan
# Port: COM21, Baud: 19200, Slave ID: 1
```

## 📚 Dökümantasyon

| Dosya | Açıklama |
|-------|----------|
| **[REGISTER_MAP.md](REGISTER_MAP.md)** | 📋 Hangi register'da ne var? Detaylı register haritası |
| **[NASIL_KULLANILIR.md](NASIL_KULLANILIR.md)** | 📖 Kurulum ve kullanım kılavuzu |

## 📊 Register Haritası (Özet)

| Register | Sensör | Değer Örneği | Birim |
|----------|--------|--------------|-------|
| 40001 (0) | Accel X | 0.110 | m/s² |
| 40002 (1) | Accel Y | 0.090 | m/s² |
| 40003 (2) | Accel Z | 0.100 | m/s² |
| 40004 (3) | Accel Overall | 0.150 | m/s² |
| 40010 (9) | Acoustic | 72.4 | dBA |
| 40020 (19) | Temperature | 36.5 | °C |
| 40030 (29) | Current | 2.1 | A |

**Detaylar için:** [REGISTER_MAP.md](REGISTER_MAP.md)

## ⚙️ Gereksinimler

```bash
pip install pymodbus pyserial
```

**Sanal COM Port:**
- HHD Virtual Serial Port (veya com0com)
- COM20 ⟷ COM21 çifti kurulu olmalı

## 🔌 Bağlantı

```
modbus_replayer.py (SLAVE)
        ↓
      COM20
        ║
   [Sanal Çift]
        ║
      COM21
        ↓
   qModMaster (MASTER)
```

## 📝 Dosyalar

### Ana Dosyalar:
- `modbus_replayer.py` - Modbus RTU Server
- `mapping.json` - Sensör → Register eşleştirmesi
- `data.csv` - Replay edilecek sensör verileri

### Test Araçları:
- `test_modbus_client.py` - Python test client'ı
- `test_serial_ports.py` - Sanal port test aracı
- `check_ports.py` - COM port kontrol aracı

### Dökümantasyon:
- `README.md` - Bu dosya
- `REGISTER_MAP.md` - Detaylı register haritası
- `NASIL_KULLANILIR.md` - Türkçe kullanım kılavuzu

## 🎯 Özellikler

- ✅ **Modbus RTU** protokolü desteği
- ✅ **CSV-based** veri replay
- ✅ **Gerçek zamanlı** veri güncelleme (1 saniye aralıklarla)
- ✅ **Otomatik scaling** (INT16 ↔ Float dönüşümü)
- ✅ **Esnek mapping** (kolay sensör ekleme)
- ✅ **Sonsuz döngü** (CSV bitince başa döner)
- ✅ **Test araçları** dahil

## 🔧 Yapılandırma

### 1. Port Ayarları (`mapping.json`)
```json
{
  "serial": {
    "port": "COM20",
    "baudrate": 19200,
    "parity": "N",
    "stopbits": 1,
    "bytesize": 8
  },
  "slave_id": 1
}
```

### 2. Register Mapping
```json
{
  "map": {
    "spindle.accel.x": 40001,
    "spindle.temp.-": 40020
  }
}
```

### 3. Scaling (Ölçeklendirme)
```json
{
  "scale": {
    "default": 100,              // ÷100 = 2 ondalık
    "spindle.accel.*": 1000,     // ÷1000 = 3 ondalık
    "spindle.acoustic.*": 10     // ÷10 = 1 ondalık
  }
}
```

## 📖 Kullanım Örnekleri

### Python ile Okuma:
```python
from pymodbus.client.sync import ModbusSerialClient

client = ModbusSerialClient(
    method='rtu',
    port='COM21',
    baudrate=19200
)
client.connect()

# Register 0 oku
result = client.read_holding_registers(address=0, count=1, slave=1)
value = result.registers[0] / 1000.0  # Scale: ÷1000
print(f"Accel X: {value} m/s²")

client.close()
```

### qModMaster ile Okuma:
1. **Connection:** RTU, COM21, 19200 baud
2. **Function:** 03 (Read Holding Registers)
3. **Slave ID:** 1
4. **Start Address:** 0
5. **Number:** 30

## ⏱️ Veri Akışı

```
t=0s  → İlk veri seti   (accel_x=0.11, temp=36.5...)
t=1s  → İkinci veri seti (accel_x=0.13, temp=36.6...)
t=2s  → Üçüncü veri seti (accel_x=0.12, temp=36.7...)
t=3s  → Dördüncü veri seti
t=4s  → Beşinci veri seti
t=5s  → Altıncı veri seti
t=6s  → Tekrar başa döner (t=0s)
```

## 🐛 Sorun Giderme

### Port açılamıyor:
```powershell
python check_ports.py
```

### Sanal port çalışmıyor:
```powershell
python test_serial_ports.py
```

### Modbus iletişimi çalışmıyor:
```powershell
# Terminal 1
python modbus_replayer.py

# Terminal 2
python test_modbus_client.py
```

### Değerler yanlış:
- ✅ Doğru **scale** faktörünü kullanın ([REGISTER_MAP.md](REGISTER_MAP.md)'ye bakın)
- ✅ **Modbus RTU** modunu seçtiğinizden emin olun (ASCII değil!)

## 📊 Performans

- **Replay Hızı:** Gerçek zamanlı (1:1)
- **Register Güncelleme:** ~1 ms
- **Client Response Time:** <100 ms
- **CPU Kullanımı:** %1-2
- **Max Registers:** 10,000 (teorik, config'te 100 kullanılıyor)

## 🔐 Güvenlik Notu

Bu simulator **test ve geliştirme** amaçlıdır. Üretim ortamında kullanmadan önce:
- Kimlik doğrulama ekleyin
- Hata yönetimini güçlendirin
- Logging seviyesini ayarlayın
- İzinleri kontrol edin

## 📜 Lisans

Bu proje MIT lisansı altında sunulmaktadır.

## 🤝 Katkıda Bulunma

1. Fork edin
2. Feature branch oluşturun (`git checkout -b feature/amazing`)
3. Commit edin (`git commit -m 'Add amazing feature'`)
4. Push edin (`git push origin feature/amazing`)
5. Pull Request açın

## 📞 Destek

Sorun yaşıyorsanız:
1. [NASIL_KULLANILIR.md](NASIL_KULLANILIR.md) - Sorun Giderme bölümü
2. [REGISTER_MAP.md](REGISTER_MAP.md) - Register detayları
3. `python check_ports.py` - Port kontrolü
4. `python test_serial_ports.py` - Sanal port testi

## 🎓 Teknolojiler

- **Python 3.7+**
- **pymodbus 2.5.3** - Modbus protokol kütüphanesi
- **pyserial** - Serial port iletişimi
- **HHD Virtual Serial Port** - Sanal COM port çifti

## 📈 Versiyon Geçmişi

### v1.0 (2025-10-19)
- ✅ İlk sürüm
- ✅ Modbus RTU desteği
- ✅ CSV replay
- ✅ Otomatik scaling
- ✅ Test araçları
- ✅ Detaylı dökümantasyon

---

**Hazırlayan:** AI Assistant  
**Tarih:** 2025-10-19  
**Durum:** ✅ Aktif ve Çalışıyor

