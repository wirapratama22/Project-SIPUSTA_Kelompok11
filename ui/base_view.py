"""Kelas induk semua halaman. Setiap halaman meng-override bangun() dan muat_ulang()."""
import customtkinter as ctk


class BaseView(ctk.CTkFrame):
    JUDUL = "Halaman"

    def __init__(self, master, app):
        super().__init__(master, fg_color="transparent")
        self.app = app
        self.service = app.service
        self.pengguna = app.pengguna
        self.bangun()
        self.muat_ulang()

    def bangun(self):
        """Susun widget (dipanggil sekali)."""
        raise NotImplementedError

    def muat_ulang(self):
        """Ambil data terbaru dari service dan tampilkan (dipanggil berulang)."""

    def judul_halaman(self, teks, baris=0):
        lbl = ctk.CTkLabel(self, text=teks, font=("Segoe UI", 24, "bold"))
        lbl.grid(row=baris, column=0, columnspan=4, sticky="w", pady=(0, 14))
        return lbl
