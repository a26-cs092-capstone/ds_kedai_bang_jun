"""
Dashboard Pemantau Bisnis - Kedai Bang Jun
Sumber data : PostgreSQL (Supabase), cadangan: unggah CSV / Excel.
Tampilan    : tema ada di .streamlit/config.toml
Embed       : siap dipasang via <iframe>. Tambahkan ?mode=ds untuk menyembunyikan blok FS.

PETA FILE (nomor baris)
-----------------------------------------------------------------------
   53     Saklar blok FS (TAMPILKAN_RINGKASAN_FS) & konfigurasi halaman
   64     Warna status stok & warna grafik
   82     Gaya tampilan tambahan (CSS)
  157     Konstanta bisnis hasil EDA (bahan utama, target, dll)
  167     Fungsi bantu tampilan (teks_bantuan, tampilkan_grafik)
  200     Koneksi database & pemuatan data (Supabase / upload)
  340     Logika perhitungan (stok, bahan rusak, pola belanja)
  615     BLOK FS: kartu ringkasan, donut status, aktivitas 7 hari
  802     Tab 1 - Stok & daftar belanja
  966     Tab 2 - Bahan rusak
 1058     Tab 3 - Pola belanja
 1145     Sidebar pengaturan & pemuatan data
 1242     Alur utama aplikasi (main)

CARA MENGHAPUS BLOK FS
-----------------------------------------------------------------------
 Cepat : set TAMPILKAN_RINGKASAN_FS = False, atau buka URL dengan ?mode=ds
 Bersih: hapus seluruh bagian "BLOK FS" + 2 baris pemanggilnya di main()
         (cari: render_ringkasan_operasional_fs)
"""

from __future__ import annotations

import os
from typing import Tuple

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError

# Muat variabel lingkungan dari .env jika tersedia (pengembangan lokal)
load_dotenv()


# ==============================================================================
# 1. KONFIGURASI HALAMAN
# ==============================================================================
# Ubah ke False jika ingin disembunyikan karena sudah disediakan oleh aplikasi FS.
# Bagian ini juga bisa disembunyikan lewat URL dengan parameter ?mode=ds.
TAMPILKAN_RINGKASAN_FS = True

