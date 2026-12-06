"""
produk.py
Modul data produk (Tahap 1: Array of Struct).

Isi file ini:
- F1 tambah_produk   : menambah produk baru (dengan validasi)
- F2 tampilkan_semua_produk : menampilkan semua produk dalam bentuk tabel
- F3 cari_produk      : mencari produk berdasarkan kode (exact) atau nama (partial)
- F4 update_stok      : mengganti stok produk dengan nilai baru
- F5 update_harga     : mengganti harga produk dengan nilai baru
- F6 hapus_produk     : menghapus produk berdasarkan kode

Tahap 2: F1, F4, F5, F6 mencatat riwayat lewat riwayat.catat_riwayat (R1).
Tahap 3: F1, F4, F5, F6 merekam aksi lewat undo.rekam_undo (U2).
         Fungsi inti (*_inti) mengubah data tanpa mencatat riwayat dan tanpa
         merekam undo, supaya bisa dipakai oleh fitur maupun oleh Undo.
"""

import riwayat  # R1: modul riwayat transaksi (Tahap 2)
import undo     # U2: modul stack undo (Tahap 3)

# Array of Struct: seluruh produk disimpan di sini (hilang saat program ditutup)
daftar_produk = []


# ---------------------------------------------------------------
# Fungsi bantu: validasi & format
# ---------------------------------------------------------------
def parse_harga(teks):
    """Ubah teks menjadi float harga. Return (nilai, pesan_error)."""
    try:
        harga = float(teks.strip().replace(",", "."))
    except ValueError:
        return None, "Harga harus berupa angka"

    # float("nan") dan float("inf") lolos float(), jadi dicek manual
    if harga != harga or harga in (float("inf"), float("-inf")):
        return None, "Harga harus berupa angka yang valid"
    if harga <= 0:
        return None, "Harga harus lebih dari 0"
    return harga, None


def parse_stok(teks):
    """Ubah teks menjadi int stok. Return (nilai, pesan_error)."""
    try:
        stok = int(teks.strip())
    except ValueError:
        return None, "Stok harus berupa angka bulat"

    if stok < 0:
        return None, "Stok tidak boleh negatif"
    return stok, None


def format_rupiah(angka):
    """Ubah angka menjadi teks Rupiah, contoh: 15000.0 -> 'Rp 15.000'."""
    if float(angka).is_integer():
        teks = f"{int(angka):,}"
    else:
        teks = f"{angka:,.2f}"
    # Format Python memakai koma sebagai pemisah ribuan, ganti ke gaya Indonesia
    teks = teks.replace(",", "X").replace(".", ",").replace("X", ".")
    return f"Rp {teks}"


def teks_angka(angka):
    """R1: ubah angka ke teks tanpa .0, contoh: 15000.0 -> '15000'."""
    if float(angka).is_integer():
        return str(int(angka))
    return str(angka)


# ---------------------------------------------------------------
# Fungsi pencarian internal
# ---------------------------------------------------------------
def cari_index_by_kode(kode):
    """Cari index produk berdasarkan kode (exact match, tidak peka huruf besar/kecil).
    Return index, atau -1 jika tidak ditemukan."""
    kode_bersih = kode.strip().casefold()
    for index, produk in enumerate(daftar_produk):
        if produk["kode_produk"].casefold() == kode_bersih:
            return index
    return -1


# ---------------------------------------------------------------
# Fungsi inti pengubah data (dipakai oleh fitur F1/F4/F5/F6 dan oleh Undo)
# Fungsi-fungsi ini TIDAK mencatat riwayat dan TIDAK merekam undo.
# ---------------------------------------------------------------
def tambah_inti(produk_baru):
    """Tambahkan produk ke akhir daftar."""
    daftar_produk.append(produk_baru)


def hapus_inti(index):
    """Keluarkan produk pada index dari daftar, lalu kembalikan produk itu."""
    return daftar_produk.pop(index)


def sisip_inti(posisi, item):
    """Sisipkan produk kembali pada posisi (index) tertentu."""
    daftar_produk.insert(posisi, item)


def ubah_stok_inti(item, stok_baru):
    """Ganti stok sebuah produk."""
    item["stok"] = stok_baru


def ubah_harga_inti(item, harga_baru):
    """Ganti harga sebuah produk."""
    item["harga"] = harga_baru


