"""
undo.py
Modul Undo (Tahap 3: Stack).

Isi file ini:
- U1 class Stack           : stack buatan sendiri (push, pop, peek, is_empty, size)
- U2 rekam_undo            : merekam satu aksi yang berhasil ke stack undo
- U3 undo_terakhir         : membatalkan aksi teratas stack
- U4 (di dalam U3)         : setiap Undo berhasil dicatat ke riwayat sebagai UNDO
- U5 lihat_aksi_terakhir   : melihat jumlah aksi dan aksi teratas tanpa membatalkan

Catatan: produk.py meng-import undo, dan undo.py meng-import produk.
Ini aman karena isi produk hanya dipakai di dalam fungsi (saat dipanggil),
bukan saat file di-import.
"""

import produk
import riwayat


# ---------------------------------------------------------------
# U1: Stack (LIFO)
# ---------------------------------------------------------------
class Stack:
    """Stack buatan sendiri. List Python dipakai hanya sebagai wadah di dalam class.
    Modul lain hanya boleh memakai: push, pop, peek, is_empty, size."""

    def __init__(self):
        self._data = []

    def push(self, item):
        """Taruh item di puncak stack."""
        self._data.append(item)

    def pop(self):
        """Ambil dan keluarkan item di puncak. Return None jika stack kosong."""
        if self.is_empty():
            return None
        return self._data.pop()

    def peek(self):
        """Lihat item di puncak tanpa mengeluarkannya. Return None jika kosong."""
        if self.is_empty():
            return None
        return self._data[-1]

    def is_empty(self):
        return len(self._data) == 0

    def size(self):
        return len(self._data)


# Satu-satunya stack undo (hilang saat program ditutup)
stack_undo = Stack()


# ---------------------------------------------------------------
# U2: Rekam aksi otomatis
# ---------------------------------------------------------------
def rekam_undo(aksi, kode_produk, data_pulih, posisi=None):
    """Rekam satu aksi yang berhasil sebagai satu entri (dict) di stack undo.
    aksi: TAMBAH / UBAH_STOK / UBAH_HARGA / HAPUS.
    data_pulih: "-" (TAMBAH), stok lama (UBAH_STOK), harga lama (UBAH_HARGA),
                atau salinan dict produk (HAPUS).
    posisi: indeks produk sebelum dihapus (hanya untuk HAPUS)."""
    entri = {
        "aksi": aksi,
        "kode_produk": kode_produk,
        "data_pulih": data_pulih,
    }
    if posisi is not None:
        entri["posisi"] = posisi
    stack_undo.push(entri)


# ---------------------------------------------------------------
# Fungsi bantu
# ---------------------------------------------------------------
def _ringkasan(item):
    """Ringkasan produk untuk riwayat, contoh: 'stok=40; harga=17000'."""
    return f"stok={item['stok']}; harga={produk.teks_angka(item['harga'])}"


def _cari_item(entri):
    """Cari produk yang terkait dengan entri. Return (index, item)."""
    index = produk.cari_index_by_kode(entri["kode_produk"])
    if index == -1:
        return -1, None
    return index, produk.daftar_produk[index]


def _data_tidak_sinkron(entri):
    return False, (f"Undo gagal: produk dengan kode '{entri['kode_produk']}' "
                   "tidak ditemukan.")


# ---------------------------------------------------------------
# U3 + U4: Undo aksi terakhir dan catat ke riwayat
# ---------------------------------------------------------------
def undo_terakhir():
    """Batalkan aksi teratas. Return (berhasil, pesan).
    Hanya memakai fungsi inti produk (tanpa catat_riwayat dan rekam_undo bawaan
    fitur), sehingga Undo tidak menambah entri baru ke stack."""
    if stack_undo.is_empty():
        return False, "Tidak ada aksi yang bisa dibatalkan."

    entri = stack_undo.pop()
    aksi = entri["aksi"]

    if aksi == "TAMBAH":
        return _undo_tambah(entri)
    if aksi == "UBAH_STOK":
        return _undo_stok(entri)
    if aksi == "UBAH_HARGA":
        return _undo_harga(entri)
    return _undo_hapus(entri)


