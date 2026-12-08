class User:
    def __init__(self, id_user, nama, username, password):
        self.id_user = id_user
        self.nama = nama
        self.username = username
        self.__password = password

    def login(self):
        return f"{self.nama} berhasil login"

    def get_password(self):
        return self.__password