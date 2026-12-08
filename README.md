# Kedai Bang Jun — Data Science

> **Semua data di repo ini adalah data simulasi (sintetis), bukan data asli kedai.** Owner belum memiliki catatan stok, sehingga tim membuat data contoh selama 90 hari (7 September – 5 Desember 2026) berdasarkan wawancara dan perkiraan dari daftar menu. Data ini dipakai untuk menguji aplikasi, analisis, dan model. Hasilnya belum menggambarkan kondisi kedai yang sebenarnya.

Repo ini berisi pekerjaan tim Data Science untuk aplikasi pencatatan stok bahan baku Kedai Bang Jun: penyiapan data, analisis untuk menjawab pertanyaan bisnis, dataset dan model prediksi status stok, serta dataset foto nota untuk fitur Gen AI.

## Peta Repo

```text
.
├── README.md                         ← file ini
├── 01_business_understanding/           ← masalah UMKM dan pertanyaan bisnis
├── 02_data_wrangling/                   ← pembersihan dan pemeriksaan data stok
│   ├── data_wrangling.ipynb
│   └── hasil_wrangling/              (hasil_wrangling.xlsx + csv/)
├── 03_eda/                              ← analisis 3 pertanyaan bisnis
│   ├── eda.ipynb
│   ├── laporan_eda.md
│   └── hasil_eda/                    (hasil_eda.xlsx + csv/ + grafik)
└── 04_modeling_stok/      ← dataset model dan pemodelan (lihat README di dalamnya)
    ├── 00_INPUT/                     (data stok, menu, dan nota)
    ├── 01_NOTEBOOK/
    ├── 02_OUTPUT/                    (dataset prediksi, train, test)
    └── 03_MODELING/                  (model dan laporan pemodelan)
```

## Data yang Tersedia

| Data           | Lokasi                                                                                 | Isi                                                                                         |
| -------------- | -------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------- |
| Transaksi stok | `Kedai_Bang_Jun_Data_Science/00_INPUT/transaksi_stok_kedai_bang_jun_90_hari_final.csv` | 4.800 transaksi keluar-masuk stok, 69 bahan, 90 hari                                        |
| Master bahan   | `.../00_INPUT/master_bahan_baku_kedai_bang_jun_final.csv`                              | Nama, kategori, satuan, dan sumber informasi tiap bahan                                     |
| Kamus asumsi   | `.../00_INPUT/kamus_assumption_id_kedai_bang_jun.csv`                                  | Arti setiap kode `assumption_id`                                                            |
| Menu           | `.../00_INPUT/[folder menu]/`                                                          | `master_menu.csv` dan `resep_menu_sintetis.csv` (takaran perkiraan, bukan resep dari owner) |
| Nota           | `.../00_INPUT/[folder nota]/`                                                          | 192 foto nota, 4 tabel anotasi, dan `petunjuk.txt`                                          |

## Cara Menjalankan

**Analisis stok (wrangling dan EDA)**

1. Jalankan `data_wrangling/data_wrangling.ipynb` (Run All). Hasilnya tersimpan di `data_wrangling/hasil_wrangling/`.
2. Jalankan `eda/eda.ipynb` (Run All). Hasilnya tersimpan di `eda/hasil_eda/`.

**Dataset model dan pemodelan:** ikuti README di `Kedai_Bang_Jun_Data_Science/`.

Library: pandas, NumPy, matplotlib, openpyxl, scikit-learn, dan joblib.

## Untuk Full-stack (FS)

| Kebutuhan                           | File                                                                                                                                |
| ----------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------- |
| Isi tabel transaksi di database uji | `transaksi_stok_kedai_bang_jun_90_hari_final.csv`                                                                                   |
| Isi tabel bahan                     | `master_bahan_baku_kedai_bang_jun_final.csv`                                                                                        |
| Fitur pengingat stok                | `eda/hasil_eda/hasil_eda.xlsx`, sheet `p2_jadwal_usulan` (titik beli ulang dan jumlah beli untuk 5 bahan utama)                     |
| Dashboard                           | `data_wrangling/hasil_wrangling/` (`saldo_harian`, `pemakaian_harian`) dan `eda/hasil_eda/` (`p1_bahan_rusak`, `p3_pareto_90_hari`) |

