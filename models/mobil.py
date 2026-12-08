from models.kendaraan import Kendaraan

class Mobil(Kendaraan):

    def hitung_tarif(self, jam):
        return jam * 5000