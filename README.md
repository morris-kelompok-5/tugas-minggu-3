# 🏃 JAGJAG – Health & Fitness Tracker

<<<<<<< HEAD
**Flet Edition | Release 1.4 RC1**

JAGJAG merupakan aplikasi *Health & Fitness Tracker* berbasis Python dan Flet yang dirancang untuk membantu pengguna memantau aktivitas fisik, merekam perjalanan menggunakan GPS, mengelola informasi kesehatan, menggunakan pendamping Kamala, serta membangun kebiasaan hidup sehat.

---

## 📌 Deskripsi Proyek

JAGJAG adalah aplikasi lintas platform yang mendukung Android dan Desktop dengan menggunakan **Python dan Flet 1.1.4** sebagai teknologi utama.

Aplikasi ini menyediakan berbagai fitur, mulai dari perekaman aktivitas berjalan secara real-time, visualisasi rute perjalanan melalui peta interaktif, informasi cuaca berdasarkan koordinat melalui Open-Meteo sebagai referensi sebelum melakukan aktivitas di luar ruangan, pengelolaan profil kesehatan, pengingat jadwal makan, hingga pendamping Kamala.

Proyek ini merupakan pengembangan lanjutan dari versi sebelumnya yang menggunakan Kivy/KivyMD. Migrasi ke Flet dilakukan untuk menghadirkan pendekatan antarmuka berbasis Flutter dengan pengalaman penggunaan yang lebih modern dan responsif.

### Informasi Proyek

| Informasi | Keterangan |
|---|---|
| Nama | JAGJAG |
| Kategori | Health & Fitness Application |
| Platform | Android & Desktop |
| Bahasa Pemrograman | Python |
| Framework | Flet 1.1.4 |
| Versi | 1.4 RC1 |
| Status | Release Candidate |

---
=======
## 📌 Deskripsi Proyek

JAGJAG adalah aplikasi Android berbasis Python, Kivy, dan KivyMD untuk merekam rute GPS, melihat riwayat perjalanan di peta, menampilkan cuaca BMKG, mengelola profil, serta membuat jadwal pengingat makan.

README ini menjelaskan struktur project, alur utama, cara menjalankan versi PC, dan cara melihat error di HP.
>>>>>>> upstream/main

## 👨‍💻 Tim Developer

| Nama | Peran |
|---|---|
<<<<<<< HEAD
| Refly | Rancangan Konsep |
| Ridhwan Sulaiman Suzana | Programmer Project dan Project Manager|
=======
| Refly | Project Manager dan Rancangan Konsep |
| Ridhwan Sulaiman Suzana | Programmer Project |
>>>>>>> upstream/main
| Arif | Flowchart |
| Dinarvadila | Poster |
| Ryokelviano | QA Testing APK |
| Naufal | Dokumentasi README |
<<<<<<< HEAD
| Vania Gita Puji Astuik | Editing dan Video |
=======
| Vania Gita Puji Astuik | Edit dan Video |

**Project:** JAGJAG – Health & Fitness Tracker  
**Kategori:** Health & Fitness Application  
**Status:** Development  
**Version:** 1.0.0
>>>>>>> upstream/main

---

## 🎯 Tujuan Proyek

<<<<<<< HEAD
1. Membantu pengguna merekam dan memantau aktivitas berjalan maupun olahraga secara real-time.
2. Menyediakan informasi profil pengguna beserta perhitungan indikator tubuh, seperti umur dan Indeks Massa Tubuh (IMT).
3. Mendukung kebiasaan hidup sehat melalui pengelolaan jadwal pengingat makan.
4. Menyediakan informasi cuaca dari BMKG sebagai referensi sebelum melakukan aktivitas di luar ruangan.
5. Mengembangkan aplikasi kesehatan yang dapat digunakan melalui perangkat Android maupun Desktop.

---

## 🚀 Fitur Utama

### 1. GPS Activity Tracking
- Perekaman lokasi pengguna secara real-time.
- Marker lokasi dengan animasi pergerakan yang halus (*smooth glide*).
- Visualisasi perjalanan menggunakan polyline.
- Penghitungan jarak dan durasi aktivitas.
- Deteksi waktu berhenti otomatis (*auto-pause*).
- Pemisahan segmen perjalanan berdasarkan kondisi pergerakan.

### 2. Interactive Map
- Menampilkan peta interaktif.
- Menampilkan riwayat perjalanan pengguna.
- Visualisasi jalur perjalanan berdasarkan koordinat GPS.
- Kompas dan indikator arah pergerakan.
- Mode tampilan North-up dan Heading-up.

### 3. Weather Information
- Informasi kondisi cuaca melalui Open-Meteo.

| Open-Meteo API | Pengambilan data cuaca berdasarkan latitude dan longitude |

- Menampilkan informasi cuaca berdasarkan lokasi pengguna.

