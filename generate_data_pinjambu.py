"""
Generator data dummy untuk database perpustakaan.
Menghasilkan 50.000 anggota, 10.000 buku, 50 petugas,
dan 500.000 transaksi peminjaman ke file SQL.

Instalasi:
    pip install Faker

Jalankan:
    python generate_data.py

Output:
    perpustakaan_data_500k.sql
"""

import random
from datetime import date, timedelta
from faker import Faker

fake = Faker("id_ID")
Faker.seed(2026)
random.seed(2026)

# Jumlah data
NUM_ANGGOTA = 50_000
NUM_BUKU = 10_000
NUM_PETUGAS = 50
NUM_TRANSAKSI = 500_000

OUTPUT_FILE = "perpustakaan_data_500k.sql"
BATCH_SIZE = 1_000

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


def sql_value(value):
    """Mengubah nilai Python menjadi literal SQL yang aman untuk teks sederhana."""
    if value is None:
        return "NULL"
    if isinstance(value, (int, float)):
        return str(value)
    return "'" + str(value).replace("\\", "\\\\").replace("'", "''") + "'"


def write_insert(file, table, columns, rows):
    """Menulis INSERT multi-row agar file lebih ringkas dan proses import lebih cepat."""
    if not rows:
        return

    column_sql = ", ".join(f"`{col}`" for col in columns)
    file.write(f"INSERT INTO `{table}` ({column_sql}) VALUES\n")
    values = []
    for row in rows:
        values.append("(" + ", ".join(sql_value(v) for v in row) + ")")
    file.write(",\n".join(values) + ";\n\n")


def generate_anggota(file):
    print(f"Membuat {NUM_ANGGOTA:,} data anggota...")
    batch = []
    for i in range(1, NUM_ANGGOTA + 1):
        nim = f"2024{i:06d}"
        nama = fake.name()
        email = f"anggota{i}@example.com"
        prodi = random.choice(PROGRAM_STUDI)
        telepon = fake.phone_number()[:20]
        alamat = fake.address().replace("\n", ", ")[:255]

        batch.append((nim, nama, email, prodi, telepon, alamat))
        if len(batch) >= BATCH_SIZE:
            write_insert(
                file, "anggota",
                ["nim", "nama", "email", "program_studi", "no_telepon", "alamat"],
                batch
            )
            batch.clear()

    write_insert(
        file, "anggota",
        ["nim", "nama", "email", "program_studi", "no_telepon", "alamat"],
        batch
    )


def generate_buku(file):
    print(f"Membuat {NUM_BUKU:,} data buku...")
    batch = []
    for i in range(1, NUM_BUKU + 1):
        kode = f"BK{i:07d}"
        isbn = f"978{random.randint(1000000000, 9999999999)}"
        judul = f"{random.choice(KATEGORI_BUKU)}: {fake.catch_phrase()}"[:200]
        penulis = random.choice(PENULIS)
        penerbit = random.choice(PENERBIT)
        tahun = random.randint(2000, 2026)
        kategori = random.choice(KATEGORI_BUKU)
        stok = random.randint(1, 25)

        batch.append((kode, isbn, judul, penulis, penerbit, tahun, kategori, stok))
        if len(batch) >= BATCH_SIZE:
            write_insert(
                file, "buku",
                ["kode_buku", "isbn", "judul", "penulis", "penerbit",
                 "tahun_terbit", "kategori", "stok"],
                batch
            )
            batch.clear()

    write_insert(
        file, "buku",
        ["kode_buku", "isbn", "judul", "penulis", "penerbit",
         "tahun_terbit", "kategori", "stok"],
        batch
    )


def generate_petugas(file):
    print(f"Membuat {NUM_PETUGAS:,} data petugas...")
    rows = []
    for i in range(1, NUM_PETUGAS + 1):
        rows.append((
            f"PTG{i:04d}",
            fake.name(),
            f"petugas{i}@example.com",
            fake.phone_number()[:20],
        ))

    write_insert(
        file, "petugas",
        ["kode_petugas", "nama", "email", "no_telepon"],
        rows
    )


def generate_transaksi(file):
    print(f"Membuat {NUM_TRANSAKSI:,} data transaksi...")
    batch = []
    start_date = date(2022, 1, 1)
    end_date = date(2026, 12, 1)
    total_days = (end_date - start_date).days

    for i in range(1, NUM_TRANSAKSI + 1):
        tanggal_pinjam = start_date + timedelta(days=random.randint(0, total_days))
        tanggal_tempo = tanggal_pinjam + timedelta(days=7)

        # Sekitar 70% transaksi sudah dikembalikan.
        if random.random() < 0.70:
            tanggal_kembali = tanggal_pinjam + timedelta(days=random.randint(1, 14))
            status = (
                "Terlambat"
                if tanggal_kembali > tanggal_tempo
                else "Dikembalikan"
            )
        else:
            tanggal_kembali = None
            status = (
                "Terlambat"
                if tanggal_tempo < date(2026, 12, 7)
                else "Dipinjam"
            )

        batch.append((
            f"TRX{i:09d}",
            random.randint(1, NUM_ANGGOTA),
            random.randint(1, NUM_BUKU),
            random.randint(1, NUM_PETUGAS),
            tanggal_pinjam.isoformat(),
            tanggal_tempo.isoformat(),
            tanggal_kembali.isoformat() if tanggal_kembali else None,
            status,
        ))

        if len(batch) >= BATCH_SIZE:
            write_insert(
                file, "peminjaman",
                ["kode_transaksi", "id_anggota", "id_buku", "id_petugas",
                 "tanggal_pinjam", "tanggal_jatuh_tempo", "tanggal_kembali", "status"],
                batch
            )
            batch.clear()

        if i % 50_000 == 0:
            print(f"  {i:,}/{NUM_TRANSAKSI:,} transaksi selesai")

    write_insert(
        file, "peminjaman",
        ["kode_transaksi", "id_anggota", "id_buku", "id_petugas",
         "tanggal_pinjam", "tanggal_jatuh_tempo", "tanggal_kembali", "status"],
        batch
    )


def main():
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        f.write("-- Data dummy perpustakaan Politeknik Negeri Indramayu\n")
        f.write("USE realtime_db;\n")
        f.write("SET FOREIGN_KEY_CHECKS = 0;\n")
        f.write("SET AUTOCOMMIT = 0;\n\n")

        generate_anggota(f)
        generate_buku(f)
        generate_petugas(f)
        generate_transaksi(f)

        f.write("COMMIT;\n")
        f.write("SET FOREIGN_KEY_CHECKS = 1;\n")
        f.write("SET AUTOCOMMIT = 1;\n")

    print("\nSelesai!")
    print(f"File SQL berhasil dibuat: {OUTPUT_FILE}")
    print("Total data: 50.000 anggota + 10.000 buku + 50 petugas + 500.000 transaksi.")


if __name__ == "__main__":
    main()
