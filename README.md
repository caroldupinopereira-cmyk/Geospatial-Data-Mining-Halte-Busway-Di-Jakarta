# Geospatial Data Mining Halte Busway di Jakarta

Analisis spasial lokasi halte dan bus stop Transjakarta untuk memahami persebaran titik, menyaring kandidat lokasi minimarket, menghitung jarak antartitik, dan membentuk zonasi berdasarkan kedekatan geografis.

Proyek ini disusun untuk tugas mata kuliah **Analisis Data Spasial**. Analisis utama tersedia dalam Jupyter Notebook, beserta tabel hasil, penjelasan, dan peta yang dapat dijalankan ulang.

> **Periode data:** data jumlah penduduk yang digunakan adalah **tahun 2023**. Tahun pengumpulan data halte dan tahun acuan batas administrasi belum dicantumkan pada berkas yang tersedia. Karena itu, proyek ini tidak mengklaim bahwa seluruh dataset berasal dari 2023 atau menggambarkan kondisi jaringan Transjakarta terkini.

[Buka notebook utama](Soal%20Halte%20Busway%20-%20Geospatial%20Data%20Mining.ipynb) · [Lihat hasil visualisasi](visualisasi/)

## Peta interaktif: zoom, pencarian, dan detail halte

Selain enam peta statis, proyek menyediakan [`visualisasi/peta_interaktif.html`](visualisasi/peta_interaktif.html). Unduh berkas HTML tersebut, lalu buka dengan browser; GitHub menampilkan sumber HTML dan tidak menjalankan peta langsung pada halaman berkas. Koneksi internet diperlukan untuk memuat pustaka peta, peta jalan, dan citra satelit.

Fitur yang tersedia:

- Peta dasar **OpenStreetMap** untuk jalan dan tempat, serta **Esri World Imagery** untuk citra satelit, dengan atribusi penyedia pada peta.
- Zoom, geser, skala, layar penuh, dan tombol kembali ke cakupan seluruh titik.
- Nama kota dan label nama halte yang muncul mulai tingkat zoom 14. Label dapat dimatikan melalui kontrol layer.
- Label halte menyertakan kode rute dari Excel; ringkasan nama, rute, dan jenis juga muncul saat kursor diarahkan ke titik. Klik titik untuk detail lengkap. Kode rute bukan garis lintasan bus.
- Pencarian nama halte dengan pembesaran ke lokasi hasil.
- Detail titik saat diklik: nama, rute pada dataset, jenis, lokasi sumber, kota hasil spatial join, koordinat, status In/Out/Transit, cluster 4/6, dan status kandidat minimarket.
- Pilihan tampilan titik menurut jenis, empat cluster, enam cluster, atau 16 target minimarket. Mode titik berganti secara eksklusif agar titik duplikat tidak bertumpuk.
- Layer batas kota dengan jumlah penduduk **2023** serta layer zona radius 500 meter yang dapat dinyalakan terpisah.

Peta dasar daring dapat berubah dan tidak diklaim sebagai peta tahun 2023. Tahun citra satelit bergantung pada penyedia dan lokasi. Tahun 2023 tetap merujuk khusus pada dataset penduduk proyek.

