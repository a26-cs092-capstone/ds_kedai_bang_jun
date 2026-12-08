# Laporan Pemodelan Machine Learning — Kedai Bang Jun

**Model terpilih:** `RandomForest_without_ingredient_id`  
**Target:** `target_stock_status_next_day` (status stok satu hari ke depan)  
**Train:** 4,262 baris · target 2026-09-08 s.d. 2026-11-08  
**Test:** 1,863 baris · target 2026-11-09 s.d. 2026-12-05

## 1. Perbandingan model pada validasi temporal

| model | peran | accuracy | balanced_accuracy | precision_macro | recall_macro | f1_macro | f1_weighted |
| --- | --- | --- | --- | --- | --- | --- | --- |
| RandomForest_without_ingredient_id | candidate_model | 0.855 | 0.804 | 0.689 | 0.804 | 0.730 | 0.864 |
| RandomForest_with_ingredient_id | candidate_model | 0.853 | 0.809 | 0.684 | 0.809 | 0.727 | 0.863 |
| DecisionTree | candidate_model | 0.815 | 0.771 | 0.629 | 0.771 | 0.662 | 0.832 |
| LogisticRegression | candidate_model | 0.797 | 0.776 | 0.614 | 0.776 | 0.645 | 0.821 |
| Baseline_Persistence | baseline | 0.822 | 0.636 | 0.639 | 0.636 | 0.637 | 0.821 |
| Baseline_Majority | baseline | 0.763 | 0.333 | 0.254 | 0.333 | 0.288 | 0.660 |

Model dipilih menggunakan Macro F1 pada bagian validasi yang diambil dari periode training. Data test tidak digunakan untuk pemilihan model.

## 2. Evaluasi pada data test

| model | peran | accuracy | balanced_accuracy | precision_macro | recall_macro | f1_macro | f1_weighted |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Baseline_Majority | baseline_test | 0.743 | 0.333 | 0.248 | 0.333 | 0.284 | 0.633 |
| Baseline_Persistence | baseline_test | 0.795 | 0.607 | 0.604 | 0.607 | 0.605 | 0.796 |
| RandomForest_without_ingredient_id | final_model_test | 0.826 | 0.765 | 0.658 | 0.765 | 0.694 | 0.839 |

### Classification report

| kelas | precision | recall | f1-score | support |
| --- | --- | --- | --- | --- |
| AMAN | 0.962 | 0.852 | 0.903 | 1384.000 |
| MENIPIS | 0.632 | 0.771 | 0.695 | 384.000 |
| SEGERA_BELI | 0.379 | 0.674 | 0.485 | 95.000 |
| accuracy | 0.826 | 0.826 | 0.826 | 0.826 |
| macro avg | 0.658 | 0.765 | 0.694 | 1863.000 |
| weighted avg | 0.864 | 0.826 | 0.839 | 1863.000 |

### Confusion matrix

| aktual | Prediksi_AMAN | Prediksi_MENIPIS | Prediksi_SEGERA_BELI |
| --- | --- | --- | --- |
| Aktual_AMAN | 1179 | 144 | 61 |
| Aktual_MENIPIS | 44 | 296 | 44 |
| Aktual_SEGERA_BELI | 3 | 28 | 64 |

## 3. Permutation importance

| fitur | importance_mean | importance_std |
| --- | --- | --- |
| days_of_stock | 0.104 | 0.011 |
| current_stock_status | 0.046 | 0.013 |
| purchase_qty | 0.002 | 0.002 |
| category | 0.002 | 0.000 |
| usage_history_available | 0.000 | 0.000 |
| damaged_qty | -0.001 | 0.000 |
| feature_day_of_week | -0.002 | 0.002 |
| feature_is_weekend | -0.002 | 0.002 |
| stock_unit | -0.003 | 0.003 |
| avg_daily_usage_reference | -0.003 | 0.005 |

## 4. Penanganan riwayat pemakaian yang belum tersedia

Sampel yang belum mempunyai histori pemakaian cukup dipertahankan dengan indikator `usage_history_available`. Imputasi median numerik dan modus kategorikal dilakukan di dalam pipeline yang di-fit pada data training, sehingga statistik imputasi tidak dipelajari dari data test.

## 5. Interpretasi dan keterbatasan

- Seluruh transaksi dan target berasal dari simulasi, bukan catatan historis aktual.
- Target dibentuk oleh aturan cakupan stok 2 dan 5 hari; model mempelajari pola simulasi tersebut.
- Metrik tidak membuktikan performa pada kondisi nyata Kedai Bang Jun.
- Kelas `SEGERA_BELI` lebih sedikit; precision dan recall kelas ini perlu diperhatikan.
- Sebelum penggunaan nyata, diperlukan catatan stok aktual, konfirmasi satuan, lead time pemasok, dan ambang stok bersama pemilik.
- Model disimpan sebagai pipeline joblib. Saat memuat model, gunakan versi scikit-learn yang kompatibel dengan lingkungan pelatihan.
