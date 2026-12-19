"""
data_model.py
Model data ruang keadaan (graf 24 simpul, 51 sisi), fungsi heuristik h(n, G),
basis pengetahuan (18 fakta F1-F18 dan 18 aturan produksi R1-R18), skenario
pengujian S1-S5, preset demo antarmuka, dan kasus uji unit K1-K10.

Sumber data:
Laporan Project Akhir Mata Kuliah Kecerdasan Buatan (5501029)
"Optimasi Urutan Pemeriksaan dan Diagnosis Kerusakan Laptop Mati Total pada
Salman Komputer Menggunakan Metode Backward Chaining dan Algoritma A*"
Kelompok 4, Kelas A, S1 Teknik Informatika, Universitas Muhammadiyah Sukabumi.
"""

from typing import Dict, List, Set, Tuple, Any

# Konstanta konversi waktu pemeriksaan ke biaya jasa teknisi (Rp2.000/menit)
COST_PER_MINUTE: int = 2000

# Simpul awal standar (nol, bukan huruf O)
START_NODE: str = "N0"

# Daftar 7 hipotesis tujuan (G1-G7)
GOAL_NODES: List[str] = ["G1", "G2", "G3", "G4", "G5", "G6", "G7"]

# ==============================================================================
# TABEL 5: Daftar simpul graf ruang keadaan (24 simpul: N0-N16 dan G1-G7)
# ==============================================================================
NODES: Dict[str, Dict[str, Any]] = {
    "N0": {
        "kode": "N0",
        "nama": "Awal: Laptop Mati Total",
        "nama_awam": "Kondisi Awal: Laptop Tidak Mau Menyala Sama Sekali",
        "kelompok": "Awal",
        "level": 0,
    },
    "N1": {
        "kode": "N1",
        "nama": "Cek Adaptor/Charger (LED & Output 19V)",
        "nama_awam": "Cek Kondisi Charger / Adaptor Listrik",
        "kelompok": "Eksternal",
        "level": 1,
    },
    "N2": {
        "kode": "N2",
        "nama": "Cek Port DC-In & Konektor Charger",
        "nama_awam": "Cek Lubang Colokan Charger di Laptop",
        "kelompok": "Eksternal",
        "level": 1,
    },
    "N3": {
        "kode": "N3",
        "nama": "Hard Reset / Power Drain (30 detik)",
        "nama_awam": "Buang Sisa Listrik (Tekan Tombol Power 30 Detik)",
        "kelompok": "Eksternal",
        "level": 1,
    },
    "N4": {
        "kode": "N4",
        "nama": "Uji Nyala Tanpa Baterai",
        "nama_awam": "Coba Nyalakan Laptop Langsung Pakai Charger Tanpa Baterai",
        "kelompok": "Eksternal",
        "level": 1,
    },
    "N5": {
        "kode": "N5",
        "nama": "Cek Tombol Power & Jalur Trigger",
        "nama_awam": "Cek Tombol Power Laptop",
        "kelompok": "Eksternal",
        "level": 1,
    },
    "N6": {
        "kode": "N6",
        "nama": "Cek Baterai CMOS/RTC & Reset BIOS",
        "nama_awam": "Reset Pengaturan Sistem Dasar (Baterai Koin BIOS)",
        "kelompok": "Ringan",
        "level": 2,
    },
    "N7": {
        "kode": "N7",
        "nama": "Buka Back Cover & Inspeksi Visual",
        "nama_awam": "Buka Penutup Belakang & Periksa Bagian Dalam Secara Visual",
        "kelompok": "Ringan",
        "level": 2,
    },
    "N8": {
        "kode": "N8",
        "nama": "Uji Minimal (Lepas RAM/SSD/Wi-Fi)",
        "nama_awam": "Coba Nyalakan Setelah Melepas RAM, SSD, dan Kartu Wi-Fi",
        "kelompok": "Ringan",
        "level": 2,
    },
    "N9": {
        "kode": "N9",
        "nama": "Cek Konektor & Voltase Baterai Internal",
        "nama_awam": "Periksa Kabel & Kesehatan Baterai Tanam di Dalam Laptop",
        "kelompok": "Ringan",
        "level": 2,
    },
    "N10": {
        "kode": "N10",
        "nama": "Bongkar Total Mainboard",
        "nama_awam": "Bongkar Mesin Utama (Mainboard) dari Casing",
        "kelompok": "Mainboard",
        "level": 3,
    },
    "N11": {
        "kode": "N11",
        "nama": "Ukur Rail Utama B+ (19V) & Fuse Input",
        "nama_awam": "Cek Jalur Listrik Utama Masuk ke Mesin (Oleh Teknisi)",
        "kelompok": "Rail",
        "level": 4,
    },
    "N12": {
        "kode": "N12",
        "nama": "Ukur Resistansi ke Ground (Cek Short)",
        "nama_awam": "Cek Apakah Ada Korsleting Listrik di Mesin (Oleh Teknisi)",
        "kelompok": "Rail",
        "level": 4,
    },
    "N13": {
        "kode": "N13",
        "nama": "Ukur Rail ALW 3,3V & 5V",
        "nama_awam": "Cek Jalur Listrik Siaga 3,3V & 5V (Oleh Teknisi)",
        "kelompok": "Rail",
        "level": 4,
    },
    "N14": {
        "kode": "N14",
        "nama": "Ukur Pin IC Charging (ACOK/ACIN)",
        "nama_awam": "Cek Chip Pengatur Pengisian Daya (Oleh Teknisi)",
        "kelompok": "Rail",
        "level": 4,
    },
    "N15": {
        "kode": "N15",
        "nama": "Suntik Tegangan & Deteksi Panas",
        "nama_awam": "Lacak Komponen Kecil yang Panas/Korslet (Oleh Teknisi)",
        "kelompok": "Isolasi",
        "level": 5,
    },
    "N16": {
        "kode": "N16",
        "nama": "Uji & Verifikasi Chip BIOS/EC (KBC)",
        "nama_awam": "Cek Chip Sistem Dasar BIOS & Pengontrol Utama (Oleh Teknisi)",
        "kelompok": "Isolasi",
        "level": 5,
    },
    "G1": {
        "kode": "G1",
        "nama": "Adaptor / Charger Rusak",
        "nama_awam": "Charger / Adaptor Laptop Rusak",
        "kelompok": "Goal",
        "level": 6,
    },
    "G2": {
        "kode": "G2",
        "nama": "Port DC-In / Baterai Bermasalah",
        "nama_awam": "Lubang Charger Longgar/Rusak atau Baterai Korslet",
        "kelompok": "Goal",
        "level": 6,
    },
    "G3": {
        "kode": "G3",
        "nama": "Tombol Power / Fleksibel Rusak",
        "nama_awam": "Tombol Power atau Kabel Fleksibelnya Rusak/Lepas",
        "kelompok": "Goal",
        "level": 6,
    },
    "G4": {
        "kode": "G4",
        "nama": "RAM / Periferal / BIOS Corrupt Ringan",
        "nama_awam": "Gangguan Ringan pada RAM, SSD, Baterai Koin, atau BIOS",
        "kelompok": "Goal",
        "level": 6,
    },
    "G5": {
        "kode": "G5",
        "nama": "IC Charging / MOSFET Input Rusak",
        "nama_awam": "Komponen Pengatur Pengisian Daya di Mesin Rusak",
        "kelompok": "Goal",
        "level": 6,
    },
    "G6": {
        "kode": "G6",
        "nama": "Short Kapasitor / MOSFET Jalur B+",
        "nama_awam": "Korsleting pada Komponen Mikro Jalur Daya (Bukan Ganti Mesin!)",
        "kelompok": "Goal",
        "level": 6,
    },
    "G7": {
        "kode": "G7",
        "nama": "IC Step-Down 3,3V/5V atau EC Rusak",
        "nama_awam": "Chip Pembagi Daya 3,3V/5V atau Chip Pengontrol Utama Rusak",
        "kelompok": "Goal",
        "level": 6,
    },
}

