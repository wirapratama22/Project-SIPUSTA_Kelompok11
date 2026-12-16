"""Model pengguna: ENCAPSULATION (atribut private) + INHERITANCE (Pengguna -> Admin / Anggota)
+ POLYMORPHISM (tampilkan_info, menu, hak_akses di-override per kelas)."""
import hashlib
from abc import ABC, abstractmethod

class Pengguna:
    """Kelas induk semua pengguna aplikasi."""

    def __init__(self, id, username, nama):
        self._id = id                # protected: boleh diakses kelas turunan
        self._username = username
        self._nama = nama

    # --- getter (public interface) ---
    @property
    def id(self):
        return self._id

    @property
    def username(self):
        return self._username

    @property
    def nama(self):
        return self._nama

    @property
    def peran(self):
        return "pengguna"

    @staticmethod
    def hash_password(password):
        """Password tidak pernah disimpan polos, hanya hash SHA-256."""
        return hashlib.sha256(password.encode("utf-8")).hexdigest()

    # --- method yang di-override oleh kelas turunan (polymorphism) ---
    def tampilkan_info(self):
        return f"Pengguna: {self._nama}"

    def menu(self):
        """Daftar halaman yang boleh dibuka."""
        return ["dashboard", "buku", "riwayat"]

    def hak_akses(self):
        return ["lihat_buku"]


class Admin(Pengguna):
    """Pustakawan: boleh mengelola buku dan mencatat transaksi."""

    @property
    def peran(self):
        return "admin"

    def tampilkan_info(self):          # method overriding
        return f"Admin: {self._nama} (pengelola perpustakaan)"

    def menu(self):                    # method overriding
        return ["dashboard", "buku", "transaksi", "riwayat", "anggota"]

    def hak_akses(self):
        return ["lihat_buku", "kelola_buku", "kelola_transaksi", "lihat_semua_riwayat"]


class LevelAnggota(ABC):
    """Kebijakan denda per level (ABSTRACTION). Tiap level meng-override hitung_denda (POLYMORPHISM)."""
    nama = ""
    batas_xp = 0

    @abstractmethod
    def hitung_denda(self, buku, hari_telat):
        pass

    @abstractmethod
    def manfaat(self):
        pass


class KutuBukuPemula(LevelAnggota):
    nama, batas_xp = "Kutu Buku Pemula", 0

    def hitung_denda(self, buku, hari_telat):
        return buku.hitung_denda(hari_telat)

    def manfaat(self):
        return "Tarif denda normal"


class KutuBukuSejati(LevelAnggota):
    nama, batas_xp = "Kutu Buku Sejati", 50

    def hitung_denda(self, buku, hari_telat):
        return buku.hitung_denda(max(0, hari_telat - 1))

    def manfaat(self):
        return "Masa tenggang 1 hari"


class LegendaPustaka(LevelAnggota):
    nama, batas_xp = "Legenda Pustaka", 150

    def hitung_denda(self, buku, hari_telat):
        return round(buku.hitung_denda(max(0, hari_telat - 2)) * 0.75)

    def manfaat(self):
        return "Masa tenggang 2 hari + diskon denda 25%"


DAFTAR_LEVEL = [KutuBukuPemula(), KutuBukuSejati(), LegendaPustaka()]


class Anggota(Pengguna):
    """Anggota perpustakaan. Punya XP dan level 'Kutu Buku' (gamifikasi)."""

    LEVEL = [(l.batas_xp, l.nama) for l in DAFTAR_LEVEL]   # sudah diganti

    def __init__(self, id, username, nama, xp=0):
        super().__init__(id, username, nama)
        self.__xp = xp

    @property
    def peran(self):
        return "anggota"

    @property
    def xp(self):
        return self.__xp

    def tambah_xp(self, jumlah):
        if jumlah < 0:
            raise ValueError("XP tidak boleh negatif")
        self.__xp += jumlah

    @staticmethod
    def level_dari_xp(xp):
        nama = Anggota.LEVEL[0][1]
        for batas, level in Anggota.LEVEL:
            if xp >= batas:
                nama = level
        return nama

    @property
    def level(self):
        return Anggota.level_dari_xp(self.__xp)

    # ===== TEMPELKAN DI SINI =====
    @staticmethod
    def kebijakan_dari_xp(xp):
        hasil = DAFTAR_LEVEL[0]
        for l in DAFTAR_LEVEL:
            if xp >= l.batas_xp:
                hasil = l
        return hasil

    @property
    def kebijakan(self):
        """Objek LevelAnggota yang sesuai XP saat ini."""
        return Anggota.kebijakan_dari_xp(self.__xp)
    # ==============================

    def tampilkan_info(self):
        return f"Anggota: {self._nama} | {self.level} ({self.__xp} XP)"

    def hak_akses(self):
        return ["lihat_buku", "lihat_riwayat_sendiri"]


def buat_pengguna(row):
    """Factory: ubah baris database menjadi objek Admin / Anggota."""
    if row["peran"] == "admin":
        return Admin(row["id"], row["username"], row["nama"])
    return Anggota(row["id"], row["username"], row["nama"], row.get("xp", 0))
