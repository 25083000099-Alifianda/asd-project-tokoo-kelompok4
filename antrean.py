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


# ---------------------------------------------------------------
# Fungsi bantu untuk Q3
# ---------------------------------------------------------------
def _periksa_keranjang(pelanggan):
    """PUTARAN 1: hanya MEMERIKSA semua item, tidak mengubah apa pun.
    Harga dan stok dibaca dari data produk SAAT INI (bukan dari keranjang).
    Return (rincian, total, alasan). Jika ada masalah, alasan berisi teks
    dan rincian None."""
    rincian = []
    total = 0

    for item in pelanggan["keranjang"]:
        kode = item["kode_produk"]
        jumlah = item["jumlah"]

        index = produk.cari_index_by_kode(kode)
        if index == -1:
            return None, 0, f"produk {kode} sudah tidak ada"

        data = produk.daftar_produk[index]
        if jumlah > data["stok"]:
            return None, 0, (f"stok {data['nama']} tidak cukup "
                             f"(diminta {jumlah}, tersedia {data['stok']})")

        subtotal = data["harga"] * jumlah
        rincian.append({"produk": data, "jumlah": jumlah, "subtotal": subtotal})
        total += subtotal

    return rincian, total, None


def _pesan_gagal(pelanggan, alasan):
    return (f"Pelanggan {pelanggan['nama_pelanggan']} "
            f"(no. {pelanggan['no_antrean']}) tidak dapat dilayani: {alasan}. "
            "Pelanggan dikeluarkan dari antrean.")


def _teks_rincian(pelanggan, rincian, total):
    """Susun tampilan keranjang sebelum konfirmasi."""
    judul = (f"{'Produk':<20} | {'Jumlah':>6} | "
             f"{'Harga Satuan':>14} | {'Subtotal':>14}")
    garis = "-" * len(judul)

    hasil = (f"Pelanggan terdepan: no. {pelanggan['no_antrean']} "
             f"{pelanggan['nama_pelanggan']}\n\n{judul}\n{garis}")
    for baris in rincian:
        data = baris["produk"]
        hasil += (f"\n{data['nama']:<20} | {baris['jumlah']:>6} | "
                  f"{produk.format_rupiah(data['harga']):>14} | "
                  f"{produk.format_rupiah(baris['subtotal']):>14}")
    hasil += f"\n{garis}\nTotal belanja: {produk.format_rupiah(total)}"
    return hasil


# ---------------------------------------------------------------
# Q3: Layani pelanggan terdepan
# ---------------------------------------------------------------
def periksa_terdepan():
    """Langkah 1 layanan: LIHAT pelanggan terdepan (front) dan periksa keranjangnya.
    Return (status, pesan):
    - "kosong": antrean kosong.
    - "gagal" : ada item bermasalah. Pelanggan sudah dikeluarkan dari antrean.
    - "siap"  : semua item lolos. Pesan berisi rincian untuk konfirmasi (y/n)."""
    if antrean_checkout.is_empty():
        return "kosong", "Tidak ada pelanggan dalam antrean."

    pelanggan = antrean_checkout.front()      # hanya mengintip, tidak mengeluarkan
    rincian, total, alasan = _periksa_keranjang(pelanggan)

    if alasan is not None:
        antrean_checkout.dequeue()            # gagal divalidasi: keluarkan
        return "gagal", _pesan_gagal(pelanggan, alasan)

    return "siap", _teks_rincian(pelanggan, rincian, total)


def batalkan_layanan():
    """Operator menjawab n: pelanggan TETAP di depan (tidak ada dequeue)."""
    if antrean_checkout.is_empty():
        return "Tidak ada pelanggan dalam antrean."
    pelanggan = antrean_checkout.front()
    return (f"Pelayanan dibatalkan. Pelanggan {pelanggan['nama_pelanggan']} "
            "tetap berada di urutan terdepan.")


def proses_checkout():
    """Langkah 2 layanan (setelah operator menjawab y). Return (berhasil, pesan).
    Dua putaran: (1) periksa semua item, (2) baru kurangi stok jika semuanya lolos."""
    if antrean_checkout.is_empty():
        return False, "Tidak ada pelanggan dalam antrean."

    pelanggan = antrean_checkout.front()

    # PUTARAN 1: periksa semua item (tanpa mengubah apa pun)
    rincian, total, alasan = _periksa_keranjang(pelanggan)
    if alasan is not None:
        antrean_checkout.dequeue()
        return False, _pesan_gagal(pelanggan, alasan)

    # PUTARAN 2: semua lolos, sekarang kurangi stok dan catat riwayat (Q4)
    for baris in rincian:
        data = baris["produk"]
        stok_lama = data["stok"]
        stok_baru = stok_lama - baris["jumlah"]
        produk.ubah_stok_inti(data, stok_baru)     # fungsi inti: tanpa undo/riwayat
        riwayat.catat_riwayat("CHECKOUT", data, str(stok_lama), str(stok_baru))

    antrean_checkout.dequeue()                     # pelanggan selesai dilayani
    undo.kosongkan_undo()                          # Q5: checkout adalah titik final

    return True, (f"Checkout berhasil: pelanggan {pelanggan['nama_pelanggan']} "
                  f"(no. {pelanggan['no_antrean']}) dilayani. "
                  f"Total {produk.format_rupiah(total)}.")


# ---------------------------------------------------------------
# Q6: Lihat antrean
# ---------------------------------------------------------------
def lihat_antrean():
    """Return teks seluruh antrean (depan ke belakang). Tidak mengubah antrean."""
    if antrean_checkout.is_empty():
        return "Antrean kosong."

    judul = (f"{'Posisi':<6} | {'No. Antrean':<11} | {'Nama Pelanggan':<20} | "
             f"{'Jenis Produk':>12} | {'Total Unit':>10}")
    hasil = (f"Jumlah pelanggan menunggu: {antrean_checkout.size()}\n\n"
             f"{judul}\n{'-' * len(judul)}")

    posisi = 1
    for pelanggan in antrean_checkout.to_list():      # salinan, hanya untuk tampilan
        jenis = len(pelanggan["keranjang"])
        unit = 0
        for item in pelanggan["keranjang"]:
            unit += item["jumlah"]
        hasil += (f"\n{posisi:<6} | {pelanggan['no_antrean']:<11} | "
                  f"{pelanggan['nama_pelanggan']:<20} | {jenis:>12} | {unit:>10}")
        posisi += 1

    depan = antrean_checkout.front()                  # aman: sudah dicek is_empty
    hasil += f"\n\nTerdepan: no. {depan['no_antrean']} {depan['nama_pelanggan']}."
    return hasil

