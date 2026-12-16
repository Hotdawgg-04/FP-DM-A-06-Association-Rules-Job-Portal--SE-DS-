# FP-DM-A-06 — Association Rule Mining Job Portal Indonesia (Fokus SE & Data Science)

**Judul Final Project:**  
*Penerapan Association Rule Mining Menggunakan Algoritma Apriori untuk Mengungkap Pola Kebutuhan Skill Bidang Software Engineering dan Data Science Melalui Web Scraping*

Folder ini adalah **versi bersih khusus Jalur SE & Data Science (`SE_DS`)** yang telah dirapikan dan dinomori ulang sesuai **Panduan Final Project Data Mining** untuk keperluan **pengumpulan luaran** dan **deployment ke Streamlit Community Cloud** (tanpa cabang `ALL_IT`, `Ekspansi IT`, `Global`, file rahasia `.env`, maupun backup JSON mentah).

---

## 1. Struktur Folder Proyek

```text
FP-DM-A-06-Association Rules Job Portal (SE-DS)/
├── .streamlit/
│   └── config.toml                                             # Tema Light Canvas + Dark Navy Sidebar
├── dashboard/                                                  # Aplikasi Streamlit (Main file: dashboard/app.py)
│   ├── app.py                                                  # Entrypoint utama, header, filter global, dan 5 tab
│   ├── loader.py                                               # Loader CSV/JSON SE_DS dengan @st.cache_data
│   ├── components/
│   │   ├── sidebar.py                                          # Sidebar global (Segmen ALL/SE/DS/NICHE & threshold)
│   │   └── styles.py                                           # Token desain Figma (Plus Jakarta Sans, JetBrains Mono, #2563EB)
│   └── tabs/
│       ├── tab1_overview.py                                    # Tab 1: Overview, KPI, Funnel & Kontribusi Portal (JSearch digabung)
│       ├── tab2_eda.py                                         # Tab 2: EDA interaktif + pratinjau lowongan ber-pagination
│       ├── tab3_modeling.py                                    # Tab 3: Sensitivitas min_support, Scatter, Heatmap & Tabel Rules
│       ├── tab4_network.py                                     # Tab 4: Directed Skill Network & Focus-Skill Ego Network
│       └── tab5_recommendation.py                              # Tab 5: Simulator Rekomendasi Skill & Kurasi Rules BAB IV
├── data/
│   ├── raw/
│   │   ├── FP-DM-A-06-DATASET.csv                              # Dataset mentah tunggal gabungan 11 sumber (11.287 baris × 17 kolom)
│   │   └── Lokal Indonesia/                                    # Pecahan CSV per portal (untuk reproduksi merge notebook 1 & 2)
│   │       ├── kalibrr_raw.csv                                 # Kalibrr (3.354 baris)
│   │       ├── dealls_raw.csv                                  # Dealls (2.426 baris)
│   │       ├── glints_raw.csv                                  # Glints ID (1.953 baris)
│   │       ├── foundit_raw.csv                                 # Foundit ID (1.031 baris)
│   │       ├── kitalulus_raw.csv                               # KitaLulus (500 baris)
│   │       ├── techinasia_raw.csv                              # Tech in Asia (300 baris)
│   │       └── Official API/
│   │           ├── careerjet_api_raw.csv                       # Careerjet Official API (883 baris)
│   │           ├── fantastic_linkedin_raw.csv                  # Fantastic.jobs LinkedIn Direct (400 baris)
│   │           ├── jsearch_api_raw.csv                         # JSearch / Google for Jobs (283 baris)
│   │           ├── rapidapi_linkedin_raw.csv                   # LinkedIn RapidAPI (150 baris)
│   │           └── jooble_api_raw.csv                          # Jooble Official API (7 baris)
│   └── processed/
│       └── SE_DS/                                              # Artefak Data Preparation & Modeling (dipakai Streamlit)
│           ├── FP-DM-A-06-SE-DS-DATASET-CLEAN.csv              # 1.686 transaksi bersih × 109 skill
│           ├── FP-DM-A-06-SE-DS-APRIORI-MATRIX-ALL.csv         # Matriks biner 1/0 Segmen ALL (1.686 × 109)
│           ├── FP-DM-A-06-SE-DS-APRIORI-MATRIX-SE.csv          # Matriks biner 1/0 Segmen SE (1.383 × 108)
│           ├── FP-DM-A-06-SE-DS-APRIORI-MATRIX-DS.csv          # Matriks biner 1/0 Segmen DS (311 × 90)
│           ├── FP-DM-A-06-SE-DS-ITEMSETS-ALL.csv               # 1.238 frequent itemsets (max_len=3)
│           ├── FP-DM-A-06-SE-DS-RULES-ALL.csv                  # 3.946 exported rules (1.602 strong; 774 lintas domain)
│           ├── FP-DM-A-06-SE-DS-RULES-SE.csv                   # 5.230 exported rules (2.100 strong)
│           ├── FP-DM-A-06-SE-DS-RULES-DS.csv                   # 2.021 exported rules (1.046 strong)
│           ├── FP-DM-A-06-SE-DS-RULES-NICHE.csv                # 1.117 niche specialized rules (Lift >= 3,0x)
│           ├── FP-DM-A-06-SE-DS-PREP-SUMMARY.json              # Ringkasan funnel & statistik prep
│           └── FP-DM-A-06-SE-DS-MODEL-SUMMARY.json             # Ringkasan metrik & sensitivitas Apriori
├── FP-DM-A-06-KODEPROGRAM_1_Scraping_Portal_Indonesia.ipynb    # Urutan 1: Web scraping 6 portal lokal (9.564 baris)
├── FP-DM-A-06-KODEPROGRAM_2_Official_API_Access_Indonesia.ipynb# Urutan 2: API access 5 sumber (1.723 baris) + merge 11.287
├── FP-DM-A-06-KODEPROGRAM_3_Data_Understanding_and_EDA.ipynb   # Urutan 3: Data Understanding & EDA (11.287 baris)
├── FP-DM-A-06-KODEPROGRAM_4_Data_Preparation.ipynb             # Urutan 4: Cleaning, Dedup 4 Tier, 109 Skill (1.686 baris)
├── FP-DM-A-06-KODEPROGRAM_5_Data_Modeling_&_Evaluation.ipynb   # Urutan 5: Apriori, Sensitivitas, Evaluasi & Visualisasi
├── .gitignore                                                  # Melindungi file rahasia (.env) & cache
├── pyrightconfig.json                                          # Konfigurasi type checking dashboard
├── requirements.txt                                            # Dependensi Python (streamlit>=1.68.0)
└── README.md                                                   # Dokumentasi proyek & panduan deploy
```

