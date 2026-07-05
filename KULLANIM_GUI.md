# SCADA Simulator GUI - Kullanım Kılavuzu

## 📋 İçindekiler
- [Kurulum](#kurulum)
- [EXE Oluşturma](#exe-oluşturma)
- [Kullanım](#kullanım)
- [Özellikler](#özellikler)
- [Sorun Giderme](#sorun-giderme)

---

## 🚀 Kurulum

### 1. Gerekli Paketleri Yükleyin

```bash
pip install -r requirements_gui.txt
```

Kurulacak paketler:
- `PyQt5` - GUI arayüzü için
- `pymodbus` - Modbus RTU protokolü için
- `pyserial` - Seri port iletişimi için

### 2. Doğrudan Python ile Çalıştırma

```bash
python scada_gui.py
```

---

## 🔨 EXE Oluşturma

### Otomatik Build (Önerilen)

```bash
# PyInstaller'ı yükleyin
pip install pyinstaller

# Build script'ini çalıştırın
python build_exe.py
```

EXE dosyası `dist\SCADA_Simulator.exe` konumunda oluşturulacaktır.

### Manuel Build

```bash
pyinstaller --name=SCADA_Simulator --onefile --windowed --add-data=mapping.json;. --add-data=data.csv;. --clean scada_gui.py
```

### EXE Dağıtımı

EXE dosyasını dağıtırken birlikte verilmesi gerekenler:
- `SCADA_Simulator.exe`
- `mapping.json` (register mapping ayarları)
- `data.csv` (başlangıç veri dosyası)

---

## 💻 Kullanım

### 1. Programı Başlatın

GUI açıldığında karşınıza endüstriyel bir SCADA arayüzü gelecektir.

### 2. RTU Bağlantı Ayarları

Sol panelde bağlantı parametrelerini ayarlayın:

| Parametre | Açıklama | Varsayılan |
|-----------|----------|------------|
| **COM Port** | RS485 bağlantı portu | COM20 |
| **Baud Rate** | İletişim hızı | 19200 |
| **Slave ID** | Modbus slave adresi | 1 |
| **Parity** | Parity biti (N/E/O) | N (None) |
| **Stop Bits** | Stop bit sayısı | 1 |
| **Data Bits** | Veri bit sayısı | 8 |

### 3. Bağlantıyı Başlatın

1. **▶ CONNECT** butonuna tıklayın
2. Durum göstergesi **● CONNECTED** olarak değişecek
3. Log konsolunda bağlantı mesajları görünecek
4. Register tablosu canlı veri göstermeye başlayacak

### 4. CSV Veri Yükleme

Yeni veri dosyası yüklemek için:

1. **📁 UPLOAD CSV DATA** butonuna tıklayın
2. CSV dosyasını seçin
3. Format: `timestamp_ms,subsystem,sensor_type,channel,value,unit`
4. Sistem otomatik olarak yeni veriyle replay'e başlayacak

### 5. Canlı Veri İzleme

Sağ paneldeki tabloda şunları göreceksiniz:

- **Sensor Key**: Sensör tanımlayıcısı (ör: `spindle.accel.x`)
- **Address**: Modbus register adresi (ör: `40001`)
- **Register Value**: Register'a yazılan ham değer
- **Real Value**: Gerçek sensör değeri (ölçeklendirilmiş)
- **Unit**: Birim (ör: `m/s2`, `C`, `A`)
- **Last Update**: Son güncelleme zamanı

### 6. Bağlantıyı Kesme

**■ DISCONNECT** butonuna tıklayarak RS485 iletişimini durdurun.

---

## ⚙️ Özellikler

### ✅ Temel Özellikler

- **RS485/Modbus RTU İletişimi**: Tam Modbus RTU slave desteği
- **Esnek Konfigürasyon**: Tüm RTU parametreleri ayarlanabilir
- **CSV Veri Replay**: Zaman damgalı veri dosyalarını otomatik replay
- **Canlı İzleme**: Register değerlerini gerçek zamanlı görüntüleme
- **Dinamik Veri Yükleme**: Çalışırken yeni CSV yükleme
- **Endüstriyel UI**: SCADA benzeri koyu tema, okunaklı göstergeler

### 📊 Register Mapping

`mapping.json` dosyasında sensör - register eşleşmesi:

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
    "spindle.temp.-": 40020
  }
}
```

### 📈 CSV Veri Formatı

```csv
timestamp_ms,subsystem,sensor_type,channel,value,unit
0,spindle,accel,x,0.11,m/s2
1000,spindle,accel,x,0.13,m/s2
2000,spindle,temp,-,36.5,C
```

---

## 🔧 Sorun Giderme

### ❌ "Port açılamadı" Hatası

**Çözümler:**
1. COM portunu kontrol edin (Aygıt Yöneticisi)
2. Başka program portu kullanıyor olabilir (kapatın)
3. Virtual COM port çifti doğru kurulmuş mu kontrol edin
4. Yönetici olarak çalıştırmayı deneyin

### ❌ "Register değerleri güncellenmiyor"

**Çözümler:**
1. CSV dosyasının doğru formatta olduğundan emin olun
2. `mapping.json` dosyasında tüm sensörler tanımlı mı kontrol edin
3. Log konsolunda hata mesajlarına bakın
4. Bağlantıyı kesip tekrar deneyin

### ❌ "EXE oluşturulamıyor"

**Çözümler:**
1. PyInstaller kurulu mu: `pip install pyinstaller`
2. Tüm bağımlılıklar yüklü mü: `pip install -r requirements_gui.txt`
3. Build klasörlerini temizleyin: `rmdir /s dist build`
4. Tekrar build deneyin: `python build_exe.py`

### ❌ "PyQt5 modülü bulunamadı"

```bash
pip install PyQt5
```

### ❌ "pymodbus import hatası"

```bash
pip install pymodbus pyserial
```

---

## 📝 Test Senaryosu

### Virtual COM Port ile Test

1. **Virtual Serial Port Tool** yükleyin (COM20 ↔ COM21 bridge)
2. GUI'de **COM20** seçin
3. **qModMaster** gibi bir Modbus client'ı **COM21**'e bağlayın
4. GUI'de CONNECT yapın
5. Client'tan register okuma yapın (ör: Address 40001, Function 03)

### Gerçek RS485 ile Test

1. **USB-RS485 dönüştürücü** takın
2. COM port numarasını belirleyin
3. GUI'de ilgili portu seçin
4. Fiziksel Modbus master cihazını RS485'e bağlayın
5. CONNECT yapın ve master'dan okuma yapın

---

## 📞 Destek

Sorunlarınız için:
- Log konsolunu kontrol edin
- `mapping.json` ayarlarını gözden geçirin
- COM port ayarlarını doğrulayın
- Seri port erişim izinlerini kontrol edin

---

## 🎨 UI Özellikleri

- **Endüstriyel Koyu Tema**: SCADA sistemlerine benzer modern arayüz
- **Renkli Durum Göstergeleri**: Yeşil (bağlı), kırmızı (bağlı değil)
- **Canlı Log Konsolu**: Renkli, zaman damgalı sistem mesajları
- **Responsive Tablo**: Otomatik kolon boyutlandırma
- **İstatistikler**: Aktif register sayısı ve güncelleme sayacı

---

## 📄 Lisans

Bu yazılım endüstriyel test ve simülasyon amaçlıdır.

**Geliştirme Tarihi**: 2025  
**Version**: 1.0

