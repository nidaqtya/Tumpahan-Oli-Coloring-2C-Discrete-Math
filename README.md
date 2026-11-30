# Tumpahan Oli Coloring - 2C Discrete Math

# Penjadwalan Pembersihan Tumpahan Oli Jalan Nasional Cibadak (Graph Coloring)

Repositori ini berisi implementasi **Graph Coloring** untuk memodelkan penjadwalan pembersihan tumpahan oli di koridor Jalan Nasional Cibadak, Kabupaten Sukabumi. Proyek ini merupakan Tugas Besar Mata Kuliah Matematika Diskrit Kelas 2C.

Dua algoritma pewarnaan graf digunakan untuk menyelesaikan permasalahan ini, yaitu **Greedy Coloring** dan **DSATUR**. Keduanya dibandingkan berdasarkan jumlah warna, validitas pewarnaan, distribusi simpul, dan waktu eksekusi. Program juga menyediakan simulasi graf dinamis untuk melihat perubahan hasil pewarnaan ketika terjadi penambahan konflik pada jaringan jalan.

---

## Identitas Kelompok

**Mata Kuliah:** Matematika Diskrit Lanjut  
**Kelas:** 2C-D4  
**Kelompok:** 4

| No. | Nama Anggota | NIM |
|---:|---|---|
| 1 | Falisha Reyhana | 251524067 |
| 2 | Najla Gianneta Agisny | 251524080 |
| 3 | Nida Atqiya | 251524082 |
| 4 | Salsabila Ramdhani Zahra | 251524086 |

---

## 1. Deskripsi Studi Kasus

Tumpahan oli di jalan dapat menyebabkan permukaan jalan menjadi licin dan meningkatkan risiko kecelakaan bagi pengguna jalan. Proses pembersihan perlu dilakukan dengan memperhatikan kondisi lalu lintas dan hubungan antarsegmen jalan agar kegiatan pembersihan tidak menimbulkan konflik tambahan.

Studi kasus mengambil koridor Jalan Nasional Cibadak, Kabupaten Sukabumi, dengan cakupan pemodelan dari Simpang Ratu hingga Ujung Timur Raya Bogor. Untuk menyederhanakan permasalahan, koridor tersebut dimodelkan menjadi 12 segmen lokasi. Setiap segmen direpresentasikan sebagai simpul (*vertex*), sedangkan hubungan konflik antarsegmen direpresentasikan sebagai sisi (*edge*).

Penjadwalan pembersihan dilakukan dengan prinsip bahwa dua segmen yang saling memiliki hubungan konflik tidak boleh dijadwalkan pada gelombang pembersihan yang sama. Dalam model ini digunakan asumsi ketersediaan 3 unit armada Damkar. Setiap warna merepresentasikan satu gelombang atau kelompok jadwal pembersihan.

## 2. Formulasi dan Pemodelan Graf

Permasalahan direpresentasikan menggunakan graf tidak berarah:

\[
G=(V,E)
\]

Keterangan:

- \(V\) merupakan himpunan simpul yang merepresentasikan segmen lokasi.
- \(E\) merupakan himpunan sisi yang merepresentasikan hubungan konflik antarsegmen.

### 2.1 Karakteristik Graf

| Komponen | Nilai |
|---|---|
| Jumlah simpul awal (\|V\|) | 12 |
| Jumlah sisi awal (\|E\|) | 15 |
| Jumlah sisi setelah event | 16 |
| Jenis graf | Undirected Graph |
| Algoritma | Greedy Coloring dan DSATUR |
| Jumlah gelombang yang digunakan | 3 |
| Jumlah unit Damkar | 3 unit (asumsi pemodelan) |

### 2.2 Daftar Simpul Lokasi

Setiap simpul merepresentasikan segmen lokasi yang dimodelkan pada koridor Cibadak.

| Simpul | Lokasi | Keterangan |
|---|---|---|
| V1 | Simpang Ratu | Titik awal koridor (Start) |
| V2 | Mutiara Salon Cibadak | Segmen ruas barat |
| V3 | Pelangi Cibadak | Segmen ruas barat-tengah |
| V4 | PHD Indonesia Cibadak | Segmen area komersial |
| V5 | Selatan PHD Cibadak | Segmen di sekitar area PHD |
| V6 | RS DKH / Yomart Cibadak | Segmen akses fasilitas kesehatan |
| V7 | Lapis Bogor Sangkuriang | Segmen yang terhubung dengan akses Gg. Jaksa |
| V8 | Erafone Cibadak | Segmen area pertokoan |
| V9 | The Public Coffee | Segmen sekitar akses lingkar pasar |
| V10 | Depan Mal Ramayana Cibadak | Segmen dengan parameter kepadatan 1.200 kendaraan/jam |
| V11 | CFC Ramayana Cibadak | Segmen ruas timur pasar |
| V12 | Ujung Timur Raya Bogor | Titik akhir koridor (Goal) |