# ==============================================================================
# TABEL 6: Daftar sisi dan bobot pemeriksaan (51 sisi berarah berbobot positif)
# Urutan sisi dipertahankan persis seperti Tabel 6 pada laporan PDF.
# ==============================================================================
EDGES: List[Dict[str, Any]] = [
    {"no": 1, "dari": "N0", "ke": "N1", "menit": 3, "tindakan": "Ukur output adaptor/charger dengan multimeter", "tindakan_awam": "Cek lampu charger dan pastikan charger mengeluarkan listrik normal"},
    {"no": 2, "dari": "N0", "ke": "N3", "menit": 3, "tindakan": "Lakukan hard reset / power drain 30 detik", "tindakan_awam": "Lepas charger, lalu tekan dan tahan tombol power selama 30 detik"},
    {"no": 3, "dari": "N0", "ke": "N7", "menit": 10, "tindakan": "Buka back cover dan lakukan inspeksi visual", "tindakan_awam": "Buka penutup belakang laptop untuk mengecek kondisi bagian dalam"},
    {"no": 4, "dari": "N0", "ke": "N10", "menit": 38, "tindakan": "Shortcut: langsung bongkar total mainboard tanpa cek awal", "tindakan_awam": "Jalan pintas berisiko: langsung bongkar total mesin tanpa cek dasar"},
    {"no": 5, "dari": "N1", "ke": "G1", "menit": 2, "tindakan": "Konfirmasi adaptor drop/0V dengan adaptor uji", "tindakan_awam": "Coba pinjam/uji dengan charger lain yang dipastikan normal"},
    {"no": 6, "dari": "N1", "ke": "N2", "menit": 4, "tindakan": "Periksa fisik port DC-In dan pin tengah", "tindakan_awam": "Periksa lubang colokan charger apakah longgar, bengkok, atau gosong"},
    {"no": 7, "dari": "N1", "ke": "N4", "menit": 3, "tindakan": "Uji nyala adaptor langsung tanpa baterai", "tindakan_awam": "Lepas baterai lalu coba nyalakan laptop langsung memakai charger"},
    {"no": 8, "dari": "N1", "ke": "N5", "menit": 5, "tindakan": "Ukur tegangan dan respons tombol power", "tindakan_awam": "Periksa apakah tombol power macet atau tidak merespons saat ditekan"},
    {"no": 9, "dari": "N2", "ke": "G2", "menit": 3, "tindakan": "Konfirmasi port DC-In longgar/hangus/patah", "tindakan_awam": "Pastikan lubang colokan charger memang rusak/longgar/hangus"},
    {"no": 10, "dari": "N2", "ke": "N7", "menit": 8, "tindakan": "Buka back cover untuk cek kabel DC-In internal", "tindakan_awam": "Buka penutup belakang untuk mengecek kabel konektor charger di dalam"},
    {"no": 11, "dari": "N3", "ke": "N4", "menit": 2, "tindakan": "Uji nyala dengan adaptor saja tanpa baterai", "tindakan_awam": "Coba nyalakan laptop dengan charger saja tanpa memasang baterai"},
    {"no": 12, "dari": "N3", "ke": "N5", "menit": 4, "tindakan": "Periksa respons pin switch tombol power", "tindakan_awam": "Periksa tombol power apakah dapat memicu laptop menyala"},
    {"no": 13, "dari": "N3", "ke": "N6", "menit": 7, "tindakan": "Buka akses baterai CMOS dan reset RTC", "tindakan_awam": "Cabut sebentar baterai koin (CMOS) untuk mereset sistem dasar laptop"},
    {"no": 14, "dari": "N4", "ke": "G2", "menit": 3, "tindakan": "Menyala tanpa baterai; konfirmasi baterai short/rusak", "tindakan_awam": "Laptop menyala tanpa baterai, artinya baterai lama bermasalah/korslet"},
    {"no": 15, "dari": "N4", "ke": "N7", "menit": 8, "tindakan": "Buka back cover untuk inspeksi internal", "tindakan_awam": "Buka penutup belakang laptop untuk pengecekan komponen bagian dalam"},
    {"no": 16, "dari": "N4", "ke": "N9", "menit": 6, "tindakan": "Akses dan ukur tegangan pack baterai internal", "tindakan_awam": "Buka akses ke baterai tanam dan periksa sambungan kabelnya"},
    {"no": 17, "dari": "N5", "ke": "G3", "menit": 3, "tindakan": "Short manual pin power berhasil; switch rusak", "tindakan_awam": "Laptop menyala saat dipicu langsung oleh teknisi, artinya tombol power rusak"},
    {"no": 18, "dari": "N5", "ke": "N7", "menit": 8, "tindakan": "Buka back cover untuk cek fleksibel tombol power", "tindakan_awam": "Buka penutup belakang untuk mengecek kabel pita tombol power"},
    {"no": 19, "dari": "N6", "ke": "G4", "menit": 3, "tindakan": "Konfirmasi CMOS drop/BIOS hang setelah reset RTC", "tindakan_awam": "Laptop kembali normal setelah baterai koin/BIOS direset"},
    {"no": 20, "dari": "N6", "ke": "N8", "menit": 5, "tindakan": "Lanjutkan uji minimal tanpa RAM/SSD/Wi-Fi", "tindakan_awam": "Lepas komponen tambahan (RAM, SSD, Wi-Fi) lalu coba nyalakan kembali"},
    {"no": 21, "dari": "N7", "ke": "N8", "menit": 5, "tindakan": "Lepas periferal (RAM/SSD/Wi-Fi) dan uji nyala", "tindakan_awam": "Lepas RAM, SSD, dan kartu Wi-Fi untuk mengetahui apakah ada yang korslet"},
    {"no": 22, "dari": "N7", "ke": "N9", "menit": 4, "tindakan": "Ukur voltase konektor baterai internal", "tindakan_awam": "Periksa kabel dan arus dari baterai tanam laptop"},
    {"no": 23, "dari": "N7", "ke": "N6", "menit": 5, "tindakan": "Lepas dan ukur baterai CMOS 3V di mainboard", "tindakan_awam": "Lepas dan periksa baterai koin (CMOS) pada papan mesin"},
    {"no": 24, "dari": "N7", "ke": "N10", "menit": 18, "tindakan": "Lanjutkan pembongkaran mainboard dari casing", "tindakan_awam": "Lepas papan mesin utama dari casing untuk pemeriksaan teknisi"},
    {"no": 25, "dari": "N7", "ke": "G3", "menit": 5, "tindakan": "Fleksibel tombol power terlihat lepas/putus", "tindakan_awam": "Terlihat kabel pita tombol power terlepas atau putus"},
    {"no": 26, "dari": "N7", "ke": "G4", "menit": 25, "tindakan": "Shortcut: ganti satu set RAM/SSD/CMOS tanpa isolasi", "tindakan_awam": "Jalan pintas mahal: langsung ganti semua RAM/SSD/CMOS tanpa cek satu per satu"},
    {"no": 27, "dari": "N7", "ke": "G6", "menit": 42, "tindakan": "Shortcut: probe acak board tanpa melepas mainboard", "tindakan_awam": "Jalan pintas mahal: menebak komponen rusak secara acak tanpa pemeriksaan terarah"},
    {"no": 28, "dari": "N8", "ke": "G4", "menit": 3, "tindakan": "Konfirmasi RAM/SSD/Wi-Fi menyebabkan no-power", "tindakan_awam": "Dipastikan salah satu dari RAM/SSD/Wi-Fi yang membuat laptop mati"},
    {"no": 29, "dari": "N8", "ke": "N10", "menit": 16, "tindakan": "Bongkar mainboard karena uji minimal tetap mati", "tindakan_awam": "Bongkar mesin utama karena melepas RAM/SSD tidak membuat laptop menyala"},
    {"no": 30, "dari": "N9", "ke": "G2", "menit": 3, "tindakan": "Konfirmasi soket/baterai internal short atau 0V", "tindakan_awam": "Dipastikan baterai tanam atau soketnya rusak/korslet"},
    {"no": 31, "dari": "N9", "ke": "N10", "menit": 16, "tindakan": "Bongkar mainboard untuk cek jalur power internal", "tindakan_awam": "Bongkar mesin utama untuk memeriksa jalur listrik internal"},
    {"no": 32, "dari": "N10", "ke": "N11", "menit": 5, "tindakan": "Ukur tegangan rail utama B+ (19V) & fuse input", "tindakan_awam": "Teknisi mengukur aliran listrik utama 19V yang masuk ke mesin"},
    {"no": 33, "dari": "N10", "ke": "N12", "menit": 5, "tindakan": "Ukur resistansi jalur B+/3V/5V terhadap ground", "tindakan_awam": "Teknisi mengecek apakah ada jalur listrik yang mengalami korsleting"},
    {"no": 34, "dari": "N10", "ke": "N16", "menit": 12, "tindakan": "Langsung baca/flash chip BIOS & cek IC EC", "tindakan_awam": "Teknisi langsung mengecek dan memprogram ulang chip BIOS/EC"},
    {"no": 35, "dari": "N10", "ke": "G5", "menit": 36, "tindakan": "Shortcut: probe acak area IC charging tanpa cek rail", "tindakan_awam": "Jalan pintas mahal: langsung menebak area IC pengisian tanpa ukur jalur listrik"},
    {"no": 36, "dari": "N10", "ke": "G6", "menit": 35, "tindakan": "Shortcut: telusuri short acak board tanpa isolasi", "tindakan_awam": "Jalan pintas mahal: mencari titik korslet secara acak tanpa pelacakan terukur"},
    {"no": 37, "dari": "N10", "ke": "G7", "menit": 38, "tindakan": "Shortcut: langsung uji/angkat IC power tanpa cek ALW", "tindakan_awam": "Jalan pintas berisiko: langsung mencopot chip daya tanpa mengecek jalurnya"},
    {"no": 38, "dari": "N11", "ke": "N14", "menit": 6, "tindakan": "Ukur sinyal ACOK, ACIN, dan gate MOSFET input", "tindakan_awam": "Teknisi memeriksa sinyal kerja chip pengatur pengisian daya"},
    {"no": 39, "dari": "N11", "ke": "N12", "menit": 4, "tindakan": "Ukur resistansi rail B+ terhadap ground", "tindakan_awam": "Teknisi memastikan apakah jalur listrik utama mengalami korsleting"},
    {"no": 40, "dari": "N11", "ke": "N13", "menit": 6, "tindakan": "B+ normal; lanjut ukur rail ALW 3,3V dan 5V", "tindakan_awam": "Jalur utama normal, teknisi lanjut mengecek jalur listrik siaga 3,3V & 5V"},
    {"no": 41, "dari": "N12", "ke": "N15", "menit": 7, "tindakan": "Short terdeteksi; suntik tegangan & deteksi panas", "tindakan_awam": "Korsleting ditemukan; teknisi mencari komponen kecil yang panas"},
    {"no": 42, "dari": "N12", "ke": "N13", "menit": 5, "tindakan": "Tidak short; lanjut ukur rail ALW 3,3V dan 5V", "tindakan_awam": "Tidak ada korslet; teknisi lanjut mengukur jalur listrik siaga 3,3V & 5V"},
    {"no": 43, "dari": "N13", "ke": "N16", "menit": 7, "tindakan": "ALW hadir; cek chip BIOS & sinyal EC (RSMRST)", "tindakan_awam": "Listrik siaga normal; teknisi mengecek chip BIOS dan chip pengontrol utama"},
    {"no": 44, "dari": "N13", "ke": "G7", "menit": 4, "tindakan": "ALW hilang/drop; konfirmasi IC step-down 3,3V/5V rusak", "tindakan_awam": "Listrik siaga tidak keluar; dipastikan chip pembagi daya 3,3V/5V rusak"},
    {"no": 45, "dari": "N14", "ke": "G5", "menit": 4, "tindakan": "ACOK/ACIN gagal; konfirmasi IC charging/MOSFET rusak", "tindakan_awam": "Sinyal chip pengisian gagal; dipastikan IC charging/MOSFET input rusak"},
    {"no": 46, "dari": "N14", "ke": "N12", "menit": 4, "tindakan": "Cek resistansi bila tegangan charging tertahan", "tindakan_awam": "Teknisi mengecek apakah ada korsleting yang menahan arus pengisian"},
    {"no": 47, "dari": "N15", "ke": "G6", "menit": 3, "tindakan": "Konfirmasi kapasitor/MOSFET kecil short (panas)", "tindakan_awam": "Komponen mikro (kapasitor/MOSFET kecil) yang panas ditemukan; cukup ganti komponen ini (< Rp20.000), bukan ganti mainboard"},
    {"no": 48, "dari": "N15", "ke": "G5", "menit": 5, "tindakan": "Sumber panas pada area IC charging/MOSFET input", "tindakan_awam": "Sumber panas terdeteksi di area chip pengatur pengisian daya"},
    {"no": 49, "dari": "N15", "ke": "G7", "menit": 6, "tindakan": "Sumber panas pada area IC step-down/EC", "tindakan_awam": "Sumber panas terdeteksi di area chip pembagi daya/pengontrol utama"},
    {"no": 50, "dari": "N16", "ke": "G4", "menit": 4, "tindakan": "Konfirmasi BIOS corrupt (pulih pasca reflash ringan)", "tindakan_awam": "Program BIOS hanya error dan dapat dipulihkan dengan pemrograman ulang"},
    {"no": 51, "dari": "N16", "ke": "G7", "menit": 4, "tindakan": "Sinyal EC/KBC tidak merespons; konfirmasi IC EC rusak", "tindakan_awam": "Chip pengontrol utama (EC) tidak merespons dan perlu perbaikan/penggantian"},
]


