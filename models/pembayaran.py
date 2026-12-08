class Pembayaran:

    def __init__(self, metode, jumlah):
        self.metode = metode
        self.jumlah = jumlah

    def proses_pembayaran(self):
        return f"Pembayaran {self.jumlah} via {self.metode} berhasil"