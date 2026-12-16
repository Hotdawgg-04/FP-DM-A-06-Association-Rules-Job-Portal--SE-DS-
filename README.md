# FP-DM-A-06 — Association Rule Mining Job Portal Indonesia (Fokus SE & Data Science)

**Judul Final Project:**  
*Penerapan Association Rule Mining Menggunakan Algoritma Apriori untuk Mengungkap Pola Kebutuhan Skill Bidang Software Engineering dan Data Science Melalui Web Scraping*

- **Kelompok:** `FP-DM-A-06` (Data Mining Kelas A)
- **Aplikasi Streamlit Aktif:** https://fp-dm-a-06.streamlit.app/
- **Metodologi:** CRISP-DM & Association Rule Mining (`Apriori` — `mlxtend`)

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
└── README.md                                                   # Dokumentasi proyek & penjelasan tiap file Python
```

---

## 2. Dataset Mentah Tunggal (`11.287` Baris)

Seluruh data mentah sebelum *Data Preparation* disimpan pada **1 file CSV tunggal** sesuai format penamaan Panduan (`FP-DM-A-06-DATASET.csv`) dan dibaca langsung oleh notebook urutan **3** dan **4**:

| File | Komposisi | Dimensi |
| :--- | :--- | :--- |
| **`data/raw/FP-DM-A-06-DATASET.csv`** | **9.564** baris web scraping (`KODEPROGRAM_1`) + **1.723** baris API access (`KODEPROGRAM_2`) | **11.287 baris × 17 kolom** |

> File CSV pecahan per portal di `data/raw/Lokal Indonesia/` dan `Official API/` disimpan untuk reproduksi penggabungan pada `KODEPROGRAM_1` dan `KODEPROGRAM_2` tanpa mengirim *request* baru ke server/API.

---

## 3. Penjelasan Singkat Isi Tiap File Python & Notebook (`Panduan B.3`)

### A. File Notebook Analisis (`CRISP-DM` Berurutan 1–5)

| Urutan | Nama File | Tahap CRISP-DM | Penjelasan Singkat Isi File |
| :---: | :--- | :--- | :--- |
| 1 | `FP-DM-A-06-KODEPROGRAM_1_Scraping_Portal_Indonesia.ipynb` | Data Acquisition (2a) | Mengakuisisi **9.564** lowongan kerja dari 6 portal Indonesia yang lolos pemeriksaan `robots.txt` (Kalibrr, Dealls, Glints ID, Foundit ID, KitaLulus, Tech in Asia) dan menyimpannya ke `data/raw/Lokal Indonesia/`. |
| 2 | `FP-DM-A-06-KODEPROGRAM_2_Official_API_Access_Indonesia.ipynb` | Data Acquisition (2b) | Mengakuisisi **1.723** lowongan dari 5 sumber API resmi/pihak ketiga (Careerjet, Fantastic.jobs LinkedIn, JSearch, LinkedIn RapidAPI, Jooble), lalu pada **Bagian 7** menggabungkan seluruh 11 sumber menjadi `data/raw/FP-DM-A-06-DATASET.csv` (`11.287` baris). *(Data sudah tersimpan; tidak perlu Run All agar kuota API aman — jalankan Bagian 1 & 7 saja untuk merge ulang lokal.)* |
| 3 | `FP-DM-A-06-KODEPROGRAM_3_Data_Understanding_and_EDA.ipynb` | Data Understanding (2) | Memuat `FP-DM-A-06-DATASET.csv` (`11.287` baris), mengidentifikasi tipe atribut, mengaudit kualitas data 6 dimensi (*Completeness, Uniqueness, Consistency, Conformity, Timeliness, Integrity*), serta memvisualisasikan EDA awal. |
| 4 | `FP-DM-A-06-KODEPROGRAM_4_Data_Preparation.ipynb` | Data Preparation (3) | Memuat `FP-DM-A-06-DATASET.csv`, membersihkan HTML/tanggal/metadata, menjalankan deduplikasi 4 lapis, menyaring wilayah Indonesia & domain **SE & Data Science**, mengekstrak **109** skill kanonik (*anti-substring regex*), dan mengekspor dataset bersih (`1.686` baris) serta matriks biner `TransactionEncoder` ke `data/processed/SE_DS/`. |
| 5 | `FP-DM-A-06-KODEPROGRAM_5_Data_Modeling_&_Evaluation.ipynb` | Modeling & Evaluation (4–5) | Menjalankan algoritma **Apriori** (`mlxtend`) pada matriks segmen `ALL`, `SE`, `DS`, dan scan `NICHE`; menguji sensitivitas `min_support` (`0.10`–`0.01`); mengevaluasi metrik (*Support, Confidence, Lift, Leverage, Conviction, Zhang*); serta memvisualisasikan *scatter*, *heatmap*, dan graf jaringan. |

### B. File Aplikasi Visualisasi Streamlit (`dashboard/`)

| Nama File | Fungsi Utama |
| :--- | :--- |
| `dashboard/app.py` | Entrypoint aplikasi Streamlit: memuat konfigurasi halaman, tema, filter global dari sidebar, *header*, tombol ekspor CSV, dan merender 5 tab visualisasi. |
| `dashboard/loader.py` | Modul pemuatan data dari `data/processed/SE_DS/` dengan `@st.cache_data` (rules, dataset bersih, ringkasan persiapan data, dan ringkasan model). |
| `dashboard/components/sidebar.py` | Komponen sidebar kontrol global: pemilih segmen (`ALL`, `SE`, `DS`, `NICHE`), slider `Min Support` / `Min Confidence` / `Min Lift`, toggle `Cross-Domain`, dan pencarian skill. |
| `dashboard/components/styles.py` | Pengaturan CSS desain antarmuka (tema terang `#F8FAFC`, sidebar navy `#0F172A`, aksen brand `#2563EB`, serta font `Plus Jakarta Sans` & `JetBrains Mono`). |
| `dashboard/tabs/tab1_overview.py` | **Tab 1 (Overview & Funnel):** 4 kartu KPI, *Data Reduction Funnel*, proporsi rumpun SE/DS, kontribusi 11 portal (`JSearch` digabung), dan matriks ringkasan segmen. |
| `dashboard/tabs/tab2_eda.py` | **Tab 2 (EDA):** Filter wilayah/mode/jumlah skill, top jabatan & top skill, sebaran geografis, proporsi *work mode*, histogram jumlah skill, serta tabel pratinjau lowongan ber-*pagination*. |
| `dashboard/tabs/tab3_modeling.py` | **Tab 3 (Modeling & Evaluasi):** KPI pemodelan, grafik sensitivitas `min_support`, *scatter plot Support vs Confidence*, *heatmap Confidence Core Skills*, analisis asimetri & jebakan `Lift < 1`, serta tabel rules interaktif. |
| `dashboard/tabs/tab4_network.py` | **Tab 4 (Jaringan Skill):** Graf berarah ekosistem 4 komunitas keahlian (`NetworkX` + `Plotly`) dan *Focus-Skill Ego Network* (relasi 1-hop masuk & keluar per skill). |
| `dashboard/tabs/tab5_recommendation.py` | **Tab 5 (Rekomendasi Skill):** Simulasi interaktif rekomendasi skill lanjutan berdasarkan profil yang dikuasai, *preset* 1-klik, implikasi strategis, dan kurasi rules pilihan BAB IV. |

---

## 4. Akses Dashboard Online & Menjalankan Secara Lokal

- **Dashboard Streamlit Online:** https://fp-dm-a-06.streamlit.app/
- **Menjalankan di Komputer Lokal:**
  ```bash
  pip install -r requirements.txt
  streamlit run dashboard/app.py
  ```
