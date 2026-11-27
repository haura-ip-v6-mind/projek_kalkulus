"""Klien Strava API sederhana: OAuth2, daftar aktivitas, dan data stream."""
import os
import time
from urllib.parse import urlencode

import requests

AUTH_URL = "https://www.strava.com/oauth/authorize"
TOKEN_URL = "https://www.strava.com/oauth/token"
API_URL = "https://www.strava.com/api/v3"


def baca_konfigurasi(st_secrets=None):
    """Ambil client_id, client_secret, redirect_uri dari st.secrets atau environment variable."""
    def ambil(nama, default=None):
        if st_secrets is not None:
            try:
                if nama in st_secrets:
                    return str(st_secrets[nama])
            except Exception:
                pass
        return os.environ.get(nama, default)

    return {
        "client_id": ambil("STRAVA_CLIENT_ID"),
        "client_secret": ambil("STRAVA_CLIENT_SECRET"),
        "redirect_uri": ambil("REDIRECT_URI", "http://localhost:8501"),
    }


def buat_url_login(client_id, redirect_uri, scope="read,activity:read"):
    """URL halaman izin Strava. Pakai scope 'activity:read_all' untuk aktivitas privat."""
    params = {
        "client_id": client_id,
        "redirect_uri": redirect_uri,
        "response_type": "code",
        "approval_prompt": "auto",
        "scope": scope,
    }
    return f"{AUTH_URL}?{urlencode(params)}"


def tukar_kode(client_id, client_secret, code):
    """Tukar authorization code menjadi access token + refresh token."""
    r = requests.post(
        TOKEN_URL,
        data={
            "client_id": client_id,
            "client_secret": client_secret,
            "code": code,
            "grant_type": "authorization_code",
        },
        timeout=20,
    )
    r.raise_for_status()
    return r.json()


def perbarui_token(client_id, client_secret, refresh_token):
    r = requests.post(
        TOKEN_URL,
        data={
            "client_id": client_id,
            "client_secret": client_secret,
            "grant_type": "refresh_token",
            "refresh_token": refresh_token,
        },
        timeout=20,
    )
    r.raise_for_status()
    return r.json()


def token_masih_valid(token_info):
    return token_info is not None and token_info.get("expires_at", 0) > time.time() + 60


def _get(path, access_token, params=None):
    r = requests.get(
        f"{API_URL}{path}",
        headers={"Authorization": f"Bearer {access_token}"},
        params=params,
        timeout=30,
    )
    if r.status_code == 429:
        raise RuntimeError("Batas request Strava tercapai (100 per 15 menit / 1000 per hari). Coba lagi nanti.")
    r.raise_for_status()
    return r.json()


def ambil_aktivitas(access_token, jumlah=30):
    """Daftar aktivitas terbaru milik atlet yang login."""
    return _get("/athlete/activities", access_token, {"per_page": jumlah, "page": 1})


def ambil_stream(access_token, activity_id):
    """Ambil stream time, distance, altitude. Hasil: dict {'time': [...], 'distance': [...], 'altitude': [...]}."""
    data = _get(
        f"/activities/{activity_id}/streams",
        access_token,
        {"keys": "time,distance,altitude", "key_by_type": "true"},
    )
    return {k: v["data"] for k, v in data.items()}
