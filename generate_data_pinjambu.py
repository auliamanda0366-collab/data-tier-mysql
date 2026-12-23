"""
Generator data dummy untuk database pinjambu (MySQL 8.4).
Menghasilkan data yang sesuai dengan skema ternormalisasi:
- kategori (11 referensi)
- penerbit (8 referensi)
- anggota (default 50.000)
- petugas (default 50, termasuk PTG001 Dewi Anjani)
- buku (default 10.000, stok_tersedia sinkron dengan pinjaman aktif)
- peminjaman (default 500.000)
- detail_peminjaman (default 500.000)
- pengembalian & detail_pengembalian (untuk transaksi yang sudah dikembalikan)

Instalasi:
    pip install Faker

Jalankan:
    python generate_data_pinjambu.py

Output default:
    perpustakaan_data_500k.sql
"""

import argparse
import os
import random
import tempfile
from datetime import date, timedelta
from faker import Faker

fake = Faker("id_ID")
Faker.seed(2026)
random.seed(2026)

# Jumlah data default
DEFAULT_NUM_ANGGOTA = 50_000
DEFAULT_NUM_BUKU = 10_000
DEFAULT_NUM_PETUGAS = 50
DEFAULT_NUM_TRANSAKSI = 500_000

DEFAULT_OUTPUT_FILE = "perpustakaan_data_500k.sql"
BATCH_SIZE = 1_000

DENDA_PER_HARI = 1000
LAMA_PINJAM_HARI = 7
TANGGAL_ACUAN = date(2026, 12, 21)

PROGRAM_STUDI = [
    "Teknik Informatika",
    "Rekayasa Perangkat Lunak",
    "Teknik Mesin",
    "Teknik Pendingin dan Tata Udara",
    "Teknik Elektronika",
    "Perancangan Manufaktur",
    "Teknik Komputer",
    "Sistem Informasi",
]

KATEGORI_BUKU = [
    "Teknologi Informasi",
    "Pemrograman",
    "Basis Data",
    "Jaringan Komputer",
    "Matematika",
    "Bahasa",
    "Manajemen",
    "Teknik",
    "Sains",
    "Novel",
    "Pendidikan",
]

PENULIS = [
    "Budi Santoso", "Siti Rahmawati", "Andi Wijaya",
    "Dewi Anggraini", "Rina Kurniawati", "Agus Setiawan",
    "Rudi Hartono", "Maya Putri", "Dian Pratama",
    "Ahmad Fauzi", "Nina Marlina", "Eko Saputra",
]

PENERBIT = [
    "Penerbit Informatika", "Andi Publisher", "Erlangga",
    "Gramedia", "Deepublish", "Media Komputindo",
    "Pustaka Ilmu", "Cipta Media",
]

KONDISI_BUKU = ("Baik", "Rusak", "Hilang")
KONDISI_WEIGHTS = (0.98, 0.015, 0.005)


class RawSQL:
    """Penanda literal SQL mentah (mis. variabel MySQL @kat_1) tanpa tanda kutip."""

    def __init__(self, expr: str):
        self.expr = expr


def sql_value(value):
    """Mengubah nilai Python menjadi literal SQL yang aman."""
    if value is None:
        return "NULL"
    if isinstance(value, RawSQL):
        return value.expr
    if isinstance(value, (int, float)):
        return str(value)
    return "'" + str(value).replace("\\", "\\\\").replace("'", "''") + "'"


def write_insert(file, table, columns, rows, ignore=False):
    """Menulis INSERT multi-row agar file ringkas dan import cepat."""
    if not rows:
        return

    kw = "INSERT IGNORE INTO" if ignore else "INSERT INTO"
    column_sql = ", ".join(f"`{col}`" for col in columns)
    file.write(f"{kw} `{table}` ({column_sql}) VALUES\n")
    values = ["(" + ", ".join(sql_value(v) for v in row) + ")" for row in rows]
    file.write(",\n".join(values) + ";\n\n")


