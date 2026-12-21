import random
import argparse

from datetime import date, timedelta
from faker import Faker

# ==========================================
# KONFIGURASI GENERATOR PINJAMBU
# ==========================================

fake = Faker("id_ID")

Faker.seed(2026)
random.seed(2026)

parser = argparse.ArgumentParser()
parser.add_argument("--test", action="store_true")
args = parser.parse_args()

TEST_MODE = args.test

if TEST_MODE:
    NUM_ANGGOTA = 100
    NUM_BUKU = 50
    NUM_PETUGAS = 5
    NUM_TRANSAKSI = 1000
    OUTPUT_FILE = "pinjambu_data_test.sql"
else:
    NUM_ANGGOTA = 50_000
    NUM_BUKU = 10_000
    NUM_PETUGAS = 50
    NUM_TRANSAKSI = 500_000
    OUTPUT_FILE = "pinjambu_data_500k.sql"

BATCH_SIZE = 1000
DENDA_PER_HARI = 1000

TODAY = date.today()
START_DATE = TODAY - timedelta(days=1825)

PROGRAM_STUDI = [
    "D3 Teknik Informatika",
    "D3 Teknik Mesin",
    "D3 Teknik Pendingin dan Tata Udara",
    "D4 Rekayasa Perangkat Lunak",
    "D4 Teknologi Rekayasa Manufaktur"
]

KATEGORI = [
    "Teknologi Informasi",
    "Pemrograman",
    "Basis Data",
    "Jaringan Komputer",
    "Matematika",
    "Teknik Mesin",
    "Manajemen",
    "Bahasa",
    "Pendidikan",
    "Umum"
]

PENERBIT = [
    "Andi",
    "Elex Media Komputindo",
    "Gramedia",
    "Informatika",
    "Erlangga",
    "Deepublish",
    "Salemba",
    "Bumi Aksara",
    "Prenada Media",
    "Mizan"
]

TOPIK_BUKU = [
    "Pemrograman Java",
    "Pemrograman Python",
    "Basis Data MySQL",
    "Pemrograman Web",
    "Sistem Operasi",
    "Jaringan Komputer",
    "Algoritma dan Struktur Data",
    "Rekayasa Perangkat Lunak",
    "Kecerdasan Buatan",
    "Keamanan Komputer",
    "Internet of Things",
    "Matematika Teknik"
]

# ==========================================
# FUNGSI SQL
# ==========================================

def sql_value(value):

    if value is None:
        return "NULL"

    if isinstance(value, (int, float)):
        return str(value)

    value = str(value)

    value = value.replace("\\", "\\\\")
    value = value.replace("'", "''")
    value = value.replace("\r", " ")
    value = value.replace("\n", " ")

    return "'" + value + "'"


def write_insert(file, table, columns, rows):

    batch = []

    column_names = ", ".join(
        f"`{column}`" for column in columns
    )

    def flush():

        if not batch:
            return

        file.write(
            f"INSERT INTO `{table}` "
            f"({column_names}) VALUES\n"
        )

        file.write(",\n".join(batch))
        file.write(";\n\n")

        batch.clear()

    for row in rows:

        values = ", ".join(
            sql_value(value) for value in row
        )

        batch.append(f"({values})")

        if len(batch) >= BATCH_SIZE:
            flush()

    flush()


# ==========================================
# GENERATE DATA KATEGORI
# ==========================================

def generate_kategori():

    for i, nama in enumerate(KATEGORI, 1):

        yield (
            i,
            nama,
            "Kategori buku " + nama
        )


# ==========================================
# GENERATE DATA PENERBIT
# ==========================================

def generate_penerbit():

    for i, nama in enumerate(PENERBIT, 1):

        yield (
            i,
            nama,
            fake.city(),
            f"penerbit{i}@example.com",
            f"021{i:08d}"
        )


# ==========================================
# GENERATE DATA ANGGOTA
# ==========================================

def generate_anggota():

    for i in range(1, NUM_ANGGOTA + 1):

        yield (
            i,
            f"2024{i:06d}",
            fake.name(),
            f"anggota{i}@example.com",
            random.choice(PROGRAM_STUDI),
            f"08{i:010d}",
            fake.address()[:255],
            "Aktif"
        )


# ==========================================
# GENERATE DATA PETUGAS
# ==========================================

