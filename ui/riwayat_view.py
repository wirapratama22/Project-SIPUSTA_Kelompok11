from ui.base_view import BaseView
from ui.widgets import buat_tabel, isi_tabel
import customtkinter as ctk


class RiwayatView(BaseView):
    JUDUL = "Riwayat"

    def bangun(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        self.judul_halaman("Riwayat Transaksi")
        panel = ctk.CTkFrame(self, corner_radius=16, fg_color=("#FFFFFF", "#1C1F2B"))
        panel.grid(row=1, column=0, sticky="nsew")
        self._tabel = buat_tabel(panel, [("anggota", "Anggota", 140), ("judul", "Judul Buku", 240), ("pinjam", "Dipinjam", 100),
                                         ("tempo", "Jatuh Tempo", 100), ("kembali", "Dikembalikan", 110), ("status", "Status", 100)], tinggi=16)
        self._tabel.pack(fill="both", expand=True, padx=12, pady=12)

    def muat_ulang(self):
        semua = "lihat_semua_riwayat" in self.pengguna.hak_akses()    # anggota hanya melihat riwayat sendiri
        fmt = lambda d: d.strftime("%d-%m-%Y") if d else "-"
        baris = [(r["id"], (r["anggota"], r["judul"], fmt(r["tgl_pinjam"]), fmt(r["tgl_jatuh_tempo"]),
                            fmt(r["tgl_kembali"]), r["status"].capitalize()),
                  "selesai" if r["status"] == "dikembalikan" else None)
                 for r in self.service.riwayat(100, None if semua else self.pengguna.id)]
        isi_tabel(self._tabel, baris)
