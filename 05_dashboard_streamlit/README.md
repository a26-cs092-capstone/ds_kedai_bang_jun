# Dashboard Stok Kedai Bang Jun (Streamlit)

Dashboard untuk membantu pemilik kedai menjawab tiga pertanyaan sehari-hari:

1. **Bahan apa yang perlu dibeli, dan berapa banyak?** (tab _Stok & daftar belanja_)
2. **Bahan apa yang paling sering rusak atau terbuang?** (tab _Bahan rusak_)
3. **Bagaimana jadwal belanja yang lebih efisien?** (tab _Pola belanja_)

Angka dan aturannya mengikuti hasil EDA di folder `03_eda/`. Semua data dalam proyek ini **sintetis**
(90 hari, 7 Sep - 5 Des 2026), dibuat untuk keperluan capstone.

---

## 1. Isi folder

```
05_dashboard_streamlit/
├── dashboard.py              # seluruh aplikasi (satu file, ada peta baris di bagian atas)
├── requirements.txt          # daftar library
├── .streamlit/
│   ├── config.toml           # tema warna
│   └── secrets.toml.example  # contoh pengaturan koneksi database
├── .env.example              # contoh pengaturan koneksi database (lokal)
├── .gitignore
└── README.md
```

Data contoh untuk mencoba tanpa database ada di folder `02_data_wrangling/`
(`transaksi_stok_...csv` dan `master_bahan_baku_...csv`), jadi tidak perlu disalin ke sini.

## 2. Menjalankan di komputer sendiri

```bash
cd 05_dashboard_streamlit
pip install -r requirements.txt
streamlit run dashboard.py
```

Jalankan dari **dalam folder `05_dashboard_streamlit`** supaya tema di `.streamlit/config.toml` terbaca.

Ada dua sumber data. Dashboard memilih sendiri dengan urutan ini:

| Urutan | Sumber                | Cara                                                   |
| ------ | --------------------- | ------------------------------------------------------ |
| 1      | **File unggahan**     | Sidebar > "Unggah transaksi" dan "Unggah master bahan" |
| 2      | **Database Supabase** | Isi `DATABASE_URL`                                     |

Untuk mencoba cepat tanpa database: unggah dua file CSV dari `02_data_wrangling/`.

**Format file unggahan**

- CSV harus berpemisah **koma** (bukan titik koma). Simpan dari Excel sebagai _CSV UTF-8 (Comma delimited)_.
- Kolom wajib di file transaksi: `transaction_id, transaction_date, ingredient_id, transaction_type, quantity, reason`.
- Nilai `reason` yang dipakai: `PEMBELIAN`, `TERPAKAI`, `RUSAK`. Nilai `transaction_type`: `MASUK` / `KELUAR`.
- File master bahan: `ingredient_id, ingredient_name, category, stock_unit`.

## 3. Menghubungkan ke database (Supabase / PostgreSQL)

Dashboard **hanya membaca** data. Yang dibaca:

| Objek                  | Kolom yang dipakai                                                                                                                    |
| ---------------------- | ------------------------------------------------------------------------------------------------------------------------------------- |
| tabel `bahan_baku`     | `ingredient_id, ingredient_name, category, stock_unit, source_status, notes, stok_minimum, is_aktif`                                  |
| tabel `transaksi_stok` | `transaction_id, transaction_date, ingredient_id, transaction_type, quantity, unit, reason, data_source, is_synthetic, assumption_id` |
| view `v_stok_bahan`    | `ingredient_id` + kolom stok saat ini (mis. `stok_saat_ini`). Jika view tidak ada, stok dihitung dari seluruh transaksi               |

Isi `DATABASE_URL` dengan salah satu cara:

- **Lokal:** salin `.env.example` menjadi `.env`, isi nilainya.
- **Streamlit Community Cloud:** menu _Settings > Secrets_, tempel isi `.streamlit/secrets.toml.example`.
- **Server sendiri:** set sebagai environment variable `DATABASE_URL`.

Saran: pakai akun database **read-only** khusus dashboard. Data di-cache 60 detik; tombol
**Muat ulang data** di halaman memaksa ambil ulang.

## 4. Cara dashboard menentukan status stok

| Istilah           | Cara hitung                                                                                                                      |
| ----------------- | -------------------------------------------------------------------------------------------------------------------------------- |
| Pemakaian harian  | total `TERPAKAI` pada periode / jumlah hari periode                                                                              |
| Batas minimum     | `stok_minimum` dari database bila diisi; bila kosong = pemakaian harian x cadangan hari (default 1 hari, bisa diubah di sidebar) |
| Titik beli ulang  | pemakaian harian tertinggi + batas minimum                                                                                       |
| **Segera Beli**   | stok <= batas minimum                                                                                                            |
| **Menipis**       | stok <= titik beli ulang                                                                                                         |
| **Aman**          | selain itu                                                                                                                       |
| Saran jumlah beli | kebutuhan sampai belanja berikutnya, dibulatkan ke atas sesuai kemasan beli yang biasa (median)                                  |