---

## 2. Dataset Mentah Tunggal (`11.287` Baris)

Seluruh data mentah sebelum *Data Preparation* telah digabung ke dalam **1 file CSV tunggal** sesuai ketentuan penamaan Panduan (`FP-DM-A-06-DATASET.csv`) dan langsung dibaca oleh notebook urutan **3** dan **4**:

| File | Komposisi | Dimensi |
| :--- | :--- | :--- |
| **`data/raw/FP-DM-A-06-DATASET.csv`** | **9.564** baris web scraping (`KODEPROGRAM_1`) + **1.723** baris API access (`KODEPROGRAM_2`) | **11.287 baris × 17 kolom** |

> File pecahan per portal di `data/raw/Lokal Indonesia/` dan `Official API/` dipertahankan agar sel penggabungan pada `KODEPROGRAM_1` dan `KODEPROGRAM_2` dapat dijalankan ulang kapan saja tanpa mengirim *request* baru ke server/API.

---

## 3. Penjelasan Singkat File Program (Sesuai Panduan B.3)

| Urutan | File | Tahap CRISP-DM | Fungsi Utama |
| :---: | :--- | :--- | :--- |
| 1 | `FP-DM-A-06-KODEPROGRAM_1_Scraping_Portal_Indonesia.ipynb` | Data Acquisition (2a) | Mengumpulkan 9.564 lowongan dari Kalibrr, Dealls, Glints ID, Foundit ID, KitaLulus, dan Tech in Asia (lolos audit `robots.txt`). |
| 2 | `FP-DM-A-06-KODEPROGRAM_2_Official_API_Access_Indonesia.ipynb` | Data Acquisition (2b) | Mengumpulkan 1.723 lowongan dari Careerjet API, Fantastic LinkedIn, JSearch, LinkedIn RapidAPI, dan Jooble API, lalu menggabungkan ke-11 sumber ke `data/raw/FP-DM-A-06-DATASET.csv`. *(Jangan di-Run All agar tidak memotong kuota API; cukup jalankan Bagian 1 & 7 untuk merge ulang lokal.)* |
| 3 | `FP-DM-A-06-KODEPROGRAM_3_Data_Understanding_and_EDA.ipynb` | Data Understanding (2) | Memuat `FP-DM-A-06-DATASET.csv` (`11.287` baris), audit kualitas 6 dimensi, dan EDA awal lintas portal/wilayah/domain. |
| 4 | `FP-DM-A-06-KODEPROGRAM_4_Data_Preparation.ipynb` | Data Preparation (3) | Memuat `FP-DM-A-06-DATASET.csv`, deduplikasi 4 lapis, filter lokasi Indonesia, klasifikasi domain SE/DS, ekstraksi 109 skill kanonik, dan ekspor matriks biner (`1.686 × 109`) ke `data/processed/SE_DS/`. |
| 5 | `FP-DM-A-06-KODEPROGRAM_5_Data_Modeling_&_Evaluation.ipynb` | Modeling & Evaluation (4–5) | Algoritma Apriori (`mlxtend`), uji sensitivitas `min_support` (`0.10`–`0.01`), evaluasi metrik (*Support, Confidence, Lift, Leverage, Conviction, Zhang*), scan `NICHE`, serta visualisasi. |
| 6 | `dashboard/app.py` (+ `loader.py`, `components/`, `tabs/`) | Deployment (6) | Aplikasi Streamlit interaktif 5 tab: Overview & Funnel, EDA ber-pagination, Modeling & Evaluasi, Network & Ego Graph, serta Simulasi Rekomendasi Skill & Kurasi BAB IV. |

