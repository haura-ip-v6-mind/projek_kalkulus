# Analisis Aktivitas Strava (Turunan & Integral Numerik)

Aplikasi Streamlit yang mengambil aktivitas dari Strava lalu menghitung:
- **Turunan numerik (beda hingga):** kecepatan sesaat, gradien tanjakan, percepatan
- **Integral numerik (aturan trapesium):** total jarak dan elevation gain

Sumber data: login Strava, upload GPX/CSV, atau data demo (`rute_dummy.csv`).

## 1. Jalankan lokal

```bash
pip install -r requirements.txt
streamlit run app.py
```

Tanpa kunci Strava, aplikasi tetap jalan dengan upload GPX/CSV atau data demo.

## 2. Aktifkan login Strava

1. Buka https://www.strava.com/settings/api dan buat aplikasi.
2. Isi **Authorization Callback Domain**:
   - lokal: `localhost`
   - publik: domain aplikasimu, mis. `nama-appmu.streamlit.app` (tanpa `https://`)
3. Salin `.streamlit/secrets.toml.example` menjadi `.streamlit/secrets.toml`, lalu isi `STRAVA_CLIENT_ID`, `STRAVA_CLIENT_SECRET`, dan `REDIRECT_URI`.
4. Jalankan ulang `streamlit run app.py` dan klik **Login dengan Strava**.

Alternatif: set environment variable `STRAVA_CLIENT_ID`, `STRAVA_CLIENT_SECRET`, `REDIRECT_URI`.

## 3. Publikasikan (Streamlit Community Cloud, gratis)

1. Push proyek ke repo GitHub (`secrets.toml` sudah ada di `.gitignore`).
2. Buka https://share.streamlit.io, pilih repo dan `app.py`, klik Deploy.
3. Di **Settings → Secrets** isi nilai yang sama seperti `secrets.toml`, dengan `REDIRECT_URI` berisi URL publik aplikasi.
4. Di pengaturan API Strava, ubah **Authorization Callback Domain** ke domain aplikasi publikmu.

## Catatan

- Token Strava hanya disimpan di sesi browser masing-masing pengguna, bukan di server.
- Aplikasi Strava baru awalnya hanya boleh dipakai 1 atlet (pemilik aplikasi). Untuk pengguna lain, ajukan peningkatan kapasitas ke Strava.
- Batas API Strava: 100 request per 15 menit, 1000 per hari.
- Scope default `activity:read` (aktivitas publik/followers). Untuk aktivitas privat, ubah scope di `strava.buat_url_login` menjadi `read,activity:read_all`.
