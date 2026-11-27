import streamlit as st
import matplotlib.pyplot as plt
import pandas as pd

from kalkulus import (
    load_dan_bersihkan_data,
    baca_gpx,
    dari_stream_strava,
    analisis_rute,
)
import strava
import tampilan as ui

st.set_page_config(page_title="Telemetri Rute · Kalkulus", page_icon="⛰️", layout="wide")
st.markdown(ui.CSS, unsafe_allow_html=True)
st.markdown(ui.HERO, unsafe_allow_html=True)

cfg = strava.baca_konfigurasi(st.secrets)
strava_siap = bool(cfg["client_id"] and cfg["client_secret"])

# ------------------------------------------------------------------
# SIDEBAR
# ------------------------------------------------------------------
st.sidebar.markdown("### ⛰️ Sumber Data")
pilihan = ["Strava (login)", "Upload file GPX/CSV", "Data demo"]
sumber = st.sidebar.radio("Pilih sumber", pilihan, index=0 if strava_siap else 1, label_visibility="collapsed")
st.sidebar.markdown("### 🎚️ Smoothing GPS")
window_smooth = st.sidebar.slider(
    "Moving average (titik)", 1, 50, 15,
    help="Makin besar, profil elevasi makin halus dan gradien makin stabil.",
)


def tampilkan_hasil(df_raw, judul, label_chip="Aktivitas"):
    df, hasil = analisis_rute(df_raw)

    p99 = float(df["gradien_persen"].quantile(0.99))
    st.markdown(
        f'<div class="chip-row"><span class="chip hot">{label_chip}</span>'
        f'<span class="chip">{len(df):,} titik data</span></div>'
        f'<p class="title-act">{judul}</p>',
        unsafe_allow_html=True,
    )

    st.markdown(
        ui.kisi_kartu([
            ui.kartu("Jarak · ∫ v dt", f"{hasil['jarak_integral_manual_km']:.2f}", "km", "integral trapesium", ui.ORANGE),
            ui.kartu("Durasi", f"{hasil['durasi_menit']:.1f}", "menit", "", ui.TEAL),
            ui.kartu("Kecepatan rata-rata", f"{hasil['kecepatan_rata2_kmj']:.1f}", "km/jam",
                     f"pace {ui.format_pace(hasil['kecepatan_rata2_kmj'])}", ui.AMBER),
            ui.kartu("Elevation gain", f"{hasil['total_elevation_gain_m']:.0f}", "m", "jumlah kenaikan elevasi", ui.ORANGE),
            ui.kartu("Tanjakan curam · P99", f"{p99:.1f}", "%", "99% titik lebih landai dari ini", ui.TEAL),
            ui.kartu("Kecepatan maks", f"{hasil['kecepatan_maks_kmj']:.1f}", "km/jam", "", ui.AMBER),
        ]),
        unsafe_allow_html=True,
    )

    tab1, tab2, tab3, tab4 = st.tabs(["⛰️ Profil Elevasi", "⚡ Kecepatan", "📐 Gradien", "🧮 Data & Validasi"])

    with tab1:
        st.markdown(
            '<div class="legend-slope">turun<i></i>nanjak curam &nbsp;·&nbsp; warna garis = kemiringan dh/ds</div>',
            unsafe_allow_html=True,
        )
        fig = ui.grafik_elevasi(df)
        st.pyplot(fig, use_container_width=True)
        plt.close(fig)

    with tab2:
        st.markdown(
            '<p class="note">v(t) = ds/dt. Luas di bawah kurva ini adalah total jarak (integral).</p>',
            unsafe_allow_html=True,
        )
        fig = ui.grafik_kecepatan(df)
        st.pyplot(fig, use_container_width=True)
        plt.close(fig)

    with tab3:
        st.markdown(
            '<p class="note">Gradien = dh/ds × 100%. Ditampilkan dihaluskan dan dibatasi ±25% agar noise GPS tidak mendominasi.</p>',
            unsafe_allow_html=True,
        )
        fig = ui.grafik_gradien(df)
        st.pyplot(fig, use_container_width=True)
        plt.close(fig)

    with tab4:
        jarak_asli = hasil["jarak_asli_km"]
        error_persen = (
            abs(jarak_asli - hasil["jarak_integral_manual_km"]) / jarak_asli * 100 if jarak_asli else 0.0
        )
        st.markdown(
            '<table class="val">'
            f'<tr><td>Jarak asli (GPS)</td><td>{jarak_asli:.4f} km</td></tr>'
            f'<tr><td>Integral trapesium (manual)</td><td>{hasil["jarak_integral_manual_km"]:.4f} km</td></tr>'
            f'<tr><td>Integral trapesium (NumPy)</td><td>{hasil["jarak_integral_numpy_km"]:.4f} km</td></tr>'
            f'<tr><td>Persentase error</td><td>{error_persen:.4f} %</td></tr>'
            f'<tr><td>Tanjakan tercuram (maks mentah)</td><td>{hasil["tanjakan_tercuram_persen"]:.2f} %</td></tr>'
            f'<tr><td>Turunan tercuram (min mentah)</td><td>{hasil["turunan_tercuram_persen"]:.2f} %</td></tr>'
            "</table>",
            unsafe_allow_html=True,
        )
        st.write("")
        kolom = ["waktu_detik", "jarak_meter", "elevasi_halus", "kecepatan_kmj", "gradien_persen", "percepatan_ms2"]
        st.dataframe(df[kolom].head(200), use_container_width=True, height=280)
        st.download_button(
            "⬇️ Unduh hasil (CSV)",
            df[kolom].to_csv(index=False).encode("utf-8"),
            file_name="hasil_analisis_rute.csv",
            mime="text/csv",
        )


