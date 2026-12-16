-- SIPUSTA - skema MySQL. Jalankan: mysql -u root -p < schema.sql
CREATE DATABASE IF NOT EXISTS sipusta CHARACTER SET utf8mb4;
USE sipusta;

CREATE TABLE IF NOT EXISTS pengguna (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    username      VARCHAR(50)  NOT NULL UNIQUE,
    password_hash CHAR(64)     NOT NULL,           -- SHA-256 hex
    nama          VARCHAR(100) NOT NULL,
    peran         ENUM('admin','anggota') NOT NULL,
    xp            INT NOT NULL DEFAULT 0           -- poin level "Kutu Buku"
);

CREATE TABLE IF NOT EXISTS buku (
    id        INT AUTO_INCREMENT PRIMARY KEY,
    kode      VARCHAR(20)  NOT NULL UNIQUE,
    judul     VARCHAR(150) NOT NULL,
    penulis   VARCHAR(100) NOT NULL,
    kategori  VARCHAR(50)  NOT NULL,
    tipe      ENUM('fisik','ebook') NOT NULL DEFAULT 'fisik',
    stok      INT NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS peminjaman (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    id_anggota      INT NOT NULL,
    id_buku         INT NOT NULL,
    tgl_pinjam      DATE NOT NULL,
    tgl_jatuh_tempo DATE NOT NULL,
    tgl_kembali     DATE NULL,
    status          ENUM('dipinjam','dikembalikan') NOT NULL DEFAULT 'dipinjam',
    FOREIGN KEY (id_anggota) REFERENCES pengguna(id),
    FOREIGN KEY (id_buku)    REFERENCES buku(id)
);

CREATE TABLE IF NOT EXISTS denda (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    id_peminjaman INT NOT NULL,
    jumlah        INT NOT NULL,
    status        ENUM('belum','lunas') NOT NULL DEFAULT 'belum',
    FOREIGN KEY (id_peminjaman) REFERENCES peminjaman(id)
);

CREATE TABLE IF NOT EXISTS pembayaran (
    id         INT AUTO_INCREMENT PRIMARY KEY,
    id_denda   INT NOT NULL,
    metode     ENUM('qris','tunai') NOT NULL,
    jumlah     INT NOT NULL,
    referensi  VARCHAR(40) NOT NULL,
    waktu      TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (id_denda) REFERENCES denda(id)
);


-- ===== DATA CONTOH (password: admin123, budi123, sari123, dika123) =====
INSERT INTO pengguna (username, password_hash, nama, peran, xp) VALUES
 ('admin','240be518fabd2724ddb6f04eeb1da5967448d7e831c08c8fa822809f74c720a9','Admin Perpustakaan','admin',0),
 ('budi','e8979d2eb704c94fa2fa5044edba1c29232526eec3965ffc64308b6783f2de12','Budi S.','anggota',40),
 ('sari','ec0dbbe4afd86f8e1c3e9810f5ebd7a1c23c3a286dc9b3ca4d9e0389a244b290','Sari A.','anggota',120),
 ('dika','dfa2ff914d8a9586450aa638ba5999b14a0aa95d625207ac1c31678b5e5ac623','Dika R.','anggota',0);

INSERT INTO buku (kode, judul, penulis, kategori, tipe, stok) VALUES
 ('BK-001','Pemrograman Python','Andi Pratama','Pemrograman','fisik',5),
 ('BK-002','Basis Data MySQL','Rina Wulandari','Basis Data','fisik',4),
 ('BK-003','Konsep OOP','Dewi Lestari','Pemrograman','fisik',1),
 ('BK-004','Algoritma Dasar','Hadi Santoso','Algoritma','fisik',3),
 ('BK-005','Keamanan Siber untuk Pemula','Maya Putri','Keamanan','ebook',0),
 ('BK-006','Desain UI Modern','Fajar Nugroho','Desain','fisik',2);

-- Satu pinjaman sengaja telat 3 hari supaya fitur denda + QRIS bisa langsung dicoba
INSERT INTO peminjaman (id_anggota, id_buku, tgl_pinjam, tgl_jatuh_tempo, status)
VALUES (2, 3, DATE_SUB(CURDATE(), INTERVAL 10 DAY), DATE_SUB(CURDATE(), INTERVAL 3 DAY), 'dipinjam');
UPDATE buku SET stok = 0 WHERE kode = 'BK-003';
