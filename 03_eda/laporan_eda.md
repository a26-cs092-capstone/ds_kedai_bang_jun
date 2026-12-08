# Laporan Analisis Stok Bahan Baku Kedai Bang Jun

> **Penting: semua data di laporan ini adalah data simulasi, bukan data asli kedai.**
> Owner belum punya catatan stok, jadi tim membuat data contoh selama 90 hari berdasarkan wawancara dengan owner dan perkiraan dari daftar menu. Tujuannya untuk menguji cara analisis yang nanti dipakai setelah aplikasi mencatat data asli. Karena itu, angka di bawah **tidak menggambarkan kondisi kedai yang sebenarnya**.

## Ringkasan Singkat

| Pertanyaan                                                                   | Kondisi di data                   | Insight/Temuan                                                              | Rekomendasi                                                                                     |
| ---------------------------------------------------------------------------- | --------------------------------- | --------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------- |
| **1. Bahan apa yang paling sering rusak?**                                   | 68 kali bahan rusak dalam 90 hari | Hampir semuanya sayuran (85%), terutama daun bawang, tomat, kol, dan selada | Beli sayur lebih sedikit tapi lebih sering, dan catat setiap bahan yang dibuang                 |
| **2. Kapan harus beli ulang 5 bahan utama supaya stok tidak menipis?**       | Kotak makan sempat habis 8 hari   | Kotak makan dan beras dibeli seminggu sekali tanpa melihat sisa stok        | Cek stok setiap tutup kedai. Kalau sudah sedikit, beli besok pagi                               |
| **3. Bahan apa yang paling sering dibeli, dan bisakah belanjanya digabung?** | Owner belanja setiap hari         | 6 kelompok bahan mencakup 84% dari semua pembelian                          | Belanja bahan selain ayam cukup 4 kali seminggu, cukup untuk mengurangi hari belanja sampai 40% |

## Tentang Data

- **Isi data:** 4.800 catatan keluar-masuk stok dari 69 jenis bahan, periode 7 September – 5 Desember 2026 (90 hari).
- **Asal data:** 13 bahan berasal dari wawancara dengan owner, sedangkan 56 bahan lainnya adalah perkiraan tim dari daftar menu.
- **Satuan berbeda-beda.** Ada yang kg, liter, butir, dan pcs, jadi jumlahnya tidak bisa langsung dijumlahkan antarbahan. Karena itu, perbandingan memakai hitungan "berapa kali" atau "berapa persen".
- **Cara mengulang analisis:** jalankan `data_wrangling.ipynb` (membersihkan data), lalu `eda.ipynb` (analisis).

## Pertanyaan 1: Bahan Apa yang Paling Sering Rusak?

![Bahan rusak](hasil_eda/p1_bahan_rusak.png)

**Insight**

- Dalam 90 hari, bahan rusak terjadi **68 kali** pada 16 jenis bahan.
- **58 dari 68 kejadian (85%) adalah sayuran.** Paling sering daun bawang, tomat, kol, dan selada, masing-masing 7 kali.
- Jumlah yang terbuang kecil. Paling banyak petai, sekitar 3 dari setiap 100 bagian yang dipakai. Bahan lain di bawah 2 dari 100.
- Biasanya bahan rusak sekitar **2 hari setelah dibeli**.

**Target:** mengurangi kejadian rusak sampai setengahnya, dari 68 kali menjadi paling banyak 34 kali dalam 90 hari. Caranya cukup fokus ke 7 sayuran yang paling sering rusak.

**Rekomendasi**

1. Beli sayuran dalam jumlah lebih sedikit tapi lebih sering, dan simpan sesuai jenisnya (misalnya di kulkas).
2. Catat setiap bahan yang dibuang di aplikasi dengan pilihan alasan "RUSAK", supaya kita tahu kondisi aslinya.

**Perlu diingat:** kejadian rusak di data ini dibuat oleh tim, dan owner belum pernah menyebut ada bahan yang rusak. Jadi daftar "bahan paling sering rusak" di atas masih dugaan dan perlu dibuktikan dengan data asli.

## Pertanyaan 2: Kapan Harus Beli Ulang 5 Bahan Utama?

