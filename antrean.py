"""
antrean.py
Modul antrean checkout (Tahap 4: Queue).

Isi file ini:
- Q1 class Queue          : queue buatan sendiri
                            (enqueue, dequeue, front, is_empty, size, to_list)
- Q2 masuk antrean        : cek_nama, tambah_item_keranjang, masuk_antrean
- Q3 layani terdepan      : periksa_terdepan, proses_checkout, batalkan_layanan
- Q4 (di proses_checkout) : mencatat CHECKOUT ke riwayat
- Q5 (di proses_checkout) : mengosongkan stack undo setelah checkout berhasil
- Q6 lihat_antrean        : menampilkan seluruh antrean

Aturan import: antrean.py boleh meng-import produk, riwayat, dan undo,
tetapi ketiga modul itu TIDAK boleh meng-import antrean (hindari import melingkar).
"""

from collections import deque

import produk
import riwayat
import undo


# ---------------------------------------------------------------
# Q1: Queue (FIFO)
# ---------------------------------------------------------------
class Queue:
    """Queue buatan sendiri. deque dipakai hanya sebagai wadah di dalam class.
    Modul lain hanya boleh memakai: enqueue, dequeue, front, is_empty, size, to_list."""

    def __init__(self):
        self._data = deque()

    def enqueue(self, item):
        """Masukkan item di belakang antrean."""
        self._data.append(item)

    def dequeue(self):
        """Keluarkan item paling depan. Return None jika antrean kosong."""
        if self.is_empty():
            return None
        return self._data.popleft()

    def front(self):
        """Lihat item paling depan tanpa mengeluarkannya. Return None jika kosong."""
        if self.is_empty():
            return None
        return self._data[0]

    def is_empty(self):
        return len(self._data) == 0

    def size(self):
        return len(self._data)

    def to_list(self):
        """Salinan isi antrean dari depan ke belakang. HANYA untuk menampilkan."""
        return list(self._data)


# Satu-satunya antrean checkout (hilang saat program ditutup)
antrean_checkout = Queue()

# Nomor antrean terakhir yang sudah dipakai. Tidak pernah turun atau dipakai ulang.
_nomor_terakhir = 0

# ---------------------------------------------------------------
# Q2: Masuk antrean
# ---------------------------------------------------------------
def cek_nama(nama):
    """Return pesan error jika nama kosong, atau None jika nama valid."""
    if not nama.strip():
        return "Nama pelanggan tidak boleh kosong."
    return None


def tambah_item_keranjang(keranjang, kode, jumlah_teks):
    """Validasi satu item lalu masukkan ke keranjang (list) jika valid.
    Keranjang hanya menyimpan kode_produk dan jumlah.
    Return (berhasil, pesan)."""
    kode = kode.strip()

    # 1. Produk harus ada di daftar produk
    index = produk.cari_index_by_kode(kode)
    if index == -1:
        return False, f"Produk dengan kode '{kode}' tidak ditemukan."
    data = produk.daftar_produk[index]

    # 2. Produk yang sama tidak boleh masuk dua kali
    for item in keranjang:
        if item["kode_produk"] == data["kode_produk"]:
            return False, f"Produk {data['nama']} sudah ada di keranjang."

    # 3. Jumlah harus bilangan bulat > 0
    try:
        jumlah = int(jumlah_teks.strip())
    except ValueError:
        return False, "Jumlah harus berupa angka bulat lebih dari 0."
    if jumlah <= 0:
        return False, "Jumlah harus berupa angka bulat lebih dari 0."

    # 4. Jumlah tidak boleh melebihi stok saat ini (pengaman awal)
    if jumlah > data["stok"]:
        return False, (f"Stok produk {data['nama']} tidak cukup "
                       f"(tersedia: {data['stok']}).")

    keranjang.append({"kode_produk": data["kode_produk"], "jumlah": jumlah})
    return True, f"Item ditambahkan: {data['nama']} x{jumlah}."


def masuk_antrean(nama, keranjang):
    """Daftarkan pelanggan ke belakang antrean. Return (berhasil, pesan).
    no_antrean hanya naik jika pelanggan berhasil masuk."""
    global _nomor_terakhir

    pesan_nama = cek_nama(nama)
    if pesan_nama:
        return False, pesan_nama
    if len(keranjang) == 0:
        return False, "Keranjang tidak boleh kosong. Tambahkan minimal 1 produk."

    _nomor_terakhir += 1
    pelanggan = {
        "no_antrean": _nomor_terakhir,
        "nama_pelanggan": nama.strip(),
        "keranjang": keranjang,
    }
    antrean_checkout.enqueue(pelanggan)

    return True, (f"Pelanggan {pelanggan['nama_pelanggan']} masuk antrean "
                  f"dengan nomor {pelanggan['no_antrean']}. "
                  f"Posisi antrean: {antrean_checkout.size()}.")
