# Sistem Manajemen Toko / Inventori

Program berbasis **Command Line Interface (CLI)** untuk mengelola data produk toko, dibangun dengan Python menggunakan empat struktur data: **Array of Struct** (Tahap 1), **Doubly Linked List** (Tahap 2), **Stack** (Tahap 3), dan **Queue** (Tahap 4).

> **Project Semester Algoritma dan Struktur Data, Tahap 1 sampai 4**
> Sistem Informasi, FTI Universitas Merdeka Malang · Semester 3 · Tahun Ajaran 2026/2027
> Dosen Pengampu: Amadea Permana

---

## Kelompok 4

| No | Nama Lengkap | NIM |
| --- | --- | --- |
| 1 | Livia Agistina Afrizal | 25083000077 |
| 2 | Karuniansyah Daryawan P. L. | 25083000083 |
| 3 | Muhammad Irsyad Firmansyah | 25083000094 |
| 4 | Alifianda Nur Mahardika | 25083000099 |

---

## Deskripsi Sistem

Sistem ini membantu operator toko (pemilik atau admin) mengelola produk tanpa pencatatan manual di buku. Selain mengelola data produk, sistem mencatat riwayat setiap perubahan, bisa membatalkan kesalahan, dan melayani pelanggan sesuai urutan antrean.

| Tahap | Kemampuan | Struktur Data |
| --- | --- | --- |
| 1 | Kelola data produk (tambah, tampil, cari, update stok dan harga, hapus) | Array of Struct (list of dict) |
| 2 | Riwayat transaksi | Doubly Linked List dengan `tail` |
| 3 | Undo aksi terakhir | Stack |
| 4 | Antrean checkout pelanggan | Queue |

Data produk disimpan di memori sebagai list yang berisi dictionary dengan lima atribut:

| Atribut | Tipe | Contoh | Aturan |
| --- | --- | --- | --- |
| `kode_produk` | `str` | `"PRD001"` | Unik, tidak boleh kosong, pengecekan tidak membedakan huruf besar/kecil |
| `nama` | `str` | `"Minyak Goreng 1L"` | Tidak boleh kosong |
| `kategori` | `str` | `"Sembako"` | Tidak boleh kosong |
| `harga` | `float` | `15000.0` | Angka lebih dari 0 |
| `stok` | `int` | `50` | Bilangan bulat, tidak negatif |

> **Catatan:** seluruh data (produk, riwayat, stack undo, antrean) hanya berada di memori dan akan hilang saat program ditutup, sesuai ketentuan brief.

---

## Cara Menjalankan

**Prasyarat:** Python 3 terpasang. Tidak memerlukan library eksternal (hanya Python standar).

```bash
# 1. Clone repository
git clone https://github.com/25083000099-Alifianda/asd-project-tokoo-kelompok4.git

# 2. Masuk ke folder project
cd asd-project-tokoo-kelompok4

# 3. Pindah ke branch develop
git checkout develop

# 4. Jalankan program
python main.py
```

Setelah program berjalan, pilih menu dengan mengetik angka lalu tekan Enter. Setelah satu fitur selesai, program kembali ke menu utama sampai memilih `0` (Keluar).

```text
--------------------------------------------
                 MENU UTAMA
--------------------------------------------
1.  Tambah Produk Baru
2.  Tampilkan Semua Produk
3.  Cari Produk
4.  Update Stok Produk
5.  Update Harga Produk
6.  Hapus Produk
7.  Tampilkan Riwayat Transaksi
8.  Riwayat per Produk
9.  Riwayat Terbaru
10. Undo Aksi Terakhir
11. Lihat Aksi Terakhir
12. Masuk Antrean Checkout
13. Layani Pelanggan Terdepan
14. Lihat Antrean
0.  Keluar
--------------------------------------------
Pilih menu (0-14):
```

---

## Fitur yang Sudah Ada

### Tahap 1: Data Produk (Array of Struct)

| Kode | Menu | Fitur | Fungsi | Keterangan |
| --- | --- | --- | --- | --- |
| F1 | 1 | Tambah Produk Baru | `tambah_produk()` | Validasi kode (tidak kosong, tidak duplikat), nama, kategori, harga, dan stok |
| F2 | 2 | Tampilkan Semua Produk | `tampilkan_semua_produk()` | Tabel dengan kolom No, Kode, Nama, Kategori, Harga, Stok; lebar kolom menyesuaikan isi |
| F3 | 3 | Cari Produk | `cari_produk()` | Berdasarkan kode (exact match) atau nama (partial match, tidak peka huruf besar/kecil) |
| F4 | 4 | Update Stok | `update_stok()` | Mengganti stok dengan nilai baru, menampilkan stok sebelumnya dan sekarang |
| F5 | 5 | Update Harga | `update_harga()` | Menampilkan harga lama dan harga baru dalam format Rupiah |
| F6 | 6 | Hapus Produk | `hapus_produk()` | Menghapus produk berdasarkan kode, dengan konfirmasi (y/n) |

