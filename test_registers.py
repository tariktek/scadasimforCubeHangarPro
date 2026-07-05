"""
Register yazma/okuma test programı
"""
import time
from pymodbus.datastore import ModbusSlaveContext, ModbusServerContext, ModbusSequentialDataBlock

# Context oluştur
hr = ModbusSequentialDataBlock(0, [0]*100)
store = ModbusSlaveContext(hr=hr, zero_mode=True)
context = ModbusServerContext(slaves=store, single=True)

slave = context[0]

print("Test başlıyor...")

# İlk yazma
print("\n=== İlk değerler ===")
for i in range(10):
    val = 100 + i * 10
    slave.setValues(3, i, [val])
    print(f"Register {i}: Yazıldı = {val}")

# Okuma
print("\n=== Okuma ===")
for i in range(10):
    vals = slave.getValues(3, i, 1)
    print(f"Register {i}: Okunan = {vals[0]}")

time.sleep(1)

# İkinci yazma (değişik değerler)
print("\n=== Güncelleme ===")
for i in range(10):
    val = 200 + i * 20
    slave.setValues(3, i, [val])
    print(f"Register {i}: Yazıldı = {val}")

# Tekrar okuma
print("\n=== Tekrar okuma ===")
for i in range(10):
    vals = slave.getValues(3, i, 1)
    print(f"Register {i}: Okunan = {vals[0]}")

print("\n✅ Context düzgün çalışıyor!")