### 4. Health Profile
- Pengelolaan nama pengguna.
- Tanggal lahir.
- Berat badan.
- Tinggi badan.
- Perhitungan umur otomatis.
- Perhitungan Indeks Massa Tubuh (IMT).
- Kategori IMT berdasarkan hasil perhitungan.

### 5. Meal Reminder
- Membuat jadwal pengingat makan.
- Mengatur nama jadwal.
- Mengatur waktu pengingat.
- Integrasi dengan layanan notifikasi.

### 6. Crash Log & Bug Monitoring
- Pencatatan error aplikasi.
- Penyimpanan traceback.
- Menampilkan laporan error dalam format log.
- Memeriksa permasalahan aplikasi melalui halaman Profile.
- Menyalin laporan error untuk kebutuhan debugging.
=======
1. Membantu pengguna merekam dan meninjau aktivitas berjalan/olahraga.
2. Menyediakan informasi profil dan indikator tubuh sederhana.
3. Mendukung kebiasaan harian melalui jadwal pengingat.
4. Memberikan konteks cuaca untuk membantu pengguna merencanakan aktivitas.

## 🚀 Fitur Utama

- **Perekaman rute GPS** secara langsung dengan marker dan garis rute pada peta.
- **Penghitungan aktivitas**, termasuk jarak dan durasi aktif; waktu diam otomatis diperhitungkan sebagai jeda.
- **Riwayat rute** yang disimpan dan dapat dilihat kembali pada halaman peta.
- **Kompas dan mode Heading-up** untuk mengikuti arah perjalanan pada Android.
- **Cuaca BMKG**, mencakup kondisi saat ini dan prakiraan, dengan cache saat koneksi tidak tersedia.
- **Profil pengguna** berupa nama, tanggal lahir, berat, dan tinggi, beserta perhitungan umur dan IMT.
- **Jadwal pengingat makan** dengan beberapa waktu yang diteruskan ke aplikasi alarm Android.
- **Check bug** di dalam aplikasi: melihat log dan laporan error dalam bentuk JSON, lalu menyalin atau mengirimnya.
>>>>>>> upstream/main

---

## 🛠️ Teknologi yang Digunakan

<<<<<<< HEAD
| Teknologi | Kegunaan |
|---|---|
| Python | Bahasa pemrograman utama |
| Flet 1.1.4 | Framework antarmuka berbasis Flutter |
| flet-map | Rendering peta interaktif |
| flet-geolocator | Pengambilan lokasi GPS |
| BMKG API | Pengambilan informasi cuaca |
| JSON | Penyimpanan data lokal |
| pyproject.toml | Konfigurasi proyek dan dependensi |
| Flet CLI | Proses build aplikasi Android |

Konfigurasi aplikasi, termasuk informasi paket, versi, dependensi, izin perangkat, dan pengaturan build Android, dikelola melalui file `pyproject.toml`.
=======
- Python, Kivy, dan KivyMD untuk logika serta antarmuka.
- Kivy Garden MapView untuk tampilan peta.
- Pyjnius untuk mengakses service lokasi, sensor, alarm, dan API Android.
- Buildozer dan python-for-android untuk membangun APK.
- BMKG API untuk prakiraan cuaca.
- JSON dan JSON Lines untuk penyimpanan lokal.

Konfigurasi Android seperti nama paket, versi Python, dependensi, izin, arsitektur, API target, dan service terdapat di [`buildozer.spec`](buildozer.spec).
>>>>>>> upstream/main

---

## 📂 Struktur Folder

```text
<<<<<<< HEAD
JAGJAG/
│
├── main.py
├── pyproject.toml
├── requirements.txt
├── README.md
│
├── assets/
│   ├── fonts/
│   ├── icon/
│   │   └── (aset ikon)
│   ├── kamala/
│   │   └── (aset maskot Kamala)
│   ├── icon.png
│   └── splash.png
│
├── data/
│   ├── profiles.json
│   ├── schedules.json
│   ├── history.json
│   └── weather_cache.json
│
└── content/
    │
    ├── _components/
    │   └── (Navbar dan komponen UI bersama)
    │
    ├── config/
    │   └── paths.py
    │
    ├── page/
    │   ├── Home/page.py
    │   ├── Kamala/page.py
    │   ├── Manager/page.py
    │   ├── Map/page.py
    │   ├── Profile/page.py
    │   ├── Record/page.py
    │   └── Time/page.py
    │
    ├── service/
    │   ├── tracker.py
    │   ├── heading.py
    │   ├── history_manager.py
    │   ├── weather_manager.py
    │   ├── profile_manager.py
    │   ├── alarm_manager.py
    │   ├── location_store.py
    │   └── crash_log.py
    │
    └── util/
        ├── math_body_health.py
        └── math_location.py
```

**Keterangan:**

- `main.py`: Titik masuk utama aplikasi.
- `assets/`: Menyimpan aset visual seperti font, ikon, dan gambar.
- `content/_components/`: Menyimpan komponen antarmuka yang digunakan bersama.
- `content/config/`: Mengelola konfigurasi dan lokasi penyimpanan data.
- `content/page/`: Menyimpan seluruh halaman aplikasi.
- `content/service/`: Menyimpan layanan utama untuk pengolahan data dan aktivitas aplikasi.
- `content/util/`: Menyimpan fungsi utilitas pendukung.