### Tahap 2: Riwayat Transaksi (Doubly Linked List)

| Kode | Menu | Fitur | Fungsi | Keterangan |
| --- | --- | --- | --- | --- |
| R1 | otomatis | Catat riwayat | `catat_riwayat()` | Mencatat aksi yang **berhasil** dari F1, F4, F5, F6 (juga UNDO dan CHECKOUT) sebagai node baru di akhir list lewat `tail` |
| R2 | 7 | Tampilkan seluruh riwayat | `tampilkan_semua_riwayat()` | Tabel dari yang paling lama, disertai ringkasan jumlah per jenis aksi |
| R3 | 8 | Riwayat per produk | `tampilkan_riwayat_produk()` | Semua riwayat satu produk berdasarkan kode; produk yang sudah dihapus tetap bisa dicari |
| R4 | 9 | Riwayat terbaru | `tampilkan_riwayat_terbaru()` | Menampilkan N riwayat terakhir, dari terbaru ke terlama (menelusuri dari `tail` lewat `prev`) |

Jenis aksi di riwayat: `TAMBAH`, `UBAH_STOK`, `UBAH_HARGA`, `HAPUS`, `UNDO`, dan `CHECKOUT`. Riwayat **hanya bertambah**: catatan lama tidak pernah diubah atau dihapus. Aksi yang gagal atau dibatalkan tidak dicatat.

### Tahap 3: Undo (Stack)

| Kode | Menu | Fitur | Fungsi | Keterangan |
| --- | --- | --- | --- | --- |
| U1 | - | Modul Stack | `class Stack` | Operasi `push`, `pop`, `peek`, `is_empty`, `size`; tidak crash saat kosong |
| U2 | otomatis | Rekam aksi | `rekam_undo()` | Merekam aksi berhasil dari F1, F4, F5, F6 sebagai entri di stack |
| U3 | 10 | Undo aksi terakhir | `undo_terakhir()` | Membatalkan aksi teratas (LIFO); produk yang dihapus kembali ke posisi semula |
| U4 | otomatis | Catat Undo ke riwayat | `catat_riwayat()` | Undo yang berhasil dicatat sebagai `UNDO (aksi yang dibatalkan)` |
| U5 | 11 | Lihat aksi terakhir | `lihat_aksi_terakhir()` | Menampilkan jumlah aksi yang bisa dibatalkan dan aksi teratas, tanpa membatalkan |

Data yang direkam per aksi (`data_pulih`): `"-"` untuk TAMBAH, stok lama untuk UBAH_STOK, harga lama untuk UBAH_HARGA, dan salinan produk beserta posisinya untuk HAPUS.

### Tahap 4: Antrean Checkout (Queue)

| Kode | Menu | Fitur | Fungsi | Keterangan |
| --- | --- | --- | --- | --- |
| Q1 | - | Modul Queue | `class Queue` | Operasi `enqueue`, `dequeue`, `front`, `is_empty`, `size`, dan `to_list` (khusus tampilan) |
| Q2 | 12 | Masuk antrean | `masuk_antrean()` | Pelanggan mendaftar dengan nama dan keranjang (kode produk dan jumlah) |
| Q3 | 13 | Layani pelanggan terdepan | `periksa_terdepan()`, `proses_checkout()` | Menampilkan keranjang dan total, meminta konfirmasi (y/n), lalu mengurangi stok |
| Q4 | otomatis | Catat checkout ke riwayat | `catat_riwayat()` | Satu catatan `CHECKOUT` per jenis produk di keranjang |
| Q5 | otomatis | Kosongkan stack undo | `kosongkan_undo()` | Setiap checkout yang berhasil mengosongkan stack undo |
| Q6 | 14 | Lihat antrean | `lihat_antrean()` | Tabel semua pelanggan yang menunggu dan pelanggan terdepan |

Aturan penting Tahap 4:

- **FIFO:** pelanggan yang paling lama menunggu dilayani lebih dulu. Pelanggan terdepan dilihat dengan `front()`, dan baru dikeluarkan dengan `dequeue()` setelah konfirmasi `y` atau saat gagal divalidasi. Jawaban `n` membuat pelanggan tetap di depan.
- **Keranjang hanya menyimpan kode produk dan jumlah.** Harga dan stok selalu dibaca dari data produk saat pelanggan dilayani, karena bisa berubah selama pelanggan menunggu.
- **Semua atau tidak sama sekali:** semua item keranjang diperiksa dulu (produk masih ada, stok cukup). Stok baru dikurangi setelah semuanya lolos dan operator menjawab `y`. Jika ada satu item bermasalah, transaksi gagal total tanpa mengubah stok dan tanpa catatan riwayat.
- **Nomor antrean** naik hanya jika pelanggan berhasil masuk dan tidak dipakai ulang walau antrean sudah kosong.
- **Checkout adalah titik final:** checkout tidak direkam ke stack undo, dan checkout yang berhasil mengosongkan stack undo supaya Undo tidak mengembalikan stok lama.

