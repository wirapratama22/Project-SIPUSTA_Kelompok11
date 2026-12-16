import customtkinter as ctk

from ui.login_view import LoginView
from ui.main_view import MainView


class App(ctk.CTk):
    """Jendela utama. Menyimpan service dan pengguna yang sedang login."""

    def __init__(self, service):
        super().__init__()
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
        self.title("SIPUSTA - Sistem Informasi Perpustakaan")
        self.geometry("1150x700")
        self.minsize(1000, 620)
        self.service = service
        self.pengguna = None
        self._layar = None
        self.tampilkan_login()

    def _ganti(self, layar):
        if self._layar is not None:
            self._layar.destroy()
        self._layar = layar
        self._layar.pack(fill="both", expand=True)

    def tampilkan_login(self):
        self.pengguna = None
        self._ganti(LoginView(self, self.service, self.masuk))

    def masuk(self, pengguna):
        self.pengguna = pengguna
        self._ganti(MainView(self, self, self.tampilkan_login))
