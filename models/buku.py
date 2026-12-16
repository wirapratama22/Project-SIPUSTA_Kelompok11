"""Model buku: ENCAPSULATION (stok private + validasi), INHERITANCE (Buku -> BukuFisik / EBook),
POLYMORPHISM (hitung_denda, kurangi_stok, tampilkan_info berbeda tiap jenis)."""
from abc import ABC, abstractmethod


class Buku(ABC):
    """Kelas abstrak. Tidak bisa dibuat langsung, harus lewat BukuFisik atau EBook."""

    TIPE = "buku"
    LAMA_PINJAM = 7          # hari

    def __init__(self, id, kode, judul, penulis, kategori, stok=0):
        self.id = id
        self.kode = kode
        self.judul = judul
        self.penulis = penulis
        self.kategori = kategori
        self.__stok = 0                 # private
        self.stok = stok                # lewat setter agar divalidasi

    # --- encapsulation: akses stok hanya lewat getter/setter ---
    @property
    def stok(self):
        return self.__stok

    @stok.setter
    def stok(self, nilai):
        if nilai < 0:
            raise ValueError("Stok tidak boleh negatif")
        self.__stok = nilai

    @property
    def tipe(self):
        return self.TIPE

    @property
    def lama_pinjam(self):
        return self.LAMA_PINJAM

    def tersedia(self):
        return self.__stok > 0

    def kurangi_stok(self):
        self.stok = self.__stok - 1

    def tambah_stok(self):
        self.stok = self.__stok + 1

    @abstractmethod
    def hitung_denda(self, hari_terlambat):
        """Setiap jenis buku punya aturan denda sendiri."""

    def tampilkan_info(self):
        return f"[{self.kode}] {self.judul} - {self.penulis} ({self.kategori}) | stok: {self.__stok}"


class BukuFisik(Buku):
    TIPE = "fisik"
    LAMA_PINJAM = 7
    DENDA_PER_HARI = 1000

    def hitung_denda(self, hari_terlambat):
        return max(0, hari_terlambat) * self.DENDA_PER_HARI


class EBook(Buku):
    """E-book tidak habis stok dan tidak kena denda."""
    TIPE = "ebook"
    LAMA_PINJAM = 3

    def tersedia(self):                 # method overriding
        return True

    def kurangi_stok(self):             # method overriding: stok tidak berkurang
        pass

    def tambah_stok(self):
        pass

    def hitung_denda(self, hari_terlambat):
        return 0

    def tampilkan_info(self):           # method overriding
        return f"[{self.kode}] {self.judul} - {self.penulis} ({self.kategori}) | E-Book (tanpa batas)"


def buat_buku(row):
    """Factory: baris database -> objek BukuFisik / EBook."""
    kelas = EBook if row["tipe"] == "ebook" else BukuFisik
    return kelas(row["id"], row["kode"], row["judul"], row["penulis"], row["kategori"], row["stok"])
