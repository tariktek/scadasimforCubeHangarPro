"""
SCADA Simulator GUI - RS485 Modbus RTU Interface
Simple and Understandable Design
"""

import sys
import os
import csv
import json
import struct
import time
import threading
from pathlib import Path
from datetime import datetime
from typing import Optional, Dict, List

from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
    QGroupBox, QLabel, QPushButton, QComboBox, QSpinBox, QTableWidget,
    QTableWidgetItem, QFileDialog, QMessageBox, QHeaderView, QFrame,
    QTextEdit, QLineEdit, QSplitter, QGridLayout, QFormLayout
)
from PyQt5.QtCore import Qt, QTimer, pyqtSignal, QThread
from PyQt5.QtGui import QFont, QColor, QPalette

from pymodbus.datastore import ModbusSlaveContext, ModbusServerContext, ModbusSequentialDataBlock
try:
    from pymodbus.server.sync import StartSerialServer
except ImportError:
    from pymodbus.server import StartSerialServer
from pymodbus.framer.rtu_framer import ModbusRtuFramer
from pymodbus.device import ModbusDeviceIdentification


def get_application_path():
    """Uygulamanın çalıştığı klasörü döndürür (EXE veya script)"""
    if getattr(sys, 'frozen', False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))

def get_resource_path(filename):
    """Dosya yolunu bulur (önce app klasörü, sonra _MEIPASS)"""
    # 1. Öncelik: EXE'nin yanındaki dosya (Kullanıcı düzenleyebilir)
    app_path = os.path.join(get_application_path(), filename)
    if os.path.exists(app_path):
        return app_path
        
    # 2. Öncelik: PyInstaller ile gömülen dosya (Varsayılan)
    if hasattr(sys, '_MEIPASS'):
        bundled_path = os.path.join(sys._MEIPASS, filename)
        if os.path.exists(bundled_path):
            return bundled_path
            
    # 3. Öncelik: Çalışma dizini
    if os.path.exists(filename):
        return filename
        
    return app_path  # Bulunamazsa varsayılan yol


