from datetime import date, timedelta
from database.repository import SQLiteRepository
from models.pengguna import Anggota
from models.transaksi import Peminjaman

repo = SQLiteRepository()
buku = repo.ambil_buku(1)
hari_ini = date.today()

for xp in (0, 60, 200):
    a = Anggota(0, "x", "Tes", xp)
    p = Peminjaman(0, 0, buku, hari_ini - timedelta(days=10), hari_ini - timedelta(days=5), hari_ini)
    print(f"{a.level:20} normal={p.hitung_denda():>6}  setelah level={p.hitung_denda(level=a.kebijakan):>6}")