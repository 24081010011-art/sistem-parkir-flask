class Transaksi:

    def __init__(self, id_transaksi, pembayaran):
        self.id_transaksi = id_transaksi
        self.pembayaran = pembayaran

    def detail_transaksi(self):
        return (
            f"ID: {self.id_transaksi}\n"
            f"{self.pembayaran.proses_pembayaran()}"
        )