class ModbusReplayThread(QThread):
    """CSV verilerini Modbus registerlarına yazan thread"""
    log_signal = pyqtSignal(str)
    register_update = pyqtSignal(dict)  # {key: {addr, value, raw_value}}
    
    def __init__(self, csv_path: str, mapping_config: dict, context):
        super().__init__()
        self.csv_path = csv_path
        self.mapping_config = mapping_config
        self.context = context
        self.running = False
        self.paused = False
        
    def run(self):
        self.running = True
        while self.running:
            try:
                self.replay_csv()
            except Exception as e:
                self.log_signal.emit(f"[ERROR] Replay hatası: {e}")
                time.sleep(2) # Hata durumunda bekle
            time.sleep(0.5)  # Döngü arası bekleme
    
    def stop(self):
        self.running = False
        
    def key_of(self, r):
        return f"{r['subsystem']}.{r['sensor_type']}.{r['channel']}"
    
    def to_int16(self, v, scale):
        x = int(round(float(v) * scale))
        return max(min(x, 32767), -32768) & 0xFFFF
    
    def parse_modbus_address(self, addr):
        addr = int(addr)
        if 40001 <= addr <= 49999:
            return 3, addr - 40001  # Holding Registers
        elif 30001 <= addr <= 39999:
            return 4, addr - 30001  # Input Registers
        elif 10001 <= addr <= 19999:
            return 2, addr - 10001  # Discrete Inputs
        elif 1 <= addr <= 9999:
            return 1, addr - 1  # Coils
        else:
            return 3, addr - 1  # Default HR
    
    def replay_csv(self):
        if not os.path.exists(self.csv_path):
            raise FileNotFoundError(f"Dosya bulunamadı: {self.csv_path}")

        # Config kontrolü
        if "map" not in self.mapping_config:
            raise KeyError("'map' konfigürasyonu eksik! Lütfen mapping.json dosyasını kontrol edin.")

        # CSV oku
        rows = []
        with open(self.csv_path, "r", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                r["timestamp_ms"] = int(float(r["timestamp_ms"]))
                r["value"] = float(r["value"])
                rows.append(r)
        
        if not rows:
            return
        
        # Zaman normalizasyonu
        t0 = rows[0]["timestamp_ms"]
        for r in rows:
            r["timestamp_ms"] -= t0
        
        cfg = self.mapping_config
        scale_default = int(cfg.get("scale", {}).get("default", 100))
        scale_over = {k: v for k, v in cfg.get("scale", {}).items() if k != "default"}
        
        # Her döngüde slave context'i yeniden al
        try:
            slave = self.context[0]
        except:
            self.log_signal.emit(f"[ERROR] Context alınamadı!")
            return
            
        t_start = time.monotonic()
        i = 0
        
        self.log_signal.emit(f"[REPLAY] Döngü başladı - {len(rows)} veri işlenecek")
        
        while i < len(rows) and self.running:
            if self.paused:
                time.sleep(0.1)
                continue
                
            r = rows[i]
            due = r["timestamp_ms"] / 1000.0
            now = time.monotonic() - t_start
            delay = due - now
            
            if delay > 0:
                time.sleep(min(delay, 0.1))  # Max 100ms sleep
                continue
            
            k = self.key_of(r)
            
            # Scale hesapla
            scale = scale_default
            for patt, sc in scale_over.items():
                base = patt.replace("*", "")
                if k.startswith(base):
                    scale = int(sc)
                    break
            
            addr = cfg["map"].get(k)
            if not addr:
                i += 1
                continue
            
            # Register'a yaz
            func_code, reg_offset = self.parse_modbus_address(addr)
            val = self.to_int16(r["value"], scale)
            
            try:
                slave.setValues(func_code, reg_offset, [val])
                
                # DEBUG log - yazılan değeri kontrol et
                if i % 7 == 0:  # Her 7 satırda bir log (her timestamp'te)
                    # Yazılan değeri geri oku
                    read_val = slave.getValues(func_code, reg_offset, 1)
                    self.log_signal.emit(f"[DATA] Register {addr} yazıldı: {val} (okunan: {read_val[0]}, raw: {r['value']:.3f})")
            except Exception as e:
                self.log_signal.emit(f"[ERROR] Register {addr} yazılamadı: {e}")
            
            # GUI'yi güncelle
            self.register_update.emit({
                "key": k,
                "address": addr,
                "value": val,
                "raw_value": r["value"],
                "unit": r.get("unit", ""),
                "scale": scale
            })
            
            i += 1
        
        self.log_signal.emit("[INFO] Replay döngüsü tamamlandı - yeniden başlatılıyor...")


class ModbusServerThread(QThread):
    """Modbus RTU sunucusunu çalıştıran thread"""
    log_signal = pyqtSignal(str)
    status_signal = pyqtSignal(bool)  # True=running, False=stopped
    
    def __init__(self, context, serial_cfg):
        super().__init__()
        self.context = context
        self.serial_cfg = serial_cfg
        self.running = False
        
    def run(self):
        try:
            self.running = True
            self.status_signal.emit(True)
            
            identity = ModbusDeviceIdentification()
            identity.VendorName = 'SCADA Simulator'
            identity.ProductCode = 'SIM'
            identity.ProductName = 'Modbus RTU Simulator'
            identity.ModelName = 'GUI v1.0'
            identity.MajorMinorRevision = '1.0'
            
            self.log_signal.emit(f"[SERVER] Sunucu başlatılıyor: {self.serial_cfg['port']}")
            
            StartSerialServer(
                context=self.context,
                framer=ModbusRtuFramer,
                identity=identity,
                port=self.serial_cfg["port"],
                baudrate=self.serial_cfg.get("baudrate", 19200),
                bytesize=self.serial_cfg.get("bytesize", 8),
                parity=self.serial_cfg.get("parity", "N"),
                stopbits=self.serial_cfg.get("stopbits", 1),
                timeout=1
            )
        except Exception as e:
            self.log_signal.emit(f"[ERROR] Sunucu hatası: {e}")
            self.status_signal.emit(False)
            self.running = False


class SCADASimulatorGUI(QMainWindow):
    def __init__(self):
        super().__init__()
        
        # Durum değişkenleri
        self.context: Optional[ModbusServerContext] = None
        self.server_thread: Optional[ModbusServerThread] = None
        self.replay_thread: Optional[ModbusReplayThread] = None
        
        # Varsayılan boş config
        self.mapping_config: Dict = {
            "map": {},
            "scale": {"default": 100},
            "serial": {"port": "COM20", "baudrate": 19200}
        }
        
        # Dosya yollarını belirle
        self.csv_path = get_resource_path("data.csv")
        self.mapping_path = get_resource_path("mapping.json")
        
        self.is_connected = False
        self.register_data: Dict = {}
        
        # UI oluştur
        self.init_ui()
        
        # Config yükle
        self.load_default_config()
        
    def init_ui(self):
        """Basit ve anlaşılır UI oluştur"""
        self.setWindowTitle("SCADA Simulator - RS485 Modbus RTU")
        self.setGeometry(100, 100, 1200, 800)
        
        # Ana widget ve layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setSpacing(10)
        main_layout.setContentsMargins(15, 15, 15, 15)
        
        # Üst Panel: Ayarlar ve Bağlantı
        settings_panel = self.create_settings_panel()
        main_layout.addWidget(settings_panel)
        
        # Orta Panel: Tablo ve Log (Splitter ile)
        splitter = QSplitter(Qt.Vertical)
        
        # Register tablosu
        table_panel = self.create_table_panel()
        splitter.addWidget(table_panel)
        
        # Log konsolu
        log_panel = self.create_log_panel()
        splitter.addWidget(log_panel)
        
        # Boyut ayarları
        splitter.setStretchFactor(0, 3)
        splitter.setStretchFactor(1, 1)
        
        main_layout.addWidget(splitter)
        
        # Durum çubuğu
        self.status_bar = self.statusBar()
        self.status_label = QLabel("DISCONNECTED")
        self.status_label.setStyleSheet("color: red; font-weight: bold;")
        self.status_bar.addPermanentWidget(self.status_label)
        
    def create_settings_panel(self) -> QWidget:
        """Ayarlar ve kontrol paneli"""
        panel = QGroupBox("Settings & Connection")
        layout = QHBoxLayout(panel)
        
        # Sol: RTU Ayarları
        form_layout = QFormLayout()
        
        self.port_combo = QComboBox()
        self.port_combo.addItems([f"COM{i}" for i in range(1, 21)])
        self.port_combo.setCurrentText("COM20")
        form_layout.addRow("COM Port:", self.port_combo)
        
        self.baud_combo = QComboBox()
        self.baud_combo.addItems(["4800", "9600", "19200", "38400", "57600", "115200"])
        self.baud_combo.setCurrentText("19200")
        form_layout.addRow("Baud Rate:", self.baud_combo)
        
        self.slave_spin = QSpinBox()
        self.slave_spin.setRange(1, 247)
        self.slave_spin.setValue(1)
        form_layout.addRow("Slave ID:", self.slave_spin)
        
        layout.addLayout(form_layout)
        
        # Orta: Diğer Ayarlar
        form_layout2 = QFormLayout()
        
        self.parity_combo = QComboBox()
        self.parity_combo.addItems(["N", "E", "O"])
        self.parity_combo.setCurrentText("N")
        form_layout2.addRow("Parity:", self.parity_combo)
        
        self.stop_spin = QSpinBox()
        self.stop_spin.setRange(1, 2)
        self.stop_spin.setValue(1)
        form_layout2.addRow("Stop Bits:", self.stop_spin)
        
        self.databits_combo = QComboBox()
        self.databits_combo.addItems(["7", "8"])
        self.databits_combo.setCurrentText("8")
        form_layout2.addRow("Data Bits:", self.databits_combo)
        
        layout.addLayout(form_layout2)
        
        # Sağ: Kontroller
        ctrl_layout = QVBoxLayout()
        
        self.connect_btn = QPushButton("Connect")
        self.connect_btn.clicked.connect(self.on_connect)
        ctrl_layout.addWidget(self.connect_btn)
        
        self.disconnect_btn = QPushButton("Disconnect")
        self.disconnect_btn.clicked.connect(self.on_disconnect)
        self.disconnect_btn.setEnabled(False)
        ctrl_layout.addWidget(self.disconnect_btn)
        
        self.upload_csv_btn = QPushButton("Upload CSV")
        self.upload_csv_btn.clicked.connect(self.on_upload_csv)
        ctrl_layout.addWidget(self.upload_csv_btn)
        
        layout.addLayout(ctrl_layout)
        
        return panel
    
    def create_table_panel(self) -> QWidget:
        """Register tablosu"""
        group = QGroupBox("Live Register Data")
        layout = QVBoxLayout(group)
        
        self.register_table = QTableWidget()
        self.register_table.setColumnCount(6)
        self.register_table.setHorizontalHeaderLabels([
            "Sensor Key", "Address", "Register Value", "Real Value", "Unit", "Last Update"
        ])
        
        header = self.register_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.Stretch)
        
        layout.addWidget(self.register_table)
        
        # İstatistikler
        stats_layout = QHBoxLayout()
        self.stats_registers = QLabel("Active Registers: 0")
        self.stats_updates = QLabel("Updates: 0")
        stats_layout.addWidget(self.stats_registers)
        stats_layout.addWidget(self.stats_updates)
        stats_layout.addStretch()
        
        layout.addLayout(stats_layout)
        
        self.update_count = 0
        
        return group
    
    def create_log_panel(self) -> QWidget:
        """Log paneli"""
        group = QGroupBox("System Log")
        layout = QVBoxLayout(group)
        
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        layout.addWidget(self.log_text)
        
        return group
    
    def load_default_config(self):
        """Varsayılan config yükle"""
        try:
            if os.path.exists(self.mapping_path):
                with open(self.mapping_path, "r", encoding="utf-8") as f:
                    self.mapping_config = json.load(f)
                
                if "serial" in self.mapping_config:
                    serial = self.mapping_config["serial"]
                    self.port_combo.setCurrentText(serial.get("port", "COM20"))
                    self.baud_combo.setCurrentText(str(serial.get("baudrate", 19200)))
                    self.parity_combo.setCurrentText(serial.get("parity", "N"))
                    self.stop_spin.setValue(serial.get("stopbits", 1))
                    self.databits_combo.setCurrentText(str(serial.get("bytesize", 8)))
                
                if "slave_id" in self.mapping_config:
                    self.slave_spin.setValue(self.mapping_config["slave_id"])
                
                self.log_message(f"Config loaded from: {self.mapping_path}")
                self.log_message(f"Registers: {len(self.mapping_config.get('map', {}))}")
            else:
                self.log_message(f"Warning: mapping.json not found at {self.mapping_path}")
                self.log_message("Using default configuration.")
        except Exception as e:
            self.log_message(f"Error loading config: {e}")
    
    def on_connect(self):
        """Bağlantı başlat"""
        try:
            self.mapping_config["serial"] = {
                "port": self.port_combo.currentText(),
                "baudrate": int(self.baud_combo.currentText()),
                "parity": self.parity_combo.currentText(),
                "stopbits": self.stop_spin.value(),
                "bytesize": int(self.databits_combo.currentText())
            }
            self.mapping_config["slave_id"] = self.slave_spin.value()
            
            self.log_message("Initializing Modbus context...")
            di = ModbusSequentialDataBlock(0, [0]*2000)
            co = ModbusSequentialDataBlock(0, [0]*2000)
            ir = ModbusSequentialDataBlock(0, [0]*10000)
            hr = ModbusSequentialDataBlock(0, [0]*10000)
            store = ModbusSlaveContext(di=di, co=co, ir=ir, hr=hr, zero_mode=True)
            self.context = ModbusServerContext(slaves=store, single=True)
            
            self.log_message("Starting server...")
            self.server_thread = ModbusServerThread(self.context, self.mapping_config["serial"])
            self.server_thread.log_signal.connect(self.log_message)
            self.server_thread.status_signal.connect(self.on_server_status_changed)
            self.server_thread.start()
            
            time.sleep(0.5)
            
            self.log_message("Starting replay...")
            self.replay_thread = ModbusReplayThread(self.csv_path, self.mapping_config, self.context)
            self.replay_thread.log_signal.connect(self.log_message)
            self.replay_thread.register_update.connect(self.on_register_update)
            self.replay_thread.start()
            
            self.connect_btn.setEnabled(False)
            self.disconnect_btn.setEnabled(True)
            self.is_connected = True
            self.update_status_label(True)
            
            # Disable settings
            self.port_combo.setEnabled(False)
            self.baud_combo.setEnabled(False)
            self.slave_spin.setEnabled(False)
            
            self.log_message(f"Connected: {self.port_combo.currentText()} @ {self.baud_combo.currentText()}")
            
        except Exception as e:
            self.log_message(f"Connection error: {e}")
            QMessageBox.critical(self, "Connection Error", f"Could not connect:\n{e}")
    
    def on_disconnect(self):
        """Bağlantıyı kes"""
        try:
            self.log_message("Disconnecting...")
            
            if self.replay_thread:
                self.replay_thread.stop()
                self.replay_thread.wait(2000)
            
            if self.server_thread:
                self.server_thread.running = False
                self.server_thread.wait(2000)
            
            self.connect_btn.setEnabled(True)
            self.disconnect_btn.setEnabled(False)
            self.is_connected = False
            self.update_status_label(False)
            
            # Enable settings
            self.port_combo.setEnabled(True)
            self.baud_combo.setEnabled(True)
            self.slave_spin.setEnabled(True)
            
            self.log_message("Disconnected")
            
        except Exception as e:
            self.log_message(f"Disconnect error: {e}")
    
    def on_upload_csv(self):
        """CSV dosyası yükle"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Select CSV File", "", "CSV Files (*.csv);;All Files (*)"
        )
        
        if file_path:
            self.csv_path = file_path
            self.log_message(f"New CSV loaded: {file_path}")
            
            if self.is_connected and self.replay_thread:
                self.replay_thread.stop()
                self.replay_thread.wait(1000)
                
                self.replay_thread = ModbusReplayThread(self.csv_path, self.mapping_config, self.context)
                self.replay_thread.log_signal.connect(self.log_message)
                self.replay_thread.register_update.connect(self.on_register_update)
                self.replay_thread.start()
                
                self.log_message("Replay restarted with new data")
    
    def on_register_update(self, data: dict):
        """Register güncelleme"""
        key = data["key"]
        
        row = -1
        for i in range(self.register_table.rowCount()):
            if self.register_table.item(i, 0).text() == key:
                row = i
                break
        
        if row == -1:
            row = self.register_table.rowCount()
            self.register_table.insertRow(row)
            self.register_table.setItem(row, 0, QTableWidgetItem(key))
        
        self.register_table.setItem(row, 1, QTableWidgetItem(str(data["address"])))
        self.register_table.setItem(row, 2, QTableWidgetItem(str(data["value"])))
        self.register_table.setItem(row, 3, QTableWidgetItem(f"{data['raw_value']:.3f}"))
        self.register_table.setItem(row, 4, QTableWidgetItem(data["unit"]))
        self.register_table.setItem(row, 5, QTableWidgetItem(datetime.now().strftime("%H:%M:%S")))
        
        self.update_count += 1
        self.stats_registers.setText(f"Active Registers: {self.register_table.rowCount()}")
        self.stats_updates.setText(f"Updates: {self.update_count}")
    
    def on_server_status_changed(self, is_running: bool):
        if not is_running:
            self.log_message("Server stopped")
    
    def log_message(self, message: str):
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log_text.append(f"[{timestamp}] {message}")
        
        scrollbar = self.log_text.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())
    
    def update_status_label(self, connected: bool):
        if connected:
            self.status_label.setText("CONNECTED")
            self.status_label.setStyleSheet("color: green; font-weight: bold;")
        else:
            self.status_label.setText("DISCONNECTED")
            self.status_label.setStyleSheet("color: red; font-weight: bold;")
    
    def closeEvent(self, event):
        if self.is_connected:
            self.on_disconnect()
        event.accept()


def main():
    app = QApplication(sys.argv)
    
    # Standart font
    font = QFont("Segoe UI", 9)
    app.setFont(font)
    
    window = SCADASimulatorGUI()
    window.show()
    
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