**Pilihan nilai kolom**

- `transaction_type`: `MASUK`, `KELUAR`
- `reason`: `STOK_AWAL`, `PEMBELIAN` (masuk), `TERPAKAI`, `RUSAK` (keluar)
- `is_synthetic`: selalu `True` di data ini.

Aplikasi menghitung saldo sendiri dari transaksi, jadi tabel `saldo_harian` hanya dipakai untuk dashboard atau pengecekan.

## Untuk AI Engineer (AE)

### a. Prediksi status stok (klasifikasi)

| Item                             | Keterangan                                                                                                               |
| -------------------------------- | ------------------------------------------------------------------------------------------------------------------------ |
| Data                             | `Kedai_Bang_Jun_Data_Science/02_OUTPUT/train.csv` (4.262 baris) dan `test.csv` (1.863 baris), dibagi berdasarkan tanggal |
| Target                           | `target_stock_status_next_day`: `AMAN`, `MENIPIS`, `SEGERA_BELI` (status stok besok)                                     |
| **Jangan dipakai sebagai fitur** | Semua kolom berawalan `target_`, termasuk `target_days_of_stock_next_day` dan `target_label_basis_next_day`              |
| Model yang sudah ada             | `03_MODELING/model_status_stok_h1.joblib` (Random Forest)                                                                |
| Hasil di data test               | Accuracy 0,826; Macro F1 0,694. Kelas `SEGERA_BELI`: precision 0,379, recall 0,674                                       |
| Detail                           | `03_MODELING/Laporan_Pemodelan_ML.md`                                                                                    |

Hal yang perlu diperhatikan:

- Label dibuat dari aturan simulasi (stok ≤ 2 hari = `SEGERA_BELI`, > 2–5 hari = `MENIPIS`), jadi model mempelajari aturan itu, bukan kondisi nyata kedai.
- Ayam fillet dibeli setiap hari, sehingga hampir selalu berlabel `SEGERA_BELI`. Ini menaikkan nilai metrik.

### b. Gen AI: membaca nota

| Item                      | Keterangan                                                                                            |
| ------------------------- | ----------------------------------------------------------------------------------------------------- |
| Foto                      | 192 foto nota (`IMG001.jpg` – `IMG192.jpg`)                                                           |
| `ground_truth_revisi.csv` | 1.230 baris. Isi tiap barang di nota: nama sesuai tulisan, nama standar, kategori, jumlah, dan satuan |
| `indeks_foto_revisi.csv`  | Menghubungkan ID foto, nama file, dan tanggal nota                                                    |
| `master_bahan_revisi.csv` | 142 nama standar beserta kategorinya                                                                  |
| `variasi_nama_revisi.csv` | 300 variasi tulisan yang dipetakan ke nama standar                                                    |

Hal yang perlu diperhatikan:

- Pakai hanya baris dengan `status_label` = **"Anotasi sebelumnya"** (sudah dicek sesuai foto) untuk evaluasi. Baris "Perlu cek" masih ambigu.
- Nama dan satuan ditulis persis seperti di nota, termasuk typo dan singkatan (`ltr`, `btl`, `bks`).
- Penjelasan lengkap ada di `petunjuk.txt` di folder nota.

## Hasil Utama

Temuan dan rekomendasi untuk 3 pertanyaan bisnis ada di **[`eda/laporan_eda.md`](eda/laporan_eda.md)**:

1. Bahan yang paling sering rusak adalah sayuran, yaitu 85% dari 68 kejadian.
2. Aturan "cek stok saat tutup, beli besok kalau sudah sedikit" menghilangkan hari stok di bawah batas aman (24 kali menjadi 0).
3. Belanja bahan selain ayam cukup 4 kali seminggu, sehingga hari belanja berkurang 40%.

Hasil model ada di `Kedai_Bang_Jun_Data_Science/03_MODELING/Laporan_Pemodelan_ML.md`.

## Keterbatasan

- Semua transaksi stok adalah simulasi. 56 dari 69 bahan masih berupa perkiraan dan belum dikonfirmasi owner.
- Batas stok aman, ambang label 2 dan 5 hari, serta jadwal belanja adalah asumsi tim, bukan ketetapan owner.
- Analisis dan model perlu dijalankan ulang setelah aplikasi mencatat data asli.