# ---------------------------------------------------------------
# F1: Tambah produk
# ---------------------------------------------------------------
def tambah_produk(kode_produk, nama, kategori, harga, stok):
    """Tambah produk baru ke daftar_produk. Return (berhasil, pesan)."""
    kode_produk = kode_produk.strip()
    nama = nama.strip()
    kategori = kategori.strip()

    # Validasi teks: tidak boleh kosong, kode tidak boleh duplikat
    if not kode_produk:
        return False, "Kode produk tidak boleh kosong"
    if cari_index_by_kode(kode_produk) != -1:
        return False, f"Kode produk '{kode_produk}' sudah digunakan"
    if not nama:
        return False, "Nama produk tidak boleh kosong"
    if not kategori:
        return False, "Kategori tidak boleh kosong"

    # Validasi angka: harga > 0 dan stok bilangan bulat >= 0
    harga_valid, error = parse_harga(harga)
    if error:
        return False, error
    stok_valid, error = parse_stok(stok)
    if error:
        return False, error

    # Semua valid, simpan sebagai satu struct (dict)
    produk_baru = {
        "kode_produk": kode_produk,
        "nama": nama,
        "kategori": kategori,
        "harga": harga_valid,
        "stok": stok_valid,
    }
    tambah_inti(produk_baru)

    # R1: catat riwayat (baris ini hanya tercapai jika semua validasi berhasil)
    riwayat.catat_riwayat(
        "TAMBAH", produk_baru, "-",
        f"stok={stok_valid}; harga={teks_angka(harga_valid)}"
    )
    # U2: rekam aksi ke stack undo
    undo.rekam_undo("TAMBAH", kode_produk, "-")

    return True, f"Produk {nama} berhasil ditambahkan."


# ---------------------------------------------------------------
# F2: Tampilkan semua produk
# ---------------------------------------------------------------
def buat_tabel_produk(daftar):
    """Susun list produk menjadi teks tabel dengan kolom
    No | Kode | Nama | Kategori | Harga | Stok.
    Dipakai F2 dan bisa dipakai ulang oleh F3 (cari produk)."""
    header = ["No", "Kode", "Nama", "Kategori", "Harga", "Stok"]

    # Siapkan baris data dalam bentuk teks
    baris_data = []
    for nomor, produk in enumerate(daftar, start=1):
        baris_data.append([
            str(nomor),
            produk["kode_produk"],
            produk["nama"],
            produk["kategori"],
            format_rupiah(produk["harga"]),
            str(produk["stok"]),
        ])

    # Lebar tiap kolom = teks terpanjang di kolom tersebut (termasuk header)
    lebar = [len(judul) for judul in header]
    for baris in baris_data:
        for i, isi in enumerate(baris):
            lebar[i] = max(lebar[i], len(isi))

    def format_baris(isi):
        # No, Harga, Stok rata kanan; sisanya rata kiri
        rata_kanan = {0, 4, 5}
        kolom = [
            isi[i].rjust(lebar[i]) if i in rata_kanan else isi[i].ljust(lebar[i])
            for i in range(len(isi))
        ]
        return " | ".join(kolom)

    garis = "-+-".join("-" * panjang for panjang in lebar)
    hasil = [format_baris(header), garis]
    hasil.extend(format_baris(baris) for baris in baris_data)
    return "\n".join(hasil)


def tampilkan_semua_produk():
    """Return string tabel semua produk, atau pesan jika data kosong."""
    if not daftar_produk:
        return "Belum ada produk yang tersimpan."
    return buat_tabel_produk(daftar_produk)


# ---------------------------------------------------------------
# F3: Cari produk
# ---------------------------------------------------------------
def cari_produk(mode, kata_kunci):
    """Cari produk berdasarkan kode atau nama.
    Return (berhasil, pesan).
    Kode dicari secara tepat, nama dicari sebagian.
    """
    # Validasi mode pencarian
    mode = mode.strip().casefold()
    if mode not in ("kode", "nama"):
        return False, "Mode pencarian tidak valid. Gunakan 'kode' atau 'nama'."

    # Validasi kata kunci
    kata_kunci = kata_kunci.strip()
    if not kata_kunci:
        return False, "Kata kunci pencarian tidak boleh kosong."

    hasil = []

    if mode == "kode":
        # Kode harus cocok secara tepat
        index = cari_index_by_kode(kata_kunci)
        if index != -1:
            hasil.append(daftar_produk[index])

    elif mode == "nama":
        # Nama mendukung pencarian sebagian dan mengabaikan kapital
        kunci = kata_kunci.casefold()
        for item in daftar_produk:
            if kunci in item["nama"].casefold():
                hasil.append(item)

    # Tampilkan pesan jika tidak ditemukan
    if not hasil:
        return False, (
            f"Produk dengan {mode} '{kata_kunci}' "
            "tidak ditemukan."
        )

    # Susun tabel hasil pencarian
    tabel = buat_tabel_produk(hasil)
    jumlah = len(hasil)

    return True, (
        f"HASIL PENCARIAN BERDASARKAN {mode.upper()}\n"
        f"{tabel}\n\n"
        f"Total produk ditemukan: {jumlah}"
    )