st.set_page_config(
    page_title="Dashboard Pemantau Bisnis - Kedai Bang Jun",
    page_icon="🍳",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ==============================================================================
# 2. WARNA
#    Palet dasar (primary, background, teks) diatur di .streamlit/config.toml.
# ==============================================================================
WARNA_AMAN = "#6A8D6D"      # hijau  : stok aman
WARNA_MENIPIS = "#D9A441"   # kuning : stok menipis
WARNA_KRITIS = "#B85C3D"    # terakota : segera beli
WARNA_NETRAL = "#B9B6A8"    # abu : kelompok "Lainnya"
WARNA_TEKS = "#33332F"
WARNA_GARIS = "#E6E3D9"

WARNA_STATUS = {
    "Segera Beli": WARNA_KRITIS,
    "Menipis": WARNA_MENIPIS,
    "Aman": WARNA_AMAN,
}


# ==============================================================================
# 3. GAYA TAMPILAN TAMBAHAN (CSS)
# ==============================================================================
st.markdown(
    """
    <style>
        /* --- Lebar & jarak halaman --- */
        .block-container { max-width: 1180px; padding-top: 1.5rem; padding-bottom: 3rem; }

        /* --- Skala huruf: judul halaman > judul bagian > judul kartu --- */
        h1 { font-size: 1.8rem !important; font-weight: 700 !important; letter-spacing: -0.025em; }
        h2 { font-size: 1.3rem !important; font-weight: 650 !important; letter-spacing: -0.015em; }
        h3, h4 { font-size: 1.05rem !important; font-weight: 650 !important; }

        /* --- Kartu putih dengan garis tipis (kartu KPI, st.metric, wadah grafik) --- */
        [data-testid="stMetric"],
        [data-testid="stVerticalBlockBorderWrapper"],
        .kpi-card {
            background: #FFFFFF;
            border: 1px solid #E6E3D9;
            border-radius: 12px;
            box-shadow: 0 1px 2px rgba(51, 51, 47, 0.04);
        }
        [data-testid="stMetric"] { padding: 0.9rem 1rem; }
        [data-testid="stMetricLabel"] p { font-size: 0.82rem !important; font-weight: 600 !important; }
        [data-testid="stMetricValue"] { font-size: 1.55rem !important; font-weight: 700 !important; }

        /* --- Kartu grafik FS: st.container(border=True, key="kartu-...") --- */
        [class*="st-key-kartu-"] { background: #FFFFFF; border-radius: 12px; }

        /* --- Kartu KPI gaya FS (angka besar berwarna + titik status) --- */
        .kpi-card { padding: 0.9rem 1.1rem; position: relative; }
        .kpi-label { font-size: 0.85rem; opacity: 0.75; }
        .kpi-value { font-size: 2rem; font-weight: 700; line-height: 1.25; margin-top: 0.2rem; }
        .kpi-unit { font-size: 0.85rem; font-weight: 400; opacity: 0.7; margin-left: 0.45rem; }
        .kpi-dot { position: absolute; top: 1rem; right: 1.1rem; width: 10px; height: 10px; border-radius: 50%; }

                /* --- Kotak insight: kartu putih + garis warna di kiri (warna diisi dari Python) --- */
        .insight {
            background: #FFFFFF;
            border: 1px solid #E6E3D9;
            border-left: 5px solid #A0713F;
            border-radius: 12px;
            padding: 0.85rem 1.1rem;
            margin-bottom: 0.75rem;
            line-height: 1.55;
        }

        /* --- Kartu lipat & tabel di dalam kartu --- */
        [data-testid="stExpander"] details {
            background: #FFFFFF;
            border: 1px solid #E6E3D9;
            border-radius: 12px;
        }
        [class*="st-key-kartu-"] div[data-testid="stDataFrame"] { border: none; }

        /* --- Teks penjelas di bawah judul --- */
        .page-description { opacity: 0.72; font-size: 0.96rem; line-height: 1.5; margin-bottom: 0.65rem; }
        .section-help { opacity: 0.72; font-size: 0.88rem; margin-top: -0.35rem; margin-bottom: 0.9rem; }

        /* --- Tab & tabel --- */
        [data-testid="stTabs"] button { font-size: 0.92rem; font-weight: 600; }
        div[data-testid="stDataFrame"] { border: 1px solid #E6E3D9; border-radius: 10px; overflow: hidden; }

        /* --- Layar kecil --- */
        @media (max-width: 700px) {
            .block-container { padding: 1rem 1rem 3rem 1rem; }
            h1 { font-size: 1.55rem !important; }
        }
    </style>
    """,
    unsafe_allow_html=True,
)


# ==============================================================================
# 4. KONSTANTA BISNIS (hasil EDA Kedai Bang Jun)
# ==============================================================================
BAHAN_UTAMA = ["Ayam fillet", "Beras", "Telur ayam", "Minyak goreng", "Kotak makan"]
BAHAN_HARIAN = ["Ayam fillet"]
STOK_PENGAMAN_DEFAULT = 1
TARGET_TURUN_RUSAK_DEFAULT = 50
TARGET_TURUN_HARI_BELANJA = 0.25


# ==============================================================================
# 5. FUNGSI BANTU TAMPILAN
# ==============================================================================
def teks_bantuan(teks: str, kelas: str = "section-help") -> None:
    """Teks kecil abu-abu di bawah judul bagian."""
    st.markdown(f'<p class="{kelas}">{teks}</p>', unsafe_allow_html=True)

def kotak_insight(teks: str, jenis: str = "info") -> None:
    """Kotak insight putih dengan garis warna di kiri.
    jenis: urgent (merah) | waspada (kuning) | aman (hijau) | info (cokelat)."""
    warna = {
        "urgent": WARNA_KRITIS,
        "waspada": WARNA_MENIPIS,
        "aman": WARNA_AMAN,
        "info": "#A0713F",
    }[jenis]
    st.markdown(
        f'<div class="insight" style="border-left-color:{warna}">{teks}</div>',
        unsafe_allow_html=True,
    )

def tampilkan_grafik(fig: go.Figure) -> None:
    """Menyeragamkan gaya semua grafik (font, latar transparan, garis bantu)."""
    fig.update_layout(
        font=dict(color=WARNA_TEKS, size=12),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
    )
    fig.update_xaxes(gridcolor=WARNA_GARIS, zeroline=False)
    fig.update_yaxes(gridcolor=WARNA_GARIS, zeroline=False)
    st.plotly_chart(fig, width="stretch")


# ==============================================================================
# 6. KONEKSI DATABASE & PEMUATAN DATA (Supabase + cadangan upload)
# ==============================================================================
def get_database_url() -> str | None:
    """Mengambil DATABASE_URL dari st.secrets atau environment variable."""
    url = None
    try:
        if "DATABASE_URL" in st.secrets:
            url = st.secrets["DATABASE_URL"]
    except Exception:
        pass

    if not url:
        url = os.getenv("DATABASE_URL")

    if url and url.startswith("postgres://"):
        url = url.replace("postgres://", "postgresql://", 1)
    return url


@st.cache_resource
def get_db_engine(db_url: str):
    """Membuat SQLAlchemy engine dengan pool_pre_ping agar tahan koneksi terputus."""
    return create_engine(db_url, pool_pre_ping=True, pool_recycle=300)


def _normalize_view_stok(df_view: pd.DataFrame) -> pd.DataFrame:
    """Menyesuaikan nama kolom stok dari view v_stok_bahan secara fleksibel."""
    if df_view.empty:
        return pd.DataFrame(columns=["ingredient_id", "stok_saat_ini"])

    df = df_view.copy()
    kandidat_kolom = [
        "stok_saat_ini",
        "current_stock",
        "stok_akhir",
        "sisa_stok",
        "total_stok",
        "stok",
        "saldo",
    ]
    kolom_ditemukan = next((c for c in kandidat_kolom if c in df.columns), None)

    if kolom_ditemukan:
        df["stok_saat_ini"] = pd.to_numeric(df[kolom_ditemukan], errors="coerce").fillna(0.0)
    elif {"total_masuk", "total_keluar"}.issubset(df.columns):
        df["stok_saat_ini"] = (
            pd.to_numeric(df["total_masuk"], errors="coerce").fillna(0.0)
            - pd.to_numeric(df["total_keluar"], errors="coerce").fillna(0.0)
        )
    else:
        return pd.DataFrame(columns=["ingredient_id", "stok_saat_ini"])

    return df[["ingredient_id", "stok_saat_ini"]]


@st.cache_data(ttl=60, show_spinner="Mengambil data terbaru dari database...")
def load_data_from_supabase(db_url: str) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Mengambil data bahan_baku, transaksi_stok, dan v_stok_bahan dari Supabase."""
    engine = get_db_engine(db_url)
    with engine.connect() as conn:
        df_bahan = pd.read_sql(
            text(
                """
                SELECT ingredient_id, ingredient_name, category, stock_unit,
                       source_status, notes, stok_minimum, is_aktif
                FROM bahan_baku
                """
            ),
            conn,
        )
        df_trx = pd.read_sql(
            text(
                """
                SELECT transaction_id, transaction_date, ingredient_id,
                       transaction_type, quantity, unit, reason,
                       data_source, is_synthetic, assumption_id
                FROM transaksi_stok
                """
            ),
            conn,
        )
        try:
            df_view_raw = pd.read_sql(text("SELECT * FROM v_stok_bahan"), conn)
            df_stok = _normalize_view_stok(df_view_raw)
        except SQLAlchemyError:
            df_stok = pd.DataFrame(columns=["ingredient_id", "stok_saat_ini"])

    df_trx["transaction_date"] = pd.to_datetime(df_trx["transaction_date"], errors="coerce")
    df_trx["quantity"] = pd.to_numeric(df_trx["quantity"], errors="coerce").fillna(0.0)
    df_bahan["stok_minimum"] = pd.to_numeric(df_bahan["stok_minimum"], errors="coerce")
    return df_bahan, df_trx, df_stok


def load_data_from_upload(uploaded_file, uploaded_master=None) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Memuat data cadangan dari file transaksi (dan opsional file master bahan)."""
    df_trx = pd.read_csv(uploaded_file) if uploaded_file.name.lower().endswith(".csv") else pd.read_excel(uploaded_file)

    wajib = {"transaction_id", "transaction_date", "ingredient_id", "transaction_type", "quantity", "reason"}
    kurang = wajib - set(df_trx.columns)
    if kurang:
        raise ValueError(f"Kolom berikut tidak ditemukan di file: {', '.join(sorted(kurang))}")

    df_trx["transaction_date"] = pd.to_datetime(df_trx["transaction_date"], errors="coerce")
    df_trx["quantity"] = pd.to_numeric(df_trx["quantity"], errors="coerce").fillna(0.0)

    if uploaded_master is not None:
        df_bahan = (
            pd.read_csv(uploaded_master)
            if uploaded_master.name.lower().endswith(".csv")
            else pd.read_excel(uploaded_master)
        )
        if "stok_minimum" not in df_bahan.columns:
            df_bahan["stok_minimum"] = np.nan
        if "is_aktif" not in df_bahan.columns:
            df_bahan["is_aktif"] = True
        return df_bahan, df_trx, pd.DataFrame(columns=["ingredient_id", "stok_saat_ini"])

    df_bahan = pd.DataFrame({"ingredient_id": df_trx["ingredient_id"].dropna().unique()})
    if "ingredient_name" in df_trx.columns:
        df_bahan["ingredient_name"] = df_bahan["ingredient_id"].map(df_trx.groupby("ingredient_id")["ingredient_name"].first())
    else:
        df_bahan["ingredient_name"] = df_bahan["ingredient_id"]

    if "category" in df_trx.columns:
        df_bahan["category"] = df_bahan["ingredient_id"].map(df_trx.groupby("ingredient_id")["category"].first()).fillna("Umum")
    else:
        df_bahan["category"] = "Umum"

    kolom_unit = "stock_unit" if "stock_unit" in df_trx.columns else ("unit" if "unit" in df_trx.columns else None)
    if kolom_unit:
        df_bahan["stock_unit"] = df_bahan["ingredient_id"].map(df_trx.groupby("ingredient_id")[kolom_unit].first()).fillna("unit")
    else:
        df_bahan["stock_unit"] = "unit"

    df_bahan["stok_minimum"] = np.nan
    df_bahan["is_aktif"] = True
    return df_bahan, df_trx, pd.DataFrame(columns=["ingredient_id", "stok_saat_ini"])


# ==============================================================================
# 7. LOGIKA PERHITUNGAN (sinkron dengan EDA)
# ==============================================================================
def filter_transaksi_periode(df_trx: pd.DataFrame, pilihan_hari: int | None) -> pd.DataFrame:
    """Memfilter transaksi berdasarkan rentang hari terakhir untuk analisis."""
    trx = df_trx.dropna(subset=["transaction_date"]).copy()
    if pilihan_hari is None or trx.empty:
        return trx
    tgl_akhir = trx["transaction_date"].max()
    tgl_awal = tgl_akhir - pd.Timedelta(days=pilihan_hari - 1)
    return trx[trx["transaction_date"] >= tgl_awal].copy()


def hitung_ringkasan_stok(
    df_bahan: pd.DataFrame,
    df_trx_penuh: pd.DataFrame,
    df_trx_analisis: pd.DataFrame,
    df_stok_view: pd.DataFrame,
    hari_pengaman: int = STOK_PENGAMAN_DEFAULT,
) -> pd.DataFrame:
    """
    Menghitung stok saat ini (dari seluruh riwayat / view) serta batas aman & saran beli
    berdasarkan periode pemakaian yang dipilih.
    """
    bahan_aktif = df_bahan[df_bahan["is_aktif"].fillna(True)].copy()
    trx_full = df_trx_penuh.dropna(subset=["transaction_date"]).copy()
    trx = df_trx_analisis.dropna(subset=["transaction_date"]).copy()

    if not df_stok_view.empty:
        stok_now = df_stok_view.copy()
    else:
        trx_signed = trx_full.assign(
            net_qty=np.where(trx_full["transaction_type"] == "MASUK", trx_full["quantity"], -trx_full["quantity"])
        )
        stok_now = (
            trx_signed.groupby("ingredient_id", as_index=False)["net_qty"]
            .sum()
            .rename(columns={"net_qty": "stok_saat_ini"})
        )

    if not trx.empty:
        tgl_min, tgl_max = trx["transaction_date"].min(), trx["transaction_date"].max()
        total_hari = max(1, int((tgl_max - tgl_min).days) + 1)
    else:
        total_hari = 1

    pakai = trx[trx["reason"] == "TERPAKAI"]
    if not pakai.empty:
        pakai_harian = pakai.groupby(["ingredient_id", "transaction_date"], as_index=False)["quantity"].sum()
        stat_pakai = (
            pakai_harian.groupby("ingredient_id", as_index=False)
            .agg(total_terpakai=("quantity", "sum"), pemakaian_harian_maks=("quantity", "max"))
        )
        stat_pakai["pemakaian_harian"] = stat_pakai["total_terpakai"] / total_hari
    else:
        stat_pakai = pd.DataFrame(
            columns=["ingredient_id", "total_terpakai", "pemakaian_harian_maks", "pemakaian_harian"]
        )

    beli = trx[trx["reason"] == "PEMBELIAN"].sort_values("transaction_date")
    if not beli.empty:
        jarak_beli = (
            beli.groupby("ingredient_id")["transaction_date"]
            .apply(lambda s: float(s.diff().dt.days.median()) if len(s) > 1 else 7.0)
            .reset_index(name="jarak_belanja_hari")
        )
        kemasan_beli = beli.groupby("ingredient_id")["quantity"].median().reset_index(name="kemasan_beli_median")
    else:
        jarak_beli = pd.DataFrame(columns=["ingredient_id", "jarak_belanja_hari"])
        kemasan_beli = pd.DataFrame(columns=["ingredient_id", "kemasan_beli_median"])

    df = (
        bahan_aktif.merge(stok_now, on="ingredient_id", how="left")
        .merge(stat_pakai, on="ingredient_id", how="left")
        .merge(jarak_beli, on="ingredient_id", how="left")
        .merge(kemasan_beli, on="ingredient_id", how="left")
    )

    df["stok_saat_ini"] = df["stok_saat_ini"].fillna(0.0).clip(lower=0.0)
    df["pemakaian_harian"] = df["pemakaian_harian"].fillna(0.0)
    df["pemakaian_harian_maks"] = df["pemakaian_harian_maks"].fillna(df["pemakaian_harian"])
    df["jarak_belanja_hari"] = df["jarak_belanja_hari"].fillna(7.0).clip(lower=1.0)
    df["kemasan_beli_median"] = df["kemasan_beli_median"].fillna(1.0).clip(lower=0.1)

    pakai_manual = df["stok_minimum"].notna() & (df["stok_minimum"] > 0)
    df["batas_minimum"] = np.where(
        pakai_manual,
        df["stok_minimum"],
        np.round(df["pemakaian_harian"] * hari_pengaman, 2),
    )
    df["sumber_batas"] = np.where(pakai_manual, "Diatur Pemilik", "Otomatis")
    df["titik_beli_ulang"] = np.round(df["pemakaian_harian_maks"] + df["batas_minimum"], 2)

    kebutuhan_siklus = (
        df["titik_beli_ulang"] + (df["pemakaian_harian"] * df["jarak_belanja_hari"]) - df["stok_saat_ini"]
    ).clip(lower=0.0)
    df["saran_jumlah_beli"] = np.where(
        df["jarak_belanja_hari"] <= 1.0,
        np.round(kebutuhan_siklus, 2),
        np.ceil(kebutuhan_siklus / df["kemasan_beli_median"]) * df["kemasan_beli_median"],
    )

    kondisi = [
        df["stok_saat_ini"] <= df["batas_minimum"],
        df["stok_saat_ini"] <= df["titik_beli_ulang"],
    ]
    df["status"] = np.select(kondisi, ["Segera Beli", "Menipis"], default="Aman")

    df["perkiraan_tahan_hari"] = np.where(
        df["pemakaian_harian"] > 0,
        np.round(df["stok_saat_ini"] / df["pemakaian_harian"], 1),
        np.nan,
    )
    df["is_bahan_utama"] = df["ingredient_name"].isin(BAHAN_UTAMA)

    urutan_status = {"Segera Beli": 0, "Menipis": 1, "Aman": 2}
    df["_rank"] = df["status"].map(urutan_status)
    df = df.sort_values(["_rank", "is_bahan_utama", "perkiraan_tahan_hari"], ascending=[True, False, True])
    return df.drop(columns=["_rank"]).reset_index(drop=True)


def hitung_analisis_rusak(df_trx: pd.DataFrame, df_bahan: pd.DataFrame) -> pd.DataFrame:
    """Menghitung bahan yang paling sering rusak (P1)."""
    trx = df_trx.merge(
        df_bahan[["ingredient_id", "ingredient_name", "category", "stock_unit"]],
        on="ingredient_id",
        how="left",
        suffixes=("", "_master"),
    )
    if "ingredient_name" not in trx.columns:
        trx["ingredient_name"] = trx["ingredient_id"]
    if "category" not in trx.columns:
        trx["category"] = "Umum"

    rusak = trx[trx["reason"] == "RUSAK"].copy()
    if rusak.empty:
        return pd.DataFrame()

    keluar = (
        trx[trx["reason"].isin(["TERPAKAI", "RUSAK"])]
        .pivot_table(index="ingredient_id", columns="reason", values="quantity", aggfunc="sum", fill_value=0.0)
        .reset_index()
    )
    if "TERPAKAI" not in keluar.columns:
        keluar["TERPAKAI"] = 0.0
    if "RUSAK" not in keluar.columns:
        keluar["RUSAK"] = 0.0

    beli = (
        trx[trx["reason"] == "PEMBELIAN"][["ingredient_id", "transaction_date"]]
        .rename(columns={"transaction_date": "tgl_beli"})
        .sort_values("tgl_beli")
    )
    if not beli.empty:
        r_sorted = rusak.sort_values("transaction_date")
        r_merged = pd.merge_asof(
            r_sorted, beli, left_on="transaction_date", right_on="tgl_beli", by="ingredient_id", direction="backward"
        )
        r_merged["hari_sejak_beli"] = (r_merged["transaction_date"] - r_merged["tgl_beli"]).dt.days
        median_usia = r_merged.groupby("ingredient_id")["hari_sejak_beli"].median().reset_index(name="usia_simpan_hari")
    else:
        median_usia = pd.DataFrame(columns=["ingredient_id", "usia_simpan_hari"])

    p1 = (
        rusak.groupby(["ingredient_id", "ingredient_name", "category"], as_index=False)
        .agg(
            kali_rusak=("transaction_id", "count"),
            jumlah_rusak=("quantity", "sum"),
            satuan=("unit" if "unit" in rusak.columns else "stock_unit", "first"),
        )
        .merge(keluar, on="ingredient_id", how="left")
        .merge(median_usia, on="ingredient_id", how="left")
    )

    total_keluar = p1["TERPAKAI"] + p1["RUSAK"]
    p1["persen_rusak"] = np.where(total_keluar > 0, np.round(p1["RUSAK"] / total_keluar * 100, 2), 0.0)
    p1 = p1.sort_values(["kali_rusak", "persen_rusak"], ascending=False).reset_index(drop=True)

    p1["saran_tindakan"] = np.where(
        p1["category"].str.contains("Sayur|Buah|Herba", case=False, na=False),
        "Beli porsi lebih kecil tapi lebih sering / cek suhu kulkas",
        "Periksa kondisi & catat setiap pembuangan di aplikasi",
    )
    return p1


def hitung_pola_belanja(
    df_trx: pd.DataFrame, df_bahan: pd.DataFrame
) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, int, int]:
    """Menghitung kategori paling sering dibeli, simulasi jadwal gabungan, & daftar bahan gabungan (P3)."""
    trx = df_trx.merge(
        df_bahan[["ingredient_id", "ingredient_name", "category"]],
        on="ingredient_id",
        how="left",
    )
    if "ingredient_name" not in trx.columns:
        trx["ingredient_name"] = trx["ingredient_id"]
    if "category" not in trx.columns:
        trx["category"] = "Umum"

    beli = trx[trx["reason"] == "PEMBELIAN"].copy()
    if beli.empty:
        return pd.DataFrame(), pd.DataFrame(), pd.DataFrame(), 0, 0

    kat = (
        beli.groupby("category", as_index=False)
        .agg(jumlah_belanja=("transaction_id", "count"), jumlah_bahan=("ingredient_id", "nunique"))
        .sort_values("jumlah_belanja", ascending=False)
        .reset_index(drop=True)
    )
    kat["porsi_pct"] = np.round(kat["jumlah_belanja"] / kat["jumlah_belanja"].sum() * 100, 1)
    kat["kumulatif_pct"] = np.round(kat["porsi_pct"].cumsum(), 1)
    batas_80 = int((kat["kumulatif_pct"] < 80).sum()) + 1
    kat["kelompok_utama"] = [
        "Termasuk 80% Belanja Terbanyak" if i < batas_80 else "Lainnya" for i in range(len(kat))
    ]

    nonharian_all = beli[~beli["ingredient_name"].isin(BAHAN_HARIAN)].sort_values("transaction_date")
    if not nonharian_all.empty:
        daftar_gabungan = (
            nonharian_all.groupby("category", as_index=False)
            .agg(
                jumlah_item=("ingredient_name", "nunique"),
                daftar_bahan=("ingredient_name", lambda s: ", ".join(sorted(s.unique()))),
            )
            .sort_values("jumlah_item", ascending=False)
            .reset_index(drop=True)
        )
    else:
        daftar_gabungan = pd.DataFrame()

    tgl_akhir = beli["transaction_date"].max()
    awal_30 = tgl_akhir - pd.Timedelta(days=29)
    nonharian30 = beli[
        (~beli["ingredient_name"].isin(BAHAN_HARIAN)) & (beli["transaction_date"] >= awal_30)
    ].copy()

    hari_aktual = int(nonharian30["transaction_date"].nunique())
    target_hari = int(np.floor(hari_aktual * (1 - TARGET_TURUN_HARI_BELANJA)))

    if hari_aktual == 0:
        return kat, pd.DataFrame(), daftar_gabungan, 0, 0

    pola_opsi = {
        "4x seminggu (Sen, Rab, Jum, Sab)": [0, 2, 4, 5],
        "3x seminggu (Sen, Rab, Jum)": [0, 2, 4],
        "2x seminggu (Sen, Kam)": [0, 3],
    }

    def majukan_tanggal(tgl, daftar_hari):
        for mundur in range(7):
            kandidat = tgl - pd.Timedelta(days=mundur)
            if kandidat.dayofweek in daftar_hari:
                return kandidat
        return tgl

    hasil_uji = []
    for label, daftar_hari in pola_opsi.items():
        tgl_baru = nonharian30["transaction_date"].apply(lambda t: majukan_tanggal(t, daftar_hari))
        jml_hari = int(tgl_baru.nunique())
        hemat_pct = round((1 - jml_hari / hari_aktual) * 100, 1)
        maju_maks = int((nonharian30["transaction_date"] - tgl_baru).dt.days.max())
        hasil_uji.append(
            {
                "Jadwal Belanja": label,
                "Hari Belanja / 30 Hari": f"{jml_hari} hari",
                "Penghematan Waktu": f"Turun {hemat_pct}%",
                "Capai Target (-25%)": "✅ Ya" if jml_hari <= target_hari else "Belum",
                "Catatan Kesegaran": f"Bahan disimpan maks {maju_maks} hari lebih awal",
            }
        )

    return kat, pd.DataFrame(hasil_uji), daftar_gabungan, hari_aktual, target_hari