def build_adjacency_list() -> Dict[str, List[Tuple[str, int, str]]]:
    """Membangun adjacency list dari EDGES dengan mempertahankan urutan Tabel 6."""
    adj: Dict[str, List[Tuple[str, int, str]]] = {code: [] for code in NODES}
    for edge in EDGES:
        adj[edge["dari"]].append((edge["ke"], edge["menit"], edge["tindakan"]))
    return adj


GRAPH: Dict[str, List[Tuple[str, int, str]]] = build_adjacency_list()

# Indeks cepat (dari, ke) -> metadata sisi
EDGE_LOOKUP: Dict[Tuple[str, str], Dict[str, Any]] = {
    (e["dari"], e["ke"]): e for e in EDGES
}

# ==============================================================================
# TABEL 7: Nilai heuristik h(n, G) setiap simpul terhadap tujuan (menit)
# ==============================================================================
HEURISTICS: Dict[str, Dict[str, int]] = {
    "N0":  {"G1": 4, "G2": 7, "G3": 8, "G4": 11, "G5": 34, "G6": 34, "G7": 33},
    "N1":  {"G1": 2, "G2": 5, "G3": 5, "G4": 10, "G5": 33, "G6": 33, "G7": 32},
    "N2":  {"G1": 0, "G2": 3, "G3": 9, "G4": 12, "G5": 32, "G6": 32, "G7": 31},
    "N3":  {"G1": 0, "G2": 5, "G3": 5, "G4": 9,  "G5": 32, "G6": 32, "G7": 31},
    "N4":  {"G1": 0, "G2": 3, "G3": 9, "G4": 10, "G5": 30, "G6": 30, "G7": 29},
    "N5":  {"G1": 0, "G2": 8, "G3": 3, "G4": 12, "G5": 32, "G6": 32, "G7": 31},
    "N6":  {"G1": 0, "G2": 0, "G3": 0, "G4": 3,  "G5": 30, "G6": 30, "G7": 29},
    "N7":  {"G1": 0, "G2": 6, "G3": 4, "G4": 5,  "G5": 28, "G6": 28, "G7": 27},
    "N8":  {"G1": 0, "G2": 0, "G3": 0, "G4": 3,  "G5": 26, "G6": 26, "G7": 25},
    "N9":  {"G1": 0, "G2": 3, "G3": 0, "G4": 15, "G5": 25, "G6": 25, "G7": 24},
    "N10": {"G1": 0, "G2": 0, "G3": 0, "G4": 14, "G5": 13, "G6": 13, "G7": 12},
    "N11": {"G1": 0, "G2": 0, "G3": 0, "G4": 12, "G5": 9,  "G6": 12, "G7": 9},
    "N12": {"G1": 0, "G2": 0, "G3": 0, "G4": 10, "G5": 10, "G6": 9,  "G7": 8},
    "N13": {"G1": 0, "G2": 0, "G3": 0, "G4": 9,  "G5": 0,  "G6": 0,  "G7": 4},
    "N14": {"G1": 0, "G2": 0, "G3": 0, "G4": 14, "G5": 4,  "G6": 13, "G7": 12},
    "N15": {"G1": 0, "G2": 0, "G3": 0, "G4": 0,  "G5": 5,  "G6": 3,  "G7": 6},
    "N16": {"G1": 0, "G2": 0, "G3": 0, "G4": 4,  "G5": 0,  "G6": 0,  "G7": 4},
    "G1":  {"G1": 0, "G2": 0, "G3": 0, "G4": 0,  "G5": 0,  "G6": 0,  "G7": 0},
    "G2":  {"G1": 0, "G2": 0, "G3": 0, "G4": 0,  "G5": 0,  "G6": 0,  "G7": 0},
    "G3":  {"G1": 0, "G2": 0, "G3": 0, "G4": 0,  "G5": 0,  "G6": 0,  "G7": 0},
    "G4":  {"G1": 0, "G2": 0, "G3": 0, "G4": 0,  "G5": 0,  "G6": 0,  "G7": 0},
    "G5":  {"G1": 0, "G2": 0, "G3": 0, "G4": 0,  "G5": 0,  "G6": 0,  "G7": 0},
    "G6":  {"G1": 0, "G2": 0, "G3": 0, "G4": 0,  "G5": 0,  "G6": 0,  "G7": 0},
    "G7":  {"G1": 0, "G2": 0, "G3": 0, "G4": 0,  "G5": 0,  "G6": 0,  "G7": 0},
}