def write_referensi(file):
    """Menulis data referensi kategori & penerbit serta variabel ID MySQL."""
    file.write("-- Referensi kategori\n")
    file.write("INSERT IGNORE INTO `kategori` (`nama_kategori`) VALUES\n")
    file.write(",\n".join(f"({sql_value(k)})" for k in KATEGORI_BUKU) + ";\n\n")

    file.write("-- Referensi penerbit\n")
    selects = [f"SELECT {sql_value(PENERBIT[0])} AS nama_penerbit"]
    for p in PENERBIT[1:]:
        selects.append(f"UNION ALL SELECT {sql_value(p)}")
    file.write(
        "INSERT INTO `penerbit` (`nama_penerbit`)\n"
        "SELECT v.nama_penerbit\n"
        "FROM (\n    " + "\n    ".join(selects) + "\n) v\n"
        "WHERE NOT EXISTS (\n"
        "    SELECT 1 FROM `penerbit` p WHERE p.nama_penerbit = v.nama_penerbit\n"
        ");\n\n"
    )

    file.write("-- Variabel ID referensi agar aman meskipun ID berbeda\n")
    for idx, k in enumerate(KATEGORI_BUKU, start=1):
        file.write(
            f"SET @kat_{idx} = (SELECT id_kategori FROM `kategori` "
            f"WHERE nama_kategori = {sql_value(k)} LIMIT 1);\n"
        )
    file.write("\n")
    for idx, p in enumerate(PENERBIT, start=1):
        file.write(
            f"SET @pen_{idx} = (SELECT id_penerbit FROM `penerbit` "
            f"WHERE nama_penerbit = {sql_value(p)} LIMIT 1);\n"
        )
    file.write("\n")


def generate_anggota(file, num_anggota):
    print(f"Membuat {num_anggota:,} data anggota...")
    cols = [
        "id_anggota", "nim", "nama", "email",
        "program_studi", "no_telepon", "status",
    ]
    batch = []
    for i in range(1, num_anggota + 1):
        nim = f"2024{i:06d}"
        nama = fake.name()[:120]
        email = f"anggota{i}@example.com"
        prodi = random.choice(PROGRAM_STUDI)
        telepon = fake.phone_number()[:20]
        status = "Aktif" if random.random() < 0.90 else "Nonaktif"

        batch.append((i, nim, nama, email, prodi, telepon, status))
        if len(batch) >= BATCH_SIZE:
            write_insert(file, "anggota", cols, batch)
            batch.clear()

    write_insert(file, "anggota", cols, batch)


def generate_petugas(file, num_petugas):
    print(f"Membuat {num_petugas:,} data petugas...")
    cols = ["id_petugas", "kode_petugas", "nama", "email", "no_telepon"]

    # Pertahankan petugas id=1 (sesuai dump pinjambu terbaru) dengan INSERT IGNORE
    write_insert(
        file,
        "petugas",
        cols,
        [(1, "PTG001", "Dewi Anjani", "Rinnnoo1010@gmail.com", None)],
        ignore=True,
    )

    rows = []
    for i in range(2, num_petugas + 1):
        rows.append((
            i,
            f"PTG{i:04d}",
            fake.name()[:120],
            f"petugas{i}@example.com",
            fake.phone_number()[:20],
        ))

    write_insert(file, "petugas", cols, rows)


def prepare_buku_meta(num_buku):
    """Menyiapkan metadata buku agar stok_tersedia dapat disinkronkan."""
    print(f"Menyiapkan {num_buku:,} metadata buku...")
    meta = []
    for i in range(1, num_buku + 1):
        kat_idx = random.randint(1, len(KATEGORI_BUKU))
        pen_idx = random.randint(1, len(PENERBIT))
        kat_nama = KATEGORI_BUKU[kat_idx - 1]
        kode = f"BK{i:07d}"
        isbn = f"978{i:010d}"
        judul = f"{kat_nama}: {fake.catch_phrase()}"[:200]
        penulis = random.choice(PENULIS)
        tahun = random.randint(2000, 2026)
        stok_awal = random.randint(5, 25)
        lokasi_rak = f"Rak {chr(65 + ((kat_idx - 1) % 6))}-{random.randint(1, 5):02d}"
        deskripsi = f"Buku referensi {kat_nama} untuk mahasiswa Politeknik Negeri Indramayu."
        meta.append((
            i, kode, isbn, judul, penulis, pen_idx, kat_idx,
            tahun, stok_awal, lokasi_rak, deskripsi,
        ))
    return meta


