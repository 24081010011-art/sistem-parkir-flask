from models.kendaraan import Kendaraan

class Motor(Kendaraan):

    def hitung_tarif(self, jam):
        return jam * 3000