-- Database: Aplikasi Peminjaman dan Pengembalian Buku
-- Studi kasus: Perpustakaan Politeknik Negeri Indramayu

CREATE DATABASE IF NOT EXISTS realtime_db
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE realtime_db;

CREATE TABLE IF NOT EXISTS anggota (
    id_anggota BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    nim VARCHAR(20) NOT NULL UNIQUE,
    nama VARCHAR(120) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    program_studi VARCHAR(100) NOT NULL,
    no_telepon VARCHAR(20),
    alamat VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS buku (
    id_buku BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    kode_buku VARCHAR(25) NOT NULL UNIQUE,
    isbn VARCHAR(20) NOT NULL UNIQUE,
    judul VARCHAR(200) NOT NULL,
    penulis VARCHAR(120) NOT NULL,
    penerbit VARCHAR(120) NOT NULL,
    tahun_terbit YEAR NOT NULL,
    kategori VARCHAR(80) NOT NULL,
    stok INT UNSIGNED NOT NULL DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_buku_judul (judul),
    INDEX idx_buku_kategori (kategori)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS petugas (
    id_petugas BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    kode_petugas VARCHAR(20) NOT NULL UNIQUE,
    nama VARCHAR(120) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    no_telepon VARCHAR(20),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS peminjaman (
    id_peminjaman BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    kode_transaksi VARCHAR(30) NOT NULL UNIQUE,
    id_anggota BIGINT UNSIGNED NOT NULL,
    id_buku BIGINT UNSIGNED NOT NULL,
    id_petugas BIGINT UNSIGNED NOT NULL,
    tanggal_pinjam DATE NOT NULL,
    tanggal_jatuh_tempo DATE NOT NULL,
    tanggal_kembali DATE NULL,
    status ENUM('Dipinjam', 'Dikembalikan', 'Terlambat') NOT NULL DEFAULT 'Dipinjam',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_peminjaman_anggota
        FOREIGN KEY (id_anggota) REFERENCES anggota(id_anggota),
    CONSTRAINT fk_peminjaman_buku
        FOREIGN KEY (id_buku) REFERENCES buku(id_buku),
    CONSTRAINT fk_peminjaman_petugas
        FOREIGN KEY (id_petugas) REFERENCES petugas(id_petugas),
    INDEX idx_peminjaman_anggota (id_anggota),
    INDEX idx_peminjaman_buku (id_buku),
    INDEX idx_peminjaman_tanggal (tanggal_pinjam),
    INDEX idx_peminjaman_status (status)
) ENGINE=InnoDB;
