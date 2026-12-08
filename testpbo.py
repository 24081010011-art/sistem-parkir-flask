from models.admin import Admin
from models.petugas import Petugas

admin = Admin(
    1,
    "Vin",
    "admin",
    "123"
)

petugas = Petugas(
    2,
    "Budi",
    "petugas",
    "456"
)

print(admin.login())
print(petugas.login())

from models.motor import Motor
from models.mobil import Mobil

motor = Motor("L 1234 AB")
mobil = Mobil("W 5678 CD")

print("Tarif Motor :", motor.hitung_tarif(3))
print("Tarif Mobil :", mobil.hitung_tarif(3))

from models.pembayaran import Pembayaran
from models.transaksi import Transaksi

pembayaran = Pembayaran(
    "QRIS",
    15000
)

transaksi = Transaksi(
    "TRX001",
    pembayaran
)

print()
print(transaksi.detail_transaksi())