# ------------------------------------------------------------------
# SUMBER 1: STRAVA
# ------------------------------------------------------------------
def halaman_strava():
    if not strava_siap:
        st.warning(
            "Kunci API Strava belum diatur. Isi `STRAVA_CLIENT_ID` dan `STRAVA_CLIENT_SECRET` "
            "(lihat README), atau pakai sumber data lain di sidebar."
        )
        return

    params = st.query_params
    if "code" in params and "token" not in st.session_state:
        try:
            st.session_state["token"] = strava.tukar_kode(
                cfg["client_id"], cfg["client_secret"], params["code"]
            )
        except Exception as e:
            st.error(f"Login Strava gagal: {e}")
        st.query_params.clear()
        st.rerun()
    if "error" in params:
        st.error("Izin Strava ditolak. Coba login lagi.")
        st.query_params.clear()

    token = st.session_state.get("token")
    if token is None:
        st.info("Login dengan Strava untuk mengambil aktivitasmu. Data hanya dipakai di sesi ini dan tidak disimpan.")
        st.link_button(
            "🔗 Login dengan Strava",
            strava.buat_url_login(cfg["client_id"], cfg["redirect_uri"]),
        )
        return

    if not strava.token_masih_valid(token):
        try:
            token = strava.perbarui_token(cfg["client_id"], cfg["client_secret"], token["refresh_token"])
            st.session_state["token"] = token
        except Exception:
            st.session_state.pop("token", None)
            st.rerun()

    atlet = token.get("athlete", {})
    nama = f"{atlet.get('firstname', '')} {atlet.get('lastname', '')}".strip()
    st.sidebar.success(f"Login sebagai {nama or 'atlet Strava'}")
    if st.sidebar.button("Logout"):
        for k in ("token", "aktivitas", "stream_cache"):
            st.session_state.pop(k, None)
        st.rerun()

    if "aktivitas" not in st.session_state:
        with st.spinner("Mengambil daftar aktivitas..."):
            try:
                st.session_state["aktivitas"] = strava.ambil_aktivitas(token["access_token"], jumlah=30)
            except Exception as e:
                st.error(f"Gagal mengambil aktivitas: {e}")
                return

    daftar = [a for a in st.session_state["aktivitas"] if a.get("distance", 0) > 0]
    if not daftar:
        st.info("Tidak ada aktivitas dengan data jarak.")
        return

    def label(a):
        tanggal = a.get("start_date_local", "")[:10]
        return f"{tanggal} · {a.get('sport_type', a.get('type', ''))} · {a['name']} ({a['distance'] / 1000:.1f} km)"

    pilih = st.selectbox("Pilih aktivitas", daftar, format_func=label)

    cache = st.session_state.setdefault("stream_cache", {})
    if pilih["id"] not in cache:
        with st.spinner("Mengambil data GPS aktivitas..."):
            try:
                cache[pilih["id"]] = strava.ambil_stream(token["access_token"], pilih["id"])
            except Exception as e:
                st.error(f"Gagal mengambil data aktivitas: {e}")
                return

    try:
        df_raw = dari_stream_strava(cache[pilih["id"]], window=window_smooth)
    except ValueError as e:
        st.warning(str(e))
        return
    tampilkan_hasil(df_raw, pilih["name"], pilih.get("sport_type", pilih.get("type", "Strava")))


# ------------------------------------------------------------------
# SUMBER 2: UPLOAD
# ------------------------------------------------------------------
def halaman_upload():
    st.caption(
        "Di Strava: buka aktivitas → ⋯ → *Export GPX*. Atau export seluruh akun lewat Settings → My Account → Download or Delete Your Account."
    )
    f = st.file_uploader("Upload file rute (GPX atau CSV)", type=["gpx", "csv"])
    if f is None:
        st.info("Upload file untuk memulai.")
        return
    if f.name.lower().endswith(".gpx"):
        df_raw = baca_gpx(f, window=window_smooth)
    else:
        df_raw = pd.read_csv(f)
        df_raw["elevasi_halus"] = df_raw["elevasi_meter"].rolling(
            window=window_smooth, center=True, min_periods=1
        ).mean()
    tampilkan_hasil(df_raw, f.name, "File " + f.name.rsplit(".", 1)[-1].upper())


# ------------------------------------------------------------------
# SUMBER 3: DEMO
# ------------------------------------------------------------------
def halaman_demo():
    try:
        df_raw = load_dan_bersihkan_data("rute_dummy.csv", window=window_smooth)
    except FileNotFoundError:
        st.error("rute_dummy.csv tidak ditemukan. Jalankan `python buat_data.py` dulu.")
        return
    tampilkan_hasil(df_raw, "Data demo (rute_dummy.csv)", "Demo")


if sumber == "Strava (login)":
    halaman_strava()
elif sumber == "Upload file GPX/CSV":
    halaman_upload()
else:
    halaman_demo()
