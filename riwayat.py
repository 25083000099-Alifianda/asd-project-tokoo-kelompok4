"""
riwayat.py
Modul riwayat transaksi (Tahap 2: Linked List).

Isi file ini:
- class Node, class LinkedList : rantai riwayat buatan sendiri
- R1 catat_riwayat              : mencatat satu aksi sebagai node baru di akhir
- R2 tampilkan_semua_riwayat    : menampilkan semua riwayat (lama ke baru)
- R3 tampilkan_riwayat_produk   : menampilkan riwayat satu produk berdasarkan kode
"""

from datetime import datetime


# ---------------------------------------------------------------
# Struktur data: Node dan Singly Linked List
# ---------------------------------------------------------------
class Node:
    """Satu node menyimpan satu dict riwayat dan penunjuk ke node berikutnya."""

    def __init__(self, data):
        self.data = data
        self.next = None


class LinkedList:
    """Singly Linked List: hanya punya head."""

    def __init__(self):
        self.head = None
        self.jumlah = 0

    def kosong(self):
        return self.head is None

    def insert_akhir(self, data):
        """Tambah node baru di akhir. Harus berjalan dari head (O(n))."""
        node_baru = Node(data)
        if self.head is None:
            self.head = node_baru
        else:
            saat_ini = self.head
            while saat_ini.next is not None:
                saat_ini = saat_ini.next
            saat_ini.next = node_baru
        self.jumlah += 1

    def iter_maju(self):
        """Telusuri dari head sampai ujung, kembalikan data tiap node."""
        saat_ini = self.head
        while saat_ini is not None:
            yield saat_ini.data
            saat_ini = saat_ini.next


# Satu-satunya linked list riwayat (hilang saat program ditutup)
daftar_riwayat = LinkedList()


# ---------------------------------------------------------------
# R1: Catat riwayat otomatis
# ---------------------------------------------------------------
def catat_riwayat(aksi, produk, nilai_lama, nilai_baru):
    """Catat satu aksi sebagai node baru di akhir linked list.
    aksi: TAMBAH / UBAH_STOK / UBAH_HARGA / HAPUS.
    produk: dict produk terkait (kode_produk dan nama diambil dari sini)."""
    data = {
        "no_urut": daftar_riwayat.jumlah + 1,
        "aksi": aksi,
        "kode_produk": produk["kode_produk"],
        "nama_produk": produk["nama"],
        "nilai_lama": nilai_lama,
        "nilai_baru": nilai_baru,
        "waktu": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }
    daftar_riwayat.insert_akhir(data)


# ---------------------------------------------------------------
# Fungsi bantu: format tabel
# ---------------------------------------------------------------
HEADER = ("No", "Waktu", "Aksi", "Kode", "Nama Produk", "Nilai Lama", "Nilai Baru")
LEBAR = (4, 19, 10, 8, 18, 14, 22)


def format_baris(nilai):
    """Susun satu baris tabel dengan lebar kolom tetap."""
    return " | ".join(str(isi).ljust(lebar) for isi, lebar in zip(nilai, LEBAR))


def header_tabel():
    """Baris judul kolom beserta garis pemisah."""
    judul = format_baris(HEADER)
    return judul + "\n" + "-" * len(judul)


def baris_dari(data):
    """Ubah satu dict riwayat menjadi satu baris tabel."""
    return format_baris((
        data["no_urut"], data["waktu"], data["aksi"], data["kode_produk"],
        data["nama_produk"], data["nilai_lama"], data["nilai_baru"],
    ))


# ---------------------------------------------------------------
# R2: Tampilkan seluruh riwayat
# ---------------------------------------------------------------
def tampilkan_semua_riwayat():
    """Return string tabel semua riwayat (lama ke baru), atau pesan jika kosong."""
    if daftar_riwayat.kosong():
        return "Belum ada riwayat transaksi."

    hasil = header_tabel()
    hitung = {"TAMBAH": 0, "UBAH_STOK": 0, "UBAH_HARGA": 0, "HAPUS": 0}

    # Traversal dari head sampai ujung, tanpa menyalin ke list lain
    for data in daftar_riwayat.iter_maju():
        hasil += "\n" + baris_dari(data)
        hitung[data["aksi"]] += 1

    ringkasan = " | ".join(f"{aksi} {jumlah}" for aksi, jumlah in hitung.items())
    hasil += f"\n\nRingkasan: {ringkasan} | Total {daftar_riwayat.jumlah}"
    return hasil


# ---------------------------------------------------------------
# R3: Tampilkan riwayat per produk
# ---------------------------------------------------------------
def tampilkan_riwayat_produk(kode):
    """Tampilkan semua riwayat satu produk (exact match kode).
    Produk yang sudah dihapus tetap bisa dicari karena riwayat menyimpan kodenya."""
    kode = kode.strip()
    if not kode:
        return "Kode produk tidak boleh kosong."

    kunci = kode.casefold()   # sama seperti F3: tidak peka huruf besar/kecil
    tabel = ""
    jumlah = 0

    for data in daftar_riwayat.iter_maju():
        if data["kode_produk"].casefold() == kunci:
            tabel += "\n" + baris_dari(data)
            jumlah += 1

    if jumlah == 0:
        return f"Tidak ada riwayat untuk produk dengan kode '{kode}'."

    return (header_tabel() + tabel +
            f"\n\nMenampilkan {jumlah} riwayat untuk produk {kode}.")