Setiap halaman dikelola melalui `Manager` sebagai pusat navigasi dan pengelolaan shared context aplikasi.

---

## 🔄 Alur Kerja Aplikasi

1. `main.py` menginisialisasi aplikasi Flet dan sistem pencatatan error.
2. `Manager` menyiapkan context bersama, termasuk navigasi, platform, dan layanan aplikasi.
3. Halaman Home ditampilkan sebagai halaman awal.
4. Pengguna dapat berpindah ke halaman Map, Record, Time, dan Profile melalui navigasi.
5. Aplikasi meminta izin lokasi dan notifikasi ketika diperlukan pada perangkat Android.
6. Setiap layanan menjalankan tugas sesuai kebutuhan halaman.
7. Apabila terjadi error, sistem mencatat informasi kesalahan ke dalam `crash.log`.

---

## 🛰️ Alur Perekaman GPS

Berikut gambaran proses perekaman aktivitas:

```mermaid
flowchart TD
    A([Buka Record]) --> B[Tampilkan Dialog Start]

    B -->|Back| X[Kembali ke Home]
    B -->|Start| C{Platform Mobile?}

    C -->|Tidak| D[Simulasi simulate_walk]
    C -->|Ya| E{Izin Lokasi dan GPS Aktif?}

    E -->|Tidak| F[Tampilkan Peringatan]
    E -->|Ya| G[Jalankan flet_geolocator]

    G --> H[Terima Data Lokasi GPS]
    D --> I[Pipeline Tracker]
    H --> I

    I --> J[Filter dan Haluskan Koordinat]
    J --> K{Jeda atau Segmen Baru?}

    K -->|Ya| L[Buat Segmen Polyline Baru]
    K -->|Tidak| M[Tambahkan Titik ke Segmen Aktif]

    L --> N[Update Peta dan Marker]
    M --> N

    N --> O{STOP Ditekan 2 Kali?}

    O -->|Belum| G
    O -->|Ya| P[Hentikan GPS dan Flush Pipeline]

    P --> Q{Rute Memenuhi Syarat?}

    Q -->|Tidak| R[Rute Tidak Disimpan]
    Q -->|Ya| S[Hitung Jarak dan Durasi]

    S --> T[Simpan ke history.json]
    T --> U([Kembali ke Home])
```

### Detail Implementasi GPS

**Android**

Pada perangkat Android, `RecordPage` menggunakan `flet-geolocator` untuk mengambil informasi lokasi secara real-time.

Data yang diterima meliputi:

- Latitude dan longitude.
- Akurasi lokasi.
- Kecepatan pergerakan.
- Heading atau arah pergerakan.

Data tersebut diteruskan ke `Pipeline` pada `tracker.py` untuk diproses lebih lanjut, termasuk penyaringan koordinat, deteksi jeda otomatis, dan pemisahan segmen perjalanan.

Marker lokasi menggunakan interpolasi animasi (*glide*) agar perpindahan posisi terlihat lebih halus.

**Desktop**

Pada platform Desktop, aplikasi menggunakan `simulate_walk` untuk menghasilkan koordinat simulasi.

Dengan demikian, alur perekaman, timer, visualisasi polyline, serta penyimpanan riwayat dapat diuji tanpa memerlukan perangkat GPS fisik.

---

## 📱 Penjelasan Halaman Aplikasi

### 1. Home

Lokasi: `content/page/Home/page.py`

Halaman utama yang menampilkan ringkasan informasi pengguna dan kondisi cuaca.

Fungsi utama:

- Menampilkan informasi cuaca BMKG.
- Menampilkan prakiraan cuaca.
- Mengakses informasi profil pengguna.
- Menjadi halaman awal navigasi aplikasi.

Data cuaca diambil secara asynchronous dan memanfaatkan cache lokal ketika koneksi internet tidak tersedia.

### 2. Map

Lokasi: `content/page/Map/page.py`

Halaman untuk melihat riwayat perjalanan yang telah direkam.

Fungsi utama:

- Menampilkan daftar riwayat aktivitas.
- Memvisualisasikan rute perjalanan.
- Menampilkan polyline berdasarkan koordinat.
- Memusatkan peta pada rute yang dipilih.

Pengelolaan data dilakukan melalui `HistoryManager`.

### 3. Record

Lokasi: `content/page/Record/page.py`

Halaman untuk melakukan perekaman aktivitas fisik secara langsung.

Fungsi utama:

- Menampilkan peta real-time.
- Merekam koordinat GPS.
- Menampilkan marker posisi pengguna.
- Menggambar jalur perjalanan berwarna oranye.
- Menampilkan timer aktivitas.
- Menampilkan status sinyal GPS.
- Menampilkan indikator kompas.
- Mendukung mode North-up dan Heading-up.
- Menyediakan tombol STOP dengan konfirmasi tekan dua kali.