# ==============================================================================
# 8. BLOK FS - RINGKASAN OPERASIONAL
# ==============================================================================
def kartu_kpi(label: str, nilai: int, satuan: str, warna: str) -> None:
    """Kartu angka besar berwarna dengan titik status."""
    st.markdown(
        f'<div class="kpi-card"><span class="kpi-dot" style="background:{warna}"></span>'
        f'<div class="kpi-label">{label}</div>'
        f'<div class="kpi-value" style="color:{warna}">{nilai}<span class="kpi-unit">{satuan}</span></div></div>',
        unsafe_allow_html=True,
    )


def render_ringkasan_operasional_fs(
    df_stok: pd.DataFrame,
    df_trx_penuh: pd.DataFrame,
) -> None:
    """
    Ringkasan operasional FS dikelompokkan dalam satu fungsi.
    Fungsi ini dapat disembunyikan tanpa mengubah tab analisis DS.
    """
    total_bahan = len(df_stok)
    jml_aman = int((df_stok["status"] == "Aman").sum())
    jml_menipis = int((df_stok["status"] == "Menipis").sum())
    jml_kritis = int((df_stok["status"] == "Segera Beli").sum())
    rasio_aman = (jml_aman / total_bahan * 100) if total_bahan > 0 else 0.0
    perlu_pengadaan = jml_menipis + jml_kritis

    st.subheader("Ringkasan kondisi kedai")
    teks_bantuan("Gambaran singkat kondisi stok dan aktivitas pencatatan selama 7 hari terakhir.")

    # Kartu ringkasan status stok
    k1, k2, k3, k4 = st.columns(4)
    with k1:
        kartu_kpi("Total bahan aktif", total_bahan, "bahan", WARNA_TEKS)
    with k2:
        kartu_kpi("Stok aman", jml_aman, "bahan", WARNA_AMAN)
    with k3:
        kartu_kpi("Mulai menipis", jml_menipis, "bahan", WARNA_MENIPIS)
    with k4:
        kartu_kpi("Perlu segera dibeli", jml_kritis, "bahan", WARNA_KRITIS)

    st.write("")

    col_kiri, col_kanan = st.columns(2, gap="small")

    # Donut: pembagian kondisi stok
    with col_kiri:
        with st.container(border=True, key="kartu-donut"):
            st.markdown("#### Kondisi stok saat ini")
            st.caption("Jumlah bahan berdasarkan status stoknya.")

            df_donut = pd.DataFrame(
                {
                    "Status": ["Aman", "Menipis", "Segera Beli"],
                    "Jumlah": [jml_aman, jml_menipis, jml_kritis],
                }
            )

            fig_donut = px.pie(
                df_donut,
                names="Status",
                values="Jumlah",
                hole=0.62,
                color="Status",
                color_discrete_map=WARNA_STATUS,
            )
            fig_donut.update_traces(
                textinfo="value",
                textposition="outside",
                sort=False,
            )
            fig_donut.add_annotation(
                text=f"<b>{total_bahan}</b><br>bahan",
                x=0.5,
                y=0.5,
                showarrow=False,
                font=dict(size=14),
            )
            fig_donut.update_layout(
                height=300,
                margin=dict(l=10, r=10, t=24, b=24),
                legend=dict(
                    orientation="h",
                    yanchor="bottom",
                    y=-0.2,
                    xanchor="center",
                    x=0.5,
                ),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
            )
            tampilkan_grafik(fig_donut)

            st.caption(
                f"{rasio_aman:.1f}% bahan berstatus aman · "
                f"{perlu_pengadaan} bahan perlu diperhatikan."
            )

    # Grafik: aktivitas transaksi selama 7 hari
    with col_kanan:
        with st.container(border=True, key="kartu-aktivitas"):
            st.markdown("#### Aktivitas stok 7 hari terakhir")
            st.caption("Jumlah transaksi stok masuk dan stok keluar per hari.")

            trx_valid = df_trx_penuh.dropna(subset=["transaction_date"]).copy()
            if not trx_valid.empty:
                tgl_akhir = trx_valid["transaction_date"].max().normalize()
                tgl_awal = tgl_akhir - pd.Timedelta(days=6)
                rentang_7 = pd.date_range(tgl_awal, tgl_akhir, freq="D")

                trx_7 = trx_valid[
                    trx_valid["transaction_date"].dt.normalize() >= tgl_awal
                ].copy()
                trx_7["tgl"] = trx_7["transaction_date"].dt.normalize()

                harian = (
                    trx_7.groupby(["tgl", "transaction_type"])
                    .size()
                    .unstack(fill_value=0)
                    .reindex(rentang_7, fill_value=0)
                )
                for tipe in ["MASUK", "KELUAR"]:
                    if tipe not in harian.columns:
                        harian[tipe] = 0

                nama_hari_id = {
                    0: "Sen", 1: "Sel", 2: "Rab", 3: "Kam",
                    4: "Jum", 5: "Sab", 6: "Min",
                }
                harian["Label"] = [
                    f"{nama_hari_id[d.dayofweek]}<br>{d.strftime('%d/%m')}"
                    for d in harian.index
                ]

                fig_line = go.Figure()
                fig_line.add_trace(
                    go.Scatter(
                        x=harian["Label"],
                        y=harian["MASUK"],
                        mode="lines+markers",
                        name="Stok masuk",
                        line=dict(color=WARNA_AMAN, width=2.5),
                        marker=dict(size=7),
                    )
                )
                fig_line.add_trace(
                    go.Scatter(
                        x=harian["Label"],
                        y=harian["KELUAR"],
                        mode="lines+markers",
                        name="Stok keluar",
                        line=dict(color=WARNA_KRITIS, width=2.5),
                        marker=dict(size=7),
                    )
                )
                fig_line.update_layout(
                    height=300,
                    margin=dict(l=10, r=15, t=24, b=24),
                    xaxis_title="",
                    yaxis_title="Jumlah transaksi",
                    legend=dict(
                        orientation="h",
                        yanchor="bottom",
                        y=-0.32,
                        xanchor="center",
                        x=0.5,
                    ),
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                )
                tampilkan_grafik(fig_line)

                total_mutasi = int(harian["MASUK"].sum() + harian["KELUAR"].sum())
                hari_puncak = (
                    harian.loc[harian["KELUAR"].idxmax(), "Label"]
                    if harian["KELUAR"].max() > 0
                    else "-"
                )
                st.caption(
                    f"{total_mutasi} transaksi dalam 7 hari · "
                    f"Keluar tertinggi: {hari_puncak.replace('<br>', ' ')}."
                )
            else:
                st.info("Belum ada aktivitas transaksi pada periode ini.")


