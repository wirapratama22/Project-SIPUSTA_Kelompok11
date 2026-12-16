"""Jendela pembayaran denda via QRIS (SIMULASI). Menampilkan QR modern, lalu konfirmasi lewat
scan webcam, upload gambar QR, atau tombol simulasi. Kubu bereaksi pada hasilnya."""
from tkinter import filedialog

import customtkinter as ctk

from models.maskot import KubuCemas, KubuMelompat, KubuSenang
from models.pembayaran import PembayaranQRIS
from services.perpustakaan_service import SipustaError
from services.qris_service import LayananQRIS
from ui.widgets import AKSEN, HIJAU, KubuWidget


class QRISDialog(ctk.CTkToplevel):
    def __init__(self, master, service, id_denda, jumlah, saat_selesai):
        super().__init__(master)
        self.title("Pembayaran Denda - QRIS (Simulasi)")
        self.geometry("440x800")
        self.resizable(False, False)
        self._service, self._id_denda, self._saat_selesai = service, id_denda, saat_selesai
        self._bayar = PembayaranQRIS(id_denda, jumlah)     # objek pembayaran, memegang payload QR
        self._lunas = False

        ctk.CTkLabel(self, text="Bayar Denda dengan QRIS", font=("Segoe UI", 20, "bold")).pack(pady=(18, 0))
        ctk.CTkLabel(self, text=f"Rp {jumlah:,}".replace(",", "."), font=("Segoe UI", 34, "bold"),
                     text_color=AKSEN).pack(pady=(4, 0))
        ctk.CTkLabel(self, text=f"Ref: {self._bayar.referensi}  •  SIPUSTA UNESA", font=("Segoe UI", 11),
                     text_color=("#6B7280", "#9CA3AF")).pack()

        # kartu QR putih supaya kontras dan mudah terbaca kamera
        kartu = ctk.CTkFrame(self, corner_radius=20, fg_color="white")
        kartu.pack(pady=14)
        try:
            self._gambar_qr = LayananQRIS.buat_gambar(self._bayar.payload, 250)
            self._qr = ctk.CTkImage(light_image=self._gambar_qr, dark_image=self._gambar_qr, size=(250, 250))
            ctk.CTkLabel(kartu, image=self._qr, text="").pack(padx=16, pady=16)
        except RuntimeError as e:
            self._gambar_qr = None
            ctk.CTkLabel(kartu, text=str(e), text_color="black", wraplength=240).pack(padx=16, pady=60)

        self._kubu = KubuWidget(self, lebar=190, tinggi=130)
        self._kubu.pack(pady=(0, 6))
        self._kubu.tampilkan(KubuSenang("Scan QR di atas untuk melunasi denda."))

        self._status = ctk.CTkLabel(self, text="Menunggu pembayaran...", font=("Segoe UI", 13, "bold"))
        self._status.pack(pady=4)

        baris1 = ctk.CTkFrame(self, fg_color="transparent")
        baris1.pack(pady=4)
        ctk.CTkButton(baris1, text="📷 Scan Kamera", width=150, fg_color=AKSEN, command=self._scan_kamera).pack(side="left", padx=5)
        ctk.CTkButton(baris1, text="🖼 Upload QR", width=150, fg_color=AKSEN, command=self._scan_gambar).pack(side="left", padx=5)
        baris2 = ctk.CTkFrame(self, fg_color="transparent")
        baris2.pack(pady=4)
        ctk.CTkButton(baris2, text="💾 Simpan QR", width=150, fg_color="gray40", command=self._simpan_qr).pack(side="left", padx=5)
        ctk.CTkButton(baris2, text="✅ Simulasi Bayar", width=150, fg_color=HIJAU, command=self._simulasi).pack(side="left", padx=5)
        ctk.CTkLabel(self, text="Simulasi: tidak ada uang sungguhan yang berpindah.", font=("Segoe UI", 10),
                     text_color=("#9CA3AF", "#6B7280")).pack(pady=(10, 0))

        self.after(200, self._fokus)

    def _fokus(self):
        self.lift()
        self.grab_set()

    def _tampil_status(self, teks, warna="#FF7675"):
        self._status.configure(text=teks, text_color=warna)

    # ------------------------------------------------------------- sumber QR
    def _scan_kamera(self):
        try:
            self._periksa(LayananQRIS.scan_kamera())
        except RuntimeError as e:
            self._tampil_status(str(e))

    def _scan_gambar(self):
        path = filedialog.askopenfilename(parent=self, filetypes=[("Gambar QR", "*.png *.jpg *.jpeg *.bmp")])
        if not path:
            return
        try:
            self._periksa(LayananQRIS.scan_gambar(path))
        except RuntimeError as e:
            self._tampil_status(str(e))

    def _simpan_qr(self):
        if self._gambar_qr is None:
            return
        path = filedialog.asksaveasfilename(parent=self, defaultextension=".png", initialfile=f"{self._bayar.referensi}.png")
        if path:
            self._gambar_qr.save(path)
            self._tampil_status("QR disimpan. Buka di HP lalu arahkan ke kamera.", "#74B9FF")

    def _simulasi(self):
        self._periksa(self._bayar.payload)

    # ------------------------------------------------------------- verifikasi & pelunasan
    def _periksa(self, payload):
        if self._lunas:
            return
        if not payload:
            self._tampil_status("QR tidak terbaca, coba lagi.")
            self._kubu.tampilkan(KubuCemas("Hmm, QR-nya tidak terbaca."))
            return
        if not self._bayar.konfirmasi(payload):
            self._tampil_status("QR tidak cocok dengan tagihan ini.")
            self._kubu.tampilkan(KubuCemas("Itu bukan QR tagihan ini."))
            return
        try:
            referensi = self._service.bayar_denda(self._id_denda, self._bayar)
        except SipustaError as e:
            self._tampil_status(str(e))
            return
        self._lunas = True
        self._tampil_status(f"LUNAS ✔  Ref {referensi}", HIJAU)
        self._kubu.tampilkan(KubuMelompat("Lunas! Terima kasih, sampai jumpa lagi."))
        self._saat_selesai()
        self.after(2200, self.destroy)