### 4. Time

Lokasi: `content/page/Time/page.py`

Halaman pengelolaan jadwal pengingat makan.

Fungsi utama:

- Menambahkan jadwal makan.
- Mengatur nama pengingat.
- Mengatur waktu pengingat.
- Memvalidasi input jadwal.
- Mengintegrasikan jadwal dengan layanan alarm dan notifikasi.

### 5. Profile

Lokasi: `content/page/Profile/page.py`

Halaman pengelolaan informasi kesehatan pengguna.

Fungsi utama:

- Menampilkan informasi biodata.
- Mengatur tanggal lahir.
- Mengatur berat dan tinggi badan.
- Menghitung umur secara otomatis.
- Menghitung Indeks Massa Tubuh (IMT).
- Menampilkan kategori IMT.
- Mengakses pengaturan aplikasi.
- Membuka Crash Log untuk memeriksa error.

---

## 🧩 Service dan Utilitas

| Modul | Fungsi |
|---|---|
| `tracker.py` | Mengelola Pipeline GPS, filter koordinat, deteksi jeda, segmentasi rute, dan simulasi Desktop. |
| `heading.py` | Mengelola HeadingFilter dan pengolahan arah mata angin. |
| `history_manager.py` | Menghitung jarak, durasi aktivitas, membersihkan koordinat, dan menyimpan riwayat. |
| `weather_manager.py` | Mengambil, memproses, menyimpan cache, dan menyediakan fallback offline untuk cuaca Open-Meteo. |
| `profile_manager.py` | Mengelola data profil pengguna. |
| `alarm_manager.py` | Mengelola jadwal pengingat dan integrasi notifikasi. |
| `crash_log.py` | Menangkap dan menyimpan error aplikasi. |
| `content/config/` | Mengelola konfigurasi dan penyimpanan data. |
| `content/util/` | Menyediakan fungsi perhitungan geografis dan kesehatan. |

---

## 💾 Sistem Penyimpanan Data

JAGJAG menggunakan JSON sebagai format penyimpanan data lokal.

Lokasi penyimpanan disesuaikan dengan platform yang digunakan:

- **Desktop:** Data disimpan pada direktori `data/` di root proyek.
- **Android:** Data disimpan pada direktori privat aplikasi.

### Daftar Data

| File | Keterangan |
|---|---|
| `profiles.json` | Menyimpan informasi profil pengguna. |
| `schedules.json` | Menyimpan jadwal pengingat makan. |
| `history.json` | Menyimpan riwayat aktivitas dan koordinat perjalanan. |
| `crash.log` | Menyimpan informasi error dan traceback aplikasi. |

Contoh struktur data profil:

```json
{
    "nama": "Pengguna",
    "tanggal_lahir": "01/01/2005",
    "berat_badan": 60,
    "tinggi_badan": 170
}
```

---

## 💻 Instalasi dan Menjalankan Aplikasi Desktop

Versi Desktop dapat digunakan untuk menguji antarmuka dan sebagian besar alur aplikasi tanpa perangkat Android.

### Prasyarat

- Python 3.11 atau lebih baru.
- Git (opsional).
- Koneksi internet untuk memuat peta dan informasi cuaca Open-Meteo.

Periksa versi Python:
=======
.
├── main.py                         # Titik masuk aplikasi
├── requirements.txt                # Daftar library untuk menjalankan di PC
├── buildozer.spec                  # Konfigurasi build APK
├── extra_manifest_application_arguments.xml
├── assets/                         # Ikon, font, dan gambar splash
├── data/                           # Data contoh/lokal desktop
├── cache/                          # Cache tile peta (desktop)
└── content/
    ├── _components/                # Komponen bersama, termasuk navbar
    ├── config/                     # Konfigurasi jendela dan keyboard
    ├── page/
    │   ├── Manager/                # Screen manager dan navigasi
    │   ├── Home/                   # Beranda dan cuaca
    │   ├── Map/                    # Peta riwayat
    │   ├── Record/                 # Perekaman GPS langsung
    │   ├── Time/                   # Jadwal dan alarm
    │   └── Profile/                # Profil, pengaturan, dan Check bug
    ├── service/                    # GPS, cuaca, profil, alarm, riwayat, laporan bug
    └── util/                       # Path dan perhitungan
