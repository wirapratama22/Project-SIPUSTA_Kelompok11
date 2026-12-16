# SIPUSTA - Sistem Informasi Perpustakaan (UAS PBO, Kelompok 11)

Aplikasi desktop Python (CustomTkinter) + MySQL dengan maskot **Kubu si Kutu Buku**, level/XP anggota,
dan pembayaran denda via **QRIS (simulasi)**.

## 1. Menjalankan

```bash
python -m venv .venv
.venv\Scripts\activate            # Windows   (Mac/Linux: source .venv/bin/activate)
pip install -r requirements.txt
python main.py                    # mode demo (SQLite, tanpa instalasi database)
```

Akun demo: `admin / admin123` (pustakawan) dan `budi / budi123`, `sari / sari123`, `dika / dika123` (anggota).
Data contoh sengaja memuat satu pinjaman **telat 3 hari**: login admin -> Transaksi -> Pengembalian -> pilih
baris merah -> "Kembalikan Terpilih" -> jendela QRIS muncul.

### Memakai MySQL (sesuai proposal)
```bash
mysql -u root -p < schema.sql
set SIPUSTA_DB=mysql              # Mac/Linux: export SIPUSTA_DB=mysql
set SIPUSTA_MYSQL_PASS=password_anda
python main.py
```
Bagian MySQL belum diuji pada mesin pembuat kode ini (tidak ada server MySQL); logika yang sama sudah diuji
di mode SQLite. Bila ada error koneksi/query MySQL, perbaiki di `database/repository.py` (kelas `MySQLRepository`).

## 2. Arsitektur tiga lapisan (sesuai slide 4)

| Lapisan | Folder | Isi |
|---|---|---|
| Tampilan (Tkinter) | `ui/` | login, dashboard, data buku, transaksi, riwayat, dialog QRIS |
| Logika (Python OOP) | `models/`, `services/` | kelas domain + aturan peminjaman, denda, XP, QRIS |
| Database | `database/`, `schema.sql` | `Repository` (query SQL), `MySQLRepository`, `SQLiteRepository` |

Aturan emas: **UI tidak boleh berisi SQL; model tidak boleh mengimpor UI.** UI -> Service -> Repository.

## 3. Pemetaan konsep OOP (bahan laporan & presentasi)

| Konsep | Di mana |
|---|---|
| Encapsulation | `Buku.__stok` (private + setter validasi), `Anggota.__xp`, `PembayaranQRIS.__terverifikasi`, atribut `_protected` di `Pengguna` |
| Inheritance | `Pengguna -> Admin/Anggota`, `Buku -> BukuFisik/EBook`, `Pembayaran -> Tunai/QRIS`, `Maskot -> 5 ekspresi Kubu`, `Repository -> MySQL/SQLite`, `BaseView -> 4 halaman` |
| Polymorphism (overriding) | `tampilkan_info()`, `menu()`, `hitung_denda()`, `proses()`, `_wajah()`, `_connect()`, `muat_ulang()` |
| Overloading | Python tidak punya overloading asli; dipakai parameter default: `cari_buku(kata_kunci, kategori=None)`. Jelaskan ini di laporan. |
| Abstraksi | `Buku`, `Pembayaran`, `Maskot`, `BaseView` adalah kelas abstrak (ABC) |
| Template method | `Maskot.gambar()` menggambar tubuh, subclass mengisi `_wajah()` |
| Factory | `buat_pengguna()`, `buat_buku()`, `reaksi()` |
| Struktur data | `list`, `dict` (peta label -> id), tuple; tambahan untuk dikerjakan: antrean reservasi (`collections.deque`) |

Class diagram ada di `docs/` (PNG/SVG untuk laporan, `.mmd` = sumber Mermaid yang bisa diedit di mermaid.live).

## 4. Urutan pengerjaan

**Minggu 1 - Fondasi (sudah ada di kode awal, tinggal dipahami & dijalankan)**
1. Semua anggota menjalankan `python main.py`, coba semua menu, baca kode per folder.
2. Buat repositori Git, commit awal, lalu kerja per cabang (`git checkout -b fitur-anggota`).
3. Pasang MySQL, jalankan `schema.sql`, coba `SIPUSTA_DB=mysql`.

**Minggu 2 - Melengkapi fitur dasar (tugas kelompok, belum ada di kode awal)**
- [ ] CRUD **Data Anggota** (halaman `ui/anggota_view.py` + method di service/repository; tambahkan ke `HALAMAN` di `ui/main_view.py` dan `Admin.menu()`).
- [ ] **Ubah** data buku (saat ini baru tambah & hapus).
- [ ] Registrasi anggota + ganti password.
- [ ] Validasi tambahan & pesan error yang ramah.