### 2.3 Daftar Sisi, Bobot Konflik, dan Kapasitas

Sisi pada graf menunjukkan hubungan konflik antara dua segmen. Setiap sisi memiliki atribut bobot konflik dan kapasitas yang digunakan dalam pemodelan.

| No. | Sisi | Bobot Konflik | Kapasitas |
|---:|---|---:|---:|
| 1 | V1 – V2 | 1.0 | 1200 |
| 2 | V2 – V3 | 1.0 | 1200 |
| 3 | V3 – V4 | 1.0 | 1200 |
| 4 | V3 – V5 | 2.0 | 450 |
| 5 | V4 – V5 | 1.0 | 1200 |
| 6 | V5 – V6 | 1.0 | 1200 |
| 7 | V5 – V8 | 2.0 | 400 |
| 8 | V6 – V7 | 1.0 | 1200 |
| 9 | V7 – V8 | 1.0 | 1200 |
| 10 | V8 – V9 | 1.0 | 1200 |
| 11 | V8 – V10 | 2.0 | 450 |
| 12 | V9 – V10 | 1.0 | 1200 |
| 13 | V10 – V11 | 1.0 | 1200 |
| 14 | V10 – V12 | 2.0 | 750 |
| 15 | V11 – V12 | 1.0 | 1200 |

Nilai bobot konflik dan kapasitas merupakan atribut dalam model simulasi. Nilai tersebut digunakan sebagai parameter pemodelan dan tidak seluruhnya merupakan data lapangan yang telah diverifikasi.

### 2.4 Konsep Graph Coloring

Graph Coloring merupakan proses memberikan warna pada setiap simpul dengan ketentuan bahwa dua simpul yang bertetangga tidak boleh memiliki warna yang sama.

Dalam proyek ini:

- Simpul merepresentasikan segmen lokasi.
- Sisi merepresentasikan konflik antarsegmen.
- Warna merepresentasikan gelombang pembersihan.
- Simpul yang terhubung langsung harus mendapatkan warna berbeda.

Secara matematis, pewarnaan yang valid memenuhi:

\[
(u,v)\in E \Rightarrow c(u)\neq c(v)
\]

Dengan \(c(v)\) merupakan warna yang diberikan kepada simpul \(v\).

Target pemodelan adalah menggunakan maksimal 3 warna atau gelombang, sesuai asumsi jumlah unit Damkar yang digunakan.

---

## 3. Algoritma yang Diimplementasikan

Proyek ini membandingkan dua algoritma pewarnaan graf, yaitu Greedy Coloring sebagai algoritma dasar dan DSATUR sebagai algoritma pembanding.

### 3.1 Greedy Coloring

Greedy Coloring memberikan warna kepada simpul secara berurutan. Pada implementasi ini, simpul diproses berdasarkan urutan indeks, mulai dari V1 hingga V12.

Langkah kerja:

1. Memulai proses dari simpul pertama.
2. Memeriksa warna yang sudah digunakan oleh tetangga simpul.
3. Memilih warna terkecil yang belum digunakan oleh tetangganya.
4. Melanjutkan proses ke simpul berikutnya.
5. Mengulangi langkah tersebut sampai seluruh simpul mendapatkan warna.

Karakteristik:
- Proses pewarnaan sederhana dan berurutan.
- Pemilihan warna didasarkan pada warna yang sudah digunakan tetangga.
- Hasil pewarnaan bergantung pada urutan simpul.
- Tidak selalu menghasilkan pembagian jumlah simpul yang merata.

Pada implementasi ini, simpul diproses berdasarkan urutan ID secara menaik, mulai dari V1 hingga V12. Apabila terjadi penambahan sisi konflik, algoritma akan melakukan pewarnaan ulang terhadap seluruh simpul menggunakan struktur graf terbaru. Dengan demikian, setiap hasil pewarnaan tetap diperiksa berdasarkan hubungan konflik yang berlaku.