# Nilai biaya optimal h*(N0, G) referensi dari Tabel 7
H_STAR_N0_REFERENCE: Dict[str, int] = {
    "G1": 5,
    "G2": 8,
    "G3": 10,
    "G4": 13,
    "G5": 42,
    "G6": 42,
    "G7": 41,
}

# ==============================================================================
# TABEL 8: Daftar fakta gejala dan hasil pemeriksaan (18 fakta: F1-F18)
# ==============================================================================
FACTS: Dict[str, Dict[str, Any]] = {
    "F1": {
        "kode": "F1",
        "deskripsi": "LED indikator adaptor/charger",
        "deskripsi_awam": "Apakah lampu kecil di kotak charger menyala saat dicolok ke listrik?",
        "nilai": ["mati", "menyala_normal"],
        "label_nilai": {
            "mati": "Mati",
            "menyala_normal": "Menyala normal",
        },
        "label_awam": {
            "mati": "Lampu charger mati total",
            "menyala_normal": "Lampu charger menyala normal",
        },
        "kategori": "Eksternal",
    },
    "F2": {
        "kode": "F2",
        "deskripsi": "Output tegangan adaptor (multimeter)",
        "deskripsi_awam": "Apakah charger mengeluarkan daya normal (19V) atau sudah dicek normal?",
        "nilai": ["normal_19v", "drop_0v"],
        "label_nilai": {
            "normal_19v": "Normal (~19V)",
            "drop_0v": "Drop / 0V",
        },
        "label_awam": {
            "normal_19v": "Charger normal / menyala di laptop lain",
            "drop_0v": "Charger tidak mengeluarkan listrik / drop",
        },
        "kategori": "Eksternal",
    },
    "F3": {
        "kode": "F3",
        "deskripsi": "Kondisi fisik port DC-In",
        "deskripsi_awam": "Bagaimana kondisi lubang colokan charger di bodi laptop?",
        "nilai": ["normal", "longgar_hangus"],
        "label_nilai": {
            "normal": "Normal",
            "longgar_hangus": "Longgar / hangus / patah",
        },
        "label_awam": {
            "normal": "Rapat, bersih, tidak goyang",
            "longgar_hangus": "Longgar, goyang, patah, atau ada bekas gosong",
        },
        "kategori": "Eksternal",
    },
    "F4": {
        "kode": "F4",
        "deskripsi": "Respons uji nyala tanpa baterai",
        "deskripsi_awam": "Jika baterai dilepas dan hanya pakai charger, apakah laptop menyala?",
        "nilai": ["menyala", "tetap_mati"],
        "label_nilai": {
            "menyala": "Menyala",
            "tetap_mati": "Tetap mati",
        },
        "label_awam": {
            "menyala": "Ya, laptop langsung menyala",
            "tetap_mati": "Tidak, laptop tetap mati",
        },
        "kategori": "Eksternal",
    },
    "F5": {
        "kode": "F5",
        "deskripsi": "Respons short manual pin power / tombol",
        "deskripsi_awam": "Apakah laptop menyala jika tombol power dipicu langsung (oleh teknisi)?",
        "nilai": ["menyala", "tetap_mati"],
        "label_nilai": {
            "menyala": "Menyala",
            "tetap_mati": "Tetap mati",
        },
        "label_awam": {
            "menyala": "Ya, menyala (berarti tombol power bermasalah)",
            "tetap_mati": "Tetap mati meski dipicu langsung",
        },
        "kategori": "Eksternal",
    },
    "F6": {
        "kode": "F6",
        "deskripsi": "Kondisi baterai CMOS / reset RTC",
        "deskripsi_awam": "Apakah baterai koin (CMOS) lemah atau sistem BIOS hang?",
        "nilai": ["drop_hang", "normal"],
        "label_nilai": {
            "drop_hang": "Drop / hang",
            "normal": "Normal",
        },
        "label_awam": {
            "drop_hang": "Ya, lemah / pulih setelah reset baterai koin",
            "normal": "Normal",
        },
        "kategori": "Ringan",
    },
    "F7": {
        "kode": "F7",
        "deskripsi": "Hasil uji minimal (lepas RAM/SSD/Wi-Fi)",
        "deskripsi_awam": "Apakah laptop menyala setelah RAM, SSD, dan kartu Wi-Fi dilepas sementara?",
        "nilai": ["menyala", "tetap_mati"],
        "label_nilai": {
            "menyala": "Menyala",
            "tetap_mati": "Tetap mati",
        },
        "label_awam": {
            "menyala": "Ya, laptop merespons / menyala",
            "tetap_mati": "Tetap mati",
        },
        "kategori": "Ringan",
    },
    "F8": {
        "kode": "F8",
        "deskripsi": "Tegangan baterai internal / konektor",
        "deskripsi_awam": "Apakah baterai tanam di dalam laptop rusak, kembung, atau korslet?",
        "nilai": ["normal", "drop_short"],
        "label_nilai": {
            "normal": "Normal",
            "drop_short": "Drop / short",
        },
        "label_awam": {
            "normal": "Baterai tanam normal",
            "drop_short": "Baterai tanam rusak / drop / korslet",
        },
        "kategori": "Ringan",
    },
    "F9": {
        "kode": "F9",
        "deskripsi": "Bau hangus atau korosi / bekas cairan",
        "deskripsi_awam": "Apakah tercium bau gosong atau laptop pernah ketumpahan air/cairan?",
        "nilai": ["ya", "tidak"],
        "label_nilai": {
            "ya": "Ya",
            "tidak": "Tidak",
        },
        "label_awam": {
            "ya": "Ya, ada bau gosong atau bekas tumpahan cairan",
            "tidak": "Tidak ada bau gosong maupun bekas cairan",
        },
        "kategori": "Visual",
    },
    "F10": {
        "kode": "F10",
        "deskripsi": "Fleksibel tombol power putus/lepas",
        "deskripsi_awam": "Apakah kabel pita tipis tombol power terlihat lepas atau sobek?",
        "nilai": ["ya", "tidak"],
        "label_nilai": {
            "ya": "Ya",
            "tidak": "Tidak",
        },
        "label_awam": {
            "ya": "Ya, kabel tombol power lepas/putus",
            "tidak": "Tidak, terpasang rapi",
        },
        "kategori": "Ringan",
    },
    "F11": {
        "kode": "F11",
        "deskripsi": "Tegangan rail utama B+ (19V) & fuse input",
        "deskripsi_awam": "Hasil cek teknisi: apakah aliran listrik utama 19V masuk ke papan mesin?",
        "nilai": ["normal_19v", "hilang_drop"],
        "label_nilai": {
            "normal_19v": "Normal (~19V)",
            "hilang_drop": "Hilang / drop",
        },
        "label_awam": {
            "normal_19v": "Aliran listrik utama masuk normal",
            "hilang_drop": "Aliran listrik utama terputus / drop",
        },
        "kategori": "Mainboard",
    },
    "F12": {
        "kode": "F12",
        "deskripsi": "Resistansi rail B+ / 3V / 5V ke ground",
        "deskripsi_awam": "Hasil cek teknisi: apakah ditemukan korsleting pada jalur listrik mesin?",
        "nilai": ["normal", "short_mendekati_0"],
        "label_nilai": {
            "normal": "Normal",
            "short_mendekati_0": "Short (mendekati 0 Ohm)",
        },
        "label_awam": {
            "normal": "Tidak ada korsleting di papan mesin",
            "short_mendekati_0": "Ada korsleting (short) di jalur listrik mesin",
        },
        "kategori": "Mainboard",
    },
    "F13": {
        "kode": "F13",
        "deskripsi": "Sinyal ACOK / ACIN pada IC charging",
        "deskripsi_awam": "Hasil cek teknisi: apakah chip pengatur pengisian daya bekerja normal?",
        "nilai": ["normal", "hilang_drop"],
        "label_nilai": {
            "normal": "Normal",
            "hilang_drop": "Hilang / drop",
        },
        "label_awam": {
            "normal": "Chip pengisian daya bekerja normal",
            "hilang_drop": "Sinyal chip pengisian daya hilang/bermasalah",
        },
        "kategori": "Mainboard",
    },
    "F14": {
        "kode": "F14",
        "deskripsi": "Tegangan rail ALW 3,3V dan 5V",
        "deskripsi_awam": "Hasil cek teknisi: apakah tegangan siaga 3,3V dan 5V tersedia?",
        "nilai": ["normal", "hilang_drop"],
        "label_nilai": {
            "normal": "Normal",
            "hilang_drop": "Hilang / drop",
        },
        "label_awam": {
            "normal": "Tegangan siaga 3,3V & 5V hadir normal",
            "hilang_drop": "Tegangan siaga 3,3V & 5V hilang / drop",
        },
        "kategori": "Mainboard",
    },
    "F15": {
        "kode": "F15",
        "deskripsi": "Titik panas saat suntik tegangan",
        "deskripsi_awam": "Hasil cek teknisi: di bagian mana komponen terasa panas saat dilacak?",
        "nilai": ["kapasitor_mosfet_b+", "area_charging", "area_stepdown_ec", "tidak_ada"],
        "label_nilai": {
            "kapasitor_mosfet_b+": "Kapasitor / MOSFET jalur B+",
            "area_charging": "Area IC charging / MOSFET input",
            "area_stepdown_ec": "Area IC step-down / EC",
            "tidak_ada": "Tidak ada titik panas",
        },
        "label_awam": {
            "kapasitor_mosfet_b+": "Komponen kecil (kapasitor/MOSFET) jalur daya utama",
            "area_charging": "Area chip pengisian daya",
            "area_stepdown_ec": "Area chip pembagi daya / pengontrol utama",
            "tidak_ada": "Tidak ditemukan komponen panas",
        },
        "kategori": "Mainboard",
    },
    "F16": {
        "kode": "F16",
        "deskripsi": "Respons chip BIOS pasca reflash ringan",
        "deskripsi_awam": "Hasil cek teknisi: apakah laptop pulih setelah chip BIOS diprogram ulang?",
        "nilai": ["pulih", "gagal"],
        "label_nilai": {
            "pulih": "Pulih",
            "gagal": "Gagal",
        },
        "label_awam": {
            "pulih": "Ya, laptop pulih setelah program ulang BIOS",
            "gagal": "Tetap gagal setelah program ulang BIOS",
        },
        "kategori": "Mainboard",
    },
    "F17": {
        "kode": "F17",
        "deskripsi": "Sinyal EC/KBC (RSMRST#)",
        "deskripsi_awam": "Hasil cek teknisi: apakah chip pengontrol utama (EC) merespons?",
        "nilai": ["normal", "gagal"],
        "label_nilai": {
            "normal": "Normal",
            "gagal": "Gagal",
        },
        "label_awam": {
            "normal": "Chip pengontrol utama merespons normal",
            "gagal": "Chip pengontrol utama tidak merespons / rusak",
        },
        "kategori": "Mainboard",
    },
    "F18": {
        "kode": "F18",
        "deskripsi": "LED indikator charger pada bodi laptop",
        "deskripsi_awam": "Bagaimana kondisi lampu indikator charger di samping/depan bodi laptop?",
        "nilai": ["mati", "berkedip_redup", "menyala_normal"],
        "label_nilai": {
            "mati": "Mati",
            "berkedip_redup": "Berkedip / redup",
            "menyala_normal": "Menyala normal",
        },
        "label_awam": {
            "mati": "Lampu indikator di laptop mati total",
            "berkedip_redup": "Lampu berkedip, redup, atau langsung mati saat dicolok",
            "menyala_normal": "Lampu indikator di laptop menyala terang normal",
        },
        "kategori": "Eksternal",
    },
}

