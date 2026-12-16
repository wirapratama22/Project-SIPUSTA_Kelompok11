"""Model transaksi peminjaman. Menggunakan objek Buku (komposisi) sehingga perhitungan denda
bersifat polymorphic: BukuFisik dan EBook menghitung denda dengan cara berbeda."""
from datetime import date


class Peminjaman:
    def __init__(self, id, id_anggota, buku, tgl_pinjam, tgl_jatuh_tempo, tgl_kembali=None):
        self.id = id
        self.id_anggota = id_anggota
        self.buku = buku                     # objek Buku (BukuFisik / EBook)
        self.tgl_pinjam = tgl_pinjam
        self.tgl_jatuh_tempo = tgl_jatuh_tempo
        self.tgl_kembali = tgl_kembali

    @property
    def status(self):
        return "dikembalikan" if self.tgl_kembali else "dipinjam"

    def hari_terlambat(self, acuan=None):
        """Selisih hari antara jatuh tempo dan tanggal kembali (atau hari ini)."""
        akhir = self.tgl_kembali or acuan or date.today()
        return max(0, (akhir - self.tgl_jatuh_tempo).days)

    def hitung_denda(self, acuan=None, level=None):
        hari = self.hari_terlambat(acuan)
        if level is not None:
            return level.hitung_denda(self.buku, hari)   # polymorphism: tergantung level anggota
        return self.buku.hitung_denda(hari)
