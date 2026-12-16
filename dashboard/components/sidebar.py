import streamlit as st
from loader import TRACK_CONFIG


def render_sidebar() -> dict:
    """Render the compact Dark Navy global sidebar without overlap or scrolling."""
    with st.sidebar:
        track_id = "A"
        cfg = TRACK_CONFIG[track_id]

        st.markdown(
            f"""
            <div style="display:flex; align-items:center; gap:10px; padding-bottom:10px; border-bottom:1px solid rgba(255,255,255,0.10); margin-bottom:10px;">
              <div style="width:32px; height:32px; border-radius:8px; background:linear-gradient(135deg,#2563EB,#1D4ED8); display:flex; align-items:center; justify-content:center; color:#FFF; flex-shrink:0; box-shadow:0 3px 8px rgba(37,99,235,0.35);">
                <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round">
                  <circle cx="12" cy="5" r="2.5"></circle>
                  <circle cx="5" cy="18" r="2.5"></circle>
                  <circle cx="19" cy="18" r="2.5"></circle>
                  <line x1="10.7" y1="7.2" x2="6.3" y2="15.8"></line>
                  <line x1="13.3" y1="7.2" x2="17.7" y2="15.8"></line>
                  <line x1="7.5" y1="18" x2="16.5" y2="18"></line>
                </svg>
              </div>
              <div style="min-width:0;">
                <div style="font-size:14px; font-weight:700; color:#F8FAFC; line-height:1.25;">IT Skill Association</div>
                <div style="font-size:11.5px; color:#CBD5E1; line-height:1.25;">Job Portal Indonesia &bull; Apriori</div>
              </div>
            </div>
            <div class="fp-sb-section">JALUR DATASET AKTIF</div>
            <div style="background:#1E293B; border:1px solid #334155; border-radius:9px; padding:4px; margin-bottom:6px;">
              <div style="display:flex; align-items:center; gap:7px; padding:6px 9px; border-radius:6px; background:#2563EB; color:#FFFFFF; font-size:12px; font-weight:600; line-height:1.3;">
                <span style="width:6px; height:6px; border-radius:50%; background:#FFFFFF; display:inline-block; flex-shrink:0;"></span>
                <span>{cfg['name']}</span>
              </div>
            </div>
            <div class="fp-sb-section" style="margin-bottom:0;">1. SEGMEN / RUMPUN PROFESI IT</div>
            """,
            unsafe_allow_html=True,
        )

        segment_options = list(cfg["segments"].keys())
        selected_segment = st.selectbox(
            "Segmen / Rumpun",
            options=segment_options,
            format_func=lambda k: cfg["segments"][k][0],
            label_visibility="collapsed",
        )
        segment_id = selected_segment if selected_segment is not None else segment_options[0]

        seg_badges = [
            ("ALL", "ALL (1.686)"),
            ("SE", "SE (1.383)"),
            ("DS", "DS (311)"),
            ("NICHE", "NICHE (1.117)"),
        ]
        seg_chips_html = "".join(
            f'<span style="padding:2px 6px; border-radius:5px; font-family:\'JetBrains Mono\',monospace; font-size:10px; font-weight:600; white-space:nowrap; '
            f'background:{"#2563EB" if k == segment_id else "#1E293B"}; '
            f'color:{"#FFFFFF" if k == segment_id else "#CBD5E1"}; '
            f'border:1px solid {"#3B82F6" if k == segment_id else "#334155"};">{lbl}</span>'
            for k, lbl in seg_badges
        )
        st.markdown(
            f"""
            <div style="display:flex; flex-wrap:wrap; gap:4px; margin:2px 0 8px 0;">{seg_chips_html}</div>
            <div class="fp-sb-section" style="margin-bottom:0;">2. THRESHOLD EVALUASI APRIORI</div>
            """,
            unsafe_allow_html=True,
        )

        min_support = st.slider(
            "Min Support",
            min_value=0.005,
            max_value=0.100,
            value=cfg["default_min_sup"],
            step=0.005,
            format="%.3f",
        )
        min_jobs = max(1, round(min_support * cfg["valid_tx"]))
        st.caption(f"Support ≥ {min_jobs:,} job")

        min_confidence = st.slider(
            "Min Confidence",
            min_value=0.10,
            max_value=0.95,
            value=0.50,
            step=0.05,
            format="%.2f",
        )
        min_lift = st.slider(
            "Min Lift Ratio",
            min_value=0.80,
            max_value=3.00,
            value=1.00,
            step=0.05,
            format="%.2f",
        )
        cross_domain_only = st.toggle("Hanya Cross-Domain Rules", value=False)
        skill_search = st.text_input(
            "Cari Skill",
            placeholder="Cari skill (mis. Python, Docker)...",
            label_visibility="collapsed",
        )

        st.markdown(
            """
            <div style="background:#1E293B; border:1px solid #334155; border-radius:9px; padding:9px 11px; margin-top:4px;">
              <div style="display:flex; align-items:center; gap:6px; font-size:12px; font-weight:700; color:#F8FAFC; margin-bottom:2px;">
                <span style="width:7px; height:7px; border-radius:50%; background:#10B981; display:inline-block; flex-shrink:0;"></span>
                <span>Kelompok FP-DM-A-06</span>
              </div>
              <div style="font-size:11px; color:#CBD5E1; line-height:1.4;">
                Data Mining A &bull; CRISP-DM &bull; Apriori (mlxtend)<br/>
                11 Portal Kerja Indonesia (2025&ndash;2026)
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    return {
        "track_id": track_id,
        "cfg": cfg,
        "segment_id": segment_id,
        "min_support": min_support,
        "min_confidence": min_confidence,
        "min_lift": min_lift,
        "cross_domain_only": cross_domain_only,
        "skill_search": skill_search,
    }
