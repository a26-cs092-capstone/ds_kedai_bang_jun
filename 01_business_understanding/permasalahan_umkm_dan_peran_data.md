# Permasalahan UMKM

## Kondisi berdasarkan wawancara

Pengelolaan stok bahan baku Kedai Bang Jun masih mengandalkan pengamatan dan pengalaman pengelola. Dari wawancara, belum ada pencatatan stok, penggunaan bahan, pembelian, maupun nota pembelian yang tersimpan secara teratur. Pembelian dilakukan dengan pola campuran: beberapa bahan disebut dibeli mingguan, sedangkan dada ayam dan bahan harian lainnya dibeli lebih sering.

Owner mengatur stok dari pengamatan dan pengalaman, tanpa batas minimum berupa angka. Akibatnya owner sulit mengetahui bahan mana yang sering terbuang (rusak), kapan harus membeli ulang, dan apakah jadwal belanja sudah efisien. Pengguna solusi ini adalah owner kedai.

Sebagian informasi bahan sudah diketahui, tetapi masih ada satuan dan detail yang belum jelas. Contohnya, berat per karung beras, berat dada ayam per bungkus, isi per pack kotak makan, serta rincian kelompok bumbu, saus, dan sambal. Jumlah pembelian minyak goreng juga perlu dikonfirmasi karena terdapat dua angka berbeda pada catatan wawancara.

## Peran Data secara Umum

Data berperan mengubah kebiasaan yang selama ini hanya berdasarkan perkiraan menjadi angka yang bisa diukur dan dibandingkan.

1. Aplikasi mencatat stok masuk dan keluar (jenis transaksi, jumlah, satuan, tanggal, alasan).
2. Catatan itu menjadi dataset, lalu dibersihkan dan dianalisis.
3. Hasilnya menjawab pertanyaan bisnis dan menjadi dasar fitur aplikasi, yaitu batas minimum, peringatan stok, dan rekomendasi pembelian.
4. Owner mengambil keputusan dari hasil itu, misalnya menyesuaikan jumlah beli atau menggabungkan hari belanja.

Karena owner belum punya data, dataset yang dipakai saat ini adalah data sintetis hasil simulasi, disusun dari fakta wawancara dan asumsi yang ditandai (is_synthetic, data_source, assumption_id). Setelah owner mulai mencatat, data nyata menggantikannya.

## Peran Data per Pertanyaan Bisnis

1. **Pertanyaan 1:** Bagaimana cara menurunkan jumlah dan persentase bahan baku yang sering tercatat rusak atau terbuang hingga 50% dalam 1 bulan ke depan?
   **Data yang dipakai:** Transaksi stok keluar dengan alasan rusak dan total pemakaian per bahan.
   **Analisis:** Jumlah dan persentase terbuang (rusak) per bahan (baseline), peringkat bahan, tren mingguan; target 50% dihitung dari baseline itu.
   **Keputusan yang didukung:** Bahan mana yang dibeli lebih sedikit atau perlu penyimpanan lebih baik.

2. **Pertanyaan 2:** Bagaimana memastikan 5 bahan baku utama dengan rata-rata pemakaian mingguan tertinggi memiliki jadwal beli ulang yang terukur (hari dan jumlah beli, berdasarkan rata-rata pemakaian mingguan dan jarak hari belanja), sehingga jumlah hari stok di bawah batas minimum untuk tiap bahan menjadi 0 hari dalam 4 minggu operasional berikutnya?
   **Data yang dipakai:** Stok keluar alasan terpakai, saldo stok harian, dan batas minimum simulasi.
   **Analisis:** Rata-rata pemakaian mingguan, jumlah hari stok di bawah batas minimum, perhitungan jadwal dan jumlah beli ulang.
   **Keputusan yang didukung:** Kapan dan berapa banyak membeli bahan utama dan nilai awal batas minimum di aplikasi.

3. **Pertanyaan 3:** Kategori bahan baku mana yang menyumbang 80% dari total transaksi pembelian (berdasarkan jumlah transaksi) dalam 30 hari terakhir, dan bagaimana cara mengonsolidasikan jadwal pembelian bahan non-harian agar jumlah hari belanja unik owner berkurang minimal 25% pada 30 hari berikutnya?
   **Data yang dipakai:** Transaksi masuk, tanggal beli, dan kategori bahan.
   **Analisis:** Persentase transaksi per kategori secara kumulatif (analisis 80/20), jumlah hari belanja unik di 30 hari terakhir (baseline), pola beli per bahan non-harian, simulasi jadwal gabungan.
   **Keputusan yang didukung:** Bahan non-harian mana yang dibeli di hari yang sama, dan berapa hari belanja yang bisa dihemat.

## Keterkaitan dengan fitur aplikasi dan AI

- Hasil analisis pemakaian menjadi acuan batas minimum dan peringatan stok di dashboard aplikasi.
- Dataset yang sudah berlabel menjadi bahan model AI tim (prediksi risiko stok atau pemakaian).
- Ringkasan temuan dapat menjadi konteks untuk fitur generatif AI, dengan aturan menyebut bahwa angkanya berasal dari simulasi.

## Batasan Data

- Data adalah simulasi. Hasil analisis menunjukkan perilaku data simulasi, bukan kondisi kedai yang sebenarnya.
- Satuan dan isi kemasan adalah asumsi tim.
- Data tidak memuat harga atau penjualan, sehingga analisis pembelian memakai jumlah dan frekuensi transaksi, bukan nilai rupiah.