# ==============================================================================
# 9. TAB ANALISIS DS - Tab 1: Stok & daftar belanja
# ==============================================================================
def render_tab_stok(
    df_stok: pd.DataFrame,
    hari_pengaman: int,
    jml_segera: int,
    jml_menipis: int,
) -> None:
    """Menampilkan kondisi stok, kebutuhan pembelian, dan daftar belanja."""
    st.subheader("Bahan apa yang perlu dibeli?")
    teks_bantuan("Periksa bahan yang stoknya mulai menipis dan jumlah yang disarankan untuk dibeli.")

    # --- Insight (kotak putih + garis warna di kiri) ---
    perlu_beli = df_stok[df_stok["status"].isin(["Segera Beli", "Menipis"])]
    if not perlu_beli.empty:
        contoh_beli = ", ".join(perlu_beli["ingredient_name"].head(5).tolist())
        tambahan = f" dan {len(perlu_beli) - 5} bahan lainnya" if len(perlu_beli) > 5 else ""
        if jml_segera > 0:
            kotak_insight(
                f"Ada {jml_segera} bahan yang perlu segera dibeli dan "
                f"{jml_menipis} bahan yang mulai menipis. "
                f"Contohnya: {contoh_beli}{tambahan}.",
                "urgent",
            )
        else:
            kotak_insight(
                f"Ada {jml_menipis} bahan yang mulai menipis. "
                f"Contohnya: {contoh_beli}{tambahan}.",
                "waspada",
            )
    else:
        kotak_insight("Semua stok bahan masih di atas batas minimum.", "aman")

    if (df_stok["sumber_batas"] == "Otomatis").any():
        kotak_insight(
            f"Batas minimum beberapa bahan masih dihitung otomatis dengan "
            f"cadangan {hari_pengaman} hari pemakaian. "
            "Nilai ini dapat disesuaikan setelah owner menentukan batas stok.",
            "info",
        )

    # --- Kartu grafik: perkiraan stok bertahan ---
    df_utama = df_stok[df_stok["is_bahan_utama"]].copy()
    if df_utama.empty:
        df_utama = df_stok.head(8).copy()

    df_plot = df_utama.sort_values(
        "perkiraan_tahan_hari",
        ascending=True,
        na_position="first",
    )
    df_plot["label_tahan"] = df_plot["perkiraan_tahan_hari"].apply(
        lambda x: f"{x:.1f} hari" if pd.notna(x) else "Belum terpakai"
    )

    with st.container(border=True, key="kartu-stok-grafik"):
        st.markdown("#### Perkiraan stok bertahan")
        st.caption("Bahan utama kedai. Semakin pendek batangnya, semakin cepat stok habis.")
        fig1 = px.bar(
            df_plot,
            x="perkiraan_tahan_hari",
            y="ingredient_name",
            color="status",
            color_discrete_map=WARNA_STATUS,
            orientation="h",
            text="label_tahan",
            labels={
                "perkiraan_tahan_hari": "Perkiraan stok bertahan (hari)",
                "ingredient_name": "",
                "status": "Kondisi stok",
            },
        )
        fig1.update_traces(textposition="outside", cliponaxis=False)
        fig1.update_layout(
            height=330,
            margin=dict(l=10, r=45, t=10, b=20),
            legend_title_text="",
        )
        tampilkan_grafik(fig1)

    # --- Kartu tabel: daftar belanja ---
    with st.container(border=True, key="kartu-stok-tabel"):
        st.markdown("#### Daftar belanja dan kondisi stok")
        st.caption("Gunakan pencarian dan pilihan status untuk menyaring daftar bahan.")

        f1, f2, f3 = st.columns([2, 2, 1.5])
        with f1:
            cari_bahan = st.text_input(
                "Cari nama bahan",
                placeholder="Misalnya: ayam, beras, telur",
            )
        with f2:
            opsi_status = st.multiselect(
                "Status stok",
                options=["Segera Beli", "Menipis", "Aman"],
                default=["Segera Beli", "Menipis"],
            )
        with f3:
            daftar_beli = df_stok[df_stok["status"].isin(["Segera Beli", "Menipis"])][
                [
                    "ingredient_name",
                    "status",
                    "stok_saat_ini",
                    "saran_jumlah_beli",
                    "stock_unit",
                ]
            ]
            st.write("")
            st.download_button(
                "Unduh daftar belanja",
                data=daftar_beli.to_csv(index=False).encode("utf-8-sig"),
                file_name="daftar_belanja_kedai_bang_jun.csv",
                mime="text/csv",
                width="stretch",
                disabled=daftar_beli.empty,
            )

        tabel_aksi = df_stok[df_stok["status"].isin(opsi_status)].copy()
        if cari_bahan.strip():
            tabel_aksi = tabel_aksi[
                tabel_aksi["ingredient_name"].str.contains(
                    cari_bahan.strip(),
                    case=False,
                    na=False,
                )
            ]

        if tabel_aksi.empty:
            st.info("Tidak ada bahan yang cocok dengan pilihan filter.")
        else:
            tampil1 = tabel_aksi[
                [
                    "ingredient_name",
                    "status",
                    "stok_saat_ini",
                    "batas_minimum",
                    "saran_jumlah_beli",
                    "stock_unit",
                    "sumber_batas",
                ]
            ].rename(
                columns={
                    "ingredient_name": "Nama bahan",
                    "status": "Status",
                    "stok_saat_ini": "Stok saat ini",
                    "batas_minimum": "Batas minimum",
                    "saran_jumlah_beli": "Saran jumlah beli",
                    "stock_unit": "Satuan",
                    "sumber_batas": "Dasar batas minimum",
                }
            )
            st.dataframe(
                tampil1,
                width="stretch",
                hide_index=True,
                column_config={
                    "Stok saat ini": st.column_config.NumberColumn(format="%.2f"),
                    "Batas minimum": st.column_config.NumberColumn(format="%.2f"),
                    "Saran jumlah beli": st.column_config.NumberColumn(format="%.2f"),
                },
            )


