import pandas as pd
import numpy as np

print("⚙️ Memulai Ekstraksi Excel Mentah...")

def ekstrak_ke_format_manual(filepath, nama_sheet, sumber_tipe, bulan_teks, tahun_angka):
    try:
        df_raw = pd.read_excel(
            filepath,
            sheet_name=nama_sheet,
            skiprows=8,
            header=None
        )

        data_bersih = []

        # ==========================================================
        # DAFTAR KATEGORI PATEN
        # ==========================================================
        if sumber_tipe.lower() == 'pkd':
            kategori_paten = [
                "analgesik, antipiretik, anti inflamasi non steroid, antipirai",
                "anastetik",
                "antialergi dan obat untuk anafilaksis",
                "antiepilepsi – antikonvulsi",
                "antiinfeksi (antibakteri, antifungi, antiprotozoa, antivirus, dll)",
                "obat yang mempengaruhi darah (antianemia)",
                "antiseptik dan disinfektan",
                "diuretik dan obat untuk hipertrofi prostat",
                "hormon, obat endokrin lain dan kontrasepsi antidiabetes",
                "kortikosteroid",
                "obat kardiovaskuler",
                "obat topikal untuk kulit",
                "larutan elektrolit, nutrisi, dan lain-lain",
                "obat untuk mata",
                "obat untuk saluran cerna",
                "obat untuk saluran napas",
                "obat yang mempengaruhi sistem imun",
                "obat untuk telinga, hidung, dan tenggorokan",
                "vitamin dan mineral",
                "obat bukan formularium nasional (fornas)",
                "obat golongan narkotika dan psikotropika",
                "obat dan bahan gigi",
                "bahan medis habis pakai / bmhp pelayanan kesehatan dasar",
                "reagen dan alat tes cepat",
                "obat/bmhp/reagen diluar data diatas"
            ]

            idx_satuan = 6
            idx_awal = 7
            idx_terima = 11
            idx_sedia = 12
            idx_keluar = 16
            idx_sisa = 17
            idx_opt = 18
            idx_minta = 19
            idx_ket = 20

        else:
            kategori_paten = [
                "obat program tuberkulosis / tbc",
                "non- obat program tuberkulosis / tbc",
                "obat program malaria",
                "obat program diare",
                "obat program kecacingan (filariasis)/antelmentik",
                "obat program kusta",
                "obat program gizi",
                "obat program kesehatan ibu dan anak",
                "obat program ims",
                "non- obat program ims/hiv",
                "obat program kesehatan jiwa/keswa",
                "vaksin dasar",
                "bahan medis habis pakai / bmhp ptm (penyakit tidak menular)",
                "reagen dan alat tes cepat",
                "obat/bmhp/reagen diluar data diatas"
            ]

            idx_satuan = 6
            idx_awal = 7
            idx_terima = 11
            idx_sedia = 12
            idx_keluar = 16
            idx_sisa = 19
            idx_opt = 20
            idx_minta = 21
            idx_ket = 22

        def normalisasi_teks(x):
            if pd.isna(x):
                return ""
            return str(x).lower().strip()

        def get_num(row, idx):
            try:
                val = row.iloc[idx]
                val = pd.to_numeric(val, errors='coerce')
                return 0 if pd.isna(val) else val
            except:
                return 0

        def get_str(row, idx):
            try:
                val = row.iloc[idx]
                return "" if pd.isna(val) else str(val).strip()
            except:
                return ""

        kategori_saat_ini = ""

        for i in range(len(df_raw)):
            row = df_raw.iloc[i]

            val_no = normalisasi_teks(row.iloc[0])
            val_nama_asli = "" if pd.isna(row.iloc[1]) else str(row.iloc[1]).strip()
            val_nama = normalisasi_teks(row.iloc[1])

            # ======================================================
            # 1. Tangkap baris kategori
            # ======================================================
            if (val_no == "" or val_no == "nan") and val_nama != "":
                teks_excel = val_nama

                for paten in kategori_paten:
                    paten_norm = paten.lower().strip()

                    kunci_paten = paten_norm[:15].strip()
                    kunci_excel = teks_excel[:15].strip()

                    if kunci_paten in teks_excel or kunci_excel in paten_norm:
                        kategori_saat_ini = paten_norm
                        break

                continue

            # ======================================================
            # 2. Ambil baris item obat/BMHP
            # ======================================================
            no_is_number = val_no.replace('.', '', 1).isdigit()
            nama_valid = val_nama != "" and val_nama != "nan" and not val_nama.isdigit()

            if no_is_number and nama_valid:
                baris_baru = {
                    'tahun': int(tahun_angka),
                    'bulan': str(bulan_teks).lower().strip(),
                    'sumber': str(sumber_tipe).lower().strip(),
                    'kategori': kategori_saat_ini,
                    'nama_item': val_nama_asli.lower().strip(),
                    'satuan': get_str(row, idx_satuan).lower().strip(),
                    'stok_awal': get_num(row, idx_awal),
                    'penerimaan': get_num(row, idx_terima),
                    'persediaan': get_num(row, idx_sedia),
                    'total_pengeluaran': get_num(row, idx_keluar),
                    'sisa_stok': get_num(row, idx_sisa),
                    'stok_optimum': get_num(row, idx_opt),
                    'permintaan': get_num(row, idx_minta),
                    'ket': get_str(row, idx_ket).lower().strip()
                }

                data_bersih.append(baris_baru)

        df_hasil = pd.DataFrame(data_bersih)

        kolom_final = [
            'tahun', 'bulan', 'sumber', 'kategori', 'nama_item', 'satuan',
            'stok_awal', 'penerimaan', 'persediaan', 'total_pengeluaran',
            'sisa_stok', 'stok_optimum', 'permintaan', 'ket'
        ]

        df_hasil = df_hasil[kolom_final]

        return df_hasil

    except Exception as e:
        print(f"❌ ERROR saat ekstraksi sheet {nama_sheet}: {e}")
        return pd.DataFrame()