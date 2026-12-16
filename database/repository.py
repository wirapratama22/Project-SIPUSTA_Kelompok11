"""Lapisan data. Repository (induk) berisi semua query SQL; MySQLRepository dan SQLiteRepository
(turunan) hanya menentukan cara koneksi dan placeholder (INHERITANCE + POLYMORPHISM).
Seluruh SQL ditulis dengan placeholder '?' lalu diganti sesuai database yang dipakai."""
import sqlite3
from datetime import date, timedelta

import config
from models.buku import buat_buku
from models.pengguna import Anggota, Pengguna


def _tgl(v):
    """Normalisasi tanggal: MySQL mengembalikan date, SQLite mengembalikan teks."""
    if v is None or isinstance(v, date):
        return v
    return date.fromisoformat(str(v)[:10])


def _iso(d):
    return d.isoformat()


class Repository:
    placeholder = "?"

    def __init__(self):
        self._conn = self._connect()

    def _connect(self):
        raise NotImplementedError

    # ------------------------------------------------------------------ util
    def _jalankan(self, sql, params=(), ambil=None, commit=False):
        sql = sql.replace("?", self.placeholder)
        cur = self._conn.cursor()
        try:
            cur.execute(sql, params)
            hasil = None
            if ambil in ("satu", "semua"):
                kolom = [d[0] for d in cur.description]
                if ambil == "satu":
                    r = cur.fetchone()
                    hasil = dict(zip(kolom, r)) if r else None
                else:
                    hasil = [dict(zip(kolom, r)) for r in cur.fetchall()]
            if commit:
                self._conn.commit()
                if hasil is None:
                    hasil = cur.lastrowid
            return hasil
        finally:
            cur.close()

    @staticmethod
    def _norm(row):
        if row:
            for k in ("tgl_pinjam", "tgl_jatuh_tempo", "tgl_kembali"):
                if k in row:
                    row[k] = _tgl(row[k])
        return row

    # ------------------------------------------------------------------ pengguna
    def cari_pengguna(self, username):
        return self._jalankan("SELECT * FROM pengguna WHERE username = ?", (username,), ambil="satu")

    def ambil_anggota(self, id_anggota):
        r = self._jalankan("SELECT * FROM pengguna WHERE id = ? AND peran = 'anggota'",
                           (id_anggota,), ambil="satu")
        return Anggota(r["id"], r["username"], r["nama"], r["xp"]) if r else None

    def daftar_anggota(self):
        rows = self._jalankan("SELECT * FROM pengguna WHERE peran = 'anggota' ORDER BY nama", ambil="semua")
        return [Anggota(r["id"], r["username"], r["nama"], r["xp"]) for r in rows]

    def tambah_xp(self, id_anggota, xp):
        self._jalankan("UPDATE pengguna SET xp = xp + ? WHERE id = ?", (xp, id_anggota), commit=True)

    def tambah_pengguna_anggota(self, username, password_hash, nama):
        self._jalankan(
            "INSERT INTO pengguna (username, password_hash, nama, peran, xp) "
            "VALUES (?, ?, ?, 'anggota', 0)",
            (username, password_hash, nama),
            commit=True,
        )

    def kurangi_xp(self, id_anggota, xp):
        self._jalankan("UPDATE pengguna SET xp = xp - ? WHERE id = ?", (xp, id_anggota), commit=True)

    def papan_peringkat(self, limit=10):
        return self._jalankan(
            "SELECT id, nama, xp FROM pengguna WHERE peran = 'anggota' ORDER BY xp DESC, nama LIMIT ?",
            (limit,), ambil="semua")

    # ------------------------------------------------------------------ buku (CRUD)
    def daftar_buku(self, kata_kunci="", kategori=None):
        sql = "SELECT * FROM buku WHERE (judul LIKE ? OR penulis LIKE ? OR kode LIKE ?)"
        like = f"%{kata_kunci}%"
        params = [like, like, like]
        if kategori:
            sql += " AND kategori = ?"
            params.append(kategori)
        rows = self._jalankan(sql + " ORDER BY judul", tuple(params), ambil="semua")
        return [buat_buku(r) for r in rows]

    def ambil_buku(self, id_buku):
        r = self._jalankan("SELECT * FROM buku WHERE id = ?", (id_buku,), ambil="satu")
        return buat_buku(r) if r else None

    def daftar_kategori(self):
        rows = self._jalankan("SELECT DISTINCT kategori FROM buku ORDER BY kategori", ambil="semua")
        return [r["kategori"] for r in rows]

    def tambah_buku(self, buku):
        return self._jalankan(
            "INSERT INTO buku (kode, judul, penulis, kategori, tipe, stok) VALUES (?,?,?,?,?,?)",
            (buku.kode, buku.judul, buku.penulis, buku.kategori, buku.tipe, buku.stok), commit=True)

    def hapus_buku(self, id_buku):
        self._jalankan("DELETE FROM buku WHERE id = ?", (id_buku,), commit=True)

    def update_stok(self, id_buku, stok):
        self._jalankan("UPDATE buku SET stok = ? WHERE id = ?", (stok, id_buku), commit=True)

    # ------------------------------------------------------------------ peminjaman
    def jumlah_pinjam_aktif(self, id_anggota):
        r = self._jalankan("SELECT COUNT(*) AS n FROM peminjaman WHERE id_anggota = ? AND status = 'dipinjam'",
                           (id_anggota,), ambil="satu")
        return r["n"]

    def tambah_peminjaman(self, id_anggota, id_buku, tgl_pinjam, tgl_jatuh_tempo):
        return self._jalankan(
            "INSERT INTO peminjaman (id_anggota, id_buku, tgl_pinjam, tgl_jatuh_tempo, status) "
            "VALUES (?,?,?,?, 'dipinjam')",
            (id_anggota, id_buku, _iso(tgl_pinjam), _iso(tgl_jatuh_tempo)), commit=True)

    def ambil_peminjaman(self, id_pinjam):
        return self._norm(self._jalankan("SELECT * FROM peminjaman WHERE id = ?", (id_pinjam,), ambil="satu"))

    def tutup_peminjaman(self, id_pinjam, tgl_kembali):
        self._jalankan("UPDATE peminjaman SET tgl_kembali = ?, status = 'dikembalikan' WHERE id = ?",
                       (_iso(tgl_kembali), id_pinjam), commit=True)

    _SELECT_PINJAM = (
        "SELECT p.id, u.nama AS anggota, b.judul, p.tgl_pinjam, p.tgl_jatuh_tempo, p.tgl_kembali, p.status "
        "FROM peminjaman p JOIN pengguna u ON u.id = p.id_anggota JOIN buku b ON b.id = p.id_buku ")

    def pinjaman_aktif(self):
        rows = self._jalankan(self._SELECT_PINJAM + "WHERE p.status = 'dipinjam' ORDER BY p.tgl_jatuh_tempo",
                              ambil="semua")
        return [self._norm(r) for r in rows]

    def pinjaman_aktif_by_kode(self, kode):
        rows = self._jalankan(
            self._SELECT_PINJAM + "WHERE p.status = 'dipinjam' AND b.kode = ? ORDER BY p.tgl_jatuh_tempo",
            (kode,), ambil="semua")
        return [self._norm(r) for r in rows]

    def riwayat(self, limit=50, id_anggota=None):
        sql, params = self._SELECT_PINJAM, []
        if id_anggota:
            sql += "WHERE p.id_anggota = ? "
            params.append(id_anggota)
        params.append(limit)
        rows = self._jalankan(sql + "ORDER BY p.id DESC LIMIT ?", tuple(params), ambil="semua")
        return [self._norm(r) for r in rows]

    # ------------------------------------------------------------------ denda & pembayaran
    def tambah_denda(self, id_pinjam, jumlah):
        return self._jalankan("INSERT INTO denda (id_peminjaman, jumlah, status) VALUES (?,?, 'belum')",
                              (id_pinjam, jumlah), commit=True)

    def ambil_denda(self, id_denda):
        return self._jalankan("SELECT * FROM denda WHERE id = ?", (id_denda,), ambil="satu")

    def lunasi_denda(self, id_denda, metode, jumlah, referensi):
        self._jalankan("INSERT INTO pembayaran (id_denda, metode, jumlah, referensi) VALUES (?,?,?,?)",
                       (id_denda, metode, jumlah, referensi), commit=True)
        self._jalankan("UPDATE denda SET status = 'lunas' WHERE id = ?", (id_denda,), commit=True)

    # ------------------------------------------------------------------ statistik
    def statistik(self):
        def hitung(sql, params=()):
            return self._jalankan(sql, params, ambil="satu")["n"]
        return {
            "total_buku": hitung("SELECT COUNT(*) AS n FROM buku"),
            "anggota": hitung("SELECT COUNT(*) AS n FROM pengguna WHERE peran = 'anggota'"),
            "dipinjam": hitung("SELECT COUNT(*) AS n FROM peminjaman WHERE status = 'dipinjam'"),
            "terlambat": hitung("SELECT COUNT(*) AS n FROM peminjaman WHERE status = 'dipinjam' "
                                "AND tgl_jatuh_tempo < ?", (_iso(date.today()),)),
            "stok_menipis": hitung("SELECT COUNT(*) AS n FROM buku WHERE tipe = 'fisik' AND stok <= 1"),
        }

    def buku_terpopuler(self, limit=5):
        return self._jalankan(
            "SELECT b.judul, COUNT(*) AS n FROM peminjaman p JOIN buku b ON b.id = p.id_buku "
            "GROUP BY b.id, b.judul ORDER BY n DESC, b.judul LIMIT ?", (limit,), ambil="semua")

    def semua_tgl_pinjam(self):
        rows = self._jalankan("SELECT tgl_pinjam FROM peminjaman", ambil="semua")
        return [_tgl(r["tgl_pinjam"]) for r in rows]

    def total_denda_per_status(self):
        rows = self._jalankan("SELECT status, SUM(jumlah) AS total FROM denda GROUP BY status", ambil="semua")
        return {r["status"]: int(r["total"] or 0) for r in rows}


