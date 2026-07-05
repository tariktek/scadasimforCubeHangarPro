# 🎛️ SCADA Simulator GUI - RS485 Modbus RTU

Sade ve anlaşılır **SCADA arayüzü** ile RS485 üzerinden Modbus RTU simülasyonu.

![Status](https://img.shields.io/badge/status-production-green)
![Python](https://img.shields.io/badge/python-3.7+-blue)
![Platform](https://img.shields.io/badge/platform-Windows-lightgrey)

---

## 📸 Özellikler

### ✨ Temel Özellikler

- 🔌 **RS485/Modbus RTU İletişimi** - Tam Modbus RTU slave desteği
- 🎨 **Sade Arayüz** - Anlaşılır ve temiz kullanıcı deneyimi
- 📊 **Canlı Veri İzleme** - Register değerlerini gerçek zamanlı görüntüleme
- 📁 **CSV Veri Replay** - Zaman damgalı veri dosyalarını otomatik replay
- ⚙️ **Esnek Konfigürasyon** - Tüm RTU parametreleri ayarlanabilir
- 📈 **Dinamik Veri Yükleme** - Çalışırken yeni CSV yükleme
- 📝 **Canlı Log Konsolu** - Sistem mesajları
- 💻 **Tek EXE Dosyası** - Kolay dağıtım, kurulum gerektirmez

### 🎯 Kullanım Alanları

- SCADA sistemleri test ve geliştirme
- Modbus RTU protokol testleri
- Sensör verisi simülasyonu
- RS485 iletişim testleri
- PLC ve SCADA eğitim senaryoları

---

## 🚀 Hızlı Başlangıç

### Yöntem 1: Otomatik Kurulum (Önerilen)

```batch
quick_install.bat
```

Bu script otomatik olarak:
1. Python versiyonunu kontrol eder
2. Gerekli paketleri yükler
3. PyInstaller'ı kurar
4. EXE dosyasını oluşturur

### Yöntem 2: Manuel Kurulum

```bash
# 1. Gerekli paketleri yükle
pip install -r requirements_gui.txt

# 2. Programı çalıştır
python scada_gui.py

# 3. (Opsiyonel) EXE oluştur
pip install pyinstaller
python build_exe.py
```

---

## 📦 Dosya Yapısı

```
scada_sim/
├── 📄 scada_gui.py              # Ana GUI uygulaması
├── 📄 build_exe.py              # EXE oluşturucu script
├── 📄 SCADA_Simulator.spec      # PyInstaller config
├── 📄 requirements_gui.txt      # Python bağımlılıkları
├── 📄 mapping.json              # Register mapping ayarları
├── 📄 data.csv                  # Örnek veri dosyası
├── 📄 KULLANIM_GUI.md          # Detaylı kullanım kılavuzu
├── 📄 quick_install.bat        # Otomatik kurulum
├── 📄 run_gui.bat              # Hızlı çalıştırma
├── 📄 create_icon.py           # Icon oluşturucu
```

---

## 🎮 Kullanım

### 1️⃣ Programı Başlatın

**Python ile:**
```batch
run_gui.bat
```
veya
```bash
python scada_gui.py
```

**EXE ile:**
```
dist\SCADA_Simulator.exe
```

### 2️⃣ Bağlantı Ayarları

Üst panelde RTU parametrelerini ayarlayın:

| Parametre | Örnek | Açıklama |
|-----------|-------|----------|
| COM Port | COM20 | RS485 bağlantı portu |
| Baud Rate | 19200 | İletişim hızı |
| Slave ID | 1 | Modbus slave adresi |
| Parity | N | Parity kontrolü (N/E/O) |
| Stop Bits | 1 | Stop bit sayısı |
| Data Bits | 8 | Veri bit sayısı |

### 3️⃣ Bağlantıyı Başlatın

1. **Connect** butonuna tıklayın
2. Durum çubuğunda **CONNECTED** (yeşil) yazısı görünecek
3. Log konsolunda bağlantı mesajları görünecek
4. Register tablosu canlı veri göstermeye başlayacak

### 4️⃣ Veri İzleme

**Live Register Data** tablosunda:
- Sensör isimleri
- Register adresleri
- Ham ve gerçek değerler
- Birimler
- Son güncelleme zamanı

---

## 📋 Konfigürasyon

### mapping.json

Register mapping ve RTU ayarları:

```json
{
  "serial": {
    "port": "COM20",
    "baudrate": 19200,
    "parity": "N",
    "stopbits": 1,
    "bytesize": 8
  },
  "slave_id": 1,
  "scale": {
    "default": 100,
    "spindle.accel.*": 1000,
    "spindle.acoustic.*": 10
  },
  "map": {
    "spindle.accel.x": 40001,
    "spindle.accel.y": 40002,
    "spindle.accel.z": 40003,
    "spindle.temp.-": 40020
  }
}
```

### data.csv

Sensör verileri (zaman damgalı):

```csv
timestamp_ms,subsystem,sensor_type,channel,value,unit
0,spindle,accel,x,0.11,m/s2
1000,spindle,accel,x,0.13,m/s2
2000,spindle,temp,-,36.5,C
```

---

## 🎨 UI Özellikleri

### Sade Tasarım

- **Temiz Arayüz**: Standart ve anlaşılır görünüm
- **Kolay Erişim**: Tüm ayarlar tek bir panelde
- **Responsive Layout**: Pencere boyutlandırma desteği
- **Canlı Güncelleme**: Gerçek zamanlı veri gösterimi

---

## ❓ Sorun Giderme

### Port Açılamıyor

```
[ERROR] Port açılamadı: Access denied
```

**Çözüm:**
- COM port numarasını kontrol edin
- Başka program portu kullanıyor mu? (kapatın)
- Yönetici olarak çalıştırın
- USB kabloyu çıkarıp takın

### Register Güncellenmiyor

```
[WARN] Map yok: sensor_name
```

**Çözüm:**
- `mapping.json` dosyasını kontrol edin
- Sensör isimleri CSV ile eşleşiyor mu?
- **🔄 RELOAD MAPPING** butonuna basın

### PyQt5 Bulunamadı

```
ModuleNotFoundError: No module named 'PyQt5'
```

**Çözüm:**
```bash
pip install PyQt5
```

### EXE Oluşturulamıyor

```
[ERROR] Build hatası
```

**Çözüm:**
1. `pip install pyinstaller`
2. `rmdir /s dist build` (temizle)
3. `python build_exe.py` (tekrar dene)

---

## 🛠️ Geliştirme

### Yeni Sensör Ekleme

1. **data.csv** dosyasına yeni satırlar ekleyin
2. **mapping.json** içinde register adresi tanımlayın
3. **🔄 RELOAD MAPPING** yapın
4. Program otomatik olarak yeni sensörleri tanıyacak

### Custom Scale Tanımlama

```json
"scale": {
  "default": 100,
  "pressure.*": 10,
  "temperature.*": 10,
  "vibration.*": 1000
}
```

### Modbus Function Codes

GUI otomatik olarak adres aralığına göre function code seçer:

| Adres Aralığı | Function Code | Tip |
|---------------|---------------|-----|
| 1 - 9999 | 01/05 | Coils |
| 10001 - 19999 | 02 | Discrete Inputs |
| 30001 - 39999 | 04 | Input Registers |
| 40001 - 49999 | 03/06 | Holding Registers |

---

## 📊 Sistem Gereksinimleri

### Minimum

- **OS**: Windows 7 / 10 / 11
- **Python**: 3.7+
- **RAM**: 256 MB
- **Disk**: 50 MB

### Önerilen

- **OS**: Windows 10 / 11
- **Python**: 3.9+
- **RAM**: 512 MB
- **Disk**: 100 MB

---

## 📚 Bağımlılıklar

```
PyQt5>=5.15.0      # GUI framework
pymodbus>=2.5.0    # Modbus protokol
pyserial>=3.5      # Seri port iletişim
```

---

## 🔄 Versiyon Geçmişi

### v1.0 (2025)
- ✅ İlk production release
- ✅ Sade ve anlaşılır UI
- ✅ Modbus RTU slave desteği
- ✅ CSV veri replay
- ✅ Canlı register izleme
- ✅ EXE build desteği

---

## 📝 Lisans

Bu yazılım endüstriyel test ve simülasyon amaçlıdır.

---

## 🤝 Destek

Detaylı kullanım için: **[KULLANIM_GUI.md](KULLANIM_GUI.md)**

---

**Geliştirici Notu**: Bu GUI, mevcut `modbus_replayer.py` altyapısını kullanarak modern bir arayüz sağlar. Tüm backend fonksiyonaliteler korunmuştur.

---

Made with ⚙️ for SCADA Engineers
