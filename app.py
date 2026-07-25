import io
import time

import joblib
import numpy as np
import pandas as pd
import streamlit as st

from data_parser import ekstrak_ke_format_manual
from database import inisialisasi_database, simpan_hasil_ke_database
from sidebar import sidebar

# ==========================================
# SETUP HALAMAN
# ==========================================
st.set_page_config(
    page_title="Prediksi LPLPO",
    page_icon="💊",
    layout="wide",
)
sidebar()

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700;800&display=swap');

    :root {
        --kmk-teal: #0F7A73;
        --kmk-teal-dark: #0A4F4B;
        --kmk-teal-light: #E3F4F2;
        --kmk-lime: #C7D92E;
        --kmk-lime-dark: #8FA30E;
        --kmk-danger: #D64545;
        --kmk-danger-bg: #FDECEC;
        --kmk-success-bg: #E9F8F0;
        --kmk-text: #1B1F1E;
        --kmk-text-muted: #63706D;
        --kmk-radius: 14px;
        --kmk-shadow: 0 4px 18px rgba(10, 79, 75, 0.08);
    }

    html, body, [class*="css"] { font-family: 'Poppins', sans-serif; color: var(--kmk-text); }
    .main { background-color: #F4F5F6; }

    /* ===== Header banner gaya Kemenkes ===== */
    .kmk-header {
        background: linear-gradient(115deg, var(--kmk-teal-dark) 0%, var(--kmk-teal) 55%, #159C93 100%);
        border-radius: var(--kmk-radius);
        padding: 26px 32px;
        margin-bottom: 22px;
        box-shadow: var(--kmk-shadow);
        position: relative;
        overflow: hidden;
    }
    .kmk-header::after {
        content: "";
        position: absolute;
        right: -60px;
        top: -60px;
        width: 200px;
        height: 200px;
        border-radius: 50%;
        background: rgba(199, 217, 46, 0.14);
    }
    .kmk-header .kmk-eyebrow {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        background: var(--kmk-lime);
        color: var(--kmk-teal-dark);
        font-size: 11.5px;
        font-weight: 800;
        letter-spacing: 0.06em;
        text-transform: uppercase;
        padding: 5px 12px;
        border-radius: 999px;
        margin-bottom: 12px;
    }
    .kmk-header h1 {
        font-family: 'Poppins', sans-serif;
        color: #FFFFFF;
        font-size: 28px;
        font-weight: 800;
        margin: 0 0 6px 0;
        line-height: 1.25;
        position: relative;
        z-index: 1;
    }
    .kmk-header p {
        color: rgba(255,255,255,0.88);
        font-size: 14px;
        margin: 0;
        max-width: 640px;
        line-height: 1.55;
        position: relative;
        z-index: 1;
    }

    /* ===== Section card wrapper ===== */
    .kmk-section-title {
        font-family: 'Poppins', sans-serif;
        font-weight: 700;
        font-size: 17px;
        color: var(--kmk-teal-dark);
        display: flex;
        align-items: center;
        gap: 8px;
        margin-bottom: 2px;
    }
    .kmk-section-sub {
        color: var(--kmk-text-muted);
        font-size: 13px;
        margin-bottom: 14px;
    }

    /* ===== Metrics ===== */
    div[data-testid="stMetric"] {
        background: #FFFFFF;
        border: 1px solid #E1EEE7;
        border-left: 4px solid var(--kmk-teal);
        border-radius: 12px;
        padding: 14px 16px 10px 16px;
        box-shadow: var(--kmk-shadow);
    }
    div[data-testid="stMetricValue"] { font-size: 26px; font-weight: 800; color: var(--kmk-text); }
    div[data-testid="stMetricLabel"] { font-size: 12.5px; font-weight: 600; color: var(--kmk-text-muted); }

    /* ===== Buttons ===== */
    .stButton>button {
        width: 100%;
        border-radius: 10px;
        height: 46px;
        font-weight: 700;
        border: none;
        background: linear-gradient(120deg, var(--kmk-teal) 0%, var(--kmk-teal-dark) 100%);
        color: #FFFFFF;
        box-shadow: 0 4px 12px rgba(10, 79, 75, 0.28);
        transition: transform 0.12s ease-in-out, box-shadow 0.12s ease-in-out;
    }
    .stButton>button:hover {
        transform: translateY(-1px);
        box-shadow: 0 6px 16px rgba(10, 79, 75, 0.38);
        color: #FFFFFF;
    }
    div[data-testid="stDownloadButton"] button {
        background: #FFFFFF;
        color: var(--kmk-teal-dark);
        border: 1.5px solid var(--kmk-teal);
        box-shadow: none;
    }
    div[data-testid="stDownloadButton"] button:hover {
        background: var(--kmk-teal-light);
    }

    /* ===== File uploader ===== */
    div[data-testid="stFileUploaderDropzone"] {
        background: var(--kmk-teal-light);
        border: 1.5px dashed var(--kmk-teal);
        border-radius: 12px;
    }

    /* ===== Tabs ===== */
    button[data-testid="stTab"] { font-weight: 600; }
    div[data-testid="stTabs"] button[aria-selected="true"] {
        color: var(--kmk-teal-dark);
        border-bottom-color: var(--kmk-teal) !important;
    }

    /* ===== Alerts ===== */
    div[data-testid="stAlertContentInfo"] { color: var(--kmk-text); }
    div[data-baseweb="notification"] { border-radius: 12px; }

    hr { border-color: #DCEBE3 !important; }
    </style>
    """,
    unsafe_allow_html=True,
)

inisialisasi_database()

st.markdown(
    """
    <div class="kmk-header">
        <div class="kmk-eyebrow">LPLPO AI</div>
        <h1>💊 Sistem Cerdas Prediksi Pengadaan Obat LPLPO</h1>
        <p>Aplikasi Data Mining untuk menganalisis pola pemakaian dan memprediksi kebutuhan stok obat Puskesmas</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# ==========================================
# FUNGSI BANTUAN
# ==========================================
bulan_map = {
    "januari": 1,
    "februari": 2,
    "maret": 3,
    "april": 4,
    "mei": 5,
    "juni": 6,
    "juli": 7,
    "agustus": 8,
    "september": 9,
    "oktober": 10,
    "november": 11,
    "desember": 12,
}

bulan_urutan = list(bulan_map.keys())


def bulan_berikutnya(bulan_teks, tahun):
    bulan_num = bulan_map[bulan_teks.lower()]
    if bulan_num == 12:
        return "januari", tahun + 1
    return bulan_urutan[bulan_num], tahun


def pastikan_numerik(df, kolom):
    for col in kolom:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)
    return df


def normalisasi_teks(df, kolom):
    for col in kolom:
        if col in df.columns:
            df[col] = df[col].astype(str).str.lower().str.strip()
    return df


# ==========================================
# LOAD MODEL
# ==========================================
@st.cache_resource
def muat_sistem_ai():
    preprocessor = joblib.load("preprocessor_lplpo.pkl")
    kmeans_bundle = joblib.load("kmeans_lplpo.pkl")
    rf_model = joblib.load("rf_klasifikasi_status_permintaan.pkl")
    xgb_model = joblib.load("xgb_regresi_jumlah_permintaan.pkl")
    return preprocessor, kmeans_bundle, rf_model, xgb_model


try:
    preprocessor, kmeans_bundle, rf_clf, xgb_reg = muat_sistem_ai()
    kmeans_model = kmeans_bundle["model"]
    cluster_mapping = kmeans_bundle["cluster_mapping"]
    label_mapping = kmeans_bundle["label_mapping"]
    num_cols_for_cluster = kmeans_bundle["num_cols_for_cluster"]
    model_siap = True
except Exception as e:
    st.error(
        "⚠️ Gagal memuat sistem AI. Pastikan file `.pkl` berikut ada di folder aplikasi:\n\n"
        "- `preprocessor_lplpo.pkl`\n"
        "- `kmeans_lplpo.pkl`\n"
        "- `rf_klasifikasi_status_permintaan.pkl`\n"
        "- `xgb_regresi_jumlah_permintaan.pkl`\n\n"
        f"Detail error: {e}"
    )
    model_siap = False


if model_siap:
    st.markdown(
        """
        <div class="kmk-section-title">📤 Upload Data LPLPO</div>
        <div class="kmk-section-sub">Pilih periode data, unggah file Excel LPLPO, lalu jalankan proses prediksi.</div>
        """,
        unsafe_allow_html=True,
    )

    col1, col2, col3 = st.columns([1, 1, 2])

    with col1:
        bulan_input = st.selectbox("Bulan Data LPLPO", bulan_urutan, index=11)

    with col2:
        tahun_input = st.number_input(
            "Tahun Data LPLPO",
            min_value=2020,
            max_value=2035,
            value=2025,
            step=1,
        )

    bulan_prediksi, tahun_prediksi = bulan_berikutnya(bulan_input, tahun_input)

    with col3:
        st.info(
            f"Data yang diupload dianggap sebagai data **{bulan_input.capitalize()} {tahun_input}**.\n\n"
            f"Sistem akan membuat rekomendasi untuk **{bulan_prediksi.capitalize()} {tahun_prediksi}**."
        )

    file_lplpo = st.file_uploader("Upload File LPLPO (.xlsx)", type=["xlsx"])

    if file_lplpo is not None:
        with st.spinner("Menyaring data Excel LPLPO mentah..."):
            try:
                excel_bytes = file_lplpo.getvalue()

                df_pkd = ekstrak_ke_format_manual(
                    filepath=io.BytesIO(excel_bytes),
                    nama_sheet="PKD",
                    sumber_tipe="pkd",
                    bulan_teks=bulan_input,
                    tahun_angka=tahun_input,
                )

                df_program = ekstrak_ke_format_manual(
                    filepath=io.BytesIO(excel_bytes),
                    nama_sheet="PROGRAM",
                    sumber_tipe="program",
                    bulan_teks=bulan_input,
                    tahun_angka=tahun_input,
                )

                df_mentah_rapi = pd.concat([df_pkd, df_program], ignore_index=True)

                if df_mentah_rapi.empty:
                    st.error("Data hasil ekstraksi kosong. Periksa format file Excel dan nama sheet PKD/PROGRAM.")
                    ekstrak_sukses = False
                else:
                    ekstrak_sukses = True

            except Exception as e:
                st.error(f"Gagal membaca Excel. Pastikan sheet bernama `PKD` dan `PROGRAM`. Error: {e}")
                ekstrak_sukses = False

        if ekstrak_sukses:
            tab_petunjuk, tab_data_mentah = st.tabs(["💡 Alur Sistem", "📄 Data yang Diekstrak"])

            with tab_petunjuk:
                st.success(f"Data berhasil diekstrak. Terdeteksi **{len(df_mentah_rapi)}** baris item obat/BMHP.")
                st.info(
                    """
                    **Alur Data Mining Sistem:**

                    1. Sistem membaca Excel LPLPO mentah dan mengubahnya menjadi tabel standar.
                    2. K-Means mengelompokkan item menjadi slow moving, medium moving, dan fast moving.
                    3. Random Forest memprediksi status perlu atau tidak perlu permintaan.
                    4. XGBoost memprediksi jumlah permintaan untuk item yang perlu diminta.
                    5. Data hasil ekstraksi dan hasil prediksi disimpan ke SQLite.
                    """
                )

            with tab_data_mentah:
                st.dataframe(df_mentah_rapi, use_container_width=True)

            st.markdown(
                '<div class="kmk-section-title">🤖 Eksekusi Analisis Pola Pemakaian</div>'
                '<div class="kmk-section-sub">Jalankan mesin AI untuk mengenali pola pemakaian dan menghasilkan rekomendasi pengadaan.</div>',
                unsafe_allow_html=True,
            )
            tombol_analisis = st.button(
                f"🚀 Kenali Pola dan Buat Prediksi {bulan_prediksi.capitalize()} {tahun_prediksi}",
                type="primary",
            )

            if tombol_analisis:
                with st.spinner("Sistem sedang menggali pola pemakaian dan membuat prediksi..."):
                    time.sleep(1)

                    try:
                        # ==========================================
                        # 1. FEATURE ENGINEERING
                        # ==========================================
                        df_mesin = df_mentah_rapi.copy()
                        df_mesin = normalisasi_teks(df_mesin, ["sumber", "kategori", "nama_item", "satuan"])

                        numeric_cols = [
                            "stok_awal",
                            "penerimaan",
                            "persediaan",
                            "total_pengeluaran",
                            "sisa_stok",
                            "stok_optimum",
                        ]
                        df_mesin = pastikan_numerik(df_mesin, numeric_cols)

                        df_mesin["bulan"] = bulan_map[bulan_input.lower()]
                        df_mesin["pengeluaran_murni"] = df_mesin["stok_optimum"] / 2
                        df_mesin["jumlah_ed"] = df_mesin["total_pengeluaran"] - df_mesin["pengeluaran_murni"]
                        df_mesin["jumlah_ed"] = df_mesin["jumlah_ed"].clip(lower=0)

                        # Pendekatan lag untuk data upload satu bulan
                        df_mesin["sisa_stok_lag_1"] = df_mesin["stok_awal"]
                        df_mesin["pengeluaran_lag_1"] = 0.0
                        df_mesin["rata_pengeluaran_3bln"] = 0.0

                        # ==========================================
                        # 2. PREPROCESSOR
                        # ==========================================
                        cols_preprocessor = [
                            "bulan",
                            "stok_awal",
                            "penerimaan",
                            "persediaan",
                            "sisa_stok",
                            "pengeluaran_murni",
                            "jumlah_ed",
                            "sisa_stok_lag_1",
                            "pengeluaran_lag_1",
                            "rata_pengeluaran_3bln",
                            "sumber",
                            "kategori",
                            "satuan",
                        ]

                        X_raw_for_preprocessor = df_mesin[cols_preprocessor].copy()
                        X_processed = preprocessor.transform(X_raw_for_preprocessor)

                        if hasattr(X_processed, "toarray"):
                            X_processed = X_processed.toarray()

                        semua_fitur_rf = list(rf_clf.feature_names_in_)

                        if "cluster_kmeans" not in semua_fitur_rf:
                            raise ValueError(
                                "Kolom `cluster_kmeans` tidak ditemukan pada fitur Random Forest. "
                                "Pastikan model RF final dilatih dengan kolom `cluster_kmeans`."
                            )

                        nama_fitur_prep = [col for col in semua_fitur_rf if col != "cluster_kmeans"]

                        if X_processed.shape[1] != len(nama_fitur_prep):
                            raise ValueError(
                                f"Jumlah fitur preprocessor tidak cocok. "
                                f"Output preprocessor: {X_processed.shape[1]}, "
                                f"fitur RF tanpa cluster_kmeans: {len(nama_fitur_prep)}."
                            )

                        df_model_ready = pd.DataFrame(X_processed, columns=nama_fitur_prep)

                        # ==========================================
                        # 3. K-MEANS CLUSTERING
                        # ==========================================
                        for col in num_cols_for_cluster:
                            if col not in df_mesin.columns:
                                raise ValueError(f"Kolom untuk K-Means tidak ditemukan: {col}")

                        X_cluster_raw = df_mesin[num_cols_for_cluster].clip(lower=0)
                        X_cluster_log = np.log1p(X_cluster_raw)

                        cluster_raw = kmeans_model.predict(X_cluster_log)
                        cluster_final = pd.Series(cluster_raw).map(cluster_mapping)

                        if cluster_final.isna().any():
                            raise ValueError("Ada hasil cluster K-Means yang gagal dipetakan ke label final.")

                        cluster_final = cluster_final.astype(int)
                        df_model_ready["cluster_kmeans"] = cluster_final.values
                        df_model_ready = df_model_ready[semua_fitur_rf]

                        # ==========================================
                        # 4. RANDOM FOREST CLASSIFICATION
                        # ==========================================
                        status_prediksi = rf_clf.predict(df_model_ready)

                        if hasattr(rf_clf, "predict_proba"):
                            probabilitas_perlu = rf_clf.predict_proba(df_model_ready)[:, 1]
                        else:
                            probabilitas_perlu = np.zeros(len(df_model_ready))

                        # ==========================================
                        # 5. XGBOOST REGRESSION
                        # ==========================================
                        prediksi_jumlah = np.zeros(len(df_model_ready), dtype=int)
                        mask_perlu_pesan = status_prediksi == 1

                        if mask_perlu_pesan.sum() > 0:
                            X_regresi = df_model_ready.loc[mask_perlu_pesan].copy()
                            pred_log = xgb_reg.predict(X_regresi)
                            pred_jumlah = np.expm1(pred_log)
                            pred_jumlah = np.clip(pred_jumlah, 0, None)
                            pred_jumlah = np.round(pred_jumlah).astype(int)
                            prediksi_jumlah[mask_perlu_pesan] = pred_jumlah

                        # ==========================================
                        # 6. SUSUN HASIL
                        # ==========================================
                        kolom_identitas = ["kategori", "nama_item", "satuan", "stok_awal", "sisa_stok"]
                        df_hasil = df_mentah_rapi[kolom_identitas].copy()

                        df_hasil["cluster_kmeans"] = cluster_final.values
                        df_hasil["label_cluster"] = df_hasil["cluster_kmeans"].map(label_mapping)
                        df_hasil["Status_Permintaan_Angka"] = status_prediksi
                        df_hasil["Probabilitas_Perlu"] = probabilitas_perlu
                        df_hasil["Jumlah_Wajib_Dipesan"] = prediksi_jumlah

                        df_hasil["Status_Permintaan"] = df_hasil["Status_Permintaan_Angka"].map(
                            {1: "🔴 PERLU PERMINTAAN", 0: "🟢 TIDAK PERLU"}
                        )

                        df_hasil["Klaster_Pemakaian"] = df_hasil["label_cluster"].map(
                            {
                                "slow_moving": "Pemakaian Rendah",
                                "medium_moving": "Pemakaian Sedang",
                                "fast_moving": "Pemakaian Tinggi",
                            }
                        )

                        df_hasil["Probabilitas_Perlu"] = (df_hasil["Probabilitas_Perlu"] * 100).round(2)

                        # Simpan versi lengkap ke database sebelum kolom tampilan dirapikan
                        df_hasil_database = df_hasil.copy()
                        id_upload_tersimpan = simpan_hasil_ke_database(
                            df_lplpo=df_mentah_rapi,
                            df_hasil=df_hasil_database,
                            nama_file=file_lplpo.name,
                            bulan_data=bulan_input,
                            tahun_data=tahun_input,
                            bulan_prediksi=bulan_prediksi,
                            tahun_prediksi=tahun_prediksi,
                        )

                        kolom_rapi = [
                            "nama_item",
                            "Status_Permintaan",
                            "Jumlah_Wajib_Dipesan",
                            "Klaster_Pemakaian",
                            "Probabilitas_Perlu",
                            "kategori",
                            "satuan",
                            "stok_awal",
                            "sisa_stok",
                        ]
                        df_hasil = df_hasil[kolom_rapi]

                        # ==========================================
                        # 7. DASHBOARD HASIL
                        # ==========================================
                        st.markdown(
                            f'<div class="kmk-section-title">📊 Ringkasan Prediksi {bulan_prediksi.capitalize()} {tahun_prediksi}</div>'
                            '<div class="kmk-section-sub">Hasil evaluasi seluruh item obat dan BMHP berdasarkan model AI.</div>',
                            unsafe_allow_html=True,
                        )

                        total_item = len(df_hasil)
                        jumlah_kritis = int((status_prediksi == 1).sum())
                        jumlah_aman = total_item - jumlah_kritis
                        total_rekomendasi = int(df_hasil["Jumlah_Wajib_Dipesan"].sum())

                        m1, m2, m3, m4 = st.columns(4)
                        m1.metric("Total Item Dievaluasi", f"{total_item} Item")
                        m2.metric("🟢 Tidak Perlu", f"{jumlah_aman} Item")
                        m3.metric("🔴 Perlu Permintaan", f"{jumlah_kritis} Item")
                        m4.metric("Total Rekomendasi Unit", f"{total_rekomendasi:,}".replace(",", "."))

                        st.divider()
                        col_judul, col_download = st.columns([3, 1])

                        with col_judul:
                            st.markdown(
                                '<div class="kmk-section-title">🎯 Detail Tabel Rekomendasi AI</div>'
                                '<div class="kmk-section-sub">Klik nama kolom untuk mengurutkan, atau unduh hasil lengkap dalam format Excel.</div>',
                                unsafe_allow_html=True,
                            )

                        with col_download:
                            buffer = io.BytesIO()
                            with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
                                df_hasil.to_excel(writer, index=False, sheet_name="Prediksi_Pesanan")

                            st.download_button(
                                label="📥 Download Hasil Excel",
                                data=buffer.getvalue(),
                                file_name=f"Prediksi_{bulan_prediksi.capitalize()}_{tahun_prediksi}_LPLPO.xlsx",
                                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                            )

                        def warnai_baris_tabel(row):
                            if str(row["Status_Permintaan"]).startswith("🔴"):
                                return ["background-color: #FDECEC"] * len(row)
                            return ["background-color: #E9F8F0"] * len(row)

                        st.dataframe(df_hasil.style.apply(warnai_baris_tabel, axis=1), use_container_width=True, height=550)

                        st.success(
                            f"🎯 Data berhasil dianalisis dan tersimpan ke database SQLite dengan ID upload {id_upload_tersimpan}."
                        )
                        st.caption("Buka halaman History di sidebar Streamlit untuk melihat riwayat data yang sudah disimpan.")

                    except Exception as e:
                        st.error(f"Terjadi error saat proses prediksi: {e}")
                        st.exception(e)