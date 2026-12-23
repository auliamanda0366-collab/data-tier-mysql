-- Seed data referensi untuk database pinjambu
-- Aman dijalankan berulang kali (tidak menduplikasi data).

USE pinjambu;

-- Referensi Kategori (sesuai dropdown Tambah Buku, termasuk 'Bahasa')
INSERT IGNORE INTO kategori (nama_kategori) VALUES
('Teknologi Informasi'),
('Pemrograman'),
('Basis Data'),
('Jaringan Komputer'),
('Matematika'),
('Bahasa'),
('Manajemen'),
('Teknik'),
('Sains'),
('Novel'),
('Pendidikan');

-- Referensi Penerbit (sesuai dropdown Tambah Buku, termasuk 'Andi Publisher')
INSERT INTO penerbit (nama_penerbit)
SELECT v.nama_penerbit
FROM (
    SELECT 'Penerbit Informatika' AS nama_penerbit
    UNION ALL SELECT 'Andi Publisher'
    UNION ALL SELECT 'Erlangga'
    UNION ALL SELECT 'Gramedia'
    UNION ALL SELECT 'Deepublish'
    UNION ALL SELECT 'Media Komputindo'
    UNION ALL SELECT 'Pustaka Ilmu'
    UNION ALL SELECT 'Cipta Media'
) v
WHERE NOT EXISTS (
    SELECT 1 FROM penerbit p WHERE p.nama_penerbit = v.nama_penerbit
);

-- Default Pengaturan aplikasi
INSERT IGNORE INTO pengaturan (nama_pengaturan, nilai_pengaturan, deskripsi) VALUES
('nama_perpustakaan', 'Perpustakaan Politeknik Negeri Indramayu', 'Nama perpustakaan'),
('lama_peminjaman', '7', 'Lama maksimal peminjaman dalam hari'),
('denda_per_hari', '1000', 'Denda keterlambatan per hari');