def generate_petugas():

    for i in range(1, NUM_PETUGAS + 1):

        yield (
            i,
            f"PTG{i:04d}",
            fake.name(),
            f"petugas{i}@example.com",
            f"0812{i:08d}",
            fake.address()[:255]
        )


# ==========================================
# GENERATE DATA TRANSAKSI
# ==========================================

peminjaman_rows = []
detail_peminjaman_rows = []

pengembalian_rows = []
detail_pengembalian_rows = []

riwayat_rows = []

stok_dipinjam = [0] * (NUM_BUKU + 1)

jumlah_pengembalian = 0

print("Menyiapkan transaksi...")

for i in range(1, NUM_TRANSAKSI + 1):

    id_anggota = random.randint(1, NUM_ANGGOTA)
    id_buku = random.randint(1, NUM_BUKU)
    id_petugas = random.randint(1, NUM_PETUGAS)

    tanggal_pinjam = fake.date_between(
        start_date=START_DATE,
        end_date=TODAY
    )

    jatuh_tempo = tanggal_pinjam + timedelta(days=7)

    tanggal_kembali = tanggal_pinjam + timedelta(
        days=random.randint(1, 14)
    )

    sudah_kembali = (
        random.random() < 0.90
        and tanggal_kembali <= TODAY
    )

    kode_transaksi = f"TRX{i:09d}"

    if sudah_kembali:

        status = "Dikembalikan"

    elif TODAY > jatuh_tempo:

        status = "Terlambat"
        stok_dipinjam[id_buku] += 1

    else:

        status = "Dipinjam"
        stok_dipinjam[id_buku] += 1

    peminjaman_rows.append((
        i,
        kode_transaksi,
        id_anggota,
        id_petugas,
        tanggal_pinjam,
        jatuh_tempo,
        status,
        "Data dummy PINJAMBU",
        f"{tanggal_pinjam} 08:00:00"
    ))

    detail_peminjaman_rows.append((
        i,
        i,
        id_buku,
        1
    ))

    riwayat_rows.append((
        None,
        i,
        None,
        "Peminjaman",
        f"Peminjaman buku {kode_transaksi}",
        f"{tanggal_pinjam} 08:00:00"
    ))

    # ======================================
    # DATA PENGEMBALIAN
    # ======================================

    if sudah_kembali:

        jumlah_pengembalian += 1

        id_pengembalian = jumlah_pengembalian

        terlambat = max(
            0,
            (tanggal_kembali - jatuh_tempo).days
        )

        denda = terlambat * DENDA_PER_HARI

        pengembalian_rows.append((
            id_pengembalian,
            f"KMB{id_pengembalian:09d}",
            i,
            id_petugas,
            tanggal_kembali,
            denda,
            "Pengembalian buku",
            f"{tanggal_kembali} 10:00:00"
        ))

        detail_pengembalian_rows.append((
            id_pengembalian,
            id_pengembalian,
            i,
            1,
            "Baik",
            denda,
            "Buku dikembalikan"
        ))

        riwayat_rows.append((
            None,
            i,
            id_pengembalian,
            "Pengembalian",
            f"Pengembalian buku {kode_transaksi}",
            f"{tanggal_kembali} 10:00:00"
        ))

    if i % 50_000 == 0:

        print(
            f"Transaksi disiapkan: "
            f"{i:,}/{NUM_TRANSAKSI:,}"
        )


# ==========================================
# GENERATE DATA BUKU
# ==========================================

def generate_buku():

    for i in range(1, NUM_BUKU + 1):

        stok_tersedia = random.randint(1, 20)

        stok_total = (
            stok_tersedia + stok_dipinjam[i]
        )

        yield (
            i,
            f"BK{i:07d}",
            f"978{i:010d}",
            f"{random.choice(TOPIK_BUKU)} - Edisi {i}",
            fake.name(),
            random.randint(1, len(PENERBIT)),
            random.randint(1, len(KATEGORI)),
            random.randint(2000, TODAY.year),
            stok_total,
            stok_tersedia,
            f"RAK-{random.randint(1, 100):03d}",
            "Koleksi buku perpustakaan PINJAMBU"
        )


# ==========================================
# MENULIS FILE SQL
# ==========================================

print("Membuat file SQL...")