# ==============================================================================
# TABEL 9: Daftar aturan diagnosis laptop mati total (18 aturan: R1-R18)
# ==============================================================================
RULES: List[Dict[str, Any]] = [
    {
        "kode": "R1",
        "premis": {"F1": "mati", "F2": "drop_0v"},
        "tujuan": "G1",
        "rekomendasi": "Ganti adaptor/charger sesuai spesifikasi OEM.",
        "rekomendasi_awam": "Charger laptop Anda rusak dan tidak mengalirkan listrik. Cukup ganti charger dengan spesifikasi voltase/ampere yang sesuai (mesin laptop aman).",
        "sumber": "Wawancara Salman Komputer",
    },
    {
        "kode": "R2",
        "premis": {"F18": "mati", "F2": "drop_0v"},
        "tujuan": "G1",
        "rekomendasi": "Uji ulang dengan adaptor 19V normal.",
        "rekomendasi_awam": "Tegangan charger turun/kosong. Coba nyalakan laptop menggunakan charger 19V lain yang dipastikan normal sebelum membongkar laptop.",
        "sumber": "Hardware Maintenance Manual",
    },
    {
        "kode": "R3",
        "premis": {"F2": "normal_19v", "F3": "longgar_hangus"},
        "tujuan": "G2",
        "rekomendasi": "Perbaiki atau ganti port jack DC-In.",
        "rekomendasi_awam": "Lubang colokan charger di laptop longgar atau gosong sehingga listrik tidak masuk. Cukup perbaiki atau ganti konektor colokan charger tanpa ganti mesin.",
        "sumber": "Wawancara Salman Komputer",
    },
    {
        "kode": "R4",
        "premis": {"F2": "normal_19v", "F4": "menyala"},
        "tujuan": "G2",
        "rekomendasi": "Baterai short/rusak; ganti baterai baru.",
        "rekomendasi_awam": "Laptop mau menyala saat baterai dilepas, artinya baterai lama mengalami korslet/rusak. Cukup ganti baterai baru tanpa perlu servis mainboard.",
        "sumber": "Wawancara Salman Komputer",
    },
    {
        "kode": "R5",
        "premis": {"F2": "normal_19v", "F4": "tetap_mati", "F8": "drop_short"},
        "tujuan": "G2",
        "rekomendasi": "Lepas dan ganti pack baterai internal/konektor.",
        "rekomendasi_awam": "Baterai tanam di dalam laptop mengalami korslet/drop. Teknisi cukup melepas dan mengganti baterai internal atau konektornya.",
        "sumber": "Hardware Maintenance Manual",
    },
    {
        "kode": "R6",
        "premis": {"F2": "normal_19v", "F4": "tetap_mati", "F5": "menyala"},
        "tujuan": "G3",
        "rekomendasi": "Bersihkan atau ganti switch tombol power (~Rp25k–Rp75k).",
        "rekomendasi_awam": "Mesin laptop sebenarnya normal, hanya sakelar tombol power yang rusak/kotor. Biaya ganti tombol power terjangkau (~Rp25.000–Rp75.000).",
        "sumber": "Wawancara Salman Komputer",
    },
    {
        "kode": "R7",
        "premis": {"F2": "normal_19v", "F10": "ya"},
        "tujuan": "G3",
        "rekomendasi": "Pasang ulang/ganti fleksibel tombol power.",
        "rekomendasi_awam": "Kabel pita tombol power lepas atau putus. Cukup dipasang kembali atau diganti kabel fleksibelnya saja.",
        "sumber": "Hardware Maintenance Manual",
    },
    {
        "kode": "R8",
        "premis": {"F2": "normal_19v", "F4": "tetap_mati", "F6": "drop_hang"},
        "tujuan": "G4",
        "rekomendasi": "Reset RTC dan ganti baterai CMOS CR2032 (~Rp5k–Rp15k).",
        "rekomendasi_awam": "Sistem dasar laptop hanya macet (hang) atau baterai koin habis. Cukup reset dan ganti baterai koin CR2032 (~Rp5.000–Rp15.000).",
        "sumber": "Hardware Maintenance Manual",
    },
    {
        "kode": "R9",
        "premis": {"F2": "normal_19v", "F4": "tetap_mati", "F7": "menyala"},
        "tujuan": "G4",
        "rekomendasi": "Isolasi periferal (RAM/SSD/Wi-Fi) bermasalah.",
        "rekomendasi_awam": "Salah satu komponen lepasan (RAM, SSD, atau kartu Wi-Fi) bermasalah sehingga menghambat laptop menyala. Cukup bersihkan atau ganti komponen tersebut saja.",
        "sumber": "Wawancara Salman Komputer",
    },
    {
        "kode": "R10",
        "premis": {"F14": "normal", "F16": "pulih"},
        "tujuan": "G4",
        "rekomendasi": "Reflash chip BIOS (tidak perlu ganti mainboard).",
        "rekomendasi_awam": "Program BIOS korup ringan. Cukup diprogram ulang (reflash) oleh teknisi dan tidak perlu mengganti mainboard.",
        "sumber": "Hardware Maintenance Manual",
    },
    {
        "kode": "R11",
        "premis": {"F2": "normal_19v", "F11": "hilang_drop", "F13": "hilang_drop"},
        "tujuan": "G5",
        "rekomendasi": "Ganti IC charging/MOSFET input (~Rp20k–Rp65k).",
        "rekomendasi_awam": "Chip pengatur arus masuk (IC charging/MOSFET) rusak. Cukup ganti komponen spesifik ini (~Rp20.000–Rp65.000) tanpa mengganti seluruh mainboard.",
        "sumber": "Wawancara & Skematik Rail",
    },
    {
        "kode": "R12",
        "premis": {"F18": "berkedip_redup", "F12": "short_mendekati_0", "F15": "area_charging"},
        "tujuan": "G5",
        "rekomendasi": "Ganti MOSFET/IC charging spesifik yang short.",
        "rekomendasi_awam": "Terdeteksi korsleting khusus di bagian pengisian daya. Teknisi cukup mengganti MOSFET/IC charging yang panas tanpa mengganti mainboard.",
        "sumber": "Skematik Rail & Wawancara",
    },
    {
        "kode": "R13",
        "premis": {"F9": "ya", "F11": "hilang_drop", "F13": "hilang_drop"},
        "tujuan": "G5",
        "rekomendasi": "Bersihkan korosi PCB & ganti komponen input.",
        "rekomendasi_awam": "Ada karat/bekas cairan di jalur masuk listrik. Perlu dibersihkan secara menyeluruh dan diganti komponen pengisian yang terdampak.",
        "sumber": "Wawancara Salman Komputer",
    },
    {
        "kode": "R14",
        "premis": {"F11": "hilang_drop", "F12": "short_mendekati_0", "F15": "kapasitor_mosfet_b+"},
        "tujuan": "G6",
        "rekomendasi": "Ganti kapasitor/MOSFET kecil B+ (< Rp20.000); jangan ganti mainboard.",
        "rekomendasi_awam": "Kabar baik! Penyebab mati total hanyalah korsleting pada komponen mikro (kapasitor/MOSFET kecil) seharga di bawah Rp20.000. Anda TIDAK perlu mengganti satu unit mainboard!",
        "sumber": "Wawancara Salman Komputer",
    },
    {
        "kode": "R15",
        "premis": {"F18": "berkedip_redup", "F12": "short_mendekati_0", "F15": "kapasitor_mosfet_b+"},
        "tujuan": "G6",
        "rekomendasi": "Ganti kapasitor/MOSFET panas pada rail B+.",
        "rekomendasi_awam": "Lampu indikator berkedip karena ada komponen mikro yang korslet di jalur utama. Cukup ganti kapasitor/MOSFET kecil tersebut (< Rp20.000), bukan ganti mainboard.",
        "sumber": "Skematik Rail & Wawancara",
    },
    {
        "kode": "R16",
        "premis": {"F9": "ya", "F12": "short_mendekati_0", "F15": "kapasitor_mosfet_b+"},
        "tujuan": "G6",
        "rekomendasi": "Bersihkan cairan dengan isopropil & ganti komponen B+.",
        "rekomendasi_awam": "Bekas cairan menyebabkan komponen mikro di jalur daya korslet. Bersihkan papan mesin dengan alkohol isopropil lalu ganti kapasitor/MOSFET kecil (< Rp20.000) tanpa ganti mainboard.",
        "sumber": "Wawancara Salman Komputer",
    },
    {
        "kode": "R17",
        "premis": {"F11": "normal_19v", "F12": "normal", "F14": "hilang_drop"},
        "tujuan": "G7",
        "rekomendasi": "Ganti IC step-down 3,3V/5V ALW atau cek induktor.",
        "rekomendasi_awam": "Listrik utama masuk normal, tetapi chip pembagi daya siaga (3,3V/5V) tidak bekerja. Perlu penggantian IC step-down atau pemeriksaan lilitan induktor oleh teknisi.",
        "sumber": "Hardware Maintenance Manual",
    },
    {
        "kode": "R18",
        "premis": {"F14": "normal", "F16": "gagal", "F17": "gagal"},
        "tujuan": "G7",
        "rekomendasi": "Program ulang atau ganti IC Embedded Controller (EC).",
        "rekomendasi_awam": "Chip pengontrol utama (EC) tidak merespons meskipun tegangan siaga hadir. Teknisi perlu memprogram ulang atau mengganti chip EC tersebut.",
        "sumber": "Skematik Rail & Manual",
    },
]

