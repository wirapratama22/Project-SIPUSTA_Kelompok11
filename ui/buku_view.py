from tkinter import messagebox

import customtkinter as ctk

from services.perpustakaan_service import SipustaError
from ui.base_view import BaseView
from ui.widgets import AKSEN, MERAH, buat_tabel, isi_tabel


class BukuView(BaseView):
    JUDUL = "Data Buku"

    def bangun(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)
        self.judul_halaman("Data Buku")

        bar = ctk.CTkFrame(self, fg_color="transparent")
        bar.grid(row=1, column=0, sticky="ew", pady=(0, 10))
        self._cari = ctk.CTkEntry(bar, placeholder_text="Cari judul, penulis, atau kode...", width=320, height=38, corner_radius=12)
        self._cari.pack(side="left")
        self._cari.bind("<KeyRelease>", lambda e: self.muat_ulang())
        self._kategori = ctk.CTkOptionMenu(bar, values=["Semua"] + self.service.daftar_kategori(), height=38,
                                           command=lambda _: self.muat_ulang())
        self._kategori.pack(side="left", padx=10)

        panel = ctk.CTkFrame(self, corner_radius=16, fg_color=("#FFFFFF", "#1C1F2B"))
        panel.grid(row=2, column=0, sticky="nsew")
        self._tabel = buat_tabel(panel, [("kode", "Kode", 80), ("judul", "Judul", 260), ("penulis", "Penulis", 160),
                                         ("kategori", "Kategori", 120), ("tipe", "Tipe", 70), ("stok", "Stok", 60)], tinggi=14)
        self._tabel.pack(fill="both", expand=True, padx=12, pady=12)

        if "kelola_buku" in self.pengguna.hak_akses():       # hanya Admin yang melihat form kelola
            self._bangun_form()

    def _bangun_form(self):
        self.grid_columnconfigure(1, weight=0)
        form = ctk.CTkFrame(self, corner_radius=16, fg_color=("#FFFFFF", "#1C1F2B"))
        form.grid(row=2, column=1, sticky="ns", padx=(12, 0))
        ctk.CTkLabel(form, text="Tambah Buku", font=("Segoe UI", 15, "bold")).pack(padx=16, pady=(14, 6), anchor="w")
        self._isian = {}
        for kunci, label in [("kode", "Kode (BK-007)"), ("judul", "Judul"), ("penulis", "Penulis"), ("kategori", "Kategori"), ("stok", "Stok")]:
            e = ctk.CTkEntry(form, placeholder_text=label, width=200, height=34)
            e.pack(padx=16, pady=4)
            self._isian[kunci] = e
        self._tipe = ctk.CTkSegmentedButton(form, values=["fisik", "ebook"])
        self._tipe.set("fisik")
        self._tipe.pack(padx=16, pady=6)
        self._status = ctk.CTkLabel(form, text="", wraplength=200, font=("Segoe UI", 11))
        self._status.pack(padx=16)
        ctk.CTkButton(form, text="Simpan", fg_color=AKSEN, command=self._simpan).pack(padx=16, pady=(6, 4), fill="x")
        ctk.CTkButton(form, text="Hapus terpilih", fg_color=MERAH, hover_color="#B71C1C", command=self._hapus).pack(padx=16, pady=(4, 16), fill="x")

    def _simpan(self):
        try:
            self.service.tambah_buku(*(self._isian[k].get() for k in ("kode", "judul", "penulis", "kategori")),
                                     self._tipe.get(), self._isian["stok"].get() or 0)
        except SipustaError as e:
            self._status.configure(text=str(e), text_color="#FF7675")
            return
        for e in self._isian.values():
            e.delete(0, "end")
        self._status.configure(text="Buku tersimpan ✔", text_color="#00B894")
        self._kategori.configure(values=["Semua"] + self.service.daftar_kategori())
        self.muat_ulang()

    def _hapus(self):
        pilihan = self._tabel.selection()
        if not pilihan or not messagebox.askyesno("Hapus buku", "Yakin menghapus buku terpilih?"):
            return
        try:
            self.service.hapus_buku(int(pilihan[0]))
        except SipustaError as e:
            messagebox.showwarning("Tidak bisa dihapus", str(e))
        self.muat_ulang()

    def muat_ulang(self):
        buku = self.service.cari_buku(self._cari.get(), self._kategori.get())
        isi_tabel(self._tabel, [(b.id, (b.kode, b.judul, b.penulis, b.kategori, b.tipe,
                                        "∞" if b.tipe == "ebook" else b.stok), None) for b in buku])
