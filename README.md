# Optimasi Urutan Pemeriksaan dan Diagnosis Kerusakan Laptop Mati Total (Salman Komputer)

Aplikasi web berbasis **Python 3** dan **Streamlit** beserta skrip pengujian CLI untuk **Project Akhir Mata Kuliah Kecerdasan Buatan (5501029)** — Program Studi S1 Teknik Informatika, Fakultas Sains dan Teknologi, Universitas Muhammadiyah Sukabumi.

**Disusun oleh Kelompok 4, Kelas A:**
- Naufal Alexander (Ketua) — `2430511010`
- Gisal Dapa — `2430511023`
- Azra Abizar Zaky — `2430511022`
- Rakan Agung Hidayat — `2430511017`

---

## Ringkasan Sistem

Sistem ini mengintegrasikan dua paradigma Kecerdasan Buatan untuk mendiagnosis kerusakan **laptop mati total (*no power*)** di **Salman Komputer, Sukabumi**:

1. **Reasoning (*Backward Chaining*)** — Memverifikasi hipotesis kerusakan (`G1`–`G7`) berbasis **18 fakta (`F1`–`F18`)** dan **18 aturan produksi (`R1`–`R18`)**, lengkap dengan jejak pembuktian (*trace*) per premis (`cocok` / `tidak_cocok` / `belum_diisi`) serta pemangkasan simpul (*pruning*) yang tidak relevan.
2. **Searching (`BFS`, `UCS`, `A*`, dan `BC+A*`)** — Menentukan urutan pemeriksaan termurah pada graf ruang keadaan **24 simpul (`N0`–`N16`, `G1`–`G7`)** dan **51 sisi berarah berbobot** (dalam menit dengan konversi biaya jasa **Rp2.000/menit**) menggunakan fungsi heuristik *admissible* dan *consistent* $h(n, G)$.

Dengan integrasi **BC+A***, teknisi diarahkan langsung menuju komponen rusak spesifik — termasuk memisahkan kerusakan komponen mikro seperti kapasitor/MOSFET jalur B+ (`< Rp20.000`) agar tidak salah vonis mengganti satu unit *mainboard*.

---

## Struktur File Modular

| File | Fungsi |
| :--- | :--- |
| `data_model.py` | Data graf 24 simpul (Tabel 5), 51 sisi berbobot (Tabel 6), heuristik $h(n, G)$ (Tabel 7), 18 fakta `F1`–`F18` (Tabel 8), 18 aturan `R1`–`R18` (Tabel 9), skenario `S1`–`S5` (Tabel 10), preset demo, dan kasus uji `K1`–`K10` (Tabel 13). |
| `searching.py` | Implementasi `BFS` (`collections.deque`), `UCS` (`heapq`, $h=0$), `A*` (`heapq`, $f=g+h$, *tie-breaker* $h$ terkecil), `BC+A*` (`blocked` pruning), verifikasi heuristik otomatis, dan formatter SOP pemeriksaan. |
| `reasoning.py` | Mesin inferensi *Backward Chaining* (*goal-driven*) dengan *trace* per premis serta fungsi pemangkasan simpul (`prune_nodes`). |
| `benchmark.py` | Skrip pengujian CLI memakai `time.perf_counter()` (rata-rata 3.000 eksekusi per skenario `S1`–`S5`), verifikasi heuristik, uji unit `K1`–`K10`, ekspor `hasil_benchmark.json`, dan 2 grafik Matplotlib PNG. |
| `app.py` | Antarmuka web interaktif Streamlit (mode bahasa Teknisi Servis / Pengguna Awam, Preset Cepat `S1`–`S5` & `K10`, serta 3 tab utama). |
| `requirements.txt` | Daftar dependensi Python. |

---

## Cara Instalasi

Pastikan **Python 3.10+** sudah terpasang, kemudian jalankan perintah berikut di direktori proyek:

```bash
pip install -r requirements.txt
```

---

## Cara Menjalankan

### 1. Menjalankan Pengujian CLI (`benchmark.py`)

```bash
python benchmark.py
```

Skrip ini akan:
- Memverifikasi sifat *admissible* dan *consistent* fungsi heuristik $h(n, G)$ (100% lulus).
- Menjalankan benchmark **3.000 eksekusi per skenario** (`S1`–`S5`) untuk `BFS`, `UCS`, `A*`, dan `BC+A*` serta mencocokkan hasilnya dengan **Tabel 12**.
- Menjalankan **10 kasus uji unit (`K1`–`K10`)** dan mencocokkan hasilnya dengan **Tabel 13**.
- Menghasilkan file luaran:
  - `hasil_benchmark.json`
  - `grafik_perbandingan_waktu.png`
  - `grafik_perbandingan_simpul.png`

### 2. Menjalankan Aplikasi Web Streamlit (`app.py`)

```bash
streamlit run app.py
```

Aplikasi akan terbuka otomatis di browser (biasanya di `http://localhost:8501`).

---

## Ringkasan Hasil Verifikasi

### Perbandingan Algoritma Searching (Tabel 12 — 20/20 Cocok 100%)

| Skenario | Tujuan | BFS | UCS | A* | BC+A* |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **S1** | `G2` | 10 mnt (21 simpul) | 8 mnt (8 simpul) | 8 mnt (6 simpul) | **8 mnt (4 simpul)** |
| **S2** | `G4` | 35 mnt (14 simpul) | 13 mnt (13 simpul) | 13 mnt (4 simpul) | **13 mnt (4 simpul)** |
| **S3** | `G5` | 74 mnt (19 simpul) | 42 mnt (23 simpul) | 42 mnt (23 simpul) | **42 mnt (12 simpul)** |
| **S4** | `G6` | 52 mnt (15 simpul) | 42 mnt (24 simpul) | 42 mnt (23 simpul) | **42 mnt (12 simpul)** |
| **S5** | `G7` | 76 mnt (20 simpul) | 41 mnt (22 simpul) | 41 mnt (20 simpul) | **41 mnt (12 simpul)** |

### Uji Unit Backward Chaining (Tabel 13)
- **10/10 (100%) lulus**, termasuk penolakan hipotesis tidak terbukti pada **`K10`** (`Tidak terbukti`).
