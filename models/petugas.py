from models.user import User

class Petugas(User):

    def __init__(self, id_user, nama, username, password):
        super().__init__(id_user, nama, username, password)

    def login(self):
        return f"Petugas {self.nama} berhasil login"