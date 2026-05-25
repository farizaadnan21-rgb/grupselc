# 🎓 Grupslec — Sistem Pembagian Kelompok Mahasiswa

Aplikasi desktop modern berbasis **Python + CustomTkinter** untuk membagi mahasiswa ke dalam kelompok belajar secara otomatis berdasarkan nilai akademik.

Dirancang dengan tampilan modern dark mode, statistik interaktif, import Excel/CSV, dan algoritma pembagian kelompok yang fleksibel.

---

# ✨ Preview Aplikasi

## 📋 Daftar Mahasiswa
- CRUD mahasiswa modern
- Search & filter realtime
- Import Excel/CSV
- Dark mode UI

## 👥 Pembagian Kelompok
- Balanced berdasarkan nilai
- Acak (Random)
- Berdasarkan nilai tertinggi
- Export hasil CSV

## 📊 Statistik & Visualisasi
- Jumlah mahasiswa
- Rata-rata nilai
- Nilai tertinggi & terendah
- Grafik distribusi nilai interaktif

---

# 🚀 Fitur Utama

## ✅ CRUD Mahasiswa
- Tambah mahasiswa manual
- Edit data mahasiswa
- Hapus mahasiswa
- Reset database

## ✅ Dual Input Mode

### Mode Sederhana
Input:
- Nama
- Nilai

### Mode Lengkap
Input:
- NIM
- Nama
- Nilai
- Kelas

---

## ✅ Import Excel & CSV

Mendukung:
- `.xlsx`
- `.csv`

Dengan:
- auto mapping kolom
- validasi data otomatis
- laporan error import

---

## ✅ Algoritma Pembagian Kelompok

### 🎯 Balanced (Recommended)
Mahasiswa dibagi menggunakan metode serpentine agar rata-rata nilai tiap kelompok seimbang.

### 🏆 Highest Grade
Mahasiswa dengan nilai tertinggi diprioritaskan ke kelompok tertentu.

### 🎲 Random
Pembagian sepenuhnya acak.

---

# 🖼️ Teknologi yang Digunakan

| Teknologi | Fungsi |
|---|---|
| Python | Bahasa utama |
| CustomTkinter | Modern GUI |
| SQLite | Database lokal |
| Pandas | Import Excel/CSV |
| OpenPyXL | Membaca file Excel |
| Matplotlib | Visualisasi grafik |
| PyInstaller | Build executable |

---

# 📁 Struktur Project

```text
Grupslec/
│
├── main.py
├── requirements.txt
├── sample_mahasiswa.csv
├── sample_mahasiswa.xlsx
│
├── backend/
├── database/
├── gui/
├── utils/
└── dist/
```

---

# 🛠️ Cara Menjalankan Project

Ikuti langkah-langkah berikut untuk menjalankan aplikasi Grupslec di komputer Anda:

## 1. Persiapan Lingkungan (Virtual Environment)
Aplikasi ini menggunakan virtual environment Python untuk mengisolasi dependensi. Aktifkan virtual environment dengan perintah berikut sesuai sistem operasi Anda:

**Linux / macOS:**
```bash
source .venv/bin/activate
```

**Windows (PowerShell):**
```powershell
.venv\Scripts\Activate.ps1
```

**Windows (CMD):**
```cmd
.venv\Scripts\activate.bat
```

## 2. Instalasi Dependensi
Setelah virtual environment aktif, instal seluruh library yang dibutuhkan dengan menjalankan perintah:
```bash
pip install -r requirements.txt
```

## 3. Jalankan Aplikasi
Jalankan file utama `main.py` menggunakan perintah berikut:
```bash
python main.py
```

### 💡 Alternatif Menjalankan Tanpa Aktivasi Manual (Linux/macOS)
Anda juga dapat menjalankan aplikasi secara instan tanpa mengaktifkan virtual environment secara manual terlebih dahulu:
```bash
.venv/bin/python main.py
```