# Ringkasan rekomendasi umum per hipotesis tujuan (digunakan bila hipotesis belum terbukti penuh)
GOAL_RECOMMENDATIONS: Dict[str, Dict[str, str]] = {
    "G1": {
        "teknisi": "Fokuskan pengecekan pada output tegangan adaptor (19V) menggunakan multimeter dan adaptor uji OEM.",
        "awam": "Cek charger terlebih dahulu. Coba colokkan ke stopkontak lain atau pinjam charger sejenis sebelum membawa ke tempat servis.",
    },
    "G2": {
        "teknisi": "Periksa fisik port jack DC-In dan lakukan uji nyala tanpa baterai untuk memisahkan masalah baterai vs konektor.",
        "awam": "Periksa apakah colokan charger longgar, atau coba nyalakan laptop tanpa baterai (jika bisa dilepas).",
    },
    "G3": {
        "teknisi": "Uji respons tombol power dengan short manual pin trigger dan inspeksi kabel fleksibel tombol power.",
        "awam": "Kemungkinan masalah ada pada tombol power atau kabel pitanya yang lepas, bukan kerusakan mesin berat.",
    },
    "G4": {
        "teknisi": "Lakukan hard reset, cek baterai CMOS/RTC, uji minimal tanpa RAM/SSD/Wi-Fi, atau reflash ringan chip BIOS.",
        "awam": "Coba lakukan hard reset (tahan tombol power 30 detik tanpa charger). Masalah ringan seperti RAM kotor atau BIOS hang tidak memerlukan ganti mesin.",
    },
    "G5": {
        "teknisi": "Ukur tegangan rail B+ (19V), fuse input, dan sinyal ACOK/ACIN pada IC charging serta MOSFET input.",
        "awam": "Diperlukan pengecekan teknisi pada chip pengatur pengisian daya. Penggantian komponen spesifik jauh lebih hemat dibanding ganti mainboard.",
    },
    "G6": {
        "teknisi": "Ukur resistansi rail B+ ke ground lalu lakukan suntik tegangan & deteksi panas untuk mengisolasi kapasitor/MOSFET kecil (< Rp20.000) tanpa ganti mainboard.",
        "awam": "Kerusakan kemungkinan besar hanya pada komponen mikro (< Rp20.000) yang korslet di jalur daya utama — mainboard masih dapat diselamatkan tanpa ganti utuh.",
    },
    "G7": {
        "teknisi": "Ukur rail ALW 3,3V & 5V serta verifikasi sinyal RSMRST# pada IC Embedded Controller (EC) dan chip BIOS.",
        "awam": "Diperlukan pemeriksaan jalur tegangan siaga 3,3V/5V atau chip pengontrol utama oleh teknisi servis.",
    },
}

