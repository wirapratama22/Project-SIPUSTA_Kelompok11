import customtkinter as ctk

from models.maskot import reaksi
from services.perpustakaan_service import SipustaError
from ui.base_view import BaseView
from services.qris_service import LayananQRIS
from ui.pengembalian_dialog import BayarDendaDialog, PilihPeminjamDialog
from ui.widgets import AKSEN, KubuWidget, buat_tabel, isi_tabel

class TransaksiView(BaseView):
    JUDUL = "Transaksi"

    def bangun(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        self.judul_halaman("Peminjaman & Pengembalian")

        tab = ctk.CTkTabview(self, corner_radius=16, fg_color=("#FFFFFF", "#1C1F2B"))
        tab.grid(row=1, column=0, sticky="nsew")
        self._bangun_pinjam(tab.add("Peminjaman"))
        self._bangun_kembali(tab.add("Pengembalian"))

        self._kubu = KubuWidget(self)
        self._kubu.grid(row=1, column=1, sticky="n", padx=(12, 0))
        self._kubu.tampilkan(reaksi("senang", "Siap mencatat transaksi!"))

    # ------------------------------------------------------------- peminjaman
    def _bangun_pinjam(self, tab):
        ctk.CTkLabel(tab, text="Anggota", font=("Segoe UI", 13)).pack(anchor="w", padx=20, pady=(20, 2))
        self._opsi_anggota = ctk.CTkOptionMenu(tab, values=["-"], width=360, height=38)
        self._opsi_anggota.pack(anchor="w", padx=20)
        ctk.CTkLabel(tab, text="Buku", font=("Segoe UI", 13)).pack(anchor="w", padx=20, pady=(16, 2))
        self._opsi_buku = ctk.CTkOptionMenu(tab, values=["-"], width=360, height=38)
        self._opsi_buku.pack(anchor="w", padx=20)
        self._info_pinjam = ctk.CTkLabel(tab, text="", font=("Segoe UI", 12), wraplength=420, justify="left")
        self._info_pinjam.pack(anchor="w", padx=20, pady=14)
        ctk.CTkButton(tab, text="Catat Peminjaman", height=40, fg_color=AKSEN, command=self._pinjam).pack(anchor="w", padx=20)

    def _pinjam(self):
        try:
            p = self.service.pinjam(self._peta_anggota[self._opsi_anggota.get()], self._peta_buku[self._opsi_buku.get()])
        except (SipustaError, KeyError) as e:
            self._info_pinjam.configure(text=str(e) if isinstance(e, SipustaError) else "Pilih anggota dan buku.",
                                        text_color="#FF7675")
            self._kubu.tampilkan(reaksi("gagal", "Peminjaman belum bisa dicatat."))
            return
        self._info_pinjam.configure(
            text=f"Berhasil! '{p.buku.judul}' jatuh tempo {p.tgl_jatuh_tempo.strftime('%d-%m-%Y')}.", text_color="#00B894")
        self._kubu.tampilkan(reaksi("pinjam", "Selamat membaca!"))
        self.muat_ulang()

    # ------------------------------------------------------------- pengembalian
    def _bangun_kembali(self, tab):
        bar = ctk.CTkFrame(tab, fg_color="transparent")
        bar.pack(fill="x", padx=10, pady=(10, 0))
        self._scan_entry = ctk.CTkEntry(bar, height=38,
                                        placeholder_text="Scan QR di belakang buku (atau ketik kode lalu Enter)")
        self._scan_entry.pack(side="left", fill="x", expand=True)
        self._scan_entry.bind("<Return>", lambda e: self._scan())
        ctk.CTkButton(bar, text="📷 Kamera", width=100, height=38, fg_color=AKSEN,
                      command=self._scan_kamera).pack(side="left", padx=(8, 0))

        self._tabel = buat_tabel(tab, [("anggota", "Anggota", 120), ("judul", "Judul", 220), ("tempo", "Jatuh Tempo", 100),
                                       ("telat", "Telat (hari)", 90)], tinggi=10)
        self._tabel.pack(fill="both", expand=True, padx=10, pady=(10, 8))
        self._info_kembali = ctk.CTkLabel(tab, text="", font=("Segoe UI", 12), wraplength=480, justify="left")
        self._info_kembali.pack(anchor="w", padx=12)
        ctk.CTkButton(tab, text="Kembalikan Terpilih", height=40, fg_color=AKSEN, command=self._kembalikan).pack(anchor="w", padx=12, pady=10)

    def _scan(self, kode=None):
        kode = (kode if kode is not None else self._scan_entry.get()).strip()
        self._scan_entry.delete(0, "end")
        try:
            hasil = self.service.pinjaman_by_kode(kode)
        except SipustaError as e:
            self._info_kembali.configure(text=str(e), text_color="#FF7675")
            self._kubu.tampilkan(reaksi("gagal", "Buku itu tidak sedang dipinjam."))
            return
        if len(hasil) == 1:
            self._proses_kembali(hasil[0]["id"])
        else:
            PilihPeminjamDialog(self, hasil, self._proses_kembali)

    def _scan_kamera(self):
        try:
            kode = LayananQRIS.scan_kamera()
        except RuntimeError as e:
            self._info_kembali.configure(text=str(e), text_color="#FF7675")
            return
        if kode:
            self._scan(kode)

    def _kembalikan(self):
        pilihan = self._tabel.selection()
        if not pilihan:
            self._info_kembali.configure(text="Pilih salah satu peminjaman di tabel.", text_color="#FF7675")
            return
        self._proses_kembali(int(pilihan[0]))

    def _proses_kembali(self, id_pinjam):
        try:
            h = self.service.kembalikan(id_pinjam)
        except SipustaError as e:
            self._info_kembali.configure(text=str(e), text_color="#FF7675")
            return
        teks = f"Dikembalikan. +{h['xp']} XP untuk {h['anggota'].nama}."
        if h["level_naik"]:
            teks += f" Naik level: {h['level_baru']}! 🎉"
        if h["hemat"] > 0:
            teks += f" Hemat Rp {h['hemat']:,} berkat level {h['anggota'].level}.".replace(",", ".")
        self._info_kembali.configure(text=teks, text_color="#00B894")
        self.muat_ulang()
        if h["denda"] > 0:
            self._kubu.tampilkan(reaksi("denda", f"Telat {h['hari_terlambat']} hari. Denda Rp {h['denda']:,}".replace(",", ".")))
            BayarDendaDialog(self, self.service, h["id_denda"], h["denda"], self._setelah_bayar,
                             hemat=h["hemat"], nama_level=h["anggota"].level)
        elif h["hari_terlambat"] > 0:
            self._kubu.tampilkan(reaksi("lompat", f"Telat {h['hari_terlambat']} hari, tapi bebas denda berkat levelmu!"))
        else:
            self._kubu.tampilkan(reaksi("lompat", "Tepat waktu! Kamu hebat."))
        self._scan_entry.focus()

    def _setelah_bayar(self, metode="qris"):
        if metode == "xp":
            self._kubu.tampilkan(reaksi("lunas", "Denda ditebus dengan XP! Rajin-rajin baca ya."))
        else:
            self._kubu.tampilkan(reaksi("lunas", f"Denda lunas via {metode.upper()}!"))
        self.muat_ulang()

    # ------------------------------------------------------------- data
    def muat_ulang(self):
        self._peta_anggota = {f"{a.nama}  ({a.level})": a.id for a in self.service.daftar_anggota()}
        self._peta_buku = {f"{b.kode} · {b.judul}": b.id for b in self.service.cari_buku() if b.tersedia()}
        self._opsi_anggota.configure(values=list(self._peta_anggota) or ["-"])
        self._opsi_buku.configure(values=list(self._peta_buku) or ["-"])
        if self._peta_anggota:
            self._opsi_anggota.set(next(iter(self._peta_anggota)))
        if self._peta_buku:
            self._opsi_buku.set(next(iter(self._peta_buku)))
        isi_tabel(self._tabel, [(r["id"], (r["anggota"], r["judul"], r["tgl_jatuh_tempo"].strftime("%d-%m-%Y"), r["terlambat"]),
                                 "telat" if r["terlambat"] else None) for r in self.service.pinjaman_aktif()])