**Rute transportasi dan lalu lintas:** kode rute pada Excel dapat dilihat di detail halte, tetapi berkas proyek belum memiliki geometri lintasan bus. Peta ini belum menampilkan garis rute resmi, jadwal, atau kondisi lalu lintas langsung. Untuk garis rute diperlukan sumber tambahan seperti GTFS (`routes`, `trips`, `shapes`) atau GeoJSON lintasan resmi. Layer lalu lintas Google Maps memerlukan integrasi Google Maps Platform beserta API key dan konfigurasi billing untuk penggunaan umum; bukan fitur yang otomatis tersedia dari dataset halte. Lihat [dokumentasi layer Google Maps](https://developers.google.com/maps/documentation/javascript/trafficlayer) dan [penggunaan serta billing](https://developers.google.com/maps/documentation/javascript/usage-and-billing).

Peta dibuat dengan [Folium](https://python-visualization.github.io/folium/). Tidak perlu mengunduh seluruh peta Jakarta untuk pemakaian daring; browser mengambil tile sesuai area dan zoom yang sedang dibuka. Pemakaian luring memerlukan penyiapan pustaka dan sumber tile luring secara terpisah sesuai ketentuan penyedia.

Untuk membuat ulang HTML dari akar repositori:

```powershell
.\.venv\Scripts\python.exe -m pip install folium
.\.venv\Scripts\python.exe "scripts/buat_peta_interaktif.py"
```

Peta interaktif kini tampil **langsung pada bagian soal 2a, 2b, 3a, 3b, 5b, dan 5e**, dengan layer awal sesuai topiknya. Peta gabungan tetap tersedia di bagian akhir notebook. Pratinjau peta statis ditampilkan dengan ukuran ringkas; panel peta interaktif per bagian dapat dibuka saat diperlukan. Tabel panjang dan matriks jarak ditampilkan lengkap dalam panel gulir. Berkas SVG vektor dan PNG 300 dpi tetap tersedia di `visualisasi/` untuk pembesaran dan ekspor cetak.

| Bagian | Layer awal | HTML mandiri |
|---|---|---|
| 2a | Choropleth penduduk 2023 dan nama kota | [Penduduk](visualisasi/02a_penduduk_interaktif.html) |
| 2b | 99 titik menurut jenis | [Halte dan bus stop](visualisasi/02b_halte_interaktif.html) |
| 3a | 16 target minimarket | [Target](visualisasi/03a_target_interaktif.html) |
| 3b | Target dan buffer radius 500 m | [Zona buffer](visualisasi/03b_buffer_interaktif.html) |
| 5b | Empat cluster | [Cluster 4](visualisasi/05b_cluster4_interaktif.html) |
| 5e | Enam cluster | [Cluster 6](visualisasi/05e_cluster6_interaktif.html) |

Jalankan notebook melalui Jupyter atau VS Code dengan kernel `.venv`. Jika iframe tidak ditampilkan, pastikan notebook hasil eksekusi dipercaya (*trusted*), atau buka HTML mandiri di browser. Penampil GitHub dapat membatasi JavaScript/iframe sehingga gunakan gambar statisnya untuk pratinjau GitHub.

## Ringkasan hasil

| Indikator | Hasil |
|---|---|
| Titik yang dianalisis | 99 titik: 60 halte dan 39 bus stop |
| Wilayah peta | Lima kota administrasi Jakarta, tanpa Kepulauan Seribu |
| Data penduduk | Tahun 2023, agregasi per kota administrasi |
| Kandidat minimarket awal | 39 halte dengan `Out=1` |
| Target minimarket utama | 16 halte dengan `Out=1` dan `Transit=0` |
| Radius zona target | 500 meter dari setiap halte target |
| Matriks jarak | 99 × 99, dalam kilometer |
| Pasangan titik terjauh | Cibubur Junction – Fresh Market PIK, **34,02 km** |
| Pengelompokan | Agglomerative Clustering, skenario 4 dan 6 cluster |
| Output peta | Enam peta, masing-masing dalam PNG 300 dpi dan SVG |

Angka tersebut merupakan hasil pada dataset proyek yang tersedia. Sebanyak 99 titik ini merupakan sampel halte/bus stop yang disediakan untuk tugas, bukan inventaris lengkap seluruh jaringan Transjakarta.

## Tujuan analisis

1. Mengubah koordinat halte menjadi data spasial dengan sistem referensi yang sesuai.
2. Memvisualisasikan penduduk 2023 dan persebaran halte pada peta Jakarta.
3. Menentukan kandidat lokasi minimarket yang menargetkan pengguna pada tujuan akhir perjalanan.
4. Mengidentifikasi zona dengan radius maksimal 500 meter dari halte target.
5. Menghitung jarak Haversine antartitik dan menemukan pasangan dengan jarak terbesar.
6. Mengelompokkan seluruh titik menjadi empat dan enam zona geografis, lalu menjelaskan cakupannya.

## Dataset dan tahun acuan

| Berkas | Isi dan penggunaan | Tahun acuan |
|---|---|---|
| [`Data Lokasi Halte.xlsx`](data/Data%20Lokasi%20Halte.xlsx) | 99 titik dengan sembilan kolom; dipakai untuk lokasi, seleksi target, jarak, dan clustering | Belum tercantum |
| [`Jumlah Penduduk Jakarta 2023.csv`](data/Jumlah%20Penduduk%20Jakarta%202023.csv) | Jumlah penduduk lima kota administrasi; dipakai untuk peta choropleth | **2023** |
| [`jakarta-simplified-topo.json`](data/jakarta-simplified-topo.json) | Batas lima kota dalam TopoJSON, objek `jakarta`, properti kota `kabkot` | Belum tercantum |
| [`topologi.json`](data/topologi.json) | Berkas duplikat yang disimpan dalam folder data; tidak dipakai oleh notebook utama | Belum tercantum |

Dataset merupakan berkas yang tersedia dalam proyek tugas. Instansi penerbit, tautan sumber asli, tanggal pengumpulan data halte, dan versi batas administrasi belum didokumentasikan dalam repositori ini. Informasi tersebut perlu dilengkapi jika tersedia dari pemberi tugas.

### Atribut data halte

| Kolom | Keterangan |
|---|---|
| `Nama Halte` | Nama halte atau bus stop |
| `Rute` | Nomor atau kode rute yang melayani titik tersebut |
| `Tipe` | Kategori `Halte` atau `Bus Stop` |
| `Lokasi` | Nama kota pada data sumber |
| `Lat` | Latitude atau lintang dalam derajat |
| `Long` | Longitude atau bujur dalam derajat |
| `In` | Indikator biner titik yang sering digunakan untuk masuk/tap in |
| `Out` | Indikator biner titik yang sering digunakan untuk keluar/tap out |
| `Transit` | Indikator biner titik yang sering digunakan untuk berpindah rute |

Nilai `In`, `Out`, dan `Transit` adalah penanda kategori 0/1, bukan jumlah transaksi atau volume penumpang. Pada pemeriksaan data proyek, sembilan kolom tersebut tidak memiliki nilai kosong dan tidak ditemukan baris yang identik.

### Jumlah penduduk tahun 2023

CSV dibaca dengan delimiter titik koma (`;`) dan encoding `utf-8-sig`. Kolom `Jumlah Penduduk` diproses sebagai angka.

| Kota administrasi | Penduduk (jiwa) |
|---|---:|
| Jakarta Selatan | 2.235.606 |
| Jakarta Timur | 3.079.618 |
| Jakarta Pusat | 1.049.314 |
| Jakarta Barat | 2.470.054 |
| Jakarta Utara | 1.808.985 |
| **Total lima kota** | **10.643.577** |

Total tersebut tidak mencakup Kepulauan Seribu. Peta menampilkan **jumlah penduduk**, bukan kepadatan penduduk per satuan luas. Data penduduk digunakan untuk konteks visual wilayah dan tidak menjadi fitur clustering atau bobot pemilihan target minimarket.

## Metode dan alur pengerjaan

| Bagian notebook | Proses | Output |
|---|---|---|
| 1a–1b | Memuat Excel dan membuat Point `(Long, Lat)` dengan CRS EPSG:4326 | DataFrame dan GeoDataFrame halte |
| 2a | Memuat TopoJSON, menyeragamkan nama kota, dan menggabungkannya dengan penduduk 2023 | Tabel penduduk dan peta choropleth |
| 2b | Menumpangkan titik halte di atas batas kota | Peta persebaran serta tabel ID titik |
| 3a | Menyaring halte berdasarkan `Out`, `Tipe`, dan `Transit` | Tabel kandidat serta peta target |
| 3b | Memproyeksikan target ke EPSG:32748, membuat buffer 500 m, lalu kembali ke EPSG:4326 | Peta umum dan pembesaran zona target |
| 4a–4c | Menghitung jarak Haversine dan menyusun matriks seluruh pasangan | Matriks kilometer dan pasangan terjauh |
| 5a–5c | Agglomerative Clustering dengan empat kelompok | Tabel anggota, peta, dan interpretasi wilayah |
| 5d–5f | Agglomerative Clustering dengan enam kelompok | Tabel anggota, peta, dan perbandingan zonasi |

### Kandidat minimarket dan buffer

`Out=1` digunakan sebagai pendekatan lokasi tujuan akhir perjalanan. Seleksi dibatasi pada `Tipe=Halte`, sesuai konteks soal.

- **Kandidat A:** `Tipe=Halte` dan `Out=1`, menghasilkan **39 halte**.
- **Kandidat B / target utama:** kandidat A dengan `Transit=0`, menghasilkan **16 halte**.

Pengecualian transit merupakan asumsi konservatif untuk mempersempit target ke tujuan akhir. Halte transit tetap mungkin menjadi tujuan akhir sebagian pengguna, sehingga kandidat A juga ditampilkan sebagai pembanding. Analisis buffer memakai kandidat B secara konsisten.

Buffer dihitung pada **EPSG:32748 (WGS 84 / UTM zona 48S)** agar radius dinyatakan dalam meter, kemudian dikembalikan ke EPSG:4326 untuk peta. Zona tersebut menunjukkan jarak lurus 500 meter dari titik target, bukan jarak berjalan melalui jaringan jalan. Pada hasil proyek terdapat **empat pasangan buffer yang saling tumpang tindih**.

### Jarak Haversine

Fungsi `haversine_distance` menggunakan `sklearn.metrics.pairwise.haversine_distances`. Koordinat dimasukkan dalam urutan **latitude, longitude**, dikonversi dari derajat menjadi radian, lalu hasil sudut dikalikan radius bumi **6.371 km**.

Matriks jarak berukuran **99 × 99**, bersifat simetris, dan memiliki diagonal nol. Pasangan terjauh adalah **Cibubur Junction dan Fresh Market PIK**, dengan jarak **34,02 km**. Hasil ini merupakan jarak antarkoordinat di permukaan bumi menurut model bola, tanpa mempertimbangkan rute bus, jalan, atau waktu tempuh.

### Clustering geografis

Clustering menggunakan seluruh 99 titik yang dimuat pertama kali, tanpa menyaring berdasarkan tipe atau status perjalanan.

- Algoritma: `AgglomerativeClustering`.
- Linkage: `average`.
- Fitur: `Lat` dan `Long` dalam radian.
- Jarak: matriks Haversine dengan `metric="precomputed"`.
- Jumlah kelompok: 4 dan 6 pada dua skenario terpisah.

Matriks sudut Haversine dipakai langsung pada clustering. Perkalian seluruh jarak dengan radius bumi yang sama tidak mengubah urutan penggabungan average linkage.

#### Hasil empat cluster

| Cluster | Jumlah titik | Gambaran area |
|---|---:|---|
| 0 | 57 | Pusat dan selatan, dengan sebagian titik timur, utara, dan barat; contoh Balai Kota, Bendungan Hilir, dan Blok M |
| 1 | 33 | Barat hingga pesisir utara; contoh Grogol, kawasan PIK, dan Ancol |
| 2 | 8 | Selatan; contoh Pondok Indah, Lebak Bulus, dan Ragunan |
| 3 | 1 | Cibubur Junction di tenggara |

#### Hasil enam cluster

| Cluster | Jumlah titik | Gambaran area |
|---|---:|---|
| 0 | 33 | Barat hingga pesisir utara, termasuk Grogol, PIK, dan Ancol |
| 1 | 5 | Timur laut, termasuk JIS, Kemayoran Landas Pacu Timur, Pemuda Rawamangun, Pulomas, dan Sunter Boulevard Barat |
| 2 | 8 | Selatan: Pondok Indah, Lebak Bulus, dan Ragunan |
| 3 | 1 | Cibubur Junction |
| 4 | 49 | Kelompok utama pusat dan selatan, termasuk Balai Kota, Bendungan Hilir, dan Blok M |
| 5 | 3 | Cawang Sentral, Cililitan, dan PGC |

Saat jumlah cluster dinaikkan dari empat menjadi enam, kelompok beranggotakan 57 titik terpecah menjadi kelompok beranggotakan **49, 5, dan 3 titik**. Tiga kelompok lainnya mempertahankan keanggotaannya. Nomor cluster merupakan label, bukan peringkat, dan dapat berubah pada lingkungan perangkat lunak yang berbeda.

## Galeri peta

Peta dilengkapi judul, koordinat, batas wilayah, arah utara **N**, skala, dan catatan sumber. ID pada peta persebaran/target merujuk pada tabel di notebook. Peta cluster menampilkan contoh anggota dan ringkasan kelompok.

### Penduduk Jakarta tahun 2023

![Peta jumlah penduduk lima kota administrasi Jakarta tahun 2023](visualisasi/02a_penduduk.png)

### Persebaran halte dan bus stop

![Peta 99 titik halte dan bus stop di Jakarta](visualisasi/02b_lokasi_halte.png)

### Kandidat minimarket

![Peta kandidat minimarket dengan 16 halte target utama](visualisasi/03a_kandidat_minimarket.png)

### Zona radius 500 meter

![Peta umum dan detail zona buffer 500 meter](visualisasi/03b_buffer_500m.png)

### Zonasi empat cluster

![Peta hasil pengelompokan empat cluster](visualisasi/05b_cluster_4.png)

### Zonasi enam cluster

![Peta hasil pengelompokan enam cluster](visualisasi/05e_cluster_6.png)

Versi **PNG 300 dpi** sesuai untuk laporan, sedangkan **SVG** dapat diperbesar tanpa kehilangan ketajaman elemen vektor. Semua berkas tersedia di folder [`visualisasi/`](visualisasi/).

## Struktur repositori

```text
.
├── README.md
├── .gitignore
├── Soal Halte Busway - Geospatial Data Mining.ipynb
├── scripts/
│   └── buat_peta_interaktif.py
├── data/
│   ├── Data Lokasi Halte.xlsx
│   ├── Jumlah Penduduk Jakarta 2023.csv
│   ├── jakarta-simplified-topo.json
│   └── topologi.json
├── arsip/
│   └── Soal Halte Busway - BACKUP.ipynb
└── visualisasi/
    ├── peta_interaktif.html
    ├── 02a_penduduk.png / .svg
    ├── 02b_lokasi_halte.png / .svg
    ├── 03a_kandidat_minimarket.png / .svg
    ├── 03b_buffer_500m.png / .svg
    ├── 05b_cluster_4.png / .svg
    └── 05e_cluster_6.png / .svg
```

Folder `.venv/` dibuat secara lokal dan tidak diunggah ke GitHub. Notebook di `arsip/` disimpan sebagai cadangan; gunakan notebook utama di akar repositori untuk menjalankan analisis.

## Cara menjalankan

Analisis telah dijalankan dengan **Python 3.12.9**. Gunakan lingkungan virtual agar dependensi proyek terpisah dari instalasi Python lainnya.

### 1. Clone repositori

```powershell
git clone https://github.com/caroldupinopereira-cmyk/Geospatial-Data-Mining-Halte-Busway-Di-Jakarta.git
cd "Geospatial-Data-Mining-Halte-Busway-Di-Jakarta"
```

### 2. Buat lingkungan dan instal pustaka

Contoh berikut menggunakan Windows PowerShell dan tidak memerlukan aktivasi lingkungan virtual:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install pandas geopandas numpy matplotlib scikit-learn shapely pyproj geopy openpyxl ipykernel jupyterlab topojson folium
```

`openpyxl` diperlukan untuk membaca Excel. Paket `topojson` menjadi jalur alternatif jika pembacaan TopoJSON melalui GeoPandas gagal. Instalasi di atas menggunakan versi yang tersedia saat dijalankan; versi dependensi belum dikunci dalam berkas lock, sehingga lingkungan baru dapat memberikan perbedaan tampilan atau label cluster.

### 3. Buka dan jalankan notebook

```powershell
.\.venv\Scripts\python.exe -m jupyterlab
```

1. Buka `Soal Halte Busway - Geospatial Data Mining.ipynb`.
2. Pastikan kernel menggunakan Python dari `.venv`.
3. Jalankan seluruh sel secara berurutan dari atas ke bawah.
4. Simpan notebook setelah seluruh output terbentuk.

Jalankan dari akar repositori karena notebook membaca path relatif `data/...`. Eksekusi ulang akan membuat atau memperbarui enam peta PNG dan enam peta SVG di `visualisasi/`. GitHub dapat menampilkan notebook dan gambar hasil tanpa perlu menjalankan kode.

## Pemeriksaan hasil dan batasan

- Seluruh **16 sel kode analisis** dan **satu sel tambahan peta interaktif** telah berhasil dijalankan melalui Python `.venv`, dan hasilnya tersimpan di notebook.
- Kelima kota pada peta berhasil dipasangkan dengan data penduduk 2023.
- Seluruh 99 titik berpotongan dengan gabungan poligon Jakarta pada peta yang dipakai.
- Kota hasil spatial join koordinat dapat berbeda dari kolom `Lokasi` sumber. Interpretasi wilayah cluster memakai posisi titik pada poligon yang disederhanakan; hasil ini bukan verifikasi batas administratif lapangan.
- Peta sederhana dapat mengurangi ketelitian batas wilayah. Buffer tidak memodelkan penghalang, akses pejalan kaki, pintu halte, atau jaringan jalan.
- Seleksi minimarket belum mempertimbangkan volume penumpang, pesaing, harga sewa, perizinan, dan kondisi tapak. Hasilnya adalah kandidat untuk peninjauan lebih lanjut, bukan rekomendasi investasi final.
- Cluster dibentuk berdasarkan kedekatan geografis. Ukuran kelompok tidak disyaratkan seimbang, dan cluster tunggal seperti Cibubur Junction dapat terbentuk.
- Enam cluster memberikan rincian lebih tinggi, tetapi belum dinyatakan lebih baik daripada empat cluster melalui metrik evaluasi atau validasi lapangan.
- Proyek menggunakan data penduduk **2023** dan tidak dimaksudkan sebagai gambaran kondisi penduduk atau layanan transportasi waktu nyata.

## Konteks akademik

Repositori ini mendokumentasikan pengerjaan tugas Analisis Data Spasial. Teks soal dipertahankan di notebook. Jika digunakan sebagai referensi pembelajaran, ikuti ketentuan atribusi, penggunaan data, dan integritas akademik yang berlaku pada institusi masing-masing.