# ==============================================================================
# TABEL 10: Skenario pengujian pencarian urutan pemeriksaan (S1-S5)
# ==============================================================================
SCENARIOS: List[Dict[str, Any]] = [
    {
        "kode": "S1",
        "nama": "S1 — Port DC-In / Baterai (G2)",
        "awal": "N0",
        "tujuan": "G2",
        "fakta": {"F2": "normal_19v"},
        "expected_blocked": {"N1", "N5", "N6"},
        "harapan": "Urutan cek optimal tanpa bongkar mainboard",
        "referensi": {
            "BFS":   {"path": ["N0", "N1", "N2", "G2"], "cost": 10, "expanded": 21},
            "UCS":   {"path": ["N0", "N3", "N4", "G2"], "cost": 8,  "expanded": 8},
            "A*":    {"path": ["N0", "N3", "N4", "G2"], "cost": 8,  "expanded": 6},
            "BC+A*": {"path": ["N0", "N3", "N4", "G2"], "cost": 8,  "expanded": 4},
        },
    },
    {
        "kode": "S2",
        "nama": "S2 — RAM / Periferal / BIOS (G4)",
        "awal": "N0",
        "tujuan": "G4",
        "fakta": {"F2": "normal_19v", "F3": "normal"},
        "expected_blocked": {"N1", "N2", "N5", "N9"},
        "harapan": "Hindari shortcut ganti set RAM/SSD (35 mnt)",
        "referensi": {
            "BFS":   {"path": ["N0", "N7", "G4"], "cost": 35, "expanded": 14},
            "UCS":   {"path": ["N0", "N3", "N6", "G4"], "cost": 13, "expanded": 13},
            "A*":    {"path": ["N0", "N3", "N6", "G4"], "cost": 13, "expanded": 4},
            "BC+A*": {"path": ["N0", "N3", "N6", "G4"], "cost": 13, "expanded": 4},
        },
    },
    {
        "kode": "S3",
        "nama": "S3 — IC Charging / MOSFET Input (G5)",
        "awal": "N0",
        "tujuan": "G5",
        "fakta": {"F11": "hilang_drop"},
        "expected_blocked": {"N1", "N2", "N5", "N6", "N8", "N13", "N16"},
        "harapan": "Hindari shortcut bongkar paksa (74 mnt)",
        "referensi": {
            "BFS":   {"path": ["N0", "N10", "G5"], "cost": 74, "expanded": 19},
            "UCS":   {"path": ["N0", "N3", "N4", "N9", "N10", "N11", "N14", "G5"], "cost": 42, "expanded": 23},
            "A*":    {"path": ["N0", "N3", "N4", "N9", "N10", "N11", "N14", "G5"], "cost": 42, "expanded": 23},
            "BC+A*": {"path": ["N0", "N3", "N4", "N9", "N10", "N11", "N14", "G5"], "cost": 42, "expanded": 12},
        },
    },
    {
        "kode": "S4",
        "nama": "S4 — Short Kapasitor / MOSFET B+ (G6)",
        "awal": "N0",
        "tujuan": "G6",
        "fakta": {"F12": "short_mendekati_0"},
        "expected_blocked": {"N1", "N2", "N5", "N6", "N8", "N13", "N14", "N16"},
        "harapan": "Hindari shortcut probe acak (52 mnt); komponen < Rp20.000",
        "referensi": {
            "BFS":   {"path": ["N0", "N7", "G6"], "cost": 52, "expanded": 15},
            "UCS":   {"path": ["N0", "N3", "N4", "N9", "N10", "N12", "N15", "G6"], "cost": 42, "expanded": 24},
            "A*":    {"path": ["N0", "N3", "N4", "N9", "N10", "N12", "N15", "G6"], "cost": 42, "expanded": 23},
            "BC+A*": {"path": ["N0", "N3", "N4", "N9", "N10", "N12", "N15", "G6"], "cost": 42, "expanded": 12},
        },
    },
    {
        "kode": "S5",
        "nama": "S5 — IC Step-Down 3,3V/5V / EC (G7)",
        "awal": "N0",
        "tujuan": "G7",
        "fakta": {"F14": "hilang_drop"},
        "expected_blocked": {"N1", "N2", "N5", "N6", "N8", "N14"},
        "harapan": "Hindari shortcut angkat IC power (76 mnt)",
        "referensi": {
            "BFS":   {"path": ["N0", "N10", "G7"], "cost": 76, "expanded": 20},
            "UCS":   {"path": ["N0", "N3", "N4", "N9", "N10", "N12", "N13", "G7"], "cost": 41, "expanded": 22},
            "A*":    {"path": ["N0", "N3", "N4", "N9", "N10", "N12", "N13", "G7"], "cost": 41, "expanded": 20},
            "BC+A*": {"path": ["N0", "N3", "N4", "N9", "N10", "N12", "N13", "G7"], "cost": 41, "expanded": 12},
        },
    },
]

