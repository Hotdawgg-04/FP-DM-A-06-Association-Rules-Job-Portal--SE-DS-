import pandas as pd
import streamlit as st


def _normalize_portal_name(portal: str) -> str:
    text = portal.strip()
    if not text or text.lower() == "nan":
        return "Lainnya"
    if text.startswith("JSearch"):
        return "JSearch"
    return text


def render_tab1(
    cfg: dict,
    df_clean: pd.DataFrame,
    rules_filtered: pd.DataFrame,
    min_support: float,
    min_confidence: float,
    min_lift: float,
) -> None:
    """Render Tab 1: Overview & Funnel matching the hi-fi design."""
    cross_cnt = (
        int(pd.Series(rules_filtered["is_cross_domain"], dtype="bool").sum())
        if not rules_filtered.empty and "is_cross_domain" in rules_filtered.columns
        else 0
    )

    # Row 1: 4 KPI Cards (Figma KPICard Component)
    st.markdown(
        f"""
        <div style="display:grid; grid-template-columns:repeat(4,minmax(0,1fr)); gap:16px; margin-bottom:16px;">
          <div style="background:#FFFFFF; border:1px solid #E2E8F0; border-radius:14px; padding:16px 18px; box-shadow:0 2px 8px rgba(15,23,42,0.04);">
            <div style="display:flex; flex-wrap:wrap; justify-content:space-between; align-items:center; gap:4px 8px; margin-bottom:8px;">
              <span style="font-size:10.5px; font-weight:700; letter-spacing:0.04em; color:#475569; text-transform:uppercase; padding-left:8px; border-left:3.5px solid #2563EB;">TOTAL DATA MENTAH</span>
              <span style="padding:3px 9px; border-radius:999px; font-size:10.5px; font-weight:600; background:#EFF6FF; color:#1D4ED8; white-space:nowrap;">11 Portal + API</span>
            </div>
            <div style="font-size:28px; font-weight:700; color:#0F172A; font-family:'JetBrains Mono',monospace;">{cfg['total_raw']:,}</div>
            <div style="font-size:12.5px; color:#475569; margin-top:4px;">Gabungan scraping utama &amp; Official API</div>
          </div>

          <div style="background:#FFFFFF; border:1px solid #E2E8F0; border-radius:14px; padding:16px 18px; box-shadow:0 2px 8px rgba(15,23,42,0.04);">
            <div style="display:flex; flex-wrap:wrap; justify-content:space-between; align-items:center; gap:4px 8px; margin-bottom:8px;">
              <span style="font-size:10.5px; font-weight:700; letter-spacing:0.04em; color:#475569; text-transform:uppercase; padding-left:8px; border-left:3.5px solid #0D9488;">TRANSAKSI VALID BERSIH</span>
              <span style="padding:3px 9px; border-radius:999px; font-size:10.5px; font-weight:600; background:#F0FDFA; color:#0F766E; white-space:nowrap;">{cfg['retention']} Retensi</span>
            </div>
            <div style="font-size:28px; font-weight:700; color:#0F172A; font-family:'JetBrains Mono',monospace;">{cfg['valid_tx']:,}</div>
            <div style="font-size:12.5px; color:#475569; margin-top:4px;">Lowongan {cfg['short']} Indonesia (&ge; 1 skill valid)</div>
          </div>

          <div style="background:#FFFFFF; border:1px solid #E2E8F0; border-radius:14px; padding:16px 18px; box-shadow:0 2px 8px rgba(15,23,42,0.04);">
            <div style="display:flex; flex-wrap:wrap; justify-content:space-between; align-items:center; gap:4px 8px; margin-bottom:8px;">
              <span style="font-size:10.5px; font-weight:700; letter-spacing:0.04em; color:#475569; text-transform:uppercase; padding-left:8px; border-left:3.5px solid #059669;">TAKSONOMI SKILL KANONIK</span>
              <span style="padding:3px 9px; border-radius:999px; font-size:10.5px; font-weight:600; background:#ECFDF5; color:#047857; white-space:nowrap;">Avg {cfg['avg_skill']} / job</span>
            </div>
            <div style="font-size:28px; font-weight:700; color:#0F172A; font-family:'JetBrains Mono',monospace;">{cfg['skills_count']}</div>
            <div style="font-size:12.5px; color:#475569; margin-top:4px;">Median {cfg['median_skill']} skill per lowongan kerja IT</div>
          </div>

          <div style="background:#FFFFFF; border:1px solid #E2E8F0; border-radius:14px; padding:16px 18px; box-shadow:0 2px 8px rgba(15,23,42,0.04);">
            <div style="display:flex; flex-wrap:wrap; justify-content:space-between; align-items:center; gap:4px 8px; margin-bottom:8px;">
              <span style="font-size:10.5px; font-weight:700; letter-spacing:0.04em; color:#475569; text-transform:uppercase; padding-left:8px; border-left:3.5px solid #7C3AED;">STRONG RULES TERFILTER</span>
              <span style="padding:3px 9px; border-radius:999px; font-size:10.5px; font-weight:600; background:#F5F3FF; color:#6D28D9; white-space:nowrap;">{cross_cnt:,} Cross-Domain</span>
            </div>
            <div style="font-size:28px; font-weight:700; color:#0F172A; font-family:'JetBrains Mono',monospace;">{len(rules_filtered):,}</div>
            <div style="font-size:12.5px; color:#475569; margin-top:4px;">min_sup={min_support:.2f}, Conf&ge;{int(min_confidence*100)}%, Lift&ge;{min_lift:.2f}</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Row 2: Funnel & Proporsi Rumpun + Portal Chips
    c1, c2 = st.columns(2, gap="medium")
    with c1:
        funnel_rows_html = "".join(
            f"""
            <div style="display:grid; grid-template-columns:minmax(168px,43%) 1fr auto; align-items:center; gap:12px; margin-bottom:10px;">
              <div style="font-size:12.5px; font-weight:500; color:#334155; white-space:nowrap; overflow:hidden; text-overflow:ellipsis;">{lbl}</div>
              <div style="height:10px; border-radius:999px; background:#F1F5F9; overflow:hidden;">
                <div style="height:100%; width:{pct}%; border-radius:999px; background:{'#334155' if idx==0 else ('#0D9488' if 'Filter Wilayah' in lbl else ('#059669' if idx==len(cfg['funnel'])-1 else '#2563EB'))};"></div>
              </div>
              <div style="font-family:'JetBrains Mono',monospace; font-size:12px; font-weight:600; color:#0F172A; text-align:right; min-width:112px;">{cnt:,} <span style="color:#475569; font-weight:500;">({pct}%)</span></div>
            </div>
            """
            for idx, (lbl, cnt, pct) in enumerate(cfg["funnel"])
        )
        st.markdown(
            f"""
            <div style="background:#FFF; border:1px solid #E2E8F0; border-radius:14px; padding:18px 20px; box-shadow:0 2px 8px rgba(15,23,42,0.04);">
              <div style="font-size:16px; font-weight:700; color:#0F172A;">Data Reduction Funnel (Tahap 01 &rarr; 04)</div>
              <div style="font-size:12.5px; color:#475569; margin:4px 0 14px;">Penyaringan berlapis deduplikasi 4 tier, filter wilayah Indonesia &amp; ekstraksi kamus skill kanonik</div>
              {funnel_rows_html}
              <div style="margin-top:14px; padding:11px 13px; border-radius:9px; background:#ECFDF5; border:1px solid #A7F3D0; color:#065F46; font-size:12.5px; line-height:1.45;">
                Eliminasi terbesar terjadi pada penyaringan domain non-SE/DS (7.425 &rarr; 1.820) dan penghapusan 3.844 duplikat lintas sumber.
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with c2:
        dom_html = ""
        if not df_clean.empty and "domain_label" in df_clean.columns:
            dom_counts = df_clean["domain_label"].value_counts()
            total_dom = dom_counts.sum()
            max_dom = dom_counts.max() or 1
            colors = ["#2563EB", "#7C3AED", "#0D9488", "#D97706", "#059669", "#0284C7"]
            for i, (dom_name, dom_cnt) in enumerate(dom_counts.items()):
                pct = (dom_cnt / total_dom) * 100
                bar_w = max((dom_cnt / max_dom) * 100, 4.0)
                col = colors[i % len(colors)]
                dom_html += (
                    f'<div style="display:grid; grid-template-columns:minmax(155px,42%) 1fr auto; align-items:center; gap:12px; margin-bottom:10px;">'
                    f'<div style="font-size:12.5px; font-weight:500; color:#334155;">{dom_name}</div>'
                    f'<div style="height:10px; border-radius:999px; background:#F1F5F9; overflow:hidden;">'
                    f'<div style="height:100%; width:{bar_w:.1f}%; border-radius:999px; background:{col};"></div>'
                    f'</div>'
                    f'<div style="font-family:\'JetBrains Mono\',monospace; font-size:12px; font-weight:600; color:#0F172A; text-align:right; min-width:112px;">{dom_cnt:,} <span style="color:#475569; font-weight:500;">({pct:.1f}%)</span></div>'
                    f'</div>'
                )

        portal_chips_html = ""
        portal_unique_cnt = 0
        if not df_clean.empty and "source_portal" in df_clean.columns:
            grouped_portals = (
                df_clean["source_portal"]
                .fillna("Lainnya")
                .astype(str)
                .map(_normalize_portal_name)
                .value_counts()
            )
            portal_unique_cnt = len(grouped_portals)
            for p_name, p_cnt in grouped_portals.items():
                is_jsearch = str(p_name) == "JSearch"
                chip_bg = "#EFF6FF" if is_jsearch else "#F8FAFC"
                chip_bd = "#BFDBFE" if is_jsearch else "#E2E8F0"
                chip_fg = "#1D4ED8" if is_jsearch else "#1E293B"
                label = "JSearch (Gabungan)" if is_jsearch else str(p_name)
                portal_chips_html += (
                    f'<span style="display:inline-flex; align-items:center; gap:6px; padding:5px 11px; border-radius:999px; '
                    f'border:1px solid {chip_bd}; background:{chip_bg}; font-size:12px; font-weight:600; color:{chip_fg};">'
                    f'{label} &bull; <span style="font-family:\'JetBrains Mono\',monospace;">{p_cnt:,}</span></span>'
                )

        st.markdown(
            f"""
            <div style="background:#FFF; border:1px solid #E2E8F0; border-radius:14px; padding:18px 20px; box-shadow:0 2px 8px rgba(15,23,42,0.04);">
              <div style="font-size:16px; font-weight:700; color:#0F172A;">Proporsi Rumpun Profesi IT &amp; Sumber Portal</div>
              <div style="font-size:12.5px; color:#475569; margin:4px 0 14px;">Distribusi {cfg['valid_tx']:,} transaksi bersih berdasarkan rumpun jabatan &amp; {portal_unique_cnt} portal kerja</div>
              {dom_html}
              <div style="margin-top:16px; padding-top:14px; border-top:1px solid #E2E8F0;">
                <div style="font-size:11.5px; font-weight:700; letter-spacing:0.05em; text-transform:uppercase; color:#475569; margin-bottom:10px;">KONTRIBUSI PORTAL LOWONGAN BERSIH (N = {cfg['valid_tx']:,})</div>
                <div style="display:flex; flex-wrap:wrap; gap:8px;">{portal_chips_html}</div>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # Row 3: Segment Summary Matrix for Track A (SE & Data Science)
    st.markdown(
        """
        <div style="background:#FFF; border:1px solid #E2E8F0; border-radius:14px; padding:18px 20px; margin-top:16px; box-shadow:0 2px 8px rgba(15,23,42,0.04);">
          <div style="font-size:16px; font-weight:700; color:#0F172A;">Matriks Ringkasan Segmen Pemodelan: Fokus Software Engineering &amp; Data Science (N = 1.686)</div>
          <div style="font-size:12.5px; color:#475569; margin:4px 0 14px;">Perbandingan parameter Apriori dan luaran aturan asosiasi tiap segmen pada Jalur A (pilih segmen di Sidebar Kiri)</div>
          <div style="overflow-x:auto;">
            <table style="width:100%; border-collapse:collapse; font-size:12.5px;">
              <thead>
                <tr>
                  <th style="text-align:left; padding:11px 14px; font-size:11px; font-weight:700; color:#475569; background:#F8FAFC; border-top:1px solid #E2E8F0; border-bottom:1px solid #E2E8F0;">SEGMEN ANALISIS</th>
                  <th style="text-align:left; padding:11px 14px; font-size:11px; font-weight:700; color:#1D4ED8; background:#EFF6FF; border-top:1px solid #E2E8F0; border-bottom:1px solid #E2E8F0;">TRANSAKSI &amp; SKILL</th>
                  <th style="text-align:left; padding:11px 14px; font-size:11px; font-weight:700; color:#475569; background:#F8FAFC; border-top:1px solid #E2E8F0; border-bottom:1px solid #E2E8F0;">THRESHOLD APRIORI</th>
                  <th style="text-align:left; padding:11px 14px; font-size:11px; font-weight:700; color:#475569; background:#F8FAFC; border-top:1px solid #E2E8F0; border-bottom:1px solid #E2E8F0;">FREQUENT ITEMSETS &amp; RULES</th>
                  <th style="text-align:left; padding:11px 14px; font-size:11px; font-weight:700; color:#475569; background:#F8FAFC; border-top:1px solid #E2E8F0; border-bottom:1px solid #E2E8F0;">ATURAN KUNCI (HIGH LIFT / CORE)</th>
                </tr>
              </thead>
              <tbody>
                <tr><td style="padding:12px 14px; font-weight:600; color:#0F172A; border-bottom:1px solid #F1F5F9;">ALL &mdash; Gabungan SE &amp; DS</td><td style="padding:12px 14px; color:#0F172A; background:rgba(239,246,255,0.35); border-bottom:1px solid #F1F5F9;">1.686 &times; 109 skill (8 irisan SE+DS)</td><td style="padding:12px 14px; color:#334155; border-bottom:1px solid #F1F5F9;">min_sup=0.03 (&ge;51 job), max_len=3</td><td style="padding:12px 14px; color:#334155; border-bottom:1px solid #F1F5F9;">1.238 itemsets &bull; 3.946 exported &bull; 1.602 strong (774 lintas domain)</td><td style="padding:12px 14px; color:#334155; border-bottom:1px solid #F1F5F9;">React &rarr; JS (Conf 82,2%, Lift 2,46x) &bull; Data Warehouse &rarr; ETL (Lift 10,23x)</td></tr>
                <tr><td style="padding:12px 14px; font-weight:600; color:#0F172A; border-bottom:1px solid #F1F5F9;">SE &mdash; Software Engineering</td><td style="padding:12px 14px; color:#0F172A; background:rgba(239,246,255,0.35); border-bottom:1px solid #F1F5F9;">1.383 &times; 108 skill (81,6% populasi)</td><td style="padding:12px 14px; color:#334155; border-bottom:1px solid #F1F5F9;">min_sup=0.03 (&ge;42 job), max_len=3</td><td style="padding:12px 14px; color:#334155; border-bottom:1px solid #F1F5F9;">1.575 itemsets &bull; 5.230 exported &bull; 2.100 strong (1.001 lintas domain)</td><td style="padding:12px 14px; color:#334155; border-bottom:1px solid #F1F5F9;">Ansible &harr; Terraform (Lift 12,32x) &bull; Swift &rarr; iOS (Conf 89,3%, Lift 11,87x)</td></tr>
                <tr><td style="padding:12px 14px; font-weight:600; color:#0F172A; border-bottom:1px solid #F1F5F9;">DS &mdash; Data Science &amp; Analytics</td><td style="padding:12px 14px; color:#0F172A; background:rgba(239,246,255,0.35); border-bottom:1px solid #F1F5F9;">311 &times; 90 skill (18,0% populasi)</td><td style="padding:12px 14px; color:#334155; border-bottom:1px solid #F1F5F9;">min_sup=0.05 (&ge;16 job), max_len=3</td><td style="padding:12px 14px; color:#334155; border-bottom:1px solid #F1F5F9;">596 itemsets &bull; 2.021 exported &bull; 1.046 strong (404 lintas domain)</td><td style="padding:12px 14px; color:#334155; border-bottom:1px solid #F1F5F9;">PyTorch &rarr; TensorFlow (Conf 97,4%, Lift 7,58x) &bull; CV &rarr; Deep Learning (5,85x)</td></tr>
                <tr><td style="padding:12px 14px; font-weight:600; color:#0F172A;">NICHE &mdash; Scan Paket Spesialis</td><td style="padding:12px 14px; color:#0F172A; background:rgba(239,246,255,0.35);">1.686 &times; 109 skill (Long-Tail Scan)</td><td style="padding:12px 14px; color:#334155;">min_sup=0.015 (&ge;26 job), Conf&ge;60%, Lift&ge;3,0x</td><td style="padding:12px 14px; color:#334155;">3.748 itemsets (sup 1,5%) &bull; 1.117 niche rules (284 lintas domain)</td><td style="padding:12px 14px; color:#334155;">ML + PyTorch &harr; TensorFlow (Lift 35,13x) &bull; PyTorch &harr; TensorFlow (32,20x)</td></tr>
              </tbody>
            </table>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
