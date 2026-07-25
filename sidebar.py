import streamlit as st


def sidebar():
    # ==========================================
    # TEMA VISUAL — GAYA WEBSITE KEMENKES (TOSKA)
    # ==========================================
    st.markdown("""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700;800&display=swap');

        :root {
            --kmk-teal: #0F7A73;
            --kmk-teal-dark: #0A4F4B;
            --kmk-teal-light: #E3F4F2;
            --kmk-lime: #C7D92E;
            --kmk-lime-dark: #9DAE1F;
            --kmk-text: #1B1F1E;
            --kmk-text-muted: #63706D;
        }

        html, body, [class*="css"] { font-family: 'Poppins', sans-serif; }

        /* Sembunyikan navigasi default Streamlit yang tulisan app / History */
        div[data-testid="stSidebarNav"] { display: none; }

        section[data-testid="stSidebar"] {
            background: #FFFFFF;
            border-right: 1px solid #E3EAE9;
        }
        section[data-testid="stSidebar"] > div { padding-top: 0.5rem; }

        .sb-brand {
            display: flex;
            align-items: center;
            gap: 12px;
            padding: 18px 14px;
            border-radius: 12px;
            background: linear-gradient(120deg, var(--kmk-teal-dark) 0%, var(--kmk-teal) 100%);
            margin-bottom: 18px;
            box-shadow: 0 4px 14px rgba(10, 79, 75, 0.25);
        }
        .sb-brand-badge {
            width: 42px;
            height: 42px;
            min-width: 42px;
            border-radius: 10px;
            background: rgba(255,255,255,0.16);
            border: 1px solid rgba(255,255,255,0.35);
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 21px;
        }
        .sb-brand-text .sb-title {
            font-family: 'Poppins', sans-serif;
            font-size: 17px;
            font-weight: 800;
            color: #FFFFFF;
            line-height: 1.15;
        }
        .sb-brand-text .sb-title span { color: var(--kmk-lime); }
        .sb-caption {
            font-size: 12.5px;
            color: var(--kmk-text-muted);
            margin: 0 2px 20px 2px;
            line-height: 1.5;
        }

        .sb-section-label {
            font-size: 11px;
            font-weight: 700;
            letter-spacing: 0.08em;
            text-transform: uppercase;
            color: var(--kmk-text-muted);
            margin: 4px 2px 8px 2px;
        }

        section[data-testid="stSidebar"] a[data-testid="stPageLink-NavLink"],
        section[data-testid="stSidebar"] div[data-testid="stPageLink"] a {
            background: #FFFFFF;
            border: 1px solid #E3EAE9;
            border-radius: 999px;
            padding: 9px 14px !important;
            margin-bottom: 8px;
            font-weight: 700;
            color: var(--kmk-text) !important;
            transition: all 0.15s ease-in-out;
        }
        section[data-testid="stSidebar"] a[data-testid="stPageLink-NavLink"]:hover,
        section[data-testid="stSidebar"] div[data-testid="stPageLink"] a:hover {
            background: var(--kmk-teal-light);
            border-color: var(--kmk-teal);
            color: var(--kmk-teal-dark) !important;
        }

        .sb-flow-card {
            background: var(--kmk-teal-light);
            border: 1px solid #CFE8E5;
            border-radius: 12px;
            padding: 14px 16px;
            margin-top: 6px;
        }
        .sb-flow-card .sb-flow-title {
            font-weight: 700;
            font-size: 13px;
            color: var(--kmk-teal-dark);
            margin-bottom: 8px;
            display: flex;
            align-items: center;
            gap: 6px;
        }
        .sb-flow-step {
            display: flex;
            align-items: flex-start;
            gap: 8px;
            font-size: 12.5px;
            color: var(--kmk-text);
            margin-bottom: 7px;
            line-height: 1.4;
        }
        .sb-flow-step:last-child { margin-bottom: 0; }
        .sb-flow-num {
            background: var(--kmk-teal);
            color: white;
            width: 18px;
            height: 18px;
            min-width: 18px;
            border-radius: 50%;
            font-size: 10.5px;
            font-weight: 700;
            display: flex;
            align-items: center;
            justify-content: center;
            margin-top: 1px;
        }

        .sb-footer {
            font-size: 11px;
            color: var(--kmk-text-muted);
            margin-top: 26px;
            padding-top: 14px;
            border-top: 1px dashed #D7E4E2;
            display: flex;
            align-items: center;
            gap: 6px;
        }
        .sb-footer .dot {
            width: 7px;
            height: 7px;
            border-radius: 50%;
            background: var(--kmk-lime);
            box-shadow: 0 0 0 3px rgba(199, 217, 46, 0.25);
        }
        </style>
    """, unsafe_allow_html=True)

    with st.sidebar:
        st.markdown("""
            <div class="sb-brand">
                <div class="sb-brand-badge">💊</div>
                <div class="sb-brand-text">
                    <div class="sb-title">LPLP<span>O</span> AI</div>
                </div>
            </div>
        """, unsafe_allow_html=True)
        st.markdown(
            '<div class="sb-caption">Sistem Prediksi Permintaan Obat</div>',
            unsafe_allow_html=True
        )

        st.markdown('<div class="sb-section-label">Menu</div>', unsafe_allow_html=True)

        st.page_link(
            "app.py",
            label="Prediksi LPLPO",
            icon="📊"
        )

        st.page_link(
            "pages/1_History.py",
            label="Riwayat Prediksi",
            icon="🗂️"
        )

        st.markdown('<div class="sb-section-label" style="margin-top:22px;">Panduan</div>', unsafe_allow_html=True)

        st.markdown("""
            <div class="sb-flow-card">
                <div class="sb-flow-title">📋 Alur Sistem</div>
                <div class="sb-flow-step"><span class="sb-flow-num">1</span> Upload file LPLPO</div>
                <div class="sb-flow-step"><span class="sb-flow-num">2</span> Proses dan Analisis Data</div>
                <div class="sb-flow-step"><span class="sb-flow-num">3</span> Lihat dan Simpan Hasil Rekomendasi</div>
            </div>
        """, unsafe_allow_html=True)

        st.markdown(
            '<div class="sb-footer"><span class="dot"></span>SQLite Database aktif untuk menyimpan riwayat prediksi.</div>',
            unsafe_allow_html=True
        )