Tab _Bahan rusak_: menghitung kejadian `RUSAK` per bahan; target = turun 50% dari total kejadian
(pada data contoh 90 hari: 68 kejadian, target maksimal 34).
Tab _Pola belanja_: kategori diurutkan dari paling sering dibeli sampai mencapai 80%, lalu
mensimulasikan jadwal belanja gabungan (4x, 3x, 2x seminggu) untuk bahan non-harian.
Pembelian hanya dimajukan, tidak pernah ditunda, supaya bahan tetap segar.

## 5. Untuk tim Full-Stack: cara memakai dashboard ini

Dashboard ini berdiri sendiri (aplikasi Streamlit) dan dibuat fleksibel. Tim FS bebas memilih:

**Opsi A - Jadikan dashboard utama.** Tampilkan di halaman _Dashboard_ lewat `<iframe>`.
Bagian "Ringkasan kondisi kedai" (kartu angka, donut status, aktivitas 7 hari) sudah ada di dalamnya.

**Opsi B - Halaman/menu terpisah.** Tambahkan menu atau tombol (mis. "Analisis Stok") yang membuka
halaman berisi iframe yang sama, atau membuka tautan di tab baru. Jika web FS sudah punya kartu
ringkasan sendiri, pakai `?mode=ds` supaya tidak double.

**Opsi C - Tidak digunakan dalam website.** Hanya untuk keperluan Side Quest DS

Parameter URL:

| Parameter     | Fungsi                                                             |
| ------------- | ------------------------------------------------------------------ |
| `?embed=true` | menyembunyikan header & footer Streamlit agar rapi di dalam iframe |
| `?mode=ds`    | menyembunyikan blok ringkasan FS, hanya tampil 3 tab analisis      |
| keduanya      | `?embed=true&mode=ds`                                              |

Contoh iframe:

```html
<iframe
  src="https://ALAMAT-DASHBOARD.streamlit.app/?embed=true&mode=ds"
  style="width:100%; height:1400px; border:0;"
  title="Dashboard Analisis Stok"
>
</iframe>
```

Menghapus blok FS dari kode: set `TAMPILKAN_RINGKASAN_FS = False` di `dashboard.py` (sekitar baris 53),
atau hapus bagian "BLOK FS" (lihat peta baris di bagian atas file).

**Yang perlu disiapkan FS:**

1. `DATABASE_URL` (akun read-only) untuk dashboard.
2. Nama tabel/kolom sesuai bagian 3. Jika skema berubah, kabari DS karena query ada di satu fungsi (`load_data_from_supabase`).
3. Tempat menjalankan dashboard (Streamlit Community Cloud, atau server sendiri dengan `streamlit run dashboard.py`).
4. Bila di-deploy di Community Cloud: `.streamlit/config.toml` dibaca dari **root repo**, jadi salin
   file itu ke `.streamlit/` di root repo agar tema warna ikut terbaca.

Setelah terpasang, cek bahwa halaman benar-benar tampil di dalam iframe web FS
(beberapa hosting membatasi embed).

## 6. Catatan dan batasan

- Data sintetis; angka hanya untuk simulasi.
- Status stok memakai aturan batas minimum dan titik beli ulang di atas. Aturan ini berbeda dari label
  model ML (berbasis sisa hari stok: SEGERA_BELI <= 2 hari, MENIPIS 2-5 hari), jadi hasilnya bisa tidak persis sama.
- Stok saat ini diambil dari view/seluruh riwayat (tidak ikut filter periode); pemakaian, bahan rusak, dan pola belanja mengikuti filter periode.
- Koneksi database baru diuji dengan data contoh; uji ulang saat tersambung ke database FS yang sebenarnya.

## 7. Masalah umum

| Gejala                                   | Penyebab / solusi                                                                    |
| ---------------------------------------- | ------------------------------------------------------------------------------------ |
| "Database Supabase belum bisa dihubungi" | `DATABASE_URL` belum diisi. Coba unggah CSV sebagai pengganti                        |
| "Kolom berikut tidak ditemukan"          | file unggahan kurang kolom wajib (bagian 2)                                          |
| Semua data jadi 1 kolom                  | CSV berpemisah titik koma; simpan ulang dengan koma                                  |
| Warna tema tidak berubah                 | `streamlit run` dijalankan dari folder lain; jalankan dari `05_dashboard_streamlit/` |