```

Umumnya setiap halaman memiliki `page.py` untuk perilaku/data dan `page.kv` untuk tampilan. `Manager` mengatur `MDScreenManager`; navbar mengubah screen aktif.

## Alur aplikasi

1. `main.py` memasang pencatat log (`bug_report`), memuat konfigurasi, lalu membuat `MainApp`, turunan `MDApp`.
2. `MainApp.build()` mengatur tema, lalu membuat `Manager` sebagai root UI.
3. `Manager` hanya membuat halaman **Home** saat start. Halaman Map, Record, Time, dan Profile dibuat saat pertama kali dibuka lewat navbar, supaya startup ringan.
4. Di Android, aplikasi meminta izin lokasi dan notifikasi (Android 13 ke atas).
5. Pengguna berpindah antara Home, Map, Record, Time, dan Profile melalui navbar.
6. Jika startup gagal, `main.py` menyimpan traceback ke `bug_reports.json` dan menampilkan layar error berisi traceback tersebut.

## Alur rekaman GPS

```mermaid
flowchart TD
    A([Buka Record]) --> B{Izin lokasi ada?}
    B -- Tidak --> C[Minta izin]
    C --> D{Izin diberikan?}
    D -- Tidak --> X[Tampilkan pesan dan kembali Home]
    D -- Ya --> E{GPS aktif?}
    B -- Ya --> E
    E -- Tidak --> Y[Tampilkan pesan untuk menyalakan GPS]
    Y --> X
    E -- Ya --> F[TrackManager menjalankan tracker]
    F --> G[Tracker menerima fix lokasi]
    G --> H{Koordinat, umur, dan akurasi valid?}
    H -- Tidak --> G
    H -- Ya --> I{Jeda panjang atau lompatan lokasi?}
    I -- Ya --> J[Buat segmen rute baru]
    I -- Tidak --> K[Haluskan koordinat dan saring gerakan kecil]
    J --> L[Tulis titik/event ke track.jsonl]
    K --> L
    L --> M[Record membaca baris baru dari offset terakhir]
    M --> N[Antre titik, gerakkan marker, gambar garis]
    N --> O{Stop ditekan?}
    O -- Tidak --> G
    O -- Ya --> P[Hentikan tracker dan proses titik tertunda]
    P --> Q{Minimal dua titik?}
    Q -- Tidak --> R[Rute terlalu pendek, tidak disimpan]
    Q -- Ya --> S[Hitung jarak dan durasi aktif]
    S --> T[Simpan rute ke history.json]