# ---------------------------------------------------------------
# F4: Update stok
# ---------------------------------------------------------------
def update_stok(kode, stok_baru):
    """Memperbarui stok produk dengan nilai baru.
    Return (berhasil, pesan).
    """
    # Validasi kode
    kode = kode.strip()
    if not kode:
        return False, "Kode produk tidak boleh kosong."

    # Pastikan produk tersedia
    index = cari_index_by_kode(kode)
    if index == -1:
        return False, f"Produk dengan kode '{kode}' tidak ditemukan."

    # Validasi stok baru
    if isinstance(stok_baru, str):
        stok_baru = stok_baru.strip()

    if stok_baru == "":
        return False, "Stok baru tidak boleh kosong."

    stok_valid, error = parse_stok(stok_baru)
    if error:
        return False, error

    # Perbarui stok setelah semua validasi berhasil
    item = daftar_produk[index]
    stok_lama = item["stok"]

    ubah_stok_inti(item, stok_valid)

    # R1: catat riwayat
    riwayat.catat_riwayat("UBAH_STOK", item, str(stok_lama), str(stok_valid))
    # U2: rekam aksi ke stack undo (simpan NILAI lama, bukan dict produk)
    undo.rekam_undo("UBAH_STOK", item["kode_produk"], stok_lama)

    return True, (
        f"Stok produk '{item['nama']}' berhasil diperbarui.\n"
        f"Stok sebelumnya : {stok_lama}\n"
        f"Stok sekarang   : {stok_valid}"
    )


# ---------------------------------------------------------------
# F5: Update harga
# ---------------------------------------------------------------
def update_harga(kode, harga_baru):
    """Ganti harga produk dengan nilai baru.
    Return (berhasil, pesan)."""
    kode = kode.strip()
    if not kode:
        return False, "Kode produk tidak boleh kosong"

    index = cari_index_by_kode(kode)
    if index == -1:
        return False, f"Produk dengan kode '{kode}' tidak ditemukan."

    harga_valid, error = parse_harga(harga_baru)
    if error:
        return False, error

    item = daftar_produk[index]
    harga_lama = item["harga"]
    ubah_harga_inti(item, harga_valid)

    # R1: catat riwayat
    riwayat.catat_riwayat("UBAH_HARGA", item,
                          teks_angka(harga_lama), teks_angka(harga_valid))
    # U2: rekam aksi ke stack undo (simpan NILAI lama, bukan dict produk)
    undo.rekam_undo("UBAH_HARGA", item["kode_produk"], harga_lama)

    return True, (f"Harga produk {item['nama']} berhasil diperbarui: "
                  f"{format_rupiah(harga_lama)} menjadi {format_rupiah(harga_valid)}")


# ---------------------------------------------------------------
# F6: Hapus produk
# ---------------------------------------------------------------
def hapus_produk(kode):
    """Hapus produk berdasarkan kode.
    Return (berhasil, pesan)."""

    kode = kode.strip()

    # Validasi: kode tidak boleh kosong
    if not kode:
        return False, "Kode produk tidak boleh kosong."

    # Cari produk berdasarkan kode
    index = cari_index_by_kode(kode)

    # Validasi: produk harus ditemukan
    if index == -1:
        return False, f"Produk dengan kode '{kode}' tidak ditemukan."

    # Simpan data sebelum produk dihapus
    item = daftar_produk[index]
    nama = item["nama"]

    # R1: catat riwayat SEBELUM dihapus (datanya masih dibutuhkan).
    # Fungsi ini hanya dipanggil main.py setelah operator menjawab 'y',
    # jadi pembatalan tidak tercatat.
    riwayat.catat_riwayat(
        "HAPUS", item,
        f"stok={item['stok']}; harga={teks_angka(item['harga'])}", "-"
    )
    # U2: rekam SALINAN produk dan posisinya sebelum dikeluarkan dari daftar
    undo.rekam_undo("HAPUS", item["kode_produk"], item.copy(), posisi=index)

    # Hapus produk dari list
    hapus_inti(index)

    return True, f"Produk {nama} berhasil dihapus dari sistem."