# ==============================================================================
# TABEL 13: Kasus uji unit reasoning Backward Chaining (K1-K10)
# ==============================================================================
UNIT_TESTS: List[Dict[str, Any]] = [
    {
        "kasus": "K1",
        "hipotesis": "G1",
        "fakta": {"F1": "mati", "F2": "drop_0v", "F18": "mati"},
        "diharapkan_terbukti": True,
        "diharapkan_label": "G1",
        "diharapkan_aturan": ["R1", "R2"],
    },
    {
        "kasus": "K2",
        "hipotesis": "G2",
        "fakta": {"F2": "normal_19v", "F3": "normal", "F4": "menyala"},
        "diharapkan_terbukti": True,
        "diharapkan_label": "G2",
        "diharapkan_aturan": ["R4"],
    },
    {
        "kasus": "K3",
        "hipotesis": "G2",
        "fakta": {"F2": "normal_19v", "F3": "longgar_hangus", "F4": "tetap_mati"},
        "diharapkan_terbukti": True,
        "diharapkan_label": "G2",
        "diharapkan_aturan": ["R3"],
    },
    {
        "kasus": "K4",
        "hipotesis": "G3",
        "fakta": {"F2": "normal_19v", "F4": "tetap_mati", "F5": "menyala"},
        "diharapkan_terbukti": True,
        "diharapkan_label": "G3",
        "diharapkan_aturan": ["R6"],
    },
    {
        "kasus": "K5",
        "hipotesis": "G4",
        "fakta": {"F2": "normal_19v", "F4": "tetap_mati", "F7": "menyala"},
        "diharapkan_terbukti": True,
        "diharapkan_label": "G4",
        "diharapkan_aturan": ["R9"],
    },
    {
        "kasus": "K6",
        "hipotesis": "G5",
        "fakta": {"F2": "normal_19v", "F11": "hilang_drop", "F13": "hilang_drop"},
        "diharapkan_terbukti": True,
        "diharapkan_label": "G5",
        "diharapkan_aturan": ["R11"],
    },
    {
        "kasus": "K7",
        "hipotesis": "G6",
        "fakta": {"F11": "hilang_drop", "F12": "short_mendekati_0", "F15": "kapasitor_mosfet_b+"},
        "diharapkan_terbukti": True,
        "diharapkan_label": "G6",
        "diharapkan_aturan": ["R14"],
    },
    {
        "kasus": "K8",
        "hipotesis": "G7",
        "fakta": {"F11": "normal_19v", "F12": "normal", "F14": "hilang_drop"},
        "diharapkan_terbukti": True,
        "diharapkan_label": "G7",
        "diharapkan_aturan": ["R17"],
    },
    {
        "kasus": "K9",
        "hipotesis": "G7",
        "fakta": {"F14": "normal", "F16": "gagal", "F17": "gagal"},
        "diharapkan_terbukti": True,
        "diharapkan_label": "G7",
        "diharapkan_aturan": ["R18"],
    },
    {
        "kasus": "K10",
        "hipotesis": "G6",
        "fakta": {"F2": "normal_19v", "F12": "normal", "F15": "tidak_ada"},
        "diharapkan_terbukti": False,
        "diharapkan_label": "Tidak terbukti",
        "diharapkan_aturan": [],
    },
]

# ==============================================================================
# Preset Cepat untuk Demo Streamlit (S1-S5, K10, dan Input Manual)
# Memuat fakta lengkap sehingga BC membuktikan aturan sekaligus menghasilkan
# himpunan pemangkasan (blocked) identik dengan Tabel 10.
# ==============================================================================
DEMO_PRESETS: Dict[str, Dict[str, Any]] = {
    "S4: Short Kapasitor B+ (< Rp20.000) [G6]": {
        "hipotesis": "G6",
        "fakta": {
            "F11": "hilang_drop",
            "F12": "short_mendekati_0",
            "F15": "kapasitor_mosfet_b+",
        },
        "deskripsi": "Kasus utama Salman Komputer: short komponen mikro jalur B+ (< Rp20.000) tanpa ganti mainboard.",
    },
    "S1: Port DC-In / Baterai [G2]": {
        "hipotesis": "G2",
        "fakta": {
            "F2": "normal_19v",
            "F4": "menyala",
        },
        "deskripsi": "Urutan cek eksternal optimal (8 menit, 4 simpul BC+A*) tanpa bongkar mainboard.",
    },
    "S2: RAM / Periferal / BIOS [G4]": {
        "hipotesis": "G4",
        "fakta": {
            "F2": "normal_19v",
            "F3": "normal",
            "F4": "tetap_mati",
            "F6": "drop_hang",
        },
        "deskripsi": "Menghindari shortcut mahal ganti set RAM/SSD (35 menit) menjadi 13 menit.",
    },
    "S3: IC Charging / MOSFET Input [G5]": {
        "hipotesis": "G5",
        "fakta": {
            "F2": "normal_19v",
            "F11": "hilang_drop",
            "F13": "hilang_drop",
        },
        "deskripsi": "Menghindari shortcut bongkar paksa (74 menit) dan memangkas simpul dari 23 menjadi 12.",
    },
    "S5: IC Step-Down 3,3V/5V / EC [G7]": {
        "hipotesis": "G7",
        "fakta": {
            "F11": "normal_19v",
            "F12": "normal",
            "F14": "hilang_drop",
        },
        "deskripsi": "Menghindari shortcut angkat IC power (76 menit) dan memangkas simpul dari 22 menjadi 12.",
    },
    "K10: Hipotesis Tidak Terbukti [G6]": {
        "hipotesis": "G6",
        "fakta": {
            "F2": "normal_19v",
            "F12": "normal",
            "F15": "tidak_ada",
        },
        "deskripsi": "Uji negatif K10: fakta bertentangan dengan short B+, sehingga hipotesis G6 ditolak (Tidak terbukti).",
    },
    "Input Manual": {
        "hipotesis": "G6",
        "fakta": {},
        "deskripsi": "Pilih hipotesis target dan isi fakta gejala F1–F18 secara bebas.",
    },
}


def format_rupiah(amount: int) -> str:
    """Memformat nominal rupiah dengan pemisah ribuan titik (contoh: Rp84.000)."""
    return f"Rp{amount:,.0f}".replace(",", ".")


def minutes_to_rupiah(minutes: int) -> int:
    """Konversi durasi pemeriksaan (menit) ke ekuivalen biaya jasa (Rp2.000/menit)."""
    return int(minutes) * COST_PER_MINUTE