### Validasi Input

- Kode produk tidak boleh kosong dan tidak boleh duplikat (tidak membedakan huruf besar/kecil).
- Nama dan kategori tidak boleh kosong.
- Harga harus berupa angka dan lebih dari 0 (koma desimal diterima; `nan` dan `inf` ditolak). Ketik harga tanpa pemisah ribuan, misalnya `15000`.
- Stok harus bilangan bulat dan tidak negatif (nilai desimal seperti `1.5` ditolak).
- Kode produk pada fitur cari, update, hapus, dan keranjang antrean harus ada di sistem.
- Jumlah pada keranjang antrean harus bilangan bulat lebih dari 0, tidak melebihi stok, dan produk yang sama tidak boleh dimasukkan dua kali dalam satu keranjang.
- Jumlah N pada riwayat terbaru harus bilangan bulat lebih dari 0.

---

## Struktur Data yang Digunakan

| Struktur Data | Dipakai untuk | File | Alasan |
| --- | --- | --- | --- |
| Array of Struct (list of dict) | Data produk | `produk.py` | Data produk berbentuk tabel dengan atribut tetap |
| Doubly Linked List (`head` dan `tail`) | Riwayat transaksi | `riwayat.py` | Riwayat terus bertambah di belakang (tambah di `tail` cepat) dan R4 perlu menelusuri dari catatan terbaru lewat `prev` |
| Stack (LIFO) | Undo | `undo.py` | Yang dibatalkan harus aksi paling baru lebih dulu |
| Queue (FIFO) | Antrean checkout | `antrean.py` | Pelanggan dilayani sesuai urutan datang |

Kompleksitas operasi utama:

| Operasi | Big O |
| --- | --- |
| Stack: `push`, `pop`, `peek`, `is_empty`, `size` | O(1) |
| Queue: `enqueue`, `dequeue`, `front`, `is_empty`, `size` | O(1) |
| Queue: `to_list` | O(n) |
| Doubly Linked List: `insert_akhir` (lewat `tail`) | O(1) |
| Riwayat: tampilkan semua, per produk | O(n) |
| Riwayat: N terbaru | O(N) |
| Mencari produk berdasarkan kode | O(n) |

---

## Struktur Folder