def write_buku(file, meta, active_loans):
    print(f"Menulis {len(meta):,} data buku...")
    cols = [
        "id_buku", "kode_buku", "isbn", "judul", "penulis",
        "id_penerbit", "id_kategori", "tahun_terbit",
        "stok", "stok_tersedia", "lokasi_rak", "deskripsi",
    ]
    batch = []
    for (
        id_buku, kode, isbn, judul, penulis, pen_idx, kat_idx,
        tahun, stok_awal, lokasi_rak, deskripsi,
    ) in meta:
        dipinjam = active_loans[id_buku]
        stok = max(stok_awal, dipinjam + random.randint(0, 5))
        stok_tersedia = stok - dipinjam
        batch.append((
            id_buku, kode, isbn, judul, penulis,
            RawSQL(f"@pen_{pen_idx}"), RawSQL(f"@kat_{kat_idx}"), tahun,
            stok, stok_tersedia, lokasi_rak, deskripsi,
        ))
        if len(batch) >= BATCH_SIZE:
            write_insert(file, "buku", cols, batch)
            batch.clear()

    write_insert(file, "buku", cols, batch)


def generate_transaksi_to_temp(
    temp_path, num_anggota, num_buku, num_petugas, num_transaksi
):
    print(f"Membuat {num_transaksi:,} data transaksi beserta detail & pengembalian...")
    active_loans = [0] * (num_buku + 1)

    start_date = date(2022, 1, 1)
    end_date = TANGGAL_ACUAN
    total_days = (end_date - start_date).days

    peminjaman_cols = [
        "id_peminjaman", "kode_transaksi", "id_anggota", "id_petugas",
        "tanggal_pinjam", "tanggal_jatuh_tempo", "status", "keterangan",
    ]
    detail_pinjam_cols = ["id_detail", "id_peminjaman", "id_buku", "jumlah"]
    pengembalian_cols = [
        "id_pengembalian", "kode_pengembalian", "id_peminjaman",
        "id_petugas", "tanggal_pengembalian", "total_denda", "keterangan",
    ]
    detail_kembali_cols = [
        "id_detail_pengembalian", "id_pengembalian", "id_detail",
        "jumlah_dikembalikan", "kondisi_buku", "denda", "keterangan",
    ]

    batch_pinjam = []
    batch_detail_pinjam = []
    batch_kembali = []
    batch_detail_kembali = []

    pengembalian_id = 0
    total_aktif = 0

    with open(temp_path, "w", encoding="utf-8") as tf:
        for i in range(1, num_transaksi + 1):
            id_anggota = random.randint(1, num_anggota)
            id_buku = random.randint(1, num_buku)
            id_petugas_pinjam = random.randint(1, num_petugas)

            tanggal_pinjam = start_date + timedelta(days=random.randint(0, total_days))
            tanggal_tempo = tanggal_pinjam + timedelta(days=LAMA_PINJAM_HARI)
            hari_sejak_pinjam = (TANGGAL_ACUAN - tanggal_pinjam).days

            # Transaksi lama mayoritas sudah dikembalikan; transaksi baru banyak yg masih dipinjam
            prob_kembali = 0.30 if hari_sejak_pinjam <= 14 else 0.97
            sudah_kembali = hari_sejak_pinjam > 0 and random.random() < prob_kembali

            if sudah_kembali:
                max_durasi = min(14, hari_sejak_pinjam)
                tanggal_kembali = tanggal_pinjam + timedelta(days=random.randint(1, max_durasi))
                hari_terlambat = max(0, (tanggal_kembali - tanggal_tempo).days)
                status = "Terlambat" if hari_terlambat > 0 else "Dikembalikan"
                denda_val = hari_terlambat * DENDA_PER_HARI
                kondisi = random.choices(KONDISI_BUKU, weights=KONDISI_WEIGHTS, k=1)[0]
                ket_pinjam = None
                ket_kembali = (
                    f"Terlambat {hari_terlambat} hari" if hari_terlambat > 0 else None
                )

                pengembalian_id += 1
                id_petugas_kembali = random.randint(1, num_petugas)
                denda_sql = RawSQL(f"{denda_val:.2f}")

                batch_kembali.append((
                    pengembalian_id,
                    f"KMB{pengembalian_id:09d}",
                    i,
                    id_petugas_kembali,
                    tanggal_kembali.isoformat(),
                    denda_sql,
                    ket_kembali,
                ))
                batch_detail_kembali.append((
                    pengembalian_id,
                    pengembalian_id,
                    i,
                    1,
                    kondisi,
                    denda_sql,
                    None if kondisi == "Baik" else f"Buku dikembalikan dalam kondisi {kondisi.lower()}",
                ))
            else:
                active_loans[id_buku] += 1
                total_aktif += 1
                status = "Terlambat" if tanggal_tempo < TANGGAL_ACUAN else "Dipinjam"
                ket_pinjam = None

            batch_pinjam.append((
                i,
                f"TRX{i:09d}",
                id_anggota,
                id_petugas_pinjam,
                tanggal_pinjam.isoformat(),
                tanggal_tempo.isoformat(),
                status,
                ket_pinjam,
            ))
            batch_detail_pinjam.append((i, i, id_buku, 1))

            if len(batch_pinjam) >= BATCH_SIZE:
                write_insert(tf, "peminjaman", peminjaman_cols, batch_pinjam)
                write_insert(tf, "detail_peminjaman", detail_pinjam_cols, batch_detail_pinjam)
                batch_pinjam.clear()
                batch_detail_pinjam.clear()

            if len(batch_kembali) >= BATCH_SIZE:
                write_insert(tf, "pengembalian", pengembalian_cols, batch_kembali)
                write_insert(tf, "detail_pengembalian", detail_kembali_cols, batch_detail_kembali)
                batch_kembali.clear()
                batch_detail_kembali.clear()

            if num_transaksi >= 50_000 and i % 50_000 == 0:
                print(f"  {i:,}/{num_transaksi:,} transaksi selesai")

        write_insert(tf, "peminjaman", peminjaman_cols, batch_pinjam)
        write_insert(tf, "detail_peminjaman", detail_pinjam_cols, batch_detail_pinjam)
        write_insert(tf, "pengembalian", pengembalian_cols, batch_kembali)
        write_insert(tf, "detail_pengembalian", detail_kembali_cols, batch_detail_kembali)

    return active_loans, pengembalian_id, total_aktif


