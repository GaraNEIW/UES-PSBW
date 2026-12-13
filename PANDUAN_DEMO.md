# Panduan Demo & Peta Kode One For ALL (OFA)

Dokumen ringkas ini membantu kelompok menjelaskan struktur kode dan mendemokan alur utama aplikasi OFA.

## 1. Cara Menjalankan
```powershell
.\.venv\Scripts\python.exe run.py
```
Buka `http://127.0.0.1:5000` di browser. Database SQLite (`instance/ofa.db`) dan data contoh otomatis dibuat saat aplikasi pertama kali dijalankan.

## 2. Akun Demo
- **Admin:** `admin` / `admin123`
- **Worker:** `nadia_desain` / `worker123` (atau `rizky_web`, `sari_privat`, `dimas_foto`)
- **Pembeli:** `budi` / `pembeli123`
- **Tamu (Guest):** klik tombol **Masuk sebagai Tamu** di halaman `/login`

## 3. Peta Kode (Mudah Dijelaskan)
- `run.py` & `config.py`: menjalankan Flask dan membaca `.env`.
- `app/__init__.py`: membuat aplikasi Flask, mendaftarkan blueprint, serta error handler 403/404.
- `app/helpers.py`: inisialisasi database, login, CSRF, JWT, dekorator `role_required`, upload file, dan format Rupiah.
- `app/models.py`: 10 tabel database (`User`, `ProfilWorker`, `Kategori`, `Paket`, `AddOn`, `Portofolio`, `Order`, `OrderAddOn`, `Pembayaran`, `UpdateProgres`).
- `app/seed.py`: mengisi kategori, akun demo, paket, add-on, dan portofolio awal.
- `app/routes/public.py`: halaman utama (`/`), pencarian (`/cari`), profil worker gaya Linktree (`/w/<username>`), kalkulator paket (`/paket/<id>`), form order (`/order/<id>`), lacak pesanan (`/pesanan/<kode>`), dan pembayaran simulasi (`/bayar/<kode>`).
- `app/routes/auth.py`: login, daftar pembeli/worker, masuk sebagai tamu (`/guest`), dan logout.
- `app/routes/worker.py`: dashboard worker (`/worker`), edit profil & sertifikat, CRUD portofolio, CRUD paket & add-on, serta kelola order & update progres.
- `app/routes/admin.py`: dashboard admin (`/admin`), verifikasi worker, persetujuan paket, monitoring order, dan verifikasi pembayaran DP/pelunasan.
- `app/routes/api.py`: endpoint JSON untuk live search (`/api/cari`), polling status ketersediaan (`/api/ketersediaan`), dan API JWT (`/api/login`, `/api/worker`, `/api/worker/<id>/paket`).
- `app/static/css/style.css` & `app/static/js/app.js`: tema biru laut, efek kaca pada area fokus, responsif mobile/tablet/desktop, kalkulator estimasi, dan live search.

## 4. Urutan Demo Live (3 Menit)
1. **Pembeli / Tamu:** Buka `/`, klik salah satu worker (`/w/nadia_desain`), buka paket (`/paket/1`) untuk demo kalkulator estimasi, lalu klik **Pesan Paket Ini** dan kirim pesanan. Catat kode pesanan (`OFA-...`).
2. **Worker:** Login sebagai `nadia_desain`, buka **Pesanan Masuk**, klik **Terima Pesanan**, lalu isi **Hasil Koordinasi & Total Biaya Akhir**.
3. **Pembeli:** Buka kembali `/pesanan/<kode>` (perhatikan kontak WA/email worker kini terbuka), lalu klik **Setujui Total Biaya** dan unggah bukti **Bayar DP 50%**.
4. **Admin:** Login sebagai `admin`, buka **Verifikasi Pembayaran**, klik **Verifikasi** pada pembayaran DP (status pesanan berubah menjadi `On Progress`).
5. **Selesai:** Worker mengirim update progres, pembeli mengunggah bukti **Pelunasan**, admin memverifikasi pelunasan hingga status menjadi `Done`.

## 5. Deploy ke Vercel
1. Hubungkan repository GitHub ke Vercel (sudah tersedia `vercel.json` dan `run.py`).
2. Di **Project Settings > Environment Variables** Vercel, tambahkan:
   - `SECRET_KEY` (string acak panjang)
   - `JWT_SECRET_KEY` (string acak minimal 32 karakter)
   - `DATABASE_URL` (opsional untuk demo cepat, tapi **disarankan** memakai PostgreSQL gratis seperti Neon/Supabase agar data pesanan tidak hilang saat serverless restart; jika kosong, otomatis memakai SQLite sementara di `/tmp/ofa.db`).