# ==============================================================================
# 10. TAB ANALISIS DS - Tab 2: Bahan rusak
# ==============================================================================
def render_tab_rusak(
    df_rusak: pd.DataFrame,
    total_rusak: int,
    target_rusak_pct: int,
) -> None:
    """Menampilkan bahan yang tercatat rusak atau terbuang."""
    st.subheader("Bahan apa yang paling sering rusak atau terbuang?")
    teks_bantuan("Lihat bahan yang paling sering dicatat rusak agar pembelian dan penyimpanannya bisa dievaluasi.")

    if df_rusak.empty:
        kotak_insight("Belum ada catatan bahan rusak pada periode yang dipilih.", "aman")
        return

    target_maks = int(np.floor(total_rusak * (1 - target_rusak_pct / 100)))

    # Semua bahan dengan jumlah rusak tertinggi (bisa lebih dari 3 jika seri)
    kali_tertinggi = int(df_rusak["kali_rusak"].max())
    bahan_teratas = df_rusak[df_rusak["kali_rusak"] == kali_tertinggi]["ingredient_name"].tolist()
    nama_teratas = ", ".join(bahan_teratas)
    if len(bahan_teratas) > 1:
        kalimat_teratas = (
            f"Perhatian utama: {len(bahan_teratas)} bahan paling sering rusak, "
            f"masing-masing {kali_tertinggi} kali, yaitu {nama_teratas}."
        )
    else:
        kalimat_teratas = f"Perhatian utama: {nama_teratas} paling sering rusak ({kali_tertinggi} kali)."

    m1, m2 = st.columns(2)
    m1.metric("Catatan bahan rusak", f"{total_rusak} kali")
    m2.metric(f"Target setelah turun {target_rusak_pct}%", f"Maksimal {target_maks} kali")

    kotak_insight(
        f"{kalimat_teratas} "
        "Periksa jumlah pembelian, kondisi penyimpanan, dan catat setiap bahan yang dibuang.",
        "waspada",
    )

    # --- Kartu grafik ---
    with st.container(border=True, key="kartu-rusak-grafik"):
        st.markdown("#### Bahan yang paling sering rusak")
        st.caption("10 bahan teratas berdasarkan jumlah kejadian rusak.")
        top_rusak = df_rusak.head(10).sort_values("kali_rusak", ascending=True)
        fig2 = px.bar(
            top_rusak,
            x="kali_rusak",
            y="ingredient_name",
            orientation="h",
            text="kali_rusak",
            labels={
                "kali_rusak": "Jumlah kejadian",
                "ingredient_name": "",
            },
            color_discrete_sequence=[WARNA_KRITIS],
        )
        fig2.update_traces(textposition="outside", cliponaxis=False)
        fig2.update_layout(height=340, margin=dict(l=10, r=35, t=10, b=20))
        tampilkan_grafik(fig2)

    # --- Kartu tabel ---
    with st.container(border=True, key="kartu-rusak-tabel"):
        st.markdown("#### Rincian bahan rusak")
        tampil2 = df_rusak.head(10)[
            [
                "ingredient_name",
                "kali_rusak",
                "persen_rusak",
                "usia_simpan_hari",
                "saran_tindakan",
            ]
        ].rename(
            columns={
                "ingredient_name": "Nama bahan",
                "kali_rusak": "Berapa kali rusak",
                "persen_rusak": "Persentase terbuang",
                "usia_simpan_hari": "Hari dari pembelian sampai rusak",
                "saran_tindakan": "Saran penanganan",
            }
        )
        st.dataframe(
            tampil2,
            width="stretch",
            hide_index=True,
            column_config={
                "Persentase terbuang": st.column_config.NumberColumn(format="%.2f%%"),
                "Hari dari pembelian sampai rusak": st.column_config.NumberColumn(format="%.1f hari"),
            },
        )


