from abc import ABC, abstractmethod

class Kendaraan(ABC):

    def __init__(self, plat_nomor):
        self.plat_nomor = plat_nomor

    @abstractmethod
    def hitung_tarif(self, jam):
        pass