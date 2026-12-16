from database.repository import SQLiteRepository
from services.perpustakaan_service import PerpustakaanService, SipustaError

repo = SQLiteRepository("tes_alur.db")      # database terpisah, data asli aman
svc = PerpustakaanService(repo)

# Data seed: peminjaman id=1 milik Budi (id 2), telat 3 hari
print("Anggota sebelum:", repo.ambil_anggota(2).tampilkan_info())

hasil = svc.kembalikan(1)
print("Telat (hari)   :", hasil["hari_terlambat"])
print("Denda normal   :", hasil["denda_normal"])
print("Denda akhir    :", hasil["denda"])
print("Hemat          :", hasil["hemat"])
print("XP didapat     :", hasil["xp"])

if hasil["id_denda"]:
    print("Butuh XP untuk tebus:", svc.biaya_xp(hasil["denda"]))
    try:
        info = svc.tebus_denda_xp(hasil["id_denda"])
        print("Tebus XP berhasil:", info)
    except SipustaError as e:
        print("Tebus XP gagal  :", e)

print("Anggota sesudah:", repo.ambil_anggota(2).tampilkan_info())