# ==============================================================================
# 11. TAB ANALISIS DS - Tab 3: Pola belanja
# ==============================================================================
def render_tab_belanja(
    df_kat: pd.DataFrame,
    df_jadwal: pd.DataFrame,
    df_gabungan: pd.DataFrame,
    hari_aktual: int,
    target_hari: int,
) -> None:
    """Menampilkan pola pembelian dan pilihan jadwal belanja gabungan."""
    st.subheader("Bagaimana mengatur jadwal belanja agar lebih efisien?")
    teks_bantuan("Lihat kategori yang paling sering dibeli dan simulasi penggabungan jadwal belanja bahan non-harian.")

    if df_kat.empty:
        kotak_insight("Belum ada transaksi pembelian pada periode yang dipilih.", "info")
        return

    kat_utama = ", ".join(
        df_kat[df_kat["kelompok_utama"] == "Termasuk 80% Belanja Terbanyak"]["category"].tolist()
    )
    kotak_insight(
        f"Sekitar 80% transaksi pembelian berasal dari kategori: {kat_utama}. "
        f"Untuk bahan non-harian, tercatat {hari_aktual} hari belanja dalam 30 hari terakhir. "
        f"Target pengurangannya adalah maksimal {target_hari} hari.",
        "info",
    )

    # --- Kartu grafik ---
    with st.container(border=True, key="kartu-belanja-grafik"):
        st.markdown("#### Kategori yang paling sering dibeli")
        st.caption("Persentase = porsi dari seluruh transaksi pembelian.")
        kat_plot = df_kat.sort_values("jumlah_belanja", ascending=True)
        fig3 = px.bar(
            kat_plot,
            x="jumlah_belanja",
            y="category",
            color="kelompok_utama",
            orientation="h",
            text="porsi_pct",
            category_orders={"kelompok_utama": ["Termasuk 80% Belanja Terbanyak", "Lainnya"]},
            labels={
                "jumlah_belanja": "Jumlah transaksi pembelian",
                "category": "",
                "kelompok_utama": "",
            },
            color_discrete_map={
                "Termasuk 80% Belanja Terbanyak": WARNA_AMAN,
                "Lainnya": WARNA_NETRAL,
            },
        )
        fig3.update_traces(texttemplate="%{text}%", textposition="outside", cliponaxis=False)
        fig3.update_layout(
            height=340,
            margin=dict(l=10, r=45, t=10, b=20),
            legend=dict(
                orientation="v",
                yanchor="top",
                y=1,
                xanchor="left",
                x=1.02,
                title_text="",
            ),
        )
        # kunci urutan batang: terbanyak di atas (agar tidak ikut urutan legenda)
        fig3.update_yaxes(categoryorder="array", categoryarray=kat_plot["category"].tolist())
        tampilkan_grafik(fig3)

    # --- Kartu tabel: jadwal belanja gabungan ---
    if not df_jadwal.empty:
        with st.container(border=True, key="kartu-belanja-jadwal"):
            st.markdown("#### Pilihan jadwal belanja gabungan")
            st.caption("Simulasi jadwal untuk bahan yang tidak harus dibeli setiap hari.")
            st.dataframe(df_jadwal, width="stretch", hide_index=True)

    # --- Daftar bahan yang bisa dibeli sekaligus (kartu lipat) ---
    if not df_gabungan.empty:
        with st.expander("Lihat bahan yang bisa dibeli sekaligus", expanded=False):
            tampil_gab = df_gabungan.rename(
                columns={
                    "category": "Kategori",
                    "jumlah_item": "Jumlah bahan",
                    "daftar_bahan": "Daftar bahan",
                }
            )
            st.dataframe(tampil_gab, width="stretch", hide_index=True)

