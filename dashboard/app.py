import sys
from pathlib import Path
from typing import cast

import pandas as pd
import streamlit as st

_DASHBOARD_DIR = Path(__file__).resolve().parent
if str(_DASHBOARD_DIR) not in sys.path:
    sys.path.insert(0, str(_DASHBOARD_DIR))

from components.sidebar import render_sidebar
from components.styles import inject_global_styles
from loader import load_clean_dataset, load_model_summary, load_rules
from tabs.tab1_overview import render_tab1
from tabs.tab2_eda import render_tab2
from tabs.tab3_modeling import render_tab3
from tabs.tab4_network import render_tab4
from tabs.tab5_recommendation import render_tab5

st.set_page_config(
    page_title="Dashboard Analisis Asosiasi Keahlian IT Indonesia — Apriori",
    page_icon=":material/hub:",
    layout="wide",
    initial_sidebar_state="expanded",
)

if "show_sidebar" not in st.session_state:
    st.session_state.show_sidebar = True

inject_global_styles()
if st.session_state.show_sidebar:
    st.markdown(
        "<style>section[data-testid='stSidebar'] { display: flex !important; visibility: visible !important; transform: none !important; width: 296px !important; min-width: 296px !important; max-width: 296px !important; margin-left: 0 !important; }</style>",
        unsafe_allow_html=True,
    )
else:
    st.markdown(
        "<style>section[data-testid='stSidebar'] { display: none !important; }</style>",
        unsafe_allow_html=True,
    )

filters = render_sidebar()

track_id = filters["track_id"]
cfg = filters["cfg"]
segment_id = filters["segment_id"]
min_support = filters["min_support"]
min_confidence = filters["min_confidence"]
min_lift = filters["min_lift"]
cross_domain_only = filters["cross_domain_only"]
skill_search = filters["skill_search"]

# Load & Filter Data
rules_raw = load_rules(track_id, segment_id)
df_clean = load_clean_dataset(track_id)
rules_niche = load_rules(track_id, "NICHE")
comparison_rules = load_rules("A", "ALL")
model_summary = load_model_summary(track_id)

if not rules_raw.empty:
    mask = (
        (rules_raw["support"] >= min_support)
        & (rules_raw["confidence"] >= min_confidence)
        & (rules_raw["lift"] >= min_lift)
    )
    if cross_domain_only and "is_cross_domain" in rules_raw.columns:
        mask &= rules_raw["is_cross_domain"]
    if skill_search.strip():
        q = skill_search.strip().lower()
        mask &= (
            rules_raw["antecedents_str"].str.lower().str.contains(q, na=False)
            | rules_raw["consequents_str"].str.lower().str.contains(q, na=False)
        )
    rules_filtered = cast(
        pd.DataFrame,
        rules_raw.loc[mask].sort_values(
            by=["lift", "confidence", "support"], ascending=False
        ),
    )
else:
    rules_filtered = rules_raw

# Top Header Bar (Figma TopHeaderTabs Component)
with st.container(border=True):
    col_title, col_action = st.columns([2.15, 1.55], vertical_alignment="center")
    with col_title:
        st.markdown(
            """
            <div style="font-size:22px; font-weight:800; color:#0F172A; line-height:1.25; letter-spacing:-0.015em;">
              Dashboard Analisis Asosiasi Keahlian IT Indonesia
            </div>
            <div style="font-size:13px; color:#475569; margin-top:4px; line-height:1.4;">
              Pemetaan Permintaan Skill Lintas 11 Job Portal Indonesia (Fokus SE &amp; Data Science &bull; Apriori)
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col_action:
        st.markdown(
            f"""
            <div style="display:flex; justify-content:flex-end; margin-bottom:8px;">
              <div style="display:inline-flex; align-items:center; gap:7px; padding:5px 12px; border-radius:999px; background:#ECFDF5; border:1px solid #A7F3D0; color:#047857; font-family:'JetBrains Mono',monospace; font-size:11.5px; font-weight:700; white-space:nowrap;">
                <span style="width:7px; height:7px; border-radius:50%; background:#059669; display:inline-block; flex-shrink:0;"></span>
                <span>{cfg['short']} Aktif &bull; N = {cfg['valid_tx']:,} &times; {cfg['skills_count']} Skill</span>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        btn_l, btn_r = st.columns(2, gap="small")
        with btn_l:
            if st.button(
                "Tutup Sidebar" if st.session_state.show_sidebar else "Buka Sidebar",
                icon=":material/side_navigation:",
                width="stretch",
            ):
                st.session_state.show_sidebar = not st.session_state.show_sidebar
                st.rerun()
        with btn_r:
            if not rules_filtered.empty:
                csv_bytes = rules_filtered.to_csv(index=False).encode("utf-8-sig")
                st.download_button(
                    label="Unduh Rules CSV",
                    icon=":material/download:",
                    data=csv_bytes,
                    file_name=f"apriori_rules_{track_id}_{segment_id}.csv",
                    mime="text/csv",
                    width="stretch",
                )

# 5-Tab Navigation (Vector Material Symbols icons, zero emoji)
tab1, tab2, tab3, tab4, tab5 = st.tabs(
    [
        ":material/dashboard: 1. Overview & Funnel",
        ":material/query_stats: 2. Eksplorasi Data (EDA)",
        ":material/analytics: 3. Modeling & Evaluasi",
        ":material/hub: 4. Jaringan Skill (Network)",
        ":material/auto_awesome: 5. Rekomendasi Skill (Simulasi)",
    ]
)

with tab1:
    render_tab1(cfg, df_clean, rules_filtered, min_support, min_confidence, min_lift)
with tab2:
    render_tab2(df_clean)
with tab3:
    render_tab3(
        rules_raw,
        rules_niche,
        comparison_rules,
        df_clean,
        model_summary,
        track_id,
        segment_id,
        cfg,
    )
with tab4:
    render_tab4(rules_raw, rules_niche, df_clean, segment_id)
with tab5:
    render_tab5(track_id, min_lift)
