"""Lapisan logika bisnis. UI hanya memanggil service ini; service memakai Repository dan model.
Tidak ada kode Tkinter di sini, sehingga seluruh logika bisa diuji lewat terminal."""
from datetime import date, timedelta
import math

import config
from models.buku import BukuFisik, EBook
from models.pengguna import Anggota, Pengguna, buat_pengguna
from models.transaksi import Peminjaman
import hashlib

class SipustaError(Exception):
    """Kesalahan aturan bisnis; pesannya aman ditampilkan ke pengguna."""


class PerpustakaanService:
    def __init__(self, repo):
        self._repo = repo

    # ---------------------------------------------------------------- autentikasi
    def login(self, username, password):
        row = self._repo.cari_pengguna(username.strip())
        if not row or row["password_hash"] != Pengguna.hash_password(password):
            raise SipustaError("Username atau password salah")
        return buat_pengguna(row)

    # ---------------------------------------------------------------- buku
    def cari_buku(self, kata_kunci="", kategori=None):
        """Pencarian: kategori opsional (parameter default = pengganti method overloading)."""
        return self._repo.daftar_buku(kata_kunci.strip(), None if kategori in (None, "Semua") else kategori)

    def daftar_kategori(self):
        return self._repo.daftar_kategori()

    def tambah_buku(self, kode, judul, penulis, kategori, tipe, stok):
        if not all([kode.strip(), judul.strip(), penulis.strip(), kategori.strip()]):
            raise SipustaError("Semua kolom wajib diisi")
        try:
            stok = int(stok)
            kelas = EBook if tipe == "ebook" else BukuFisik
            buku = kelas(None, kode.strip(), judul.strip(), penulis.strip(), kategori.strip(), stok)
        except ValueError:
            raise SipustaError("Stok harus berupa angka bulat >= 0")
        try:
            return self._repo.tambah_buku(buku)
        except Exception:
            raise SipustaError("Gagal menyimpan (kode buku mungkin sudah dipakai)")

    def hapus_buku(self, id_buku):
        try:
            self._repo.hapus_buku(id_buku)
        except Exception:
            raise SipustaError("Buku tidak bisa dihapus karena masih punya riwayat peminjaman")

    # ---------------------------------------------------------------- anggota
    def daftar_anggota(self):
        return self._repo.daftar_anggota()

    def daftarkan_anggota(self, username, password, nama):
        if not username.strip() or not password or not nama.strip():
            raise SipustaError("Username, password, dan nama wajib diisi")
        if self._repo.cari_pengguna(username.strip()):
            raise SipustaError("Username sudah dipakai")
        pw_hash = hashlib.sha256(password.encode()).hexdigest()
        self._repo.tambah_pengguna_anggota(username.strip(), pw_hash, nama.strip())
    # ---------------------------------------------------------------- transaksi
    def pinjam(self, id_anggota, id_buku):
        anggota, buku = self._repo.ambil_anggota(id_anggota), self._repo.ambil_buku(id_buku)
        if not anggota or not buku:
            raise SipustaError("Anggota atau buku tidak ditemukan")
        if not buku.tersedia():
            raise SipustaError(f"Stok '{buku.judul}' sedang habis")
        if self._repo.jumlah_pinjam_aktif(id_anggota) >= config.MAKS_PINJAM:
            raise SipustaError(f"{anggota.nama} sudah meminjam {config.MAKS_PINJAM} buku (batas maksimal)")
        hari_ini = date.today()
        jatuh_tempo = hari_ini + timedelta(days=buku.lama_pinjam)       # polymorphic: fisik 7 hari, ebook 3 hari
        id_pinjam = self._repo.tambah_peminjaman(id_anggota, id_buku, hari_ini, jatuh_tempo)
        buku.kurangi_stok()
        self._repo.update_stok(buku.id, buku.stok)
        self._repo.tambah_xp(id_anggota, config.XP_PINJAM)
        return Peminjaman(id_pinjam, id_anggota, buku, hari_ini, jatuh_tempo)

    def kembalikan(self, id_pinjam):
        """Mengembalikan buku. Hasil: dict berisi denda (0 bila tepat waktu), id_denda, xp, level_naik."""
        row = self._repo.ambil_peminjaman(id_pinjam)
        if not row or row["status"] != "dipinjam":
            raise SipustaError("Peminjaman tidak ditemukan atau sudah dikembalikan")
        buku = self._repo.ambil_buku(row["id_buku"])
        anggota = self._repo.ambil_anggota(row["id_anggota"])
        hari_ini = date.today()
        p = Peminjaman(row["id"], row["id_anggota"], buku, row["tgl_pinjam"], row["tgl_jatuh_tempo"], hari_ini)
        # ===== MULAI KODE BARU =====
        hari_telat = p.hari_terlambat()
        denda_normal = p.hitung_denda()
        denda = p.hitung_denda(level=anggota.kebijakan)       # denda sesudah manfaat level
        self._repo.tutup_peminjaman(id_pinjam, hari_ini)
        buku.tambah_stok()
        self._repo.update_stok(buku.id, buku.stok)
        id_denda = self._repo.tambah_denda(id_pinjam, denda) if denda > 0 else None
        xp = config.XP_KEMBALI_TEPAT if hari_telat == 0 else config.XP_KEMBALI_TELAT
        level_lama = anggota.level
        self._repo.tambah_xp(anggota.id, xp)
        level_baru = Anggota.level_dari_xp(anggota.xp + xp)
        return {"peminjaman": p, "anggota": anggota, "denda": denda, "id_denda": id_denda,
                "hari_terlambat": hari_telat, "xp": xp, "level_naik": level_baru != level_lama,
                "level_baru": level_baru,
                "denda_normal": denda_normal, "hemat": denda_normal - denda}
        # ===== SELESAI KODE BARU =====

    def bayar_denda(self, id_denda, pembayaran):
        """pembayaran: PembayaranTunai / PembayaranQRIS / PembayaranXP (polymorphism lewat proses())."""
        denda = self._repo.ambil_denda(id_denda)
        if not denda or denda["status"] == "lunas":
            raise SipustaError("Denda tidak ditemukan atau sudah lunas")
        if pembayaran.jumlah != denda["jumlah"]:
            raise SipustaError("Nominal pembayaran tidak sama dengan denda")
        try:
            referensi = pembayaran.proses()
        except Exception as e:
            raise SipustaError(str(e))
        if pembayaran.metode == "xp":
            self._repo.kurangi_xp(pembayaran.id_anggota, pembayaran.biaya_xp)
        self._repo.lunasi_denda(id_denda, pembayaran.metode, pembayaran.jumlah, referensi)
        return referensi

    def biaya_xp(self, jumlah_denda):
        """Berapa XP yang dibutuhkan untuk menebus denda."""
        return math.ceil(jumlah_denda / config.RUPIAH_PER_XP)

    def info_tebus_xp(self, id_denda):
        """Data untuk dialog: berapa XP dibutuhkan, berapa XP anggota, cukup atau tidak."""
        denda = self._repo.ambil_denda(id_denda)
        pinjam = self._repo.ambil_peminjaman(denda["id_peminjaman"])
        anggota = self._repo.ambil_anggota(pinjam["id_anggota"])
        biaya = self.biaya_xp(denda["jumlah"])
        return {"id_anggota": anggota.id, "xp": anggota.xp, "biaya": biaya, "cukup": anggota.xp >= biaya}

    def tebus_denda_xp(self, id_denda):
        denda = self._repo.ambil_denda(id_denda)
        if not denda or denda["status"] == "lunas":
            raise SipustaError("Denda tidak ditemukan atau sudah lunas")
        pinjam = self._repo.ambil_peminjaman(denda["id_peminjaman"])
        anggota = self._repo.ambil_anggota(pinjam["id_anggota"])
        biaya = self.biaya_xp(denda["jumlah"])
        if anggota.xp < biaya:
            raise SipustaError(f"XP tidak cukup (butuh {biaya} XP, kamu punya {anggota.xp} XP)")
        self._repo.kurangi_xp(anggota.id, biaya)
        self._repo.lunasi_denda(id_denda, "xp", denda["jumlah"], f"XP-{id_denda}-{biaya}")
        sisa = anggota.xp - biaya
        return {"xp_dipakai": biaya, "sisa_xp": sisa, "level_baru": Anggota.level_dari_xp(sisa)}

    def pinjaman_aktif(self):
        hari_ini = date.today()
        hasil = self._repo.pinjaman_aktif()
        for r in hasil:
            r["terlambat"] = max(0, (hari_ini - r["tgl_jatuh_tempo"]).days)
        return hasil

    def pinjaman_by_kode(self, kode):
        """Cari peminjaman aktif berdasarkan kode buku (hasil scan QR)."""
        kode = kode.strip().upper()
        if not kode:
            raise SipustaError("Kode buku kosong")
        hasil = self._repo.pinjaman_aktif_by_kode(kode)
        if not hasil:
            raise SipustaError(f"Tidak ada peminjaman aktif untuk buku {kode}")
        hari_ini = date.today()
        for r in hasil:
            r["terlambat"] = max(0, (hari_ini - r["tgl_jatuh_tempo"]).days)
        return hasil

    def riwayat(self, limit=50, id_anggota=None):
        return self._repo.riwayat(limit, id_anggota)

    def statistik(self):
        return self._repo.statistik()

    def leaderboard(self, limit=10):
        """Peringkat anggota berdasarkan XP."""
        return [{"peringkat": i, "id": r["id"], "nama": r["nama"], "xp": r["xp"],
                 "level": Anggota.level_dari_xp(r["xp"])}
                for i, r in enumerate(self._repo.papan_peringkat(limit), start=1)]
    def statistik_grafik(self, jumlah_bulan=6):
        """Data untuk grafik dashboard: buku terpopuler, peminjaman per bulan, total denda."""
        hari_ini = date.today()
        bulan = []                                   # daftar (tahun, bulan) dari terlama ke terbaru
        y, m = hari_ini.year, hari_ini.month
        for _ in range(jumlah_bulan):
            bulan.append((y, m))
            m -= 1
            if m == 0:
                y, m = y - 1, 12
        bulan.reverse()
        hitung = {k: 0 for k in bulan}
        for t in self._repo.semua_tgl_pinjam():
            if (t.year, t.month) in hitung:
                hitung[(t.year, t.month)] += 1
        denda = self._repo.total_denda_per_status()
        return {
            "populer": [(r["judul"], r["n"]) for r in self._repo.buku_terpopuler(5)],
            "per_bulan": [(f"{m:02d}/{str(y)[2:]}", n) for (y, m), n in hitung.items()],
            "denda": {"lunas": denda.get("lunas", 0), "belum": denda.get("belum", 0)},
        }