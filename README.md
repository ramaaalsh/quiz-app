![Logo Quiz App](screenshots/quiz_app_logo.png)

# Aplikasi Kuis Online Sederhana

Aplikasi web berbasis Flask untuk membuat dan mengikuti kuis online dengan fitur-fitur:

- 🔐 **Login & Register** - Akses aman menggunakan email dan password
- 📝 **Buat Kuis** - Guru dapat membuat kuis dengan password
- 🎮 **Ikuti Kuis** - Peserta dapat mengikuti kuis dengan kode dan password
- 📊 **Laporan Real-time** - Lihat skor peserta secara langsung
- 📈 **Riwayat Lengkap** - Simpan semua kuis dan hasil
- 🔄 **Auto-reset** - Hapus kuis dan data peserta dengan mudah
- 📱 **Responsive Design** - Tampilan optimal di desktop dan mobile
- 🌏 **Timezone Support** - Waktu dalam WIB (Waktu Indonesia Barat)

---

## 🚀 Instalasi

### 1. Clone Repository
```bash
git clone <url-repository>
cd quiz-app
```

### 2. Buat Virtual Environment
```bash
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

---

## 🛠️ Konfigurasi

### Database
Secara default, aplikasi menggunakan database SQLite bernama `quiz.db`. Anda tidak perlu konfigurasi tambahan.

### Port
Aplikasi berjalan pada port 5001. Jika port sudah digunakan, Anda dapat mengubahnya di `app.py`:
```python
app.run(debug=True, host='0.0.0.0', port=5001)
```

---

## 🏃 Menjalankan Aplikasi

```bash
python3 app.py
```

Aplikasi akan berjalan pada:
- **Desktop**: [http://localhost:5001](http://localhost:5001)
- **Network**: [http://[IP_ADDRESS]](http://[IP_ADDRESS])

---

## 📖 Cara Penggunaan

### 1. Login atau Register
- Buka [http://localhost:5001](http://localhost:5001)
- Klik "Daftar" untuk membuat akun baru
- Gunakan email dan password untuk login

### 2. Membuat Kuis (Role: Guru)
1. Setelah login, klik tombol "Buat Kuis"
2. Isi judul kuis
3. Buat password untuk akses kuis
4. Tambahkan soal-soal kuis
5. Klik "Simpan Kuis" untuk menyelesaikan

### 3. Mengikuti Kuis (Role: Peserta)
1. Di halaman utama, masukkan "Kode Kuis" yang diberikan
2. Klik "Masuk"
3. Masukkan "Password Kuis"
4. Klik "Mulai Kuis"
5. Jawab semua pertanyaan dan submit

### 4. Melihat Hasil
Setelah submit, Anda akan melihat skor dan rangkuman jawaban.

---

## 📂 Struktur Proyek

```
quiz-app/
├── app.py                  # Aplikasi utama Flask
├── requirements.txt        # Dependencies
├── .gitignore              # File yang diabaikan
├── templates/              # Templates HTML
│   ├── base.html           # Template dasar
│   ├── index.html          # Halaman utama
│   ├── login.html          # Login
│   ├── register.html       # Register
│   ├── create_quiz.html    # Buat kuis
│   ├── quiz.html           # Halaman kuis
│   ├── results.html        # Hasil kuis
│   ├── dashboard.html      # Dashboard admin
│   ├── admin.html          # Halaman admin
│   ├── delete_quiz.html    # Hapus kuis
│   └── edit_quiz.html      # Edit kuis
├── quiz.db                 # Database SQLite (dibuat otomatis)
└── screenshots/            # Screenshot aplikasi
    ├── quiz_app_logo.png   # Logo
    ├── screenshots_1.png   # Halaman utama
    ├── screenshots_2.png   # Halaman login
    ├── screenshots_3.png   # Halaman dashboard
    ├── screenshots_4.png   # Halaman admin
    └── screenshots_5.png   # Membuat kuis
```

---

## 🔑 Environment Variables

Untuk produksi, Anda dapat mengatur environment variables berikut:

| Variabel | Deskripsi | Contoh |
|----------|-----------|--------|
| `SECRET_KEY` | Kunci rahasia aplikasi | `your-secret-key-here` |

---

## 🔄 Fitur Admin

Akses fitur admin dengan email: [EMAIL_ADDRESS]` dan password: `admin123`

Fitur admin:
- Lihat semua kuis
- Lihat semua peserta
- Hapus kuis dengan data terkait
- Edit kuis dan soal
- Reset database (menghapus semua data)

---

## 🎯 Roadmap

- [ ] Integrasi database PostgreSQL
- [ ] Opsi multiple-choice dengan gambar
- [ ] Timer untuk setiap kuis
- [ ] Leaderboard global
- [ ] Otentikasi berbasis JWT
- [ ] Email notifikasi
- [ ] Uji unit dan integration tests

---


## 🤝 Kontribusi

Kontribusi selalu diterima! Berikut cara untuk berkontribusi:

1. Fork repository
2. Buat branch fitur (`git checkout -b feature/AmazingFeature`)
3. Commit perubahan (`git commit -m 'Add some AmazingFeature'`)
4. Push ke branch (`git push origin feature/AmazingFeature`)
5. Buka Pull Request

---

## 📄 Lisensi

Proyek ini menggunakan Lisensi MIT. Lihat file `LICENSE` untuk detail lebih lanjut.

---

## 👨‍💻 Dibuat oleh

**Your Name**  
[GitHub](https://github.com/ramaaalsh) | [LinkedIn](https://www.linkedin.com/in/diptarama-krisna-b62a2437a/)
---

## 🙏 Terima Kasih

Terima kasih telah menggunakan aplikasi kuis online sederhana ini! Jika Anda menemukan bug atau memiliki saran, jangan ragu untuk membuka issue atau pull request.
