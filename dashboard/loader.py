import json
from pathlib import Path

import pandas as pd
import streamlit as st

DATA_DIR = Path(__file__).resolve().parent.parent / "data" / "processed"

TRACK_CONFIG = {
    "A": {
        "name": "Jalur A — Fokus SE & DS (1.686)",
        "short": "Jalur A",
        "dir": DATA_DIR / "SE_DS",
        "prefix": "FP-DM-A-06-SE-DS",
        "total_raw": 11287,
        "valid_tx": 1686,
        "retention": "14,9%",
        "skills_count": 109,
        "avg_skill": "8,73",
        "median_skill": "8,0",
        "default_min_sup": 0.03,
        "segments": {
            "ALL": ("ALL — SE & Data Science (1.686)", "RULES-ALL.csv"),
            "SE": ("SE — Software Engineering (1.383)", "RULES-SE.csv"),
            "DS": ("DS — Data Science & Analytics (311)", "RULES-DS.csv"),
            "NICHE": ("NICHE — Rules Spesifik (1.117)", "RULES-NICHE.csv"),
        },
        "funnel": [
            ("1. Raw Gabungan (Scraping + API)", 11287, 100.0),
            ("2a. Setelah Dedup Intra-Sumber", 8795, 77.9),
            ("2b. Setelah Dedup Overlap LinkedIn", 8722, 77.3),
            ("2c. Setelah Dedup Cross-Source (Hash)", 7505, 66.5),
            ("2d. Setelah Dedup Deskripsi Identik", 7443, 65.9),
            ("3a. Setelah Filter Wilayah Indonesia", 7425, 65.8),
            ("3b. Setelah Filter Domain SE & DS", 1820, 16.1),
            ("4. Transaksi Valid (>= 1 Skill)", 1686, 14.9),
        ],
    },
}


@st.cache_data(show_spinner=False)
def load_rules(track_id: str, segment_id: str) -> pd.DataFrame:
    cfg = TRACK_CONFIG[track_id]
    _, filename = cfg["segments"][segment_id]
    path = cfg["dir"] / f"{cfg['prefix']}-{filename}"
    if not path.exists():
        return pd.DataFrame()
    df = pd.read_csv(path, encoding="utf-8-sig")
    if "is_cross_domain" in df.columns:
        df["is_cross_domain"] = df["is_cross_domain"].astype(bool)
    return df


@st.cache_data(show_spinner=False)
def load_clean_dataset(track_id: str) -> pd.DataFrame:
    cfg = TRACK_CONFIG[track_id]
    path = cfg["dir"] / f"{cfg['prefix']}-DATASET-CLEAN.csv"
    if not path.exists():
        return pd.DataFrame()
    return pd.read_csv(path, encoding="utf-8-sig", low_memory=False)


@st.cache_data(show_spinner=False)
def load_prep_summary(track_id: str) -> dict:
    cfg = TRACK_CONFIG[track_id]
    path = cfg["dir"] / f"{cfg['prefix']}-PREP-SUMMARY.json"
    if not path.exists():
        return {}
    with path.open(encoding="utf-8-sig") as file:
        return json.load(file)


@st.cache_data(show_spinner=False)
def load_model_summary(track_id: str) -> dict:
    cfg = TRACK_CONFIG[track_id]
    path = cfg["dir"] / f"{cfg['prefix']}-MODEL-SUMMARY.json"
    if not path.exists():
        raise FileNotFoundError(f"Ringkasan model tidak ditemukan: {path}")
    with path.open(encoding="utf-8-sig") as file:
        return json.load(file)