# ==============================================================================
# 12. SIDEBAR & ALUR UTAMA APLIKASI
# ==============================================================================
def render_sidebar_controls():
    """Menampilkan pengaturan data dan parameter analisis."""
    with st.sidebar:
        st.header("Pengaturan")

        st.markdown("**Sumber data**")
        uploaded_file = st.file_uploader(
            "Unggah transaksi (CSV / Excel)",
            type=["csv", "xlsx", "xls"],
            help="Gunakan ini sebagai cadangan jika database Supabase belum tersedia.",
        )
        uploaded_master = st.file_uploader(
            "Unggah master bahan",
            type=["csv", "xlsx", "xls"],
            help="Diperlukan jika file transaksi tidak memuat nama, kategori, dan satuan bahan.",
        )

        st.divider()
        st.markdown("**Pengaturan analisis**")

        opsi_periode = {
            "Semua data": None,
            "30 hari terakhir": 30,
            "14 hari terakhir": 14,
            "7 hari terakhir": 7,
        }
        label_periode = st.selectbox(
            "Periode analisis",
            options=list(opsi_periode.keys()),
            index=0,
            help="Mengatur periode untuk menghitung pemakaian, bahan rusak, dan pola belanja.",
        )
        pilihan_hari = opsi_periode[label_periode]

        hari_pengaman = st.slider(
            "Cadangan stok (hari)",
            min_value=1,
            max_value=5,
            value=STOK_PENGAMAN_DEFAULT,
            help=(
                "Jumlah hari cadangan yang digunakan saat batas minimum bahan "
                "belum diisi di database."
            ),
        )

        target_rusak_pct = st.slider(
            "Target pengurangan bahan rusak (%)",
            min_value=10,
            max_value=80,
            value=TARGET_TURUN_RUSAK_DEFAULT,
            step=5,
            help="Target pengurangan jumlah kejadian bahan rusak pada tab bahan rusak.",
        )

        st.divider()
        st.caption(
            "Pengaturan di sini memengaruhi tampilan analisis, "
            "bukan mengubah catatan transaksi di database."
        )

    return uploaded_file, uploaded_master, label_periode, pilihan_hari, hari_pengaman, target_rusak_pct