```

Detail: di Android `TrackManager` menjalankan foreground service yang ditentukan di `buildozer.spec`. `tracker.py` mengambil lokasi dari Android, menolak koordinat tidak valid/fix usang/akurasi di atas 25 meter, menghaluskan posisi dan membagi jalur jika ada celah waktu atau lompatan. Titik serta event jeda/lanjut ditulis satu objek JSON per baris. `Record` membaca tambahan file dengan offset, lalu memperbarui marker dan garis. Saat dihentikan, `HistoryManager` membersihkan koordinat, menghitung jarak, durasi aktif, dan menyimpan maksimal 100 rute.

Di desktop, `TrackManager` menjalankan tracker sebagai proses terpisah. `tracker.py` menghasilkan koordinat simulasi di sekitar Bandung; itu bukan lokasi GPS sungguhan.

## Penjelasan setiap halaman

### Home

`content/page/Home/page.py` dan `page.kv` menampilkan cuaca sekarang dan prakiraan. `WeatherManager` mengambil data dari BMKG pada thread terpisah dan menggunakan cache bila jaringan gagal. Saat profil belum tersedia, Home meminta pengguna membuat profil. Kolom tanggal lahir membuka date picker lewat ketukan (bukan lewat fokus), karena kolom `readonly` tidak bisa menerima fokus di Android.

### Map

`content/page/Map/page.py` dan `page.kv` memuat rute lewat `HistoryManager`, menggambar segmen dan label tanggal, serta memusatkan peta ke rute terbaru. Rute yang lebih lama digambar lebih transparan.

### Record

`content/page/Record/page.py` dan `page.kv` menampilkan peta langsung, marker, jalur, waktu, koordinat, dan kompas. Halaman ini mengatur mulai/berhenti, memproses data tracker, dan menyimpan aktivitas melalui `HistoryManager`. `CompassManager` membaca sensor arah Android dan dipakai untuk mode Heading-up.

### Time

`content/page/Time/page.py` dan `page.kv` menampilkan jadwal yang tersimpan, memvalidasi nama/frekuensi/jam, lalu meminta `AlarmManager` membuat atau membatalkan alarm berulang melalui aplikasi jam Android. Alarm dilewati di desktop.

### Profile

`content/page/Profile/page.py` dan `page.kv` menampilkan nama, tanggal lahir, berat, tinggi, umur, IMT, dan kategorinya. `Profiles` memvalidasi dan menyimpan data; `BodyMath` menghitung umur, IMT, dan kategori sesuai aturan yang tertulis di kode.

Ikon pengaturan (roda gigi) membuka menu dengan dua pilihan:

- **Edit user**: mengubah nama, tanggal lahir, berat, dan tinggi.
- **Check bug**: menampilkan laporan dalam bentuk JSON yang bisa digeser. Tombol **Salin** menyalin isinya, **Kirim** membuka share sheet Android, ikon tong sampah menghapus laporan, dan **Tutup** menutup jendela.

## Layanan dan utilitas

| Modul | Tanggung jawab |
|---|---|
| `content/service/track_manager.py` | Izin, status GPS, dan mulai/berhenti tracker Android atau desktop. |
| `content/service/tracker.py` | Pipeline GPS, filter lokasi, segmen, event jeda, dan penulisan log. |
| `content/service/history_manager.py` | Membersihkan rute, menghitung jarak/durasi, menyimpan dan menghapus riwayat. |
| `content/service/weather_manager.py` | Mengambil/mengurai BMKG dan mengelola cache cuaca. |
| `content/service/profile_manager.py` | Membaca, memvalidasi, membuat, dan memperbarui profil. |
| `content/service/alarm_manager.py` | Mengantrekan pembuatan/pembatalan alarm Android. |
| `content/service/compass_manager.py` | Membaca dan menghaluskan heading dari sensor Android. |
| `content/service/bug_report.py` | Menangkap log dan error (termasuk error di thread latar), menyimpan laporan JSON, serta menyalin dan mengirim laporan. |
| `content/util/paths.py` | Path data, aset, dan file UI; baca/tulis JSON. |
| `content/util/math_location.py` | Validasi koordinat dan perhitungan jarak rute. |
| `content/util/math_body_health.py` | Perhitungan umur, IMT, dan kategori profil. |

## Penyimpanan data

`content/util/paths.py` menaruh data di `ANDROID_PRIVATE/data` pada Android, dan di folder `data/` project pada desktop.

| File | Isi |
|---|---|
| `profiles.json` | Nama, tanggal lahir, berat, dan tinggi. |
| `schedules.json` | Jadwal dan daftar jam alarm. |
| `history.json` | Ringkasan aktivitas, waktu, jarak, titik awal/akhir, serta segmen koordinat. |
| `track.jsonl` | Log append-only, satu baris JSON per titik GPS atau event jeda/lanjut. |
| `weather_cache.json` | Cache cuaca di direktori privat aplikasi. |
| `bug_reports.json` | Maksimal 5 laporan crash/error terakhir beserta 80 baris log sebelum error. Di Android berada di direktori privat aplikasi, di desktop di root project. |

Data dalam `data/` repository adalah data lokal/contoh untuk pengembangan. Data aktif Android berada di sandbox privat aplikasi perangkat.

---

## 💻 Menjalankan Versi PC

Versi PC berguna untuk mencoba tampilan dan alur aplikasi tanpa HP. Lokasi GPS disimulasikan di sekitar Bandung.

### Yang dibutuhkan

- **Python 3.11 atau lebih baru.** Project ini sudah dijalankan di Python 3.13.
- **Koneksi internet**, untuk cuaca BMKG dan tile peta.
- **Git** (opsional, untuk mengunduh project dengan `git clone`).

Saat memasang Python di Windows, centang **Add python.exe to PATH**. Cek dengan:
>>>>>>> upstream/main

```powershell
python --version
```

<<<<<<< HEAD
### 1. Clone Repository

```powershell
git clone -b flet-version https://github.com/IsekaiRid/tugas-minggu-3.git

cd tugas-minggu-3
```

Jika sudah memiliki folder proyek, langsung buka terminal pada direktori yang berisi `main.py` dan `pyproject.toml`.

### 2. Membuat Virtual Environment

**Windows (PowerShell)**

```powershell
python -m venv .venv

.\.venv\Scripts\Activate.ps1
```

**Linux / macOS**

```bash
python3 -m venv .venv

source .venv/bin/activate
```

### 3. Menginstal Dependensi

```bash
python -m pip install --upgrade pip

