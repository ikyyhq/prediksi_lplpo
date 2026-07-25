import sqlite3
from datetime import datetime
from pathlib import Path

import pandas as pd

DB_PATH = "lplpo_prediksi.db"


def buka_koneksi_db():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def inisialisasi_database():
    conn = buka_koneksi_db()
    cur = conn.cursor()

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS upload_lplpo (
            id_upload INTEGER PRIMARY KEY AUTOINCREMENT,
            nama_file TEXT NOT NULL,
            bulan_data TEXT NOT NULL,
            tahun_data INTEGER NOT NULL,
            bulan_prediksi TEXT NOT NULL,
            tahun_prediksi INTEGER NOT NULL,
            jumlah_baris INTEGER NOT NULL,
            tanggal_upload TEXT NOT NULL
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS data_lplpo (
            id_lplpo INTEGER PRIMARY KEY AUTOINCREMENT,
            id_upload INTEGER NOT NULL,
            nomor_baris INTEGER NOT NULL,
            tahun INTEGER,
            bulan TEXT,
            sumber TEXT,
            kategori TEXT,
            nama_item TEXT,
            satuan TEXT,
            stok_awal REAL,
            penerimaan REAL,
            persediaan REAL,
            total_pengeluaran REAL,
            sisa_stok REAL,
            stok_optimum REAL,
            permintaan REAL,
            ket TEXT,
            FOREIGN KEY (id_upload) REFERENCES upload_lplpo(id_upload) ON DELETE CASCADE
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS hasil_prediksi (
            id_prediksi INTEGER PRIMARY KEY AUTOINCREMENT,
            id_lplpo INTEGER NOT NULL,
            cluster_kmeans INTEGER,
            label_cluster TEXT,
            klaster_pemakaian TEXT,
            status_permintaan_angka INTEGER,
            status_permintaan TEXT,
            probabilitas_perlu REAL,
            jumlah_wajib_dipesan INTEGER,
            tanggal_prediksi TEXT NOT NULL,
            FOREIGN KEY (id_lplpo) REFERENCES data_lplpo(id_lplpo) ON DELETE CASCADE
        )
        """
    )

    conn.commit()
    conn.close()


def _teks(row, kolom, default=""):
    if kolom not in row.index or pd.isna(row[kolom]):
        return default
    return str(row[kolom])


def _float(row, kolom, default=0.0):
    if kolom not in row.index or pd.isna(row[kolom]):
        return default
    try:
        return float(row[kolom])
    except Exception:
        return default


def _int(row, kolom, default=0):
    if kolom not in row.index or pd.isna(row[kolom]):
        return default
    try:
        return int(float(row[kolom]))
    except Exception:
        return default


def simpan_hasil_ke_database(
    df_lplpo: pd.DataFrame,
    df_hasil: pd.DataFrame,
    nama_file: str,
    bulan_data: str,
    tahun_data: int,
    bulan_prediksi: str,
    tahun_prediksi: int,
) -> int:
    """Simpan satu proses upload beserta data LPLPO dan hasil prediksinya."""
    if len(df_lplpo) != len(df_hasil):
        raise ValueError("Jumlah baris data LPLPO dan hasil prediksi tidak sama.")

    conn = buka_koneksi_db()
    cur = conn.cursor()
    waktu = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    try:
        cur.execute(
            """
            INSERT INTO upload_lplpo (
                nama_file, bulan_data, tahun_data, bulan_prediksi, tahun_prediksi,
                jumlah_baris, tanggal_upload
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                nama_file,
                bulan_data,
                int(tahun_data),
                bulan_prediksi,
                int(tahun_prediksi),
                int(len(df_lplpo)),
                waktu,
            ),
        )
        id_upload = cur.lastrowid

        id_lplpo_list = []
        for nomor_baris, (_, row) in enumerate(df_lplpo.iterrows(), start=1):
            cur.execute(
                """
                INSERT INTO data_lplpo (
                    id_upload, nomor_baris, tahun, bulan, sumber, kategori, nama_item, satuan,
                    stok_awal, penerimaan, persediaan, total_pengeluaran, sisa_stok,
                    stok_optimum, permintaan, ket
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    id_upload,
                    nomor_baris,
                    _int(row, "tahun", tahun_data),
                    _teks(row, "bulan", bulan_data),
                    _teks(row, "sumber"),
                    _teks(row, "kategori"),
                    _teks(row, "nama_item"),
                    _teks(row, "satuan"),
                    _float(row, "stok_awal"),
                    _float(row, "penerimaan"),
                    _float(row, "persediaan"),
                    _float(row, "total_pengeluaran"),
                    _float(row, "sisa_stok"),
                    _float(row, "stok_optimum"),
                    _float(row, "permintaan"),
                    _teks(row, "ket"),
                ),
            )
            id_lplpo_list.append(cur.lastrowid)

        for id_lplpo, (_, row) in zip(id_lplpo_list, df_hasil.iterrows()):
            cur.execute(
                """
                INSERT INTO hasil_prediksi (
                    id_lplpo, cluster_kmeans, label_cluster, klaster_pemakaian,
                    status_permintaan_angka, status_permintaan, probabilitas_perlu,
                    jumlah_wajib_dipesan, tanggal_prediksi
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    id_lplpo,
                    _int(row, "cluster_kmeans"),
                    _teks(row, "label_cluster"),
                    _teks(row, "Klaster_Pemakaian"),
                    _int(row, "Status_Permintaan_Angka"),
                    _teks(row, "Status_Permintaan"),
                    _float(row, "Probabilitas_Perlu"),
                    _int(row, "Jumlah_Wajib_Dipesan"),
                    waktu,
                ),
            )

        conn.commit()
        return id_upload

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


def ambil_daftar_upload() -> pd.DataFrame:
    conn = buka_koneksi_db()
    query = """
        SELECT
            u.id_upload,
            u.nama_file,
            u.bulan_data,
            u.tahun_data,
            u.bulan_prediksi,
            u.tahun_prediksi,
            u.jumlah_baris,
            u.tanggal_upload,
            COUNT(d.id_lplpo) AS total_item,
            COALESCE(SUM(CASE WHEN h.status_permintaan_angka = 1 THEN 1 ELSE 0 END), 0) AS perlu_permintaan,
            COALESCE(SUM(CASE WHEN h.status_permintaan_angka = 0 THEN 1 ELSE 0 END), 0) AS tidak_perlu,
            COALESCE(SUM(h.jumlah_wajib_dipesan), 0) AS total_rekomendasi
        FROM upload_lplpo u
        LEFT JOIN data_lplpo d ON d.id_upload = u.id_upload
        LEFT JOIN hasil_prediksi h ON h.id_lplpo = d.id_lplpo
        GROUP BY u.id_upload
        ORDER BY u.id_upload DESC
    """
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df


def ambil_detail_hasil(id_upload: int) -> pd.DataFrame:
    conn = buka_koneksi_db()
    query = """
        SELECT
            d.nomor_baris,
            d.tahun,
            d.bulan,
            d.sumber,
            d.kategori,
            d.nama_item,
            d.satuan,
            d.stok_awal,
            d.penerimaan,
            d.persediaan,
            d.total_pengeluaran,
            d.sisa_stok,
            d.stok_optimum,
            d.permintaan,
            h.cluster_kmeans,
            h.label_cluster,
            h.klaster_pemakaian,
            h.status_permintaan_angka,
            h.status_permintaan,
            h.probabilitas_perlu,
            h.jumlah_wajib_dipesan,
            h.tanggal_prediksi
        FROM data_lplpo d
        LEFT JOIN hasil_prediksi h ON h.id_lplpo = d.id_lplpo
        WHERE d.id_upload = ?
        ORDER BY d.nomor_baris
    """
    df = pd.read_sql_query(query, conn, params=(int(id_upload),))
    conn.close()
    return df


def hapus_upload(id_upload: int):
    conn = buka_koneksi_db()
    cur = conn.cursor()
    cur.execute("DELETE FROM upload_lplpo WHERE id_upload = ?", (int(id_upload),))
    conn.commit()
    conn.close()
