"""
riwayat.py
Modul riwayat transaksi (Tahap 2: Linked List, Tahap 3: catatan UNDO).

Isi file ini:
- class Node, class DoublyLinkedList : rantai riwayat buatan sendiri
- R1 catat_riwayat              : mencatat satu aksi sebagai node baru di akhir
- R2 tampilkan_semua_riwayat    : menampilkan semua riwayat (lama ke baru)
- R3 tampilkan_riwayat_produk   : menampilkan riwayat satu produk berdasarkan kode
- R4 tampilkan_riwayat_terbaru  : menampilkan N riwayat terbaru (terbaru ke terlama)

Tahap 3: aksi UNDO dicatat dengan atribut tambahan aksi_dibatalkan (U4).
"""

from datetime import datetime


# ---------------------------------------------------------------
# Struktur data: Node dan Doubly Linked List (dengan tail)
# ---------------------------------------------------------------
class Node:
    """Satu node menyimpan satu dict riwayat, penunjuk ke node
    sebelumnya (prev) dan ke node berikutnya (next)."""

    def __init__(self, data):
        self.data = data
        self.prev = None
        self.next = None


class DoublyLinkedList:
    """Doubly Linked List: punya head dan tail."""

    def __init__(self):
        self.head = None
        self.tail = None
        self.jumlah = 0

    def kosong(self):
        return self.head is None

    def insert_akhir(self, data):
        """Tambah node baru di akhir lewat tail, tanpa berjalan dari head (O(1))."""
        node_baru = Node(data)
        if self.head is None:
            self.head = node_baru
            self.tail = node_baru
        else:
            node_baru.prev = self.tail
            self.tail.next = node_baru
            self.tail = node_baru
        self.jumlah += 1

    def iter_maju(self):
        """Telusuri dari head ke ujung (lama ke baru)."""
        saat_ini = self.head
        while saat_ini is not None:
            yield saat_ini.data
            saat_ini = saat_ini.next

    def iter_mundur(self):
        """Telusuri dari tail mundur lewat prev (baru ke lama)."""
        saat_ini = self.tail
        while saat_ini is not None:
            yield saat_ini.data
            saat_ini = saat_ini.prev


# Satu-satunya linked list riwayat (hilang saat program ditutup)
daftar_riwayat = DoublyLinkedList()


# ---------------------------------------------------------------
# R1 / U4: Catat riwayat
# ---------------------------------------------------------------
def catat_riwayat(aksi, produk, nilai_lama, nilai_baru, aksi_dibatalkan="-"):
    """Catat satu aksi sebagai node baru di akhir linked list.
    aksi: TAMBAH / UBAH_STOK / UBAH_HARGA / HAPUS / UNDO.
    produk: dict produk terkait (kode_produk dan nama diambil dari sini).
    aksi_dibatalkan: hanya diisi untuk aksi UNDO (aksi yang dibatalkan)."""
    data = {
        "no_urut": daftar_riwayat.jumlah + 1,
        "aksi": aksi,
        "aksi_dibatalkan": aksi_dibatalkan,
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
LEBAR = (4, 19, 18, 8, 18, 22, 22)


def format_baris(nilai):
    """Susun satu baris tabel dengan lebar kolom tetap."""
    return " | ".join(str(isi).ljust(lebar) for isi, lebar in zip(nilai, LEBAR))


def header_tabel():
    """Baris judul kolom beserta garis pemisah."""
    judul = format_baris(HEADER)
    return judul + "\n" + "-" * len(judul)


def teks_aksi(data):
    """Teks kolom Aksi. Untuk UNDO ditulis 'UNDO (HAPUS)', dst."""
    if data["aksi"] == "UNDO":
        return f"UNDO ({data['aksi_dibatalkan']})"
    return data["aksi"]


def baris_dari(data):
    """Ubah satu dict riwayat menjadi satu baris tabel."""
    return format_baris((
        data["no_urut"], data["waktu"], teks_aksi(data), data["kode_produk"],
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
    hitung = {"TAMBAH": 0, "UBAH_STOK": 0, "UBAH_HARGA": 0, "HAPUS": 0,
              "UNDO": 0, "CHECKOUT": 0}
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


# ---------------------------------------------------------------
# R4: Tampilkan N riwayat terbaru (terbaru ke terlama)
# ---------------------------------------------------------------
def tampilkan_riwayat_terbaru(n_teks):
    """Tampilkan N riwayat terakhir, mulai dari tail lalu mundur lewat prev."""
    if daftar_riwayat.kosong():
        return "Belum ada riwayat transaksi."

    # Validasi: N harus bilangan bulat > 0
    try:
        n = int(n_teks.strip())
    except ValueError:
        return "Jumlah (N) harus berupa angka bulat."
    if n <= 0:
        return "Jumlah (N) harus lebih dari 0."

    tabel = ""
    jumlah = 0
    for data in daftar_riwayat.iter_mundur():
        if jumlah == n:
            break
        tabel += "\n" + baris_dari(data)
        jumlah += 1

    # Jika N lebih besar dari jumlah catatan, loop berhenti sendiri di head
    return header_tabel() + tabel + f"\n\nMenampilkan {jumlah} riwayat terbaru."