import customtkinter as ctk

from models.pembayaran import PembayaranTunai, PembayaranXP
from services.perpustakaan_service import SipustaError
from ui.qris_dialog import QRISDialog
from ui.widgets import AKSEN


class PilihPeminjamDialog(ctk.CTkToplevel):
    def __init__(self, master, daftar, saat_pilih):
        super().__init__(master)
        self._saat_pilih = saat_pilih
        self.title("Pilih Peminjam")
        self.geometry(f"400x{130 + 48 * len(daftar)}")
        self.resizable(False, False)
        ctk.CTkLabel(self, text="Buku ini dipinjam beberapa orang.\nPilih yang mengembalikan:",
                     font=("Segoe UI", 14, "bold")).pack(pady=14)
        for r in daftar:
            teks = f"{r['anggota']}  •  jatuh tempo {r['tgl_jatuh_tempo'].strftime('%d-%m-%Y')}"
            ctk.CTkButton(self, text=teks, height=36, fg_color=AKSEN,
                          command=lambda i=r["id"]: self._pilih(i)).pack(padx=20, pady=4, fill="x")
        self.after(200, self._fokus)

    def _fokus(self):
        self.lift()
        self.grab_set()

    def _pilih(self, id_pinjam):
        self.destroy()
        self._saat_pilih(id_pinjam)


class BayarDendaDialog(ctk.CTkToplevel):
    """Pilih metode pembayaran denda: Tunai, QRIS, atau tebus dengan XP."""

    def __init__(self, master, service, id_denda, jumlah, saat_selesai, hemat=0, nama_level=""):
        super().__init__(master)
        self._induk, self._service = master, service
        self._id_denda, self._jumlah, self._saat_selesai = id_denda, jumlah, saat_selesai
        self._xp = service.info_tebus_xp(id_denda)
        self.title("Pembayaran Denda")
        self.geometry("400x470")
        self.resizable(False, False)

        ctk.CTkLabel(self, text="Denda Keterlambatan", font=("Segoe UI", 18, "bold")).pack(pady=(20, 0))
        ctk.CTkLabel(self, text=f"Rp {jumlah:,}".replace(",", "."), font=("Segoe UI", 32, "bold"),
                     text_color=AKSEN).pack(pady=6)
        if hemat > 0:
            ctk.CTkLabel(self, text=f"⭐ {nama_level} menghemat Rp {hemat:,}".replace(",", "."),
                         font=("Segoe UI", 12, "bold"), text_color="#00B894").pack()
        ctk.CTkLabel(self, text="Pilih metode pembayaran:", font=("Segoe UI", 13)).pack(pady=(8, 4))

        self._metode = ctk.StringVar(value="tunai")
        ctk.CTkRadioButton(self, text="💵  Tunai (Cash)", variable=self._metode, value="tunai").pack(pady=6)
        ctk.CTkRadioButton(self, text="📱  QRIS", variable=self._metode, value="qris").pack(pady=6)

        cukup = self._xp["cukup"]
        ctk.CTkRadioButton(
            self, text=f"⭐  Tebus dengan XP ({self._xp['biaya']} XP)", variable=self._metode, value="xp",
            state="normal" if cukup else "disabled").pack(pady=6)
        info = (f"XP kamu: {self._xp['xp']}  →  sisa {self._xp['xp'] - self._xp['biaya']} XP" if cukup
                else f"XP kamu {self._xp['xp']}, kurang {self._xp['biaya'] - self._xp['xp']} XP")
        ctk.CTkLabel(self, text=info, font=("Segoe UI", 11),
                     text_color=("#6B7280", "#9CA3AF")).pack()

        self._status = ctk.CTkLabel(self, text="", wraplength=340, font=("Segoe UI", 12))
        self._status.pack(pady=6)
        ctk.CTkButton(self, text="Lanjutkan", height=40, fg_color=AKSEN,
                      command=self._lanjut).pack(padx=30, pady=(4, 16), fill="x")
        self.after(200, self._fokus)

    def _fokus(self):
        self.lift()
        self.grab_set()

    def _lanjut(self):
        metode = self._metode.get()
        if metode == "qris":
            self.destroy()
            QRISDialog(self._induk, self._service, self._id_denda, self._jumlah, self._saat_selesai)
            return
        if metode == "xp":
            bayar = PembayaranXP(self._id_denda, self._jumlah, self._xp["id_anggota"],
                                 self._xp["biaya"], self._xp["xp"])
        else:
            bayar = PembayaranTunai(self._id_denda, self._jumlah)
        try:
            self._service.bayar_denda(self._id_denda, bayar)
        except SipustaError as e:
            self._status.configure(text=str(e), text_color="#FF7675")
            return
        self.destroy()
        self._saat_selesai(metode)