def load_application_data(uploaded_file, uploaded_master):
    """Memuat data dari upload atau Supabase sesuai sumber yang tersedia."""
    db_url = get_database_url()

    if uploaded_file is not None:
        try:
            data = load_data_from_upload(uploaded_file, uploaded_master)
            return (*data, f"File unggahan: {uploaded_file.name}")
        except Exception as e:
            st.error(f"File tidak bisa dibaca: {e}")
            st.stop()

    if db_url:
        try:
            data = load_data_from_supabase(db_url)
            return (*data, "Database Supabase")
        except Exception as e:
            st.warning(
                "Database Supabase belum bisa dihubungi. "
                "Periksa pengaturan koneksi atau unggah file transaksi melalui panel Pengaturan."
            )
            with st.expander("Lihat detail teknis"):
                st.code(str(e))
            st.stop()

    st.info(
        "Belum ada sumber data. Hubungkan Supabase melalui DATABASE_URL "
        "atau unggah file transaksi pada panel Pengaturan."
    )
    st.stop()


def main() -> None:
    # Parameter ?mode=ds menyembunyikan seluruh blok ringkasan FS.
    try:
        mode_url = st.query_params.get("mode", "")
    except Exception:
        mode_url = ""
    tampilkan_fs = TAMPILKAN_RINGKASAN_FS and (str(mode_url).lower() != "ds")

    (
        uploaded_file,
        uploaded_master,
        label_periode,
        pilihan_hari,
        hari_pengaman,
        target_rusak_pct,
    ) = render_sidebar_controls()

    col_title, col_refresh = st.columns([4, 1])
    with col_title:
        st.title("Dashboard Pemantau Bisnis - Kedai Bang Jun")
        teks_bantuan("Pantau persediaan bahan, catatan bahan rusak, dan jadwal belanja dalam satu tempat.", "page-description")
    with col_refresh:
        st.write("")
        if st.button("Muat ulang data", width="stretch"):
            st.cache_data.clear()
            st.rerun()

    df_bahan, df_trx_penuh, df_stok_view, sumber_aktif = load_application_data(
        uploaded_file,
        uploaded_master,
    )

    if df_trx_penuh.empty:
        st.warning("Belum ada transaksi stok yang tercatat.")
        st.stop()

    df_trx_analisis = filter_transaksi_periode(df_trx_penuh, pilihan_hari)
    st.caption(
        f"Sumber data: **{sumber_aktif}** · "
        f"Periode analisis: **{label_periode}**"
    )

    # Semua angka utama dihitung menggunakan fungsi perhitungan yang sudah ada.
    df_stok = hitung_ringkasan_stok(
        df_bahan,
        df_trx_penuh,
        df_trx_analisis,
        df_stok_view,
        hari_pengaman=hari_pengaman,
    )
    df_rusak = hitung_analisis_rusak(df_trx_analisis, df_bahan)
    (
        df_kat,
        df_jadwal,
        df_gabungan,
        hari_aktual,
        target_hari,
    ) = hitung_pola_belanja(df_trx_analisis, df_bahan)

    total_rusak = int(df_rusak["kali_rusak"].sum()) if not df_rusak.empty else 0
    jml_segera = int((df_stok["status"] == "Segera Beli").sum())
    jml_menipis = int((df_stok["status"] == "Menipis").sum())

    if tampilkan_fs:
        render_ringkasan_operasional_fs(df_stok, df_trx_penuh)
        st.divider()

    tab_stok, tab_rusak, tab_belanja = st.tabs(
        [
            "Stok & daftar belanja",
            "Bahan rusak",
            "Pola belanja",
        ]
    )

    with tab_stok:
        render_tab_stok(
            df_stok,
            hari_pengaman,
            jml_segera,
            jml_menipis,
        )

    with tab_rusak:
        render_tab_rusak(
            df_rusak,
            total_rusak,
            target_rusak_pct,
        )

    with tab_belanja:
        render_tab_belanja(
            df_kat,
            df_jadwal,
            df_gabungan,
            hari_aktual,
            target_hari,
        )


if __name__ == "__main__":
    main()