Lima bahan yang dipilih adalah bahan yang disebut langsung oleh owner dan dibeli rutin: **ayam fillet, beras, telur ayam, minyak goreng, dan kotak makan.**

Owner belum menentukan batas stok aman, jadi tim menghitungnya sendiri dari data:

- **Batas aman:** stok minimal untuk 1 hari pemakaian. Stok tidak boleh turun di bawah angka ini.
- **Tanda harus beli:** kalau sisa stok tinggal cukup untuk hari tersibuk ditambah 1 hari cadangan, besok harus belanja.

| Bahan         | Beli lagi kalau sisa stok tinggal | Sekali beli      | Biasanya beli setiap |
| ------------- | --------------------------------- | ---------------- | -------------------- |
| Ayam fillet   | 4,7 kg                            | ±2,2 kg          | setiap hari          |
| Beras         | 7,7 kg                            | 1 karung (25 kg) | 7 hari               |
| Telur ayam    | 24 butir                          | 120 butir        | 11 hari              |
| Minyak goreng | 1,6 liter                         | 8 liter          | 11 hari              |
| Kotak makan   | 18 pcs                            | 50 pcs           | 7 hari               |

![Stok harian bahan utama](hasil_eda/p2_saldo_bahan_utama.png)

_Cara membaca grafik: garis biru adalah sisa stok setiap hari, garis oranye adalah batas aman, dan garis putus-putus adalah tanda harus beli. Titik oranye menandai hari stok habis._

**Insight**

- **Kotak makan pernah habis 8 hari**, dan selama 21 hari stoknya di bawah batas aman. **Beras** 3 hari di bawah batas aman. Penyebabnya, keduanya dibeli seminggu sekali tanpa melihat sisa stok, padahal pemakaiannya tidak selalu sama setiap hari.
- Ayam, telur, dan minyak goreng selalu aman.

**Uji coba usulan:** tim mencoba aturan baru ini pada data yang sama.

- Hari stok di bawah batas aman turun dari **24 kali menjadi 0** (sebelumnya kotak makan 21 hari dan beras 3 hari).
- Hari kotak makan habis turun dari **8 hari menjadi 0**.
- Frekuensi belanja juga berkurang. Contohnya, kotak makan cukup dibeli 7 kali, bukan 12 kali.
- Konsekuensinya, stok yang disimpan lebih banyak. Kotak makan rata-rata ±60 pcs (sebelumnya ±22), beras ±28 kg (sebelumnya ±15).

**Rekomendasi:** setiap tutup kedai, cek sisa stok kelima bahan ini. Kalau sudah sama atau di bawah angka di tabel, beli besok pagi. Aturan ini bisa dijadikan **fitur pengingat stok** di aplikasi.

**Perlu diingat:** aturan ini diuji pada data yang sama dengan data yang dipakai untuk membuatnya, jadi belum terbukti di kondisi nyata. Batas aman 1 hari juga pilihan tim, bukan keputusan owner.

## Pertanyaan 3: Bahan Apa yang Paling Sering Dibeli, dan Bisakah Belanjanya Digabung?

Data tidak mencatat harga, jadi yang dihitung adalah **berapa kali sebuah bahan dibeli**, bukan berapa rupiah.

![Kelompok bahan yang paling sering dibeli](hasil_eda/p3_pareto_kategori.png)

**Insight**

- Dari 580 kali pembelian, **6 kelompok bahan mencakup 84%**: protein (ayam, telur, dll.), sayuran dan buah, minuman, bumbu, kemasan, serta saus.
- **Owner belanja setiap hari.** Ayam memang dibeli setiap hari, tapi bahan lain juga dibeli setiap hari (30 dari 30 hari terakhir), rata-rata 5–6 jenis bahan sekali belanja.
- Target mengurangi hari belanja 25% berarti bahan selain ayam paling banyak dibeli **22 hari dalam sebulan**.

**Uji coba penggabungan:** belanja bahan selain ayam hanya di hari-hari tertentu.