def parse_args():
    parser = argparse.ArgumentParser(
        description="Generator data dummy untuk database pinjambu."
    )
    parser.add_argument("--anggota", type=int, default=DEFAULT_NUM_ANGGOTA)
    parser.add_argument("--buku", type=int, default=DEFAULT_NUM_BUKU)
    parser.add_argument("--petugas", type=int, default=DEFAULT_NUM_PETUGAS)
    parser.add_argument("--transaksi", type=int, default=DEFAULT_NUM_TRANSAKSI)
    parser.add_argument("--output", default=DEFAULT_OUTPUT_FILE)
    return parser.parse_args()


def main():
    args = parse_args()
    if args.petugas < 1:
        raise ValueError("Jumlah petugas minimal 1.")

    meta_buku = prepare_buku_meta(args.buku)

    fd, temp_path = tempfile.mkstemp(prefix="pinjambu_trx_", suffix=".sql")
    os.close(fd)

    try:
        active_loans, total_kembali, total_aktif = generate_transaksi_to_temp(
            temp_path, args.anggota, args.buku, args.petugas, args.transaksi
        )

        with open(args.output, "w", encoding="utf-8") as f:
            f.write("-- Data dummy perpustakaan Politeknik Negeri Indramayu\n")
            f.write("-- Disesuaikan dengan skema database pinjambu (MySQL 8.4)\n")
            f.write("-- Jalankan setelah pinjambu.sql pada tabel master/transaksi kosong.\n\n")
            f.write("USE pinjambu;\n")
            f.write("SET FOREIGN_KEY_CHECKS = 0;\n")
            f.write("SET AUTOCOMMIT = 0;\n\n")

            write_referensi(f)
            generate_anggota(f, args.anggota)
            generate_petugas(f, args.petugas)
            write_buku(f, meta_buku, active_loans)

            print("Menggabungkan data transaksi ke file output...")
            with open(temp_path, "r", encoding="utf-8") as tf:
                while True:
                    chunk = tf.read(1024 * 1024)
                    if not chunk:
                        break
                    f.write(chunk)

            f.write("COMMIT;\n")
            f.write("SET FOREIGN_KEY_CHECKS = 1;\n")
            f.write("SET AUTOCOMMIT = 1;\n")
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)

    print("\nSelesai!")
    print(f"File SQL berhasil dibuat: {args.output}")
    print(
        f"Total data: {len(KATEGORI_BUKU)} kategori + {len(PENERBIT)} penerbit + "
        f"{args.anggota:,} anggota + {args.petugas:,} petugas + "
        f"{args.buku:,} buku + {args.transaksi:,} peminjaman "
        f"({total_kembali:,} pengembalian, {total_aktif:,} masih aktif)."
    )


if __name__ == "__main__":
    main()