### 3.2 DSATUR (Degree of Saturation)

DSATUR merupakan algoritma pewarnaan graf yang menentukan urutan simpul berdasarkan derajat saturasi (*saturation degree*).

Derajat saturasi merupakan jumlah warna berbeda yang sudah digunakan oleh tetangga suatu simpul yang belum diwarnai.

Pada implementasi proyek ini, pemilihan simpul dilakukan dengan aturan:

1. Memilih simpul yang belum diwarnai dengan derajat saturasi tertinggi.
2. Jika terdapat nilai saturasi yang sama, memilih simpul dengan derajat (*degree*) tertinggi.
3. Jika masih sama, pemilihan mengikuti urutan simpul secara deterministik.
4. Memberikan warna terkecil yang belum digunakan oleh tetangganya.
5. Mengulangi proses sampai seluruh simpul mendapatkan warna.

Karakteristik:
- Pemilihan simpul dilakukan secara dinamis.
- Memprioritaskan simpul berdasarkan derajat saturasi.
- Menggunakan derajat simpul sebagai *tie-breaker*.
- Dapat menghasilkan urutan pewarnaan yang berbeda dari Greedy.

**Catatan:** Implementasi yang digunakan adalah DSATUR berdasarkan derajat saturasi dan derajat simpul. Bobot konflik dan kapasitas pada sisi graf merupakan atribut tambahan dan tidak menjadi dasar pengurutan simpul DSATUR.

---

## 4. Simulasi Graf Dinamis

Selain melakukan pewarnaan pada graf awal, program juga menyediakan simulasi dinamis untuk melihat perubahan hasil pewarnaan ketika kondisi graf mengalami perubahan.

Simulasi terdiri dari kondisi awal dan dua tahapan event.

### 4.1 Kondisi Awal (t = 0)

Pada kondisi awal, graf terdiri dari:
- 12 simpul.
- 15 sisi konflik.
- 3 gelombang warna berdasarkan hasil pewarnaan.

Kedua algoritma dijalankan pada graf awal untuk mendapatkan hasil pewarnaan masing-masing.

### 4.2 Evaluasi Kemacetan Awal

Program mengevaluasi titik kepadatan lalu lintas di Depan Mal Ramayana Cibadak (V10).

Parameter yang digunakan:
- Lokasi: V10 – Depan Mal Ramayana Cibadak.
- Kepadatan: 1.200 kendaraan/jam.
- Alokasi: 3 gelombang warna berdasarkan asumsi 3 unit Damkar.

Tahapan ini digunakan untuk mengevaluasi kondisi awal sebelum terjadi gangguan dinamis.

### 4.3 Gangguan Dinamis (t = 15 menit)

Dalam skenario simulasi, Gg. Jaksa diasumsikan tertutup akibat kendaraan mogok. Kondisi tersebut menyebabkan perubahan hubungan konflik antara V7 dan V10.

Program kemudian menambahkan sisi konflik baru:

\[
E'=E\cup\{(V7,V10)\}
\]

Setelah penambahan sisi tersebut, jumlah sisi graf berubah dari 15 menjadi 16.

Kedua algoritma dijalankan kembali untuk melihat respons terhadap perubahan graf.

### 4.4 Respons Algoritma terhadap Perubahan Graf

Berdasarkan hasil simulasi CLI, kedua algoritma menunjukkan respons yang berbeda terhadap penambahan sisi konflik antara V7 dan V10.

Greedy Coloring
- Menghasilkan urutan pemrosesan simpul awal: [1, 3, 6, 8, 11, 2, 4, 7, 9, 12, 5, 10].
- Setelah penambahan sisi konflik (V7, V10), urutan pemrosesan simpul tetap sama.
- Tidak terjadi perubahan urutan pemrosesan karena Greedy Coloring tetap mengikuti urutan simpul yang telah ditentukan.

DSATUR
- Menghasilkan urutan pemrosesan simpul awal: [2, 5, 7, 10, 1, 3, 6, 8, 11, 4, 9, 12].
- Setelah penambahan sisi konflik (V7, V10), urutan pemrosesan berubah menjadi [2, 5, 10, 1, 3, 6, 8, 11, 4, 7, 9, 12].
- Perubahan tersebut menunjukkan bahwa DSATUR menyesuaikan prioritas pemilihan simpul berdasarkan derajat saturasi dan derajat simpul pada struktur graf terbaru.

---

## 5. Struktur Direktori Proyek

