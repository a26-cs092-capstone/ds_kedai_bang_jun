# Kedai Bang Jun — Data Science & Machine Learning

## Ringkasan proyek

Paket ini memuat input final, notebook Google Colab, hasil pengolahan stok, serta artefak pemodelan Machine Learning. Alur kerja disusun dari validasi input hingga evaluasi klasifikasi status persediaan satu hari ke depan.

**Periode data:** 7 September–5 Desember 2026 (90 hari)  
**Master:** 69 bahan baku · 6 kolom  
**Transaksi:** 4.800 baris · 10 kolom  
**Status sumber transaksi:** seluruhnya sintetis/simulasi.

> **Integritas input:** file di `00_INPUT/` adalah versi final dan tidak boleh diedit di dalam proses notebook. Notebook memeriksa SHA-256 sebelum dan sesudah pengolahan. Jika hash tidak cocok, proses dihentikan.

## Struktur folder

```text
Kedai_Bang_Jun_Data_Science/
├── README.md
├── 00_INPUT/
│   ├── master_bahan_baku_kedai_bang_jun_final.csv
│   ├── transaksi_stok_kedai_bang_jun_90_hari_final.csv
│   └── kamus_assumption_id_kedai_bang_jun.csv
├── 01_NOTEBOOK/
│   └── Kedai_Bang_Jun_Data_Science.ipynb
├── 02_OUTPUT/
│   ├── feature_target_status_stok_harian.csv
│   ├── dataset_prediksi_status_stok_h1.csv
│   ├── train.csv
│   └── test.csv
└── 03_MODELING/
    ├── model_status_stok_h1.joblib
    └── Laporan_Pemodelan_ML.md
```

## Fungsi setiap folder

| Folder/file    | Isi dan fungsi                                                                                                         |
| -------------- | ---------------------------------------------------------------------------------------------------------------------- |
| `00_INPUT/`    | Tiga input tetap: master bahan baku, transaksi stok, dan kamus asumsi simulasi.                                        |
| `01_NOTEBOOK/` | Satu notebook untuk validasi, snapshot, feature engineering, pelabelan, split waktu, eksperimen, evaluasi, dan ekspor. |
| `02_OUTPUT/`   | Empat dataset hasil pengolahan untuk analisis, aplikasi, dan eksperimen model.                                         |
| `03_MODELING/` | Pipeline model terpilih dan satu laporan evaluasi yang merangkum pemilihan serta hasil test.                           |

## Ringkasan proses dan hasil

1. **Validasi input:** memeriksa struktur kolom, jumlah bahan/transaksi, ID unik, keterhubungan ID bahan, konsistensi satuan, kuantitas positif, jenis transaksi, periode, penanda sintetis, dan `assumption_id`.
2. **Snapshot harian:** membentuk 69 bahan × 90 hari = 6.210 baris. Saldo akhir dihitung dari stok awal + pembelian − pemakaian − kerusakan.
3. **Feature engineering:** menghitung pemakaian rata-rata 7 dan 30 hari, acuan pemakaian, days of stock, dan fitur kalender.
4. **Pelabelan:** status `SEGERA_BELI` untuk cakupan stok ≤ 2 hari, `MENIPIS` untuk > 2 sampai 5 hari, dan `AMAN` untuk > 5 hari. Jika histori pemakaian belum cukup, label tidak dipaksakan. Batas 2 dan 5 hari merupakan asumsi simulasi, bukan batas yang dikonfirmasi pemilik.
5. **Prediksi H+1:** fitur berasal dari hari ke-t dan target adalah status hari ke-(t+1). Dataset berisi 6.141 pasangan tanggal-bahan; sampel tanpa target yang dapat diberi label tidak dimasukkan ke train/test.
6. **Split waktu:** 4.262 sampel train dan 1.863 sampel test. Train menggunakan periode target yang lebih awal, test periode yang lebih baru.
7. **Modeling:** membandingkan baseline mayoritas, baseline persistensi, Decision Tree, Logistic Regression, dan Random Forest. Pemilihan model dilakukan berdasarkan Macro F1 pada validasi temporal di dalam train. Test hanya untuk evaluasi akhir.

## Kolom penting

**Master:** `ingredient_id`, `ingredient_name`, `category`, `stock_unit`, `source_status`, `notes`.

**Transaksi:** `transaction_id`, `transaction_date`, `ingredient_id`, `transaction_type`, `quantity`, `unit`, `reason`, `data_source`, `is_synthetic`, `assumption_id`.

**Snapshot:** stok awal, pembelian, pemakaian, kerusakan, stok akhir, rata-rata pemakaian 7/30 hari, `days_of_stock`, dan `target_stock_status`.

**Dataset prediksi:** fitur pada `feature_date` (t) dan `target_stock_status_next_day` pada `target_date` (t+1). Kolom target/audit tidak digunakan sebagai prediktor.

## Hasil model

Model terpilih pada eksperimen ini adalah Random Forest tanpa `ingredient_id` sebagai prediktor. Pada test, hasil sebelumnya menunjukkan accuracy sekitar **82,6%** dan Macro F1 sekitar **69,4%**. Nilai kelas `SEGERA_BELI` perlu mendapat perhatian karena jumlah sampelnya lebih sedikit dan recall belum sempurna. Rincian metrik, classification report, confusion matrix, perbandingan validasi, serta permutation importance terdapat di `03_MODELING/Laporan_Pemodelan_ML.md`.

## Cara menjalankan di Google Colab

1. Unduh dan ekstrak paket ZIP.
2. Buka `01_NOTEBOOK/Kedai_Bang_Jun_Data_Science.ipynb` di Google Colab.
3. Jalankan **Runtime → Run all**.
4. Jika Colab belum memiliki folder input, unggah ZIP paket lengkap atau ketiga CSV dari `00_INPUT/` saat diminta.
5. Notebook memeriksa hash input, lalu membuat ulang empat CSV di `02_OUTPUT/`, model dan laporan di `03_MODELING/`.

Library utama: pandas, NumPy, matplotlib, scikit-learn, dan joblib (tersedia pada lingkungan Google Colab standar).

## Keterbatasan dan interpretasi

- Transaksi dan target merupakan simulasi karena UMKM belum memiliki pencatatan stok historis yang lengkap.
- Batas cakupan stok 2 dan 5 hari merupakan aturan simulasi yang perlu dikonfirmasi atau disesuaikan dengan lead time dan kebijakan pemilik.
- Model mempelajari label yang dibentuk oleh aturan simulasi; metrik tidak membuktikan performa pada kondisi riil kedai.
- Kelas `SEGERA_BELI` perlu dipantau melalui precision dan recall, bukan accuracy saja.
- Sebelum penerapan operasional, kumpulkan transaksi aktual, konfirmasi satuan, lead time pemasok, dan stok minimum setiap bahan.
- File `.joblib` memuat pipeline scikit-learn; gunakan versi library yang kompatibel dan hanya muat file model dari sumber tepercaya.