| Jadwal belanja (selain ayam)     | Hari belanja per bulan | Berkurang | Paling lama dibeli lebih awal |
| -------------------------------- | ---------------------- | --------- | ----------------------------- |
| 4x seminggu (Sen, Rab, Jum, Sab) | 18 hari                | 40%       | 1 hari                        |
| 3x seminggu (Sen, Rab, Jum)      | 13 hari                | 57%       | 2 hari                        |
| 2x seminggu (Sen, Kam)           | 9 hari                 | 70%       | 3 hari                        |

**Rekomendasi:** belanja bahan selain ayam **4 kali seminggu**. Target sudah tercapai, dan bahan paling lama hanya dibeli 1 hari lebih awal, jadi sayur tidak terlalu lama disimpan. Karena belanjanya dimajukan (bukan ditunda), stok tidak akan kekurangan.

**Perlu diingat:** ayam tetap dibeli setiap hari, jadi owner tetap keluar belanja setiap hari kecuali ayam dibeli untuk 2 hari sekaligus. Jadwal yang lebih jarang bisa membuat sayur lebih cepat rusak (lihat Pertanyaan 1), jadi pilihan jadwalnya perlu diputuskan oleh owner.

## Bagaimana Kami Memastikan Hasilnya Benar?

Setiap angka penting di laporan ini **dihitung ulang langsung dari data asli (sintetis)** dengan cara terpisah, lalu dicocokkan dengan hasil analisis. **Hasilnya 10 dari 10 cocok.**

| Yang dicek                                                          | Hasil |
| ------------------------------------------------------------------- | ----- |
| Jumlah kejadian rusak (68 kali) dan rinciannya per bahan            | Cocok |
| Jumlah hari stok habis (8 hari kotak makan)                         | Cocok |
| Uji coba jadwal beli: hitungan stok seimbang dan tidak pernah minus | Cocok |
| Jumlah pembelian (580 kali) dan 6 kelompok bahan teratas            | Cocok |
| Jumlah hari belanja (30 hari)                                       | Cocok |
| Penggabungan belanja hanya memajukan, tidak menunda                 | Cocok |

Sebelum dianalisis, data juga diperiksa kebersihannya di `data_wrangling.ipynb`, misalnya tidak ada data kosong, data ganda, atau stok minus. Rinciannya ada di sheet `validasi_akhir` dan `data_wrangling_log` dalam `hasil_wrangling.xlsx`.

## Pilihan yang Dibuat Tim

| Bagian       | Pilihan tim                                                                                 |
| ------------ | ------------------------------------------------------------------------------------------- |
| Semua        | Data 100% simulasi. 56 dari 69 bahan masih perkiraan dan belum dikonfirmasi owner           |
| Pertanyaan 1 | Kejadian rusak dibuat oleh simulasi. Target: paling banyak 34 kali dalam 90 hari            |
| Pertanyaan 2 | 5 bahan utama dan cadangan stok 1 hari dipilih tim, bukan ditentukan owner                  |
| Pertanyaan 3 | Dihitung dari jumlah pembelian, bukan rupiah. Ayam tidak dihitung karena dibeli setiap hari |

Semua pilihan ini bisa diubah di bagian pengaturan paling atas `eda.ipynb`, lalu notebook dijalankan ulang.

## File Hasil

| File                       | Isi                                              |
| -------------------------- | ------------------------------------------------ |
| `hasil_eda/hasil_eda.xlsx` | Semua tabel hasil analisis, satu sheet per tabel |
| `hasil_eda/csv/`           | Isi yang sama dalam bentuk CSV                   |
| `hasil_eda/*.png`          | Tiga grafik di laporan ini                       |

**Untuk tim lain:** sheet `p2_jadwal_usulan` bisa dipakai sebagai dasar fitur pengingat stok. Sheet `p1_bahan_rusak` dan `p3_pareto_90_hari` bisa dipakai untuk dashboard.

## Langkah Berikutnya

1. Setelah owner rutin mencatat stok di aplikasi, jalankan ulang analisis ini dengan data asli.
2. Konfirmasi ke owner: berat satu karung beras, isi satu pack kotak makan, jumlah minyak goreng sekali beli (4 atau 20 bungkus), dan batas stok aman yang diinginkan.