```text
Tumpahan-Oli-Coloring-2C-Discrete-Math/
├── algorithms/
│   ├── __init__.py
│   ├── registry.py
│   └── coloring/
│       ├── dsatur.py
│       └── greedy_coloring.py
├── cases/
│   ├── scenario_loader.py
│   └── scenarios/
│       └── case_oli_sukabumi.yaml
├── config/
│   └── settings.py
├── core/
│   ├── base_algorithm.py
│   ├── graph_model.py
│   ├── interface.py
│   ├── simulation_observers.py
│   ├── simulation_runner.py
│   └── visualizer.py
├── docs/
│   ├── graf_cibadak_t0_awal.png
│   └── graf_cibadak_t15_dinamis.png
├── output/
│   └── output_case_cibadak_oli.json
├── scripts/
│   ├── cli_utils.py
│   ├── main_menu.py
│   ├── render_cibadak_graph.py
│   ├── run_benchmark.py
│   └── run_simulation.py
├── tests/
│   ├── test_all_scenarios.py
│   ├── test_coloring_validation.py
│   ├── test_dsatur_run.py
│   ├── test_dynamic_coloring.py
│   ├── test_scaffolding.py
│   └── test_scenario_loader.py
├── tracer/
│   ├── __init__.py
│   ├── delta_json_exporter.py
│   └── entropy_calculator.py
├── visualizer/
│   ├── index.html
│   ├── assets/
│   │   ├── css/
│   │   │   └── style.css
│   │   └── js/
│   │       ├── entropy-dashboard.js
│   │       ├── replayer-engine.js
│   │       └── viz-network.min.js
│   └── samples/
│       └── sample_case08_dstar.json
├── CASESS.md
├── GLOSSARY.md
├── TUTORIAL.md
├── README.md
└── requirements.txt
```

### Keterangan Direktori

| Direktori/File | Fungsi |
|---|---|
| `algorithms/` | Berisi implementasi dan registrasi algoritma pewarnaan graf |
| `algorithms/coloring/` | Berisi implementasi Greedy Coloring dan DSATUR |
| `cases/` | Berisi pemuat dan data skenario graf |
| `config/` | Berisi pengaturan program |
| `core/` | Berisi model graf, algoritma dasar, simulasi, observer, dan visualisasi |
| `docs/` | Menyimpan gambar graf kondisi awal dan dinamis |
| `output/` | Menyimpan hasil ekspor simulasi dalam format JSON |
| `scripts/` | Berisi menu utama, simulasi, benchmark, dan utilitas program |
| `tests/` | Berisi pengujian algoritma, validitas pewarnaan, dan simulasi |
| `tracer/` | Berisi komponen pencatatan dan ekspor hasil simulasi |
| `visualizer/` | Berisi dashboard visualisasi berbasis HTML, CSS, dan JavaScript |

---

## 6. Requirements dan Instalasi

### 6.1 Prasyarat

- Python versi 3.10 atau lebih baru.
- pip untuk instalasi dependensi.
- Git untuk mengambil repository.

### 6.2 Clone Repository

```bash
git clone https://github.com/nidaqtya/Tumpahan-Oli-Coloring-2C-Discrete-Math.git
```

Masuk ke direktori proyek:

```bash
cd Tumpahan-Oli-Coloring-2C-Discrete-Math
```

### 6.3 Membuat dan Mengaktifkan Virtual Environment

Buat virtual environment:

```bash
python -m venv venv
```

Aktifkan virtual environment pada Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 6.4 Instalasi Dependensi

Jalankan perintah berikut:

```bash
python -m pip install -r requirements.txt
```

Perintah tersebut akan menginstal seluruh pustaka yang dibutuhkan, termasuk NetworkX, PyYAML, Pandas, OpenPyXL, Matplotlib, dan Pytest.

---

## 7. Cara Menjalankan Program

Program menyediakan menu interaktif dan perintah CLI untuk menjalankan simulasi.

### 7.1 Menjalankan Menu Utama

Jalankan:

```bash
python -m scripts.main_menu
```

Menu utama menyediakan pilihan berikut:

| Pilihan | Fungsi |
|---|---|
| 1 | Melihat data graf dan bobot |
| 2 | Menjalankan Greedy Coloring |
| 3 | Menjalankan DSATUR |
| 4 | Membandingkan Greedy dan DSATUR |
| 5 | Menyimpan seluruh gambar PNG |
| 0 | Keluar dari program |

