"""Model pembayaran denda. Pembayaran (abstrak) -> PembayaranTunai / PembayaranQRIS.
Method proses() berbeda perilakunya di tiap kelas turunan (POLYMORPHISM)."""
import time
from abc import ABC, abstractmethod

from services.qris_service import LayananQRIS


class PembayaranGagal(Exception):
    pass


class Pembayaran(ABC):
    METODE = "tidak_diketahui"

    def __init__(self, id_denda, jumlah):
        self._id_denda = id_denda
        self._jumlah = jumlah

    @property
    def id_denda(self):
        return self._id_denda

    @property
    def jumlah(self):
        return self._jumlah

    @property
    def metode(self):
        return self.METODE

    @abstractmethod
    def proses(self):
        """Memvalidasi pembayaran. Mengembalikan nomor referensi, atau raise PembayaranGagal."""


class PembayaranTunai(Pembayaran):
    METODE = "tunai"

    def proses(self):
        return f"TUNAI-{int(time.time())}"


class PembayaranQRIS(Pembayaran):
    """Pembayaran lewat QR. SIMULASI: payload berformat QRIS (EMV + CRC16) dibuat lokal, bukan
    transaksi bank sungguhan. Untuk produksi, ganti dengan payment gateway (Midtrans/Xendit)."""
    METODE = "qris"

    def __init__(self, id_denda, jumlah):
        super().__init__(id_denda, jumlah)
        self._referensi = f"SIP{id_denda:05d}{int(time.time()) % 100000:05d}"
        self._payload = LayananQRIS.buat_payload(jumlah, self._referensi)
        self.__terverifikasi = False        # private

    @property
    def referensi(self):
        return self._referensi

    @property
    def payload(self):
        return self._payload

    def konfirmasi(self, payload_terbaca):
        """Dipanggil setelah QR discan. True bila payload cocok (CRC, nominal, referensi)."""
        self.__terverifikasi = LayananQRIS.verifikasi(payload_terbaca, self._jumlah, self._referensi)
        return self.__terverifikasi

    def proses(self):
        if not self.__terverifikasi:
            raise PembayaranGagal("QR belum discan / tidak valid")
        return self._referensi

class PembayaranXP(Pembayaran):
    """Denda ditebus dengan XP anggota (gamifikasi). Perilaku proses() berbeda dari Tunai/QRIS (POLYMORPHISM)."""
    METODE = "xp"

    def __init__(self, id_denda, jumlah, id_anggota, biaya_xp, xp_tersedia):
        super().__init__(id_denda, jumlah)
        self._id_anggota = id_anggota
        self._biaya_xp = biaya_xp
        self._xp_tersedia = xp_tersedia

    @property
    def id_anggota(self):
        return self._id_anggota

    @property
    def biaya_xp(self):
        return self._biaya_xp

    def proses(self):
        if self._xp_tersedia < self._biaya_xp:
            raise PembayaranGagal(f"XP tidak cukup (butuh {self._biaya_xp} XP, punya {self._xp_tersedia} XP)")
        return f"XP-{self._id_denda}-{self._biaya_xp}"