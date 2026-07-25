import io

import pandas as pd
import streamlit as st

from database import ambil_daftar_upload, ambil_detail_hasil, hapus_upload, inisialisasi_database
from sidebar import sidebar

st.set_page_config(page_title="History Prediksi", page_icon="📚", layout="wide")
sidebar()

inisialisasi_database()

st.title("📚 History Prediksi LPLPO")
st.caption("Halaman ini menampilkan riwayat upload data LPLPO dan hasil prediksi yang tersimpan di database SQLite.")
st.divider()


df_upload = ambil_daftar_upload()

if df_upload.empty:
    st.info("Belum ada riwayat prediksi yang tersimpan. Silakan lakukan prediksi terlebih dahulu pada halaman utama.")
    st.stop()

st.subheader("Daftar Riwayat Upload")
st.dataframe(df_upload, use_container_width=True, height=260)

opsi_upload = df_upload["id_upload"].tolist()


def label_upload(id_upload):
    row = df_upload[df_upload["id_upload"] == id_upload].iloc[0]
    return (
        f"ID {row['id_upload']} - {str(row['bulan_data']).capitalize()} {row['tahun_data']} "
        f"→ Prediksi {str(row['bulan_prediksi']).capitalize()} {row['tahun_prediksi']} "
        f"({row['nama_file']})"
    )


id_terpilih = st.selectbox("Pilih riwayat untuk dilihat", opsi_upload, format_func=label_upload)

df_detail = ambil_detail_hasil(id_terpilih)

if df_detail.empty:
    st.warning("Detail hasil untuk riwayat ini belum tersedia.")
    st.stop()

row_upload = df_upload[df_upload["id_upload"] == id_terpilih].iloc[0]

st.subheader("Ringkasan Riwayat")
col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Item", int(row_upload["total_item"]))
col2.metric("Tidak Perlu", int(row_upload["tidak_perlu"]))
col3.metric("Perlu Permintaan", int(row_upload["perlu_permintaan"]))
col4.metric("Total Rekomendasi Unit", f"{int(row_upload['total_rekomendasi']):,}".replace(",", "."))

st.subheader("Detail Hasil Prediksi")

kolom_tampil = [
    "nama_item",
    "status_permintaan",
    "jumlah_wajib_dipesan",
    "klaster_pemakaian",
    "probabilitas_perlu",
    "kategori",
    "sumber",
    "satuan",
    "stok_awal",
    "sisa_stok",
    "permintaan",
]
kolom_tampil = [col for col in kolom_tampil if col in df_detail.columns]

def warnai_baris(row):
    if str(row.get("status_permintaan", "")).startswith("🔴"):
        return ["background-color: #FADBD8"] * len(row)
    return ["background-color: #EAFAF1"] * len(row)

st.dataframe(df_detail[kolom_tampil].style.apply(warnai_baris, axis=1), use_container_width=True, height=520)

buffer = io.BytesIO()
with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
    df_detail.to_excel(writer, index=False, sheet_name="History_Prediksi")

st.download_button(
    label="📥 Download Detail History Excel",
    data=buffer.getvalue(),
    file_name=f"History_Prediksi_ID_{id_terpilih}.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
)

with st.expander("Hapus riwayat ini"):
    st.warning("Aksi ini akan menghapus data upload, data LPLPO, dan hasil prediksi untuk riwayat yang dipilih.")
    if st.button("🗑️ Hapus Riwayat Terpilih", type="secondary"):
        hapus_upload(id_terpilih)
        st.success("Riwayat berhasil dihapus. Refresh halaman untuk memperbarui tampilan.")