def _undo_tambah(entri):
    """Batalkan penambahan: hapus produk dari daftar."""
    index, item = _cari_item(entri)
    if item is None:
        return _data_tidak_sinkron(entri)

    nama = item["nama"]
    # Catat dulu ke riwayat selagi data produk masih ada
    riwayat.catat_riwayat("UNDO", item, _ringkasan(item), "-", "TAMBAH")
    produk.hapus_inti(index)
    return True, f"Undo berhasil: penambahan produk {nama} dibatalkan."


def _undo_stok(entri):
    """Batalkan ubah stok: kembalikan ke stok lama."""
    _, item = _cari_item(entri)
    if item is None:
        return _data_tidak_sinkron(entri)

    stok_sekarang = item["stok"]
    stok_lama = entri["data_pulih"]
    produk.ubah_stok_inti(item, stok_lama)
    riwayat.catat_riwayat("UNDO", item, str(stok_sekarang), str(stok_lama),
                          "UBAH_STOK")
    return True, (f"Undo berhasil: stok produk {item['nama']} dikembalikan "
                  f"dari {stok_sekarang} menjadi {stok_lama}.")


def _undo_harga(entri):
    """Batalkan ubah harga: kembalikan ke harga lama."""
    _, item = _cari_item(entri)
    if item is None:
        return _data_tidak_sinkron(entri)

    harga_sekarang = item["harga"]
    harga_lama = entri["data_pulih"]
    produk.ubah_harga_inti(item, harga_lama)
    riwayat.catat_riwayat("UNDO", item, produk.teks_angka(harga_sekarang),
                          produk.teks_angka(harga_lama), "UBAH_HARGA")
    return True, (f"Undo berhasil: harga produk {item['nama']} dikembalikan "
                  f"dari {produk.format_rupiah(harga_sekarang)} "
                  f"menjadi {produk.format_rupiah(harga_lama)}.")


def _undo_hapus(entri):
    """Batalkan hapus: sisipkan produk kembali di posisi semula."""
    item = entri["data_pulih"]
    produk.sisip_inti(entri["posisi"], item)
    riwayat.catat_riwayat("UNDO", item, "-", _ringkasan(item), "HAPUS")
    return True, f"Undo berhasil: produk {item['nama']} dikembalikan ke daftar."


# ---------------------------------------------------------------
# U5: Lihat aksi terakhir (tanpa membatalkan)
# ---------------------------------------------------------------
def lihat_aksi_terakhir():
    """Return teks jumlah aksi yang bisa dibatalkan dan aksi teratas.
    Memakai peek(), ukuran stack tidak berubah."""
    if stack_undo.is_empty():
        return "Tidak ada aksi yang bisa dibatalkan."

    entri = stack_undo.peek()
    aksi = entri["aksi"]
    kode = entri["kode_produk"]

    if aksi == "UBAH_STOK":
        rincian = f"(stok lama: {entri['data_pulih']})"
    elif aksi == "UBAH_HARGA":
        rincian = f"(harga lama: Rp {produk.teks_angka(entri['data_pulih'])})"
    elif aksi == "HAPUS":
        rincian = f"({entri['data_pulih']['nama']})"
    else:
        rincian = ""

    baris_aksi = f"Aksi terakhir: {aksi} produk {kode} {rincian}".rstrip()
    return f"Aksi yang bisa dibatalkan: {stack_undo.size()}\n{baris_aksi}"


# ---------------------------------------------------------------
# Q5: Kosongkan stack undo (dipakai setelah checkout berhasil)
# ---------------------------------------------------------------
def kosongkan_undo():
    """Keluarkan semua entri dari stack undo memakai operasi Stack (pop berulang)."""
    while not stack_undo.is_empty():
        stack_undo.pop()