class MySQLRepository(Repository):
    placeholder = "%s"

    def _connect(self):
        import mysql.connector
        return mysql.connector.connect(**config.MYSQL)


class SQLiteRepository(Repository):
    """Mode demo tanpa instalasi MySQL: membuat file sipusta_demo.db + data contoh otomatis."""
    placeholder = "?"

    _SKEMA = """
    CREATE TABLE IF NOT EXISTS pengguna (id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL, nama TEXT NOT NULL, peran TEXT NOT NULL, xp INTEGER NOT NULL DEFAULT 0);
    CREATE TABLE IF NOT EXISTS buku (id INTEGER PRIMARY KEY AUTOINCREMENT, kode TEXT UNIQUE NOT NULL,
        judul TEXT NOT NULL, penulis TEXT NOT NULL, kategori TEXT NOT NULL, tipe TEXT NOT NULL DEFAULT 'fisik',
        stok INTEGER NOT NULL DEFAULT 0);
    CREATE TABLE IF NOT EXISTS peminjaman (id INTEGER PRIMARY KEY AUTOINCREMENT, id_anggota INTEGER NOT NULL,
        id_buku INTEGER NOT NULL, tgl_pinjam TEXT NOT NULL, tgl_jatuh_tempo TEXT NOT NULL, tgl_kembali TEXT,
        status TEXT NOT NULL DEFAULT 'dipinjam');
    CREATE TABLE IF NOT EXISTS denda (id INTEGER PRIMARY KEY AUTOINCREMENT, id_peminjaman INTEGER NOT NULL,
        jumlah INTEGER NOT NULL, status TEXT NOT NULL DEFAULT 'belum');
    CREATE TABLE IF NOT EXISTS pembayaran (id INTEGER PRIMARY KEY AUTOINCREMENT, id_denda INTEGER NOT NULL,
        metode TEXT NOT NULL, jumlah INTEGER NOT NULL, referensi TEXT NOT NULL,
        waktu TEXT DEFAULT CURRENT_TIMESTAMP);
    """

    def __init__(self, file=None):
        self._file = file or config.SQLITE_FILE
        super().__init__()
        self._seed_bila_kosong()

    def _connect(self):
        conn = sqlite3.connect(self._file)
        conn.executescript(self._SKEMA)
        return conn

    def _seed_bila_kosong(self):
        if self._jalankan("SELECT COUNT(*) AS n FROM pengguna", ambil="satu")["n"]:
            return
        h = Pengguna.hash_password
        for u, p, n, peran, xp in [("admin", "admin123", "Admin Perpustakaan", "admin", 0),
                                   ("budi", "budi123", "Budi S.", "anggota", 40),
                                   ("sari", "sari123", "Sari A.", "anggota", 120),
                                   ("wira", "wira123", "Wira Pratama", "anggota", 20),
                                   ("dika", "dika123", "Dika R.", "anggota", 0)]:
            self._jalankan("INSERT INTO pengguna (username, password_hash, nama, peran, xp) VALUES (?,?,?,?,?)",
                           (u, h(p), n, peran, xp), commit=True)
        for b in [("BK-001", "Pemrograman Python", "Andi Pratama", "Pemrograman", "fisik", 5),
                  ("BK-002", "Basis Data MySQL", "Rina Wulandari", "Basis Data", "fisik", 4),
                  ("BK-003", "Konsep OOP", "Dewi Lestari", "Pemrograman", "fisik", 0),
                  ("BK-004", "Algoritma Dasar", "Hadi Santoso", "Algoritma", "fisik", 3),
                  ("BK-005", "Keamanan Siber untuk Pemula", "Maya Putri", "Keamanan", "ebook", 0),
                  ("BK-006", "Desain UI Modern", "Fajar Nugroho", "Desain", "fisik", 2)]:
            self._jalankan("INSERT INTO buku (kode, judul, penulis, kategori, tipe, stok) VALUES (?,?,?,?,?,?)",
                           b, commit=True)
        # pinjaman sengaja telat 3 hari -> bisa langsung mencoba denda + QRIS
        hari_ini = date.today()
        self.tambah_peminjaman(2, 3, hari_ini - timedelta(days=10), hari_ini - timedelta(days=3))


def buat_repository():
    return MySQLRepository() if config.MODE_DB == "mysql" else SQLiteRepository()