python -m pip install -r requirements.txt
```

### 4. Menjalankan Aplikasi

```bash
python main.py
```

Aplikasi akan dijalankan melalui jendela Desktop.

### 5. Pengujian Fitur

Berikut langkah pengujian fitur pada Desktop:

1. **Profile:** Buat profil dengan mengisi nama, tanggal lahir, berat badan, dan tinggi badan.
2. **Home:** Periksa informasi cuaca dan prakiraan berdasarkan lokasi pengguna.
3. **Record:** Tekan Start untuk menjalankan simulasi aktivitas berjalan.
4. **STOP:** Tekan tombol STOP dua kali untuk mengakhiri aktivitas.
5. **Map:** Periksa apakah rute yang telah direkam tersimpan dalam riwayat.
6. **Time:** Tambahkan jadwal pengingat makan.
7. **Profile:** Periksa kembali data pengguna dan menu Crash Log.

### Keterbatasan Desktop

- GPS menggunakan koordinat simulasi melalui `simulate_walk`.
- Tidak menggunakan sensor GPS perangkat keras.
- Sensor kompas perangkat keras tidak aktif.
- Alarm sistem Android tidak tersedia pada mode Desktop.

---

## 📦 Build Aplikasi Android (APK)

Proyek menggunakan Flet CLI untuk membangun aplikasi Android.

### Persyaratan Build

- Python.
- Flutter SDK.
- Android SDK.
- Konfigurasi dependensi pada `pyproject.toml`.

### Perintah Build

Jalankan perintah berikut dari direktori utama proyek:

```bash
flet build apk
```

Proses build akan mengunduh dan menyiapkan komponen yang diperlukan sesuai konfigurasi lingkungan build.

Hasil build APK dapat ditemukan pada direktori:

```text
build/
└── apk/
```

Pastikan konfigurasi package name, permission, versi aplikasi, dan dependensi Android telah disesuaikan sebelum melakukan build.

---

## 🐞 Debugging dan Pemeriksaan Error

JAGJAG menyediakan sistem pencatatan error untuk membantu proses identifikasi masalah aplikasi.

### 1. Melalui Aplikasi

1. Buka halaman Profile.
2. Masuk ke menu pengaturan.
3. Buka Crash Log / Check Bug.
4. Periksa informasi error.
5. Salin laporan untuk kebutuhan debugging.

### 2. Melalui Desktop

File log tersedia pada direktori utama proyek:

```text
JAGJAG/
├── main.py
├── crash.log
└── README.md
```

### 3. Melalui Android ADB

Hubungkan perangkat Android menggunakan USB Debugging.

Bersihkan log sebelumnya:

```bash
adb logcat -c
```

Kemudian tampilkan log yang berkaitan dengan aplikasi:

```bash
adb logcat | grep -iE "python|flutter|flet"
```

Pada Windows PowerShell, alternatifnya:

```powershell
adb logcat | Select-String "python|flutter|flet"
```

---

## 🔒 Privasi dan Penyimpanan

JAGJAG menggunakan penyimpanan lokal berbasis JSON untuk menyimpan informasi profil, jadwal pengingat, dan riwayat aktivitas.

Data lokasi GPS merupakan bagian dari proses perekaman perjalanan dan disimpan sebagai informasi riwayat aktivitas.

Pada Android, penyimpanan menggunakan direktori privat aplikasi.

---

## 📋 Log Pembaruan Versi

### Versi 1.4 RC1
- Memperbaiki bug besar pada proses perekaman GPS.
- Meningkatkan stabilitas pembacaan lokasi, filter koordinat, serta pemisahan segmen perjalanan.
- Memperbaiki alur penekanan STOP dua kali dan penyimpanan rute.
- Menyempurnakan sinkronisasi data pada saat pindah halaman atau aplikasi masuk ke latar belakang.
- Menyediakan mode rilis kandidat untuk pengujian lanjutan sebelum versi stabil.

### Versi 1.3
- Menambahkan **Kamala**, maskot pendamping aplikasi yang menampilkan pesan motivasi sesuai profil dan aktivitas pengguna.
- Menambahkan dukungan untuk catatan kegiatan atau keseharian dari aplikasi Kamala.
- Memperbarui pemuatan data cuaca agar posisi pengguna selalu diperbarui secara tepat.
- Menambahkan pembaruan cuaca berdasarkan perpindahan lokasi lebih dari 3 km dan cache untuk pemakaian offline.
- Melakukan bug fix pada pemrosesan waktu, pemilihan slot cuaca, dan tampilan kartu prakiraan.

### Versi 1.2
- Bug fix pada navigasi halaman dan siklus hidup aplikasi.
- Bug fix pada penyimpanan riwayat serta penghitungan jarak dan durasi.
- Memperbaiki tampilan statistik aktivitas harian dan pengelompokan data 7/30 hari.
- Menambah ketahanan aplikasi terhadap error data profil, jadwal, dan riwayat yang tidak valid.

### Versi 1.1
- Melakukan pemutakhiran penerapan framework Flet ke versi **1.1.4**.
- Menambahkan estimasi kalori dengan memperhitungkan jarak, durasi, dan berat badan pengguna.
- Menambahkan tampilan grafik kalori serta jarak pada riwayat aktivitas.
- Menyempurnakan pengelolaan GPS, kompas, status sinyal, dan indikator pergerakan.
- Memperbaiki bug navigasi, cache cuaca, notifikasi, dan penyimpanan data lokal.

### Versi 1.0
- Rilis awal JAGJAG berbasis Flet untuk Android dan Desktop.
- Melakukan migrasi antarmuka dan alur aplikasi dari Kivy/KivyMD ke **Flet 1.1.4**.
- Menambahkan perekaman GPS, peta interaktif, profil kesehatan, jadwal makan, dan riwayat perjalanan.
- Menambahkan data cuaca berbasis koordinat, penghitungan IMT, dan sistem Crash Log.
=======
### 1. Ambil project

Dengan Git:

```powershell
git clone https://github.com/IsekaiRid/tugas-minggu-3.git
cd tugas-minggu-3
```

Atau unduh ZIP dari GitHub (**Code → Download ZIP**), ekstrak, lalu buka foldernya. Pastikan kamu berada di folder yang berisi `main.py` dan `requirements.txt`. Jika project ada di dalam folder lagi, masuk ke folder itu dengan `cd`.

### 2. Buat virtual environment

Windows (PowerShell):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Linux / macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Jika berhasil, awal baris terminal berubah menjadi `(.venv)`.

### 3. Pasang library

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Proses ini mengunduh Kivy, KivyMD, MapView, dan library pendukung. Tunggu sampai selesai tanpa pesan `ERROR`.

### 4. Jalankan aplikasi

```powershell
python main.py
```

Jendela aplikasi akan terbuka dengan ukuran layar HP (360 × 640) dan tidak bisa diubah ukurannya.

### Cara mencoba fitur

1. **Buat Profil.** Saat pertama kali dibuka, formulir muncul otomatis. Isi nama, tanggal lahir (ketuk kolomnya untuk membuka kalender), berat, dan tinggi, lalu tekan **Simpan**.
2. **Home.** Menampilkan cuaca sekarang dan prakiraan 24 jam. Tekan ikon refresh untuk memuat ulang.
3. **Record.** Tekan mulai untuk melihat jalur simulasi berjalan di peta. Tekan stop untuk menyimpan rute. Rute yang terlalu pendek tidak disimpan.
4. **Map.** Menampilkan riwayat rute yang sudah disimpan. Rute terbaru paling jelas.
5. **Time.** Tambah jadwal pengingat makan. Alarm Android dilewati di PC, jadi hanya jadwalnya yang tersimpan.
6. **Profile.** Tekan ikon roda gigi lalu pilih **Edit user** atau **Check bug**.

### Yang tidak tersedia di PC

- Alarm Android dan notifikasi.
- Izin lokasi dan GPS asli (koordinat disimulasikan).
- Sensor kompas dan mode Heading-up.
- Tombol **Kirim** di Check bug (tombol **Salin** tetap berfungsi).

### Masalah yang sering terjadi

| Masalah | Solusi |
|---|---|
| `python` tidak dikenali | Pasang Python dan centang **Add to PATH**, lalu buka terminal baru. Di Windows bisa juga memakai `py -m venv .venv`. |
| Aktivasi venv diblokir PowerShell | Jalankan `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`, lalu ulangi perintah aktivasi. |
| `pip install` Kivy gagal | Periksa versi Python dengan `python --version`. Pakai 3.11 sampai 3.13, lalu buat ulang `.venv`. |
| `ModuleNotFoundError` saat `python main.py` | Venv belum aktif atau library belum terpasang. Aktifkan `.venv`, lalu ulangi langkah 3. |
| Jendela tidak muncul atau error OpenGL | Perbarui driver kartu grafis. Di Windows coba `$env:KIVY_GL_BACKEND="angle_sdl2"` sebelum `python main.py`. |
| Peta kosong atau cuaca gagal dimuat | Periksa koneksi internet. Cuaca memakai cache bila pernah berhasil dimuat sebelumnya. |
| Ingin memunculkan formulir Buat Profil lagi | Hapus file `data/profiles.json`, lalu jalankan ulang. |
| Ada error yang tidak jelas | Lihat pesan di terminal, atau buka **Profile → roda gigi → Check bug**. Laporan tersimpan di `bug_reports.json` di folder project. |

---

## 📦 Membangun APK

File dan panduan build APK (Google Colab) disertakan terpisah.

---

## 🐞 Melihat error di HP

Urutan dari yang paling mudah:

1. **Check bug di aplikasi.** Buka **Profile → ikon roda gigi → Check bug**. Isinya JSON dengan info perangkat, laporan crash/error tersimpan, dan 500 baris log sesi ini. Gunakan **Salin** atau **Kirim** untuk mengirimnya ke developer.
2. **Layar error saat start.** Jika aplikasi gagal start, `main.py` menampilkan layar hitam berisi traceback. Foto layar itu, lalu buka lagi aplikasinya: laporan yang sama juga tersimpan dan bisa dilihat di Check bug.
3. **Bug report bawaan Android** (tanpa PC), untuk kasus aplikasi tertutup sebelum Python sempat jalan. Buka **Pengaturan → Opsi pengembang → Ambil laporan bug**, bagikan file zip hasilnya, lalu cari kata `python`, `AndroidRuntime`, atau nama paket `org.isekairid.jagjag`.
4. **ADB** dari PC (USB atau Wireless debugging):
   ```text
   adb logcat -c
   adb logcat -s python AndroidRuntime
   ```
   Jalankan, buka aplikasi sampai error muncul, lalu salin hasilnya.
>>>>>>> upstream/main

---

## 📄 Lisensi

<<<<<<< HEAD
Proyek JAGJAG dikembangkan untuk tujuan pembelajaran, pengembangan perangkat lunak, dan implementasi teknologi pada bidang kesehatan dan kebugaran.

---

**JAGJAG – Track Your Movement, Build a Healthier Life.**
=======
Proyek ini dibuat untuk tujuan pembelajaran dan
pengembangan aplikasi kesehatan.
>>>>>>> upstream/main