### 7.2 Menjalankan Simulasi melalui CLI

**Greedy Coloring**

```bash
python -m scripts.run_simulation cases/scenarios/case_oli_sukabumi.yaml -a greedy
```

**DSATUR**

```bash
python -m scripts.run_simulation cases/scenarios/case_oli_sukabumi.yaml -a dsatur
```

**Melihat bantuan argumen CLI**

```bash
python -m scripts.run_simulation --help
```

Setiap eksekusi simulasi menjalankan proses pewarnaan dan event yang didefinisikan pada skenario. Program juga menghasilkan visualisasi serta log kuantitatif dalam format JSON.

---

## 8. Hasil Benchmark

Benchmark dilakukan untuk membandingkan performa Greedy Coloring dan DSATUR pada graf awal yang terdiri dari 12 simpul dan 15 sisi konflik.

### 8.1 Perbandingan Hasil Algoritma

Hasil berikut diperoleh melalui menu perbandingan algoritma pada program.

| Aspek Evaluasi | Greedy Coloring | DSATUR |
|---|---:|---:|
| Jumlah simpul | 12 | 12 |
| Jumlah sisi konflik | 15 | 15 |
| Jumlah warna | 3 | 3 |
| Konflik warna | Tidak ada | Tidak ada |
| Validitas | True | True |
| Waktu eksekusi | 0,1797 ms | 0,2741 ms |

### 8.2 Pembagian Warna

| Warna | Greedy Coloring | DSATUR |
|---|---|---|
| Merah | V1, V3, V6, V8, V11 | V2, V5, V7, V10 |
| Biru | V2, V4, V7, V9, V12 | V1, V3, V6, V8, V11 |
| Kuning | V5, V10 | V4, V9, V12 |
| Distribusi | 5–5–2 | 4–5–3 |

### 8.3 Analisis Hasil Benchmark

Berdasarkan hasil pengujian, kedua algoritma menghasilkan 3 warna dan seluruh hasil pewarnaan dinyatakan valid. Hal ini menunjukkan bahwa tidak ditemukan dua simpul bertetangga yang memiliki warna sama.

Greedy Coloring memperoleh waktu eksekusi sebesar 0,1797 ms, sedangkan DSATUR memperoleh waktu sebesar 0,2741 ms pada pengujian tersebut. Greedy memiliki waktu eksekusi lebih rendah pada pengukuran ini.

Dari pembagian warna, Greedy menghasilkan distribusi 5–5–2, sedangkan DSATUR menghasilkan distribusi 4–5–3. Pembagian warna DSATUR terlihat lebih merata karena jumlah simpul pada setiap gelombang memiliki selisih yang lebih kecil.

Hasil waktu eksekusi merupakan pengukuran dari satu pengujian dan dapat berubah bergantung pada perangkat serta kondisi eksekusi.

---

## 9. Pengujian Program

Pengujian dilakukan menggunakan `pytest` untuk memeriksa beberapa bagian program, antara lain:

- Pemrosesan skenario graf.
- Validitas hasil pewarnaan Greedy.
- Validitas hasil pewarnaan DSATUR.
- Pengujian pewarnaan graf dinamis.
- Pemeriksaan struktur dan alur pemrosesan skenario.

Untuk menjalankan seluruh pengujian:

```bash
python -m pytest -v
```

Hasil pengujian terakhir:

```text
10 passed
```

Seluruh 10 pengujian berhasil dijalankan tanpa kegagalan.

---

## 10. Kesimpulan

Berdasarkan implementasi dan pengujian yang telah dilakukan, Graph Coloring dapat digunakan untuk memodelkan penjadwalan pembersihan segmen jalan yang memiliki hubungan konflik.

Greedy Coloring dan DSATUR sama-sama menghasilkan pewarnaan valid dengan 3 warna pada graf awal. Greedy memiliki waktu eksekusi lebih rendah pada pengujian benchmark, sedangkan DSATUR menghasilkan pembagian jumlah simpul yang lebih merata pada graf awal.

Pada simulasi dinamis, penambahan sisi konflik antara V7 dan V10 menyebabkan perubahan urutan pewarnaan DSATUR, sedangkan urutan yang ditampilkan Greedy tetap sama. Hal ini memperlihatkan perbedaan respons kedua algoritma terhadap perubahan struktur graf.

---

**Tugas Besar Matematika Diskrit — Kelas 2C - D4 Kelompok 4**