**Minggu 3 - Fitur unggulan**
- [ ] **Badge** ("Tepat Waktu 5x", dst) + tabel `badge`; tampilkan di dashboard anggota.
- [ ] **Leaderboard** pembaca teraktif (urut XP).
- [ ] **Grafik** statistik (matplotlib) di dashboard.
- [ ] **QR kartu anggota**: scan untuk memilih anggota saat meminjam (pakai `LayananQRIS.scan_kamera`).
- [ ] **Struk PDF** pembayaran denda / ekspor riwayat CSV.
- [ ] Ganti gambar Kubu dengan ilustrasi sendiri (folder `assets/`) bila sempat.

**Minggu 4 - Pemolesan & dokumentasi**
- [ ] Uji semua alur, hapus bug, rapikan komentar.
- [ ] Perbarui class diagram agar sama persis dengan kode final.
- [ ] Laporan PDF: konsep OOP, class diagram, alur aplikasi, fitur & cara pakai, screenshot, tantangan.
- [ ] Siapkan slide presentasi (ganti kalimat penutup yang tidak formal) dan latihan demo.

### Saran pembagian
| Anggota | Fokus |
|---|---|
| Orang 1 | Database & model: MySQL, anggota, ubah buku, badge, leaderboard |
| Orang 2 | UI & Kubu: halaman anggota, grafik, polesan tampilan, ilustrasi maskot |
| Orang 3 | QRIS, struk PDF, QR kartu anggota, laporan & class diagram |

Semua anggota tetap harus paham seluruh kode: dosen bisa bertanya ke siapa saja. Saling review sebelum merge.

## 5. Aturan commit (rubrik meminta commit log yang jelas)
`fitur: halaman data anggota`, `perbaiki: stok negatif saat pinjam`, `dokumen: class diagram v2`, dst.
Satu perubahan = satu commit; hindari commit "update" atau "fix" saja.

## 6. Catatan QRIS
Payload QR dibuat berformat QRIS/EMV (TLV + CRC16) tetapi **simulasi**: tidak terhubung ke bank, tidak ada uang
berpindah. Untuk produksi, ganti `PembayaranQRIS` dengan integrasi payment gateway (mis. Midtrans/Xendit).
Sampaikan hal ini jujur di laporan dan presentasi. Password disimpan sebagai hash SHA-256 tanpa salt (cukup
untuk tugas; produksi sebaiknya bcrypt/argon2).

## 7. Menguji logika tanpa GUI
Seluruh logika ada di `services/` dan bisa dipanggil dari terminal:
```python
from database.repository import SQLiteRepository
from services.perpustakaan_service import PerpustakaanService
s = PerpustakaanService(SQLiteRepository("uji.db"))
print(s.statistik())
```

## Fitur Unggulan

SIPUSTA adalah sistem perpustakaan yang dibuat seperti game: anggota mengumpulkan XP,
naik level, dan levelnya memengaruhi aturan denda.

### 1. Keunikan Ide
- **Gamifikasi XP dan level**: Kutu Buku Pemula, Kutu Buku Sejati, Legenda Pustaka.
- **Denda yang dipengaruhi level**: level tinggi mendapat masa tenggang dan diskon denda.
- **Tebus denda dengan XP**: selain Tunai dan QRIS, denda bisa dilunasi dengan XP.
- **Maskot Kubu**: ekspresinya berubah sesuai kondisi (senang, cemas, marah, melompat, tidur).

### 2. Fitur Tambahan
- **Dashboard statistik**: grafik buku terpopuler, peminjaman per bulan, dan total denda.
- **Leaderboard XP**: peringkat anggota.
- **Ekspor laporan Excel**: 4 sheet (Ringkasan, Riwayat, Leaderboard, Statistik).
- **QR Code buku** dan **pembayaran QRIS** (simulasi).

### 3. Desain dan Interaksi Pengguna
- Antarmuka CustomTkinter dengan mode terang dan gelap.
- Palet warna konsisten di semua halaman.
- Umpan balik langsung lewat Kubu pada setiap transaksi.

### Penerapan Konsep PBO
| Konsep | Contoh di kode |
|---|---|
| Inheritance | `Pengguna` → `Admin`, `Anggota`; `Buku` → `BukuFisik`, `EBook` |
| Polymorphism | `LevelAnggota.hitung_denda()`, `Pembayaran.proses()`, `Maskot._wajah()` |
| Abstraction | `LevelAnggota`, `Pembayaran`, `Maskot` (kelas abstrak) |
| Encapsulation | atribut private `__xp`, akses lewat property |
| Layering | `models` / `services` / `database` / `ui` terpisah |

![Diagram Class SIPUSTA](docs/uml_class.png)