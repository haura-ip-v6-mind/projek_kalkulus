"""Tema visual: CSS, komponen HTML, dan grafik bergaya telemetri (tanpa ketergantungan Streamlit)."""
import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from matplotlib.colors import LinearSegmentedColormap, Normalize

# ---------------------------------------------------------------- warna
BG = "#121821"
GRID = "#223042"
TXT = "#9fb0c3"
ORANGE = "#fc4c02"
AMBER = "#ffb703"
TEAL = "#2dd4bf"
SLOPE_CMAP = LinearSegmentedColormap.from_list(
    "slope", [(0.0, TEAL), (0.5, "#6b7a8c"), (0.75, ORANGE), (1.0, "#ff2d55")]
)

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;700&family=JetBrains+Mono:wght@400;600&display=swap');

html, body, [class*="css"], .stApp { font-family: 'Space Grotesk', system-ui, sans-serif; }
.stApp {
  background:
    radial-gradient(900px 500px at 85% -10%, rgba(252,76,2,.16), transparent 60%),
    radial-gradient(700px 500px at -10% 30%, rgba(45,212,191,.08), transparent 60%),
    #0b0f14;
}
header[data-testid="stHeader"] { background: transparent; }
.block-container { padding-top: 2rem; max-width: 1180px; }
section[data-testid="stSidebar"] { background: #0e131a; border-right: 1px solid #1b2634; }
section[data-testid="stSidebar"] h2, section[data-testid="stSidebar"] h3 { letter-spacing:.04em; }

/* ---------- hero ---------- */
.hero { position:relative; overflow:hidden; border:1px solid #1f2c3b; border-radius:22px;
  padding:34px 36px 30px; margin-bottom:22px;
  background:linear-gradient(135deg,#131b26 0%,#0f151d 60%,#1a1410 100%); }
.hero svg { position:absolute; right:-40px; top:-30px; width:520px; opacity:.55; pointer-events:none; }
.kicker { font-family:'JetBrains Mono',monospace; font-size:.74rem; letter-spacing:.22em;
  color:#fc4c02; text-transform:uppercase; margin-bottom:10px; }
.hero h1 { font-size:2.5rem; line-height:1.08; font-weight:700; margin:0 0 12px; color:#f1f5f9; max-width:640px; }
.hero h1 em { font-style:normal; color:#fc4c02; }
.hero h1 u { text-decoration:none; background:linear-gradient(transparent 62%, rgba(45,212,191,.35) 62%); }
.hero p { color:#93a4b8; max-width:600px; margin:0; font-size:1rem; line-height:1.55; }

/* ---------- judul aktivitas ---------- */
.chip-row { display:flex; align-items:center; gap:10px; margin:6px 0 14px; flex-wrap:wrap; }
.chip { font-family:'JetBrains Mono',monospace; font-size:.72rem; letter-spacing:.12em; text-transform:uppercase;
  padding:5px 11px; border-radius:999px; border:1px solid #2a3a4e; color:#9fb0c3; background:#0f161f; }
.chip.hot { color:#fc4c02; border-color:rgba(252,76,2,.5); background:rgba(252,76,2,.08); }
.title-act { font-size:1.7rem; font-weight:700; color:#f1f5f9; margin:0; }

/* ---------- kartu statistik ---------- */
.stats { display:grid; grid-template-columns:repeat(auto-fit,minmax(170px,1fr)); gap:14px; margin:6px 0 22px; }
.stat { position:relative; background:#121821; border:1px solid #1f2c3b; border-radius:16px; padding:16px 18px 15px; overflow:hidden; }
.stat::before { content:""; position:absolute; left:0; top:0; bottom:0; width:3px; background:var(--c,#fc4c02); }
.stat .lbl { font-family:'JetBrains Mono',monospace; font-size:.68rem; letter-spacing:.14em; text-transform:uppercase; color:#7f90a5; }
.stat .val { font-family:'JetBrains Mono',monospace; font-size:1.9rem; font-weight:600; color:#f1f5f9; margin-top:6px; line-height:1.1; }
.stat .val small { font-size:.85rem; color:#7f90a5; margin-left:5px; font-weight:400; }
.stat .sub { font-size:.78rem; color:#6f8097; margin-top:6px; }

/* ---------- tab & komponen ---------- */
.stTabs [data-baseweb="tab-list"] { gap:6px; border-bottom:1px solid #1b2634; }
.stTabs [data-baseweb="tab"] { height:42px; padding:0 16px; border-radius:10px 10px 0 0; color:#8a9bb0; }
.stTabs [aria-selected="true"] { color:#fc4c02 !important; }
.stTabs [data-baseweb="tab-highlight"] { background:#fc4c02; }
.note { color:#7f90a5; font-size:.84rem; margin:2px 0 10px; }
.legend-slope { display:flex; align-items:center; gap:10px; color:#7f90a5; font-size:.8rem; margin:2px 0 8px; }
.legend-slope i { display:block; height:8px; width:180px; border-radius:6px;
  background:linear-gradient(90deg,#2dd4bf,#6b7a8c 50%,#fc4c02 75%,#ff2d55); }

table.val { width:100%; border-collapse:collapse; font-family:'JetBrains Mono',monospace; font-size:.9rem; }
table.val td { padding:10px 4px; border-bottom:1px solid #1b2634; color:#c3cfdd; }
table.val td:last-child { text-align:right; color:#f1f5f9; }

div[data-testid="stLinkButton"] a, div.stDownloadButton button {
  background:#fc4c02; color:#fff !important; border:0; border-radius:12px; font-weight:600; padding:.6rem 1.2rem; }
div[data-testid="stLinkButton"] a:hover, div.stDownloadButton button:hover { background:#ff6a2b; }
div[data-testid="stExpander"] { border:1px solid #1f2c3b; border-radius:14px; background:#0f151d; }
footer { visibility:hidden; }
</style>
"""

HERO = """
<div class="hero">
<svg viewBox="0 0 520 300" fill="none" stroke="#fc4c02" stroke-width="1.1">
<path d="M0 230 C80 190 120 250 200 210 S330 150 400 190 S500 170 520 150"/>
<path d="M0 205 C80 165 120 225 200 185 S330 125 400 165 S500 145 520 125" opacity=".8"/>
<path d="M0 180 C80 140 120 200 200 160 S330 100 400 140 S500 120 520 100" opacity=".6"/>
<path d="M0 155 C80 115 120 175 200 135 S330 75 400 115 S500 95 520 75" opacity=".45"/>
<path d="M0 130 C80 90 120 150 200 110 S330 50 400 90 S500 70 520 50" opacity=".3"/>
<path d="M0 105 C80 65 120 125 200 85 S330 25 400 65 S500 45 520 25" opacity=".18"/>
</svg>
<div class="kicker">Kalkulus &middot; Telemetri Rute</div>
<h1>Baca tiap tanjakan lewat <em>turunan</em> dan <u>integral</u></h1>
<p>Kecepatan sesaat, kemiringan jalan, dan total jarak dihitung langsung dari data GPS aktivitasmu, dengan beda hingga dan aturan trapesium.</p>
</div>
"""


def kartu(label, nilai, satuan="", sub="", warna=ORANGE):
    s = f"<small>{satuan}</small>" if satuan else ""
    sub_html = f'<div class="sub">{sub}</div>' if sub else ""
    return (
        f'<div class="stat" style="--c:{warna}"><div class="lbl">{label}</div>'
        f'<div class="val">{nilai}{s}</div>{sub_html}</div>'
    )


def kisi_kartu(daftar):
    return '<div class="stats">' + "".join(daftar) + "</div>"


def format_pace(kmj):
    if kmj <= 0.1:
        return "-"
    menit = 60.0 / kmj
    m = int(menit)
    d = int(round((menit - m) * 60))
    if d == 60:
        m, d = m + 1, 0
    return f"{m}:{d:02d} /km"


# ---------------------------------------------------------------- grafik
def _gaya(ax, xlabel, ylabel):
    ax.set_facecolor(BG)
    for sisi in ("top", "right", "left"):
        ax.spines[sisi].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.grid(axis="y", color=GRID, linewidth=0.8, alpha=0.9)
    ax.set_axisbelow(True)
    ax.tick_params(colors=TXT, labelsize=9, length=0)
    ax.set_xlabel(xlabel, color=TXT, fontsize=9.5, labelpad=8)
    ax.set_ylabel(ylabel, color=TXT, fontsize=9.5, labelpad=8)


def _fig(tinggi=4.0):
    fig, ax = plt.subplots(figsize=(10, tinggi), dpi=110)
    fig.patch.set_facecolor(BG)
    return fig, ax


def _gradien_halus(df, jendela=15):
    return (
        pd.Series(df["gradien_persen"].values)
        .rolling(jendela, center=True, min_periods=1)
        .mean()
        .values
    )


def grafik_elevasi(df):
    x = df["jarak_meter"].values / 1000
    y = df["elevasi_halus"].values
    g = _gradien_halus(df)

    fig, ax = _fig(4.3)
    ax.plot(x, df["elevasi_meter"].values, color="#8da0b5", alpha=0.28, linewidth=0.8)
    dasar = np.nanmin(y) - max(1.0, (np.nanmax(y) - np.nanmin(y)) * 0.12)
    ax.fill_between(x, y, dasar, color=ORANGE, alpha=0.07)

    titik = np.array([x, y]).T.reshape(-1, 1, 2)
    segmen = np.concatenate([titik[:-1], titik[1:]], axis=1)
    lc = LineCollection(segmen, cmap=SLOPE_CMAP, norm=Normalize(-8, 8), linewidth=3.2, capstyle="round")
    lc.set_array(g[:-1])
    ax.add_collection(lc)

    ax.set_xlim(x.min(), x.max())
    ax.set_ylim(dasar, np.nanmax(y) + max(1.0, (np.nanmax(y) - np.nanmin(y)) * 0.08))
    _gaya(ax, "Jarak (km)", "Elevasi (mdpl)")
    fig.tight_layout()
    return fig


def grafik_kecepatan(df):
    t = df["waktu_detik"].values / 60
    v = df["kecepatan_kmj"].values
    vh = pd.Series(v).rolling(15, center=True, min_periods=1).mean().values
    rata = np.nanmean(v)

    fig, ax = _fig(3.6)
    ax.plot(t, v, color=AMBER, alpha=0.22, linewidth=0.8)
    ax.plot(t, vh, color=AMBER, linewidth=2.4)
    ax.fill_between(t, vh, 0, color=AMBER, alpha=0.10)
    ax.axhline(rata, color=TEAL, linestyle=(0, (4, 4)), linewidth=1.2)
    ax.text(t.max(), rata, f"  rata-rata {rata:.1f}", color=TEAL, va="bottom", ha="right", fontsize=9)
    ax.set_xlim(t.min(), t.max())
    ax.set_ylim(0, np.nanpercentile(vh, 99.5) * 1.25 + 1)
    _gaya(ax, "Waktu (menit)", "Kecepatan (km/jam)")
    fig.tight_layout()
    return fig


def grafik_gradien(df, batas=25):
    x = df["jarak_meter"].values / 1000
    g = np.clip(_gradien_halus(df, 9), -batas, batas)

    fig, ax = _fig(3.6)
    ax.fill_between(x, g, 0, where=g >= 0, color=ORANGE, alpha=0.75, linewidth=0, interpolate=True)
    ax.fill_between(x, g, 0, where=g < 0, color=TEAL, alpha=0.75, linewidth=0, interpolate=True)
    ax.axhline(0, color="#3a4b60", linewidth=1)
    ax.set_xlim(x.min(), x.max())
    _gaya(ax, "Jarak (km)", "Kemiringan (%)")
    fig.tight_layout()
    return fig