---

## 4. Menjalankan Aplikasi Secara Lokal

```bash
pip install -r requirements.txt
streamlit run dashboard/app.py
```

---

## 5. Panduan Deploy ke Streamlit Community Cloud

1. Buat repository GitHub baru lalu *push* seluruh isi folder ini (pastikan `data/processed/SE_DS/`, `dashboard/`, `.streamlit/config.toml`, dan `requirements.txt` ikut ter-push).
2. Buka **https://share.streamlit.io**, login dengan GitHub, lalu klik **Create app**.
3. Pilih **Repository**, **Branch** (`main`), dan isi **Main file path** dengan:
   ```text
   dashboard/app.py
   ```
4. Klik **Deploy**. Setelah aktif, salin tautan publik HTTPS aplikasi ke dalam file `FP-DM-A-06-LINKSTREAMLIT.pdf`.

> Aplikasi Streamlit membaca *flat-file* CSV & JSON langsung dari `data/processed/SE_DS/` tanpa database server dan tanpa memerlukan `.env`/API key.

---

## 6. Checklist Luaran Final Project (`FP-DM-A-06`)

- [ ] `FP-DM-A-06-REPORT.pdf` — Laporan lengkap BAB I–V (PDF)
- [x] `FP-DM-A-06-DATASET.csv` — Dataset mentah tunggal (`11.287 baris × 17 kolom`, di `data/raw/`)
- [x] `FP-DM-A-06-KODEPROGRAM_1` s.d. `_5.ipynb` + `README.md` + folder `dashboard/`
- [ ] `FP-DM-A-06-LINKSTREAMLIT.pdf` — Tautan aplikasi Streamlit aktif (PDF)