with open(OUTPUT_FILE, "w", encoding="utf-8") as file:

    file.write("-- DATA DUMMY PINJAMBU\n")
    file.write("SET NAMES utf8mb4;\n")
    file.write("SET time_zone = '+07:00';\n")
    file.write("START TRANSACTION;\n\n")

    print("Generate kategori...")

    write_insert(
        file,
        "kategori",
        [
            "id_kategori",
            "nama_kategori",
            "deskripsi"
        ],
        generate_kategori()
    )

    print("Generate penerbit...")

    write_insert(
        file,
        "penerbit",
        [
            "id_penerbit",
            "nama_penerbit",
            "alamat",
            "email",
            "no_telepon"
        ],
        generate_penerbit()
    )

    print("Generate anggota...")

    write_insert(
        file,
        "anggota",
        [
            "id_anggota",
            "nim",
            "nama",
            "email",
            "program_studi",
            "no_telepon",
            "alamat",
            "status"
        ],
        generate_anggota()
    )

    print("Generate petugas...")

    write_insert(
        file,
        "petugas",
        [
            "id_petugas",
            "kode_petugas",
            "nama",
            "email",
            "no_telepon",
            "alamat"
        ],
        generate_petugas()
    )

    print("Generate buku...")

    write_insert(
        file,
        "buku",
        [
            "id_buku",
            "kode_buku",
            "isbn",
            "judul",
            "penulis",
            "id_penerbit",
            "id_kategori",
            "tahun_terbit",
            "stok",
            "stok_tersedia",
            "lokasi_rak",
            "deskripsi"
        ],
        generate_buku()
    )

    print("Generate pengaturan...")

    write_insert(
        file,
        "pengaturan",
        [
            "nama_pengaturan",
            "nilai_pengaturan",
            "deskripsi"
        ],
        [
            (
                "denda_per_hari",
                "1000",
                "Denda keterlambatan per hari"
            ),
            (
                "lama_peminjaman",
                "7",
                "Lama peminjaman dalam hari"
            )
        ]
    )

    print("Generate peminjaman...")

    write_insert(
        file,
        "peminjaman",
        [
            "id_peminjaman",
            "kode_transaksi",
            "id_anggota",
            "id_petugas",
            "tanggal_pinjam",
            "tanggal_jatuh_tempo",
            "status",
            "keterangan",
            "created_at"
        ],
        peminjaman_rows
    )

    print("Generate detail peminjaman...")

    write_insert(
        file,
        "detail_peminjaman",
        [
            "id_detail",
            "id_peminjaman",
            "id_buku",
            "jumlah"
        ],
        detail_peminjaman_rows
    )

    print("Generate pengembalian...")

    write_insert(
        file,
        "pengembalian",
        [
            "id_pengembalian",
            "kode_pengembalian",
            "id_peminjaman",
            "id_petugas",
            "tanggal_pengembalian",
            "total_denda",
            "keterangan",
            "created_at"
        ],
        pengembalian_rows
    )

    print("Generate detail pengembalian...")

    write_insert(
        file,
        "detail_pengembalian",
        [
            "id_detail_pengembalian",
            "id_pengembalian",
            "id_detail",
            "jumlah_dikembalikan",
            "kondisi_buku",
            "denda",
            "keterangan"
        ],
        detail_pengembalian_rows
    )

    print("Generate riwayat transaksi...")

    write_insert(
        file,
        "riwayat_transaksi",
        [
            "id_user",
            "id_peminjaman",
            "id_pengembalian",
            "jenis_aktivitas",
            "keterangan",
            "waktu_aktivitas"
        ],
        riwayat_rows
    )

    file.write("COMMIT;\n")

# ==========================================
# HASIL GENERATOR
# ==========================================

print("\n" + "=" * 50)
print("GENERATE DATA PINJAMBU BERHASIL")
print("=" * 50)

print(f"Mode                 : {'TEST' if TEST_MODE else 'FULL'}")
print(f"Kategori             : {len(KATEGORI):,}")
print(f"Penerbit             : {len(PENERBIT):,}")
print(f"Anggota              : {NUM_ANGGOTA:,}")
print(f"Buku                 : {NUM_BUKU:,}")
print(f"Petugas              : {NUM_PETUGAS:,}")
print(f"Peminjaman           : {NUM_TRANSAKSI:,}")
print(f"Detail peminjaman    : {NUM_TRANSAKSI:,}")
print(f"Pengembalian         : {jumlah_pengembalian:,}")
print(f"Detail pengembalian  : {jumlah_pengembalian:,}")
print(f"Riwayat transaksi    : {len(riwayat_rows):,}")
print(f"File output          : {OUTPUT_FILE}")

print("=" * 50)