```text
asd-project-tokoo-kelompok4/
|-- main.py        # Entry point dan menu utama (menu 0 sampai 14)
|-- produk.py      # Tahap 1: data produk, F1 sampai F6, fungsi inti pengubah data
|-- riwayat.py     # Tahap 2: Doubly Linked List dan fitur R1 sampai R4
|-- undo.py        # Tahap 3: class Stack dan fitur U1 sampai U5
|-- antrean.py     # Tahap 4: class Queue dan fitur Q1 sampai Q6
|-- .gitignore
`-- README.md      # Dokumentasi proyek
```

- **`main.py`** adalah titik masuk program. Berisi perulangan menu, membaca input operator, dan memanggil fungsi fitur.
- **`produk.py`** berisi list `daftar_produk`, fungsi bantu (`parse_harga`, `parse_stok`, `format_rupiah`, `teks_angka`, `cari_index_by_kode`, `buat_tabel_produk`), fungsi inti pengubah data (`tambah_inti`, `hapus_inti`, `sisip_inti`, `ubah_stok_inti`, `ubah_harga_inti`), dan enam fungsi fitur.
- **`riwayat.py`** berisi class `Node` dan `DoublyLinkedList`, `catat_riwayat()`, serta tampilan riwayat (R2, R3, R4).
- **`undo.py`** berisi class `Stack`, `rekam_undo()`, `undo_terakhir()`, `lihat_aksi_terakhir()`, dan `kosongkan_undo()`.
- **`antrean.py`** berisi class `Queue`, fungsi masuk antrean, layani pelanggan, dan lihat antrean.

**Aturan import:** `antrean.py` boleh meng-import `produk`, `riwayat`, dan `undo`, tetapi tidak sebaliknya. `main.py` memanggil semua modul. Fungsi inti (`*_inti`) di `produk.py` mengubah data tanpa mencatat riwayat dan tanpa merekam undo, sehingga bisa dipakai oleh Undo dan Checkout tanpa efek samping.

---

## Contoh Alur Singkat

1. Tambah produk `PRD001 / Minyak Goreng 1L / Sembako / 15000 / 50` (menu 1).
2. Ubah stok menjadi 40 (menu 4), lalu batalkan dengan Undo (menu 10). Stok kembali menjadi 50.
3. Daftarkan pelanggan Rina dengan `PRD001` sebanyak 2 ke antrean (menu 12).
4. Layani Rina (menu 13, jawab `y`): total Rp 30.000, stok menjadi 48, stack undo dikosongkan.
5. Lihat riwayat (menu 7): tercatat TAMBAH, UBAH_STOK, UNDO (UBAH_STOK), dan CHECKOUT.

---

## Pembagian Tugas

### Tahap 1

| Anggota | Bagian yang Dikerjakan | File / Fungsi |
| --- | --- | --- |
| **Muhammad Irsyad Firmansyah** | F1 Tambah Produk beserta seluruh validasi input dan F2 Tampilkan Semua Produk | `produk.py`: `tambah_produk()`, `parse_harga()`, `parse_stok()`, `tampilkan_semua_produk()`, `buat_tabel_produk()` |
| **Alifianda Nur Mahardika** | F3 Cari Produk, F4 Update Stok, dan README | `produk.py`: `cari_produk()`, `cari_index_by_kode()`, `format_rupiah()`, `update_stok()` · `README.md` |
| **Livia Agistina Afrizal** | F5 Update Harga dan penyusunan laporan | `produk.py`: `update_harga()` |
| **Karuniansyah Daryawan P. L.** | F6 Hapus Produk dan menu utama | `produk.py`: `hapus_produk()` · `main.py`: `tampilkan_menu_utama()`, `main()` |

### Tahap 2: Riwayat Transaksi

| Anggota | Bagian yang Dikerjakan | File / Fungsi |
| --- | --- | --- |
| **Muhammad Irsyad Firmansyah** | Struktur data: `Node`, `DoublyLinkedList` | `riwayat.py` |
| **Muhammad Irsyad Firmansyah** | R1 Catat riwayat dan penyambungan ke F1, F4, F5, F6 | `riwayat.py`: `catat_riwayat()` · `produk.py` |
| **Muhammad Irsyad Firmansyah** | R2, R3 dan menu 7, 8 | `riwayat.py`: `tampilkan_semua_riwayat()`, `tampilkan_riwayat_produk()` · `main.py` |
| **Alifianda Nur Mahardika** | R4 Riwayat terbaru dan menu 9 | `riwayat.py`: `tampilkan_riwayat_terbaru()`, `iter_mundur()` · `main.py` |

### Tahap 3: Undo

| Anggota | Bagian yang Dikerjakan | File / Fungsi |
| --- | --- | --- |
| **Alifianda Nur Mahardika** | U1 `Stack` dan U2 Rekam aksi beserta fungsi inti pengubah data | `undo.py`: `Stack`, `rekam_undo()` · `produk.py`: fungsi `*_inti` |
| **Alifianda Nur Mahardika** | U3 Undo, U4 catatan UNDO di riwayat, dan menu 10 | `undo.py`: `undo_terakhir()` · `riwayat.py`: `teks_aksi()` · `main.py` |
| **Livia Agistina Afrizal** | U5 Lihat aksi terakhir dan menu 11 | `undo.py`: `lihat_aksi_terakhir()` · `main.py` |

### Tahap 4: Antrean Checkout

| Anggota | Bagian yang Dikerjakan | File / Fungsi |
| --- | --- | --- |
| **Livia Agistina Afrizal** | Q1 `Queue`, Q2 Masuk antrean, dan menu 12 | `antrean.py`: `Queue`, `masuk_antrean()`, `tambah_item_keranjang()` · `main.py` |
| **Karuniansyah Daryawan P. L.** | Q3 Layani pelanggan, Q4 catat CHECKOUT, Q5 kosongkan undo, dan menu 13 | `antrean.py`: `periksa_terdepan()`, `proses_checkout()` · `undo.py`: `kosongkan_undo()` · `main.py` |
| **Karuniansyah Daryawan P. L.** | Q6 Lihat antrean dan menu 14 | `antrean.py`: `lihat_antrean()` · `main.py` |
---

## Tahapan Project

| Tahap | Pengembangan | Status |
| --- | --- | --- |
| 1 | Data produk dengan Array of Struct (F1 sampai F6) | Selesai |
| 2 | Riwayat transaksi dengan Doubly Linked List (R1 sampai R4) | Selesai |
| 3 | Fitur undo dengan Stack (U1 sampai U5) | Selesai |
| 4 | Antrean checkout dengan Queue (Q1 sampai Q6) | Selesai |

---

<sub>Algoritma dan Struktur Data · Sistem Informasi, FTI Unmer Malang · 2026/2027</sub>