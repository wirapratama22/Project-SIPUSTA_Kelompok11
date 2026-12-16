import customtkinter as ctk

from ui.buku_view import BukuView
from ui.dashboard_view import DashboardView
from ui.riwayat_view import RiwayatView
from ui.transaksi_view import TransaksiView
from ui.widgets import AKSEN
from ui.anggota_view import AnggotaView

HALAMAN = {
    "dashboard": ("🏠  Dashboard", DashboardView),
    "buku": ("📖  Data Buku", BukuView),
    "transaksi": ("🔄  Transaksi", TransaksiView),
    "riwayat": ("🕘  Riwayat", RiwayatView),
    "anggota": ("👥  Anggota", AnggotaView),
}


class MainView(ctk.CTkFrame):
    """Kerangka utama: sidebar kiri + area konten. Menu mengikuti pengguna.menu() (polymorphism)."""

    def __init__(self, master, app, saat_keluar):
        super().__init__(master, fg_color=("#F4F6FB", "#12141C"))
        self.app = app
        self._halaman = None
        self._tombol = {}

        sidebar = ctk.CTkFrame(self, width=220, corner_radius=0, fg_color=("#FFFFFF", "#1C1F2B"))
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)
        ctk.CTkLabel(sidebar, text="📚 SIPUSTA", font=("Segoe UI", 22, "bold"), text_color=AKSEN).pack(pady=(24, 18))
        for kunci in app.pengguna.menu():
            judul = HALAMAN[kunci][0]
            tombol = ctk.CTkButton(sidebar, text=judul, anchor="w", height=42, corner_radius=12, fg_color="transparent",
                                   text_color=("#111827", "#E5E7EB"), hover_color=("#E9E7FF", "#2A2D3E"),
                                   font=("Segoe UI", 14), command=lambda k=kunci: self.buka(k))
            tombol.pack(fill="x", padx=14, pady=3)
            self._tombol[kunci] = tombol

        bawah = ctk.CTkFrame(sidebar, fg_color="transparent")
        bawah.pack(side="bottom", fill="x", padx=14, pady=16)
        ctk.CTkLabel(bawah, text=app.pengguna.tampilkan_info(), wraplength=180, justify="left",
                     font=("Segoe UI", 11), text_color=("#6B7280", "#9CA3AF")).pack(anchor="w", pady=(0, 8))
        mode = ctk.CTkSwitch(bawah, text="Mode gelap", command=self._ganti_mode)
        mode.select()
        mode.pack(anchor="w", pady=(0, 10))
        ctk.CTkButton(bawah, text="Keluar", fg_color="gray40", command=saat_keluar).pack(fill="x")

        self._konten = ctk.CTkFrame(self, fg_color="transparent")
        self._konten.pack(side="left", fill="both", expand=True, padx=24, pady=22)
        self.buka("dashboard")

    def buka(self, kunci):
        if self._halaman is not None:
            self._halaman.destroy()
        self._halaman = HALAMAN[kunci][1](self._konten, self.app)
        self._halaman.pack(fill="both", expand=True)
        for k, t in self._tombol.items():
            t.configure(fg_color=AKSEN if k == kunci else "transparent",
                        text_color="white" if k == kunci else ("#111827", "#E5E7EB"))

    def _ganti_mode(self):
        ctk.set_appearance_mode("light" if ctk.get_appearance_mode() == "Dark" else "dark")
        self.after(80, lambda: self.buka(next(k for k, t in self._tombol.items() if t.cget("fg_color") == AKSEN)))
