from html import escape
from typing import Any, TypedDict

import pandas as pd
import streamlit as st

from loader import load_rules


class PresetItem(TypedDict):
    id: str
    title: str
    domain: str
    skills: list[str]
    input_label: str
    output_summary: str


TARGET_DOMAIN_OPTIONS = [
    ("DS", "Data Science & Analytics (N = 311)"),
    ("SE", "Software Engineering (N = 1.383)"),
    ("ALL", "Semua SE & Data Science (N = 1.686)"),
]
TARGET_DOMAINS = [label for _, label in TARGET_DOMAIN_OPTIONS]
DOMAIN_TO_SEGMENT = {label: seg for seg, label in TARGET_DOMAIN_OPTIONS}

PRESETS: list[PresetItem] = [
    {
        "id": "frontend",
        "title": "Profil Web Frontend",
        "domain": "Software Engineering (N = 1.383)",
        "skills": ["React", "JavaScript"],
        "input_label": "Input: {React, JavaScript}",
        "output_summary": "=> Git (60,3%) • Node.js (Lift 2,72x) • Next.js (Lift 3,45x)",
    },
    {
        "id": "devops",
        "title": "Profil Cloud & DevOps",
        "domain": "Software Engineering (N = 1.383)",
        "skills": ["Docker", "CI/CD"],
        "input_label": "Input: {Docker, CI/CD}",
        "output_summary": "=> Kubernetes (Lift 4,04x) • AWS (Lift 3,25x) • Ansible (5,29x)",
    },
    {
        "id": "datascience",
        "title": "Profil Data Science & AI",
        "domain": "Data Science & Analytics (N = 311)",
        "skills": ["Python", "SQL"],
        "input_label": "Input: {Python, SQL}",
        "output_summary": "=> Artificial Intelligence (54,9%) • ETL / ELT (47,7%) • Apache Spark (Lift 1,65x)",
    },
]

CARD_THEMES = [
    ("#10B981", "#059669", "#ECFDF5", "#047857"),
    ("#8B5CF6", "#7C3AED", "#FFFBEB", "#B45309"),
    ("#2563EB", "#2563EB", "#EFF6FF", "#1D4ED8"),
    ("#059669", "#0D9488", "#ECFDF5", "#047857"),
]


def _to_float(value: Any, default: float = 0.0) -> float:
    return default if value is None else float(value)


def _to_int(value: Any, default: int = 0) -> int:
    return default if value is None else int(value)


def _apply_preset(domain: str, skills: list[str]) -> None:
    st.session_state["sim_domain"] = domain
    st.session_state["sim_skills_widget"] = list(skills)


def render_tab5(track_id: str, min_lift: float = 1.0) -> None:
    """Render Tab 5: Rekomendasi Skill (Simulasi) for Jalur A (SE & DS)."""
    if "sim_domain" not in st.session_state or st.session_state.sim_domain not in TARGET_DOMAINS:
        st.session_state.sim_domain = TARGET_DOMAINS[0]
    if "sim_sort" not in st.session_state:
        st.session_state.sim_sort = "confidence"

    # --- Kartu Utama: Recommender Engine ---
    with st.container(border=True):
        st.markdown("#### Simulasi Rekomendasi Keahlian Karier IT (Association Rule Recommender Engine)")
        st.caption(
            "Pilih rumpun profesi tujuan (SE / Data Science) & skill yang sudah Anda miliki — "
            "sistem mencocokkan aturan {Skill Dimiliki} => {Next Skill Terbaik}."
        )

        c_dom, c_skl, c_btn = st.columns([1.2, 2.2, 0.8])
        with c_dom:
            selected_domain = st.selectbox(
                "1. TARGET RUMPUN PROFESI IT",
                options=TARGET_DOMAINS,
                key="sim_domain",
            )
            active_domain = (
                selected_domain if selected_domain is not None else TARGET_DOMAINS[0]
            )

        target_segment = DOMAIN_TO_SEGMENT.get(active_domain, "ALL")
        domain_rules = load_rules(track_id, target_segment)
        all_skills = sorted(
            {
                s.strip()
                for col in ["antecedents_str", "consequents_str"]
                if not domain_rules.empty and col in domain_rules.columns
                for val in domain_rules[col].dropna()
                for s in str(val).split(",")
                if s.strip()
            }
        )
        if not all_skills:
            all_skills = [
                "Python", "SQL", "React", "JavaScript", "TypeScript", "Docker",
                "CI/CD", "Git", "REST API", "AWS", "Machine Learning", "ETL / ELT",
            ]

        if "sim_skills_widget" not in st.session_state:
            st.session_state.sim_skills_widget = [
                s for s in ["Python", "SQL"] if s in all_skills
            ] or all_skills[:2]
        else:
            st.session_state.sim_skills_widget = [
                s for s in st.session_state.sim_skills_widget if s in all_skills
            ]

        with c_skl:
            selected_skills = st.multiselect(
                "2. SKILL YANG SUDAH ANDA KUASAI (ANTECEDENTS X)",
                options=all_skills,
                placeholder="+ Tambah keahlian lain...",
                key="sim_skills_widget",
            )
        with c_btn:
            st.markdown("<div style='height:28px;'></div>", unsafe_allow_html=True)
            st.button("Analisis Rekomendasi", type="primary", width="stretch")

        # Sort bar
        s_left, s_c1, s_c2 = st.columns([3, 0.9, 0.8])
        skills_label = ", ".join(selected_skills) if selected_skills else "Belum ada skill"
        lift_threshold = max(1.0, float(min_lift))
        with s_left:
            st.caption(
                f"Hasil Pencocokan Aturan {{{skills_label}}} => {{Skill Y}} pada {active_domain} • Menampilkan Top 4 Rekomendasi (Lift > {lift_threshold:.2f})"
            )
        with s_c1:
            if st.button(
                "Urutkan: Confidence",
                type="primary" if st.session_state.sim_sort == "confidence" else "secondary",
                width="stretch",
            ):
                st.session_state.sim_sort = "confidence"
                st.rerun()
        with s_c2:
            if st.button(
                "Urutkan: Lift",
                type="primary" if st.session_state.sim_sort == "lift" else "secondary",
                width="stretch",
            ):
                st.session_state.sim_sort = "lift"
                st.rerun()

        # Match rules from selected target segment (positive lift)
        recs: list[dict[str, Any]] = []
        if selected_skills and not domain_rules.empty:
            selected_set = {s.lower() for s in selected_skills}
            positive_rules = domain_rules.loc[domain_rules["lift"] > lift_threshold]
            if positive_rules.empty:
                positive_rules = domain_rules.loc[domain_rules["lift"] > 1.0]
            for row in positive_rules.to_dict("records"):
                ants = {s.strip().lower() for s in str(row.get("antecedents_str", "")).split(",") if s.strip()}
                cons = [s.strip() for s in str(row.get("consequents_str", "")).split(",") if s.strip()]
                if ants and ants.issubset(selected_set):
                    new_cons = [c for c in cons if c.lower() not in selected_set]
                    if new_cons:
                        recs.append(
                            {
                                "target": ", ".join(new_cons),
                                "antecedents": str(row.get("antecedents_str", "")),
                                "conf": _to_float(row.get("confidence", 0.0)) * 100.0,
                                "lift": _to_float(row.get("lift", 0.0)),
                                "sup": _to_float(row.get("support", 0.0)) * 100.0,
                                "jobs": _to_int(row.get("support_count", 0)),
                                "tag": str(row.get("con_domains", "Rekomendasi Skill")),
                            }
                        )

        if recs:
            sort_col = "conf" if st.session_state.sim_sort == "confidence" else "lift"
            top_recs = (
                pd.DataFrame(recs)
                .sort_values(by=[sort_col, "lift", "conf"], ascending=False)
                .drop_duplicates(subset=["target"])
                .head(4)
                .to_dict("records")
            )
            grid_cols = st.columns(2)
            for idx, rec in enumerate(top_recs):
                rank_col, acc_col, tag_bg, tag_fg = CARD_THEMES[idx % len(CARD_THEMES)]
                target_txt = escape(str(rec["target"]))
                tag_txt = escape(str(rec["tag"]))
                ant_txt = escape(str(rec["antecedents"]))
                conf_val = float(rec["conf"])
                lift_val = float(rec["lift"])
                sup_val = float(rec["sup"])
                jobs_val = int(rec["jobs"])
                with grid_cols[idx % 2]:
                    st.markdown(
                        f'<div style="background:#F8FAFC; border:1px solid #E2E8F0; border-radius:12px; padding:14px 16px; margin-bottom:10px;">'
                        f'<div style="display:flex; justify-content:space-between; align-items:center; gap:8px; margin-bottom:8px;">'
                        f'<div style="display:flex; align-items:center; gap:8px;">'
                        f'<span style="background:{rank_col}; color:#FFF; font-family:\'JetBrains Mono\',monospace; font-size:11.5px; font-weight:700; padding:2px 8px; border-radius:6px;">#{idx+1}</span>'
                        f'<span style="font-size:15px; font-weight:700; color:#0F172A;">{target_txt}</span>'
                        f'</div>'
                        f'<span style="background:{tag_bg}; color:{tag_fg}; font-size:11px; font-weight:600; padding:3px 9px; border-radius:999px;">{tag_txt}</span>'
                        f'</div>'
                        f'<div style="display:flex; gap:12px; font-size:12.5px; margin-bottom:8px;">'
                        f'<span style="font-weight:700; color:{acc_col};">Confidence: {conf_val:.1f}%</span>'
                        f'<span style="font-weight:700; color:#0F172A;">Lift: {lift_val:.2f}x</span>'
                        f'<span style="color:#475569;">Support: {sup_val:.1f}% ({jobs_val} job)</span>'
                        f'</div>'
                        f'<div style="height:6px; border-radius:999px; background:#E2E8F0; overflow:hidden; margin-bottom:8px;">'
                        f'<div style="height:100%; width:{min(100.0, conf_val):.1f}%; background:{rank_col}; border-radius:999px;"></div>'
                        f'</div>'
                        f'<div style="font-size:12.5px; color:#334155; line-height:1.45;">'
                        f'Kandidat dengan penguasaan <strong>{ant_txt}</strong> memiliki peluang {conf_val:.1f}% membutuhkan <strong>{target_txt}</strong>.'
                        f'</div>'
                        f'</div>',
                        unsafe_allow_html=True,
                    )
        else:
            st.info(
                "Belum ada rekomendasi yang cocok dengan kombinasi skill & threshold saat ini. "
                "Coba pilih skill lain atau klik salah satu preset di bawah."
            )

    # --- Kartu Tengah: Preset Simulasi Cepat ---
    with st.container(border=True):
        st.markdown("#### Preset Simulasi Cepat Jalur SE & Data Science (1-Klik Contoh Profil Kandidat)")
        st.caption("Uji cepat kombinasi keahlian untuk profil Web Frontend, Cloud & DevOps, serta Data Science & AI.")
        p_cols = st.columns(3)
        for i, preset in enumerate(PRESETS):
            with p_cols[i]:
                st.markdown(
                    f'<div style="background:#F8FAFC; border:1px solid #E2E8F0; border-radius:11px; padding:13px 14px; margin-bottom:8px;">'
                    f'<div style="font-size:14px; font-weight:700; color:#0F172A; margin-bottom:4px;">{escape(preset["title"])}</div>'
                    f'<div style="font-family:\'JetBrains Mono\',monospace; font-size:12px; font-weight:600; color:#2563EB; margin-bottom:4px;">{escape(preset["input_label"])}</div>'
                    f'<div style="font-size:12px; color:#475569; line-height:1.45;">{escape(preset["output_summary"])}</div>'
                    f'</div>',
                    unsafe_allow_html=True,
                )
                st.button(
                    "Coba Preset",
                    icon=":material/arrow_forward:",
                    key=f"preset_{preset['id']}",
                    width="stretch",
                    on_click=_apply_preset,
                    args=(preset["domain"], preset["skills"]),
                )

    # --- Kartu Bawah: Ringkasan Implikasi Strategis ---
    st.markdown(
        """
        <div style="background:#FFFFFF; border:1px solid #E2E8F0; border-radius:14px; padding:18px 20px; margin-top:4px; box-shadow:0 2px 8px rgba(15,23,42,.04);">
          <div style="font-size:16px; font-weight:700; color:#0F172A;">Ringkasan Implikasi Strategis Jalur SE &amp; Data Science (Tahap 6 CRISP-DM &mdash; Deployment Insights)</div>
          <div style="font-size:12.5px; color:#475569; margin:4px 0 14px;">Rekomendasi berbasis bukti (N = 1.686 transaksi bersih &times; 109 skill) bagi kurikulum kampus, pencari kerja, dan rekruter</div>
          <div style="display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:14px;">
            <div style="background:#EFF6FF; border:1px solid #BFDBFE; border-radius:12px; padding:15px 16px;">
              <div style="display:flex; align-items:center; gap:7px; font-size:13.5px; font-weight:700; color:#1D4ED8; margin-bottom:6px;">
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 19.5v-15A2.5 2.5 0 0 1 6.5 2H20v20H6.5a2.5 2.5 0 0 1 0-5H20"/></svg>
                <span>1. Kurikulum Inti Perguruan Tinggi</span>
              </div>
              <div style="font-size:12.5px; color:#334155; line-height:1.5;">Wajibkan penguasaan skill fondasi ber-Support tertinggi pada lowongan SE &amp; DS: Git (36,6%), JavaScript (33,3%), Python (31,2%), REST API (30,2%), SQL (29,4%), dan PostgreSQL (26,3%).</div>
            </div>
            <div style="background:#F5F3FF; border:1px solid #DDD6FE; border-radius:12px; padding:15px 16px;">
              <div style="display:flex; align-items:center; gap:7px; font-size:13.5px; font-weight:700; color:#6D28D9; margin-bottom:6px;">
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><polygon points="12 2 2 7 12 12 22 7 12 2"/><polyline points="2 17 12 22 22 17"/><polyline points="2 12 12 17 22 12"/></svg>
                <span>2. Modul Peminatan Paket Spesialis (Niche)</span>
              </div>
              <div style="font-size:12.5px; color:#334155; line-height:1.5;">Hindari mengajarkan tool secara terisolasi. Pasar merekrut dalam bundel ekosistem: PyTorch &harr; TensorFlow (Lift 32,20x Niche / 7,58x DS), Ansible &harr; Terraform (12,32x SE), Swift &rarr; iOS (11,87x), &amp; C# &harr; .NET (8,47x).</div>
            </div>
            <div style="background:#ECFDF5; border:1px solid #A7F3D0; border-radius:12px; padding:15px 16px;">
              <div style="display:flex; align-items:center; gap:7px; font-size:13.5px; font-weight:700; color:#047857; margin-bottom:6px;">
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><circle cx="18" cy="5" r="3"/><circle cx="6" cy="12" r="3"/><circle cx="18" cy="19" r="3"/><line x1="8.59" y1="13.51" x2="15.42" y2="17.49"/><line x1="15.41" y1="6.51" x2="8.59" y2="10.49"/></svg>
                <span>3. Daya Saing Lintas Domain (T-Shaped)</span>
              </div>
              <div style="font-size:12.5px; color:#334155; line-height:1.5;">Sebanyak 774 dari 1.602 Strong Rules (48,3%) bersifat lintas domain. Talenta yang menggabungkan pemrograman inti dengan Cloud/Database (mis. Python + SQL + ETL/AWS atau React + Node.js + PostgreSQL) paling diminati.</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # --- Kartu Kurasi Rules Pilihan & Implikasi Bisnis ---
    st.markdown(
        """
        <div style="background:#FFFFFF; border:1px solid #E2E8F0; border-radius:14px; padding:18px 20px; margin-top:14px; box-shadow:0 2px 8px rgba(15,23,42,.04);">
          <div style="font-size:16px; font-weight:700; color:#0F172A;">Kurasi Rules Pilihan, Makna Statistik &amp; Implikasi Bisnis (Ringkasan BAB IV &amp; Presentasi)</div>
          <div style="font-size:12.5px; color:#475569; margin:4px 0 14px;">Dari 3.946 rules hasil Apriori, dipilih perwakilan Core, Spesialis SE/DS, Cross-Domain, serta contoh aturan ditolak (Lift &lt; 1) beserta dampak nyatanya bagi portal kerja, kampus, dan industri</div>
          <div style="overflow-x:auto;">
            <table style="width:100%; border-collapse:collapse; font-size:12.5px; color:#334155;">
              <thead>
                <tr>
                  <th style="text-align:left; padding:10px 12px; font-size:11px; font-weight:700; color:#475569; background:#F8FAFC; border-top:1px solid #E2E8F0; border-bottom:1px solid #E2E8F0;">KELOMPOK &amp; RULE TERPILIH</th>
                  <th style="text-align:left; padding:10px 12px; font-size:11px; font-weight:700; color:#475569; background:#F8FAFC; border-top:1px solid #E2E8F0; border-bottom:1px solid #E2E8F0;">METRIK (SUP / CONF / LIFT)</th>
                  <th style="text-align:left; padding:10px 12px; font-size:11px; font-weight:700; color:#475569; background:#F8FAFC; border-top:1px solid #E2E8F0; border-bottom:1px solid #E2E8F0;">ARTI RULE (BAHASA PASAR KERJA)</th>
                  <th style="text-align:left; padding:10px 12px; font-size:11px; font-weight:700; color:#1D4ED8; background:#EFF6FF; border-top:1px solid #E2E8F0; border-bottom:1px solid #E2E8F0;">IMPLIKASI BISNIS &amp; KEPUTUSAN NYATA</th>
                </tr>
              </thead>
              <tbody>
                <tr>
                  <td style="padding:11px 12px; font-weight:600; color:#0F172A; border-bottom:1px solid #F1F5F9;">Core (ALL)<br/><span style="color:#2563EB;">React &rarr; JavaScript</span></td>
                  <td style="padding:11px 12px; font-family:'JetBrains Mono',monospace; font-size:11px; color:#0F172A; border-bottom:1px solid #F1F5F9;">Sup 18,6% (313)<br/>Conf 82,2%<br/>Lift 2,46x</td>
                  <td style="padding:11px 12px; border-bottom:1px solid #F1F5F9;">82,2% lowongan yang mensyaratkan React juga mewajibkan JavaScript (arah balik JS &rarr; React hanya 55,7%).</td>
                  <td style="padding:11px 12px; border-bottom:1px solid #F1F5F9;"><strong>Job Portal:</strong> Saran otomatis pelengkap profil JS bagi kandidat React (<em>Smart Profile Completion</em>).<br/><strong>Kampus:</strong> Wajibkan penguasaan JS sebelum kelas React.</td>
                </tr>
                <tr>
                  <td style="padding:11px 12px; font-weight:600; color:#0F172A; border-bottom:1px solid #F1F5F9;">Core Workflow (ALL)<br/><span style="color:#2563EB;">REST API &rarr; Git</span></td>
                  <td style="padding:11px 12px; font-family:'JetBrains Mono',monospace; font-size:11px; color:#0F172A; border-bottom:1px solid #F1F5F9;">Sup 18,6% (313)<br/>Conf 61,5%<br/>Lift 1,68x</td>
                  <td style="padding:11px 12px; border-bottom:1px solid #F1F5F9;">Mayoritas lowongan pengembang API menuntut standar kontrol versi Git untuk kolaborasi tim produksi.</td>
                  <td style="padding:11px 12px; border-bottom:1px solid #F1F5F9;"><strong>Kurikulum:</strong> Proyek pengembangan API mahasiswa wajib memakai alur Git/GitHub, bukan sekadar <em>coding</em> lokal.</td>
                </tr>
                <tr>
                  <td style="padding:11px 12px; font-weight:600; color:#0F172A; border-bottom:1px solid #F1F5F9;">Spesialis SE (DevOps)<br/><span style="color:#059669;">Ansible &harr; Terraform</span></td>
                  <td style="padding:11px 12px; font-family:'JetBrains Mono',monospace; font-size:11px; color:#0F172A; border-bottom:1px solid #F1F5F9;">Sup 3,2% (44)<br/>Conf 67,7%<br/>Lift 12,32x</td>
                  <td style="padding:11px 12px; border-bottom:1px solid #F1F5F9;">Lowongan DevOps/IaC mencari otomasi infrastruktur sebagai satu bundel erat (12,32x lebih kuat dari kebetulan).</td>
                  <td style="padding:11px 12px; border-bottom:1px solid #F1F5F9;"><strong>Job Portal:</strong> Terapkan <em>Search Expansion</em> (cari lowongan Terraform ikut merekomendasikan kandidat Ansible).<br/><strong>Bootcamp:</strong> Paket kursus bundling IaC.</td>
                </tr>
                <tr>
                  <td style="padding:11px 12px; font-weight:600; color:#0F172A; border-bottom:1px solid #F1F5F9;">Spesialis SE (Mobile)<br/><span style="color:#059669;">Swift &rarr; iOS</span></td>
                  <td style="padding:11px 12px; font-family:'JetBrains Mono',monospace; font-size:11px; color:#0F172A; border-bottom:1px solid #F1F5F9;">Sup 3,6% (50)<br/>Conf 89,3%<br/>Lift 11,87x</td>
                  <td style="padding:11px 12px; border-bottom:1px solid #F1F5F9;">Hampir 9 dari 10 lowongan Swift berpasangan langsung dengan pengembangan ekosistem iOS native.</td>
                  <td style="padding:11px 12px; border-bottom:1px solid #F1F5F9;"><strong>Rekruter / HR:</strong> Otomatiskan <em>auto-tag</em> dan filter ATS spesialis mobile agar penyaringan CV lebih presisi.</td>
                </tr>
                <tr>
                  <td style="padding:11px 12px; font-weight:600; color:#0F172A; border-bottom:1px solid #F1F5F9;">Spesialis DS (AI)<br/><span style="color:#7C3AED;">PyTorch &rarr; TensorFlow</span></td>
                  <td style="padding:11px 12px; font-family:'JetBrains Mono',monospace; font-size:11px; color:#0F172A; border-bottom:1px solid #F1F5F9;">Sup 12,2% (38 DS)<br/>Conf 97,4%<br/>Lift 7,58x (32,2x Niche)</td>
                  <td style="padding:11px 12px; border-bottom:1px solid #F1F5F9;">97,4% lowongan DS yang menyebut PyTorch juga mencantumkan TensorFlow sebagai standar ganda Deep Learning.</td>
                  <td style="padding:11px 12px; border-bottom:1px solid #F1F5F9;"><strong>Pencari Kerja DS/AI:</strong> Menguasai dua <em>framework</em> DL sekaligus meningkatkan kecocokan CV terhadap lowongan AI.</td>
                </tr>
                <tr>
                  <td style="padding:11px 12px; font-weight:600; color:#0F172A; border-bottom:1px solid #F1F5F9;">Cross-Domain (ALL)<br/><span style="color:#2563EB;">Data Warehouse &rarr; ETL / ELT</span></td>
                  <td style="padding:11px 12px; font-family:'JetBrains Mono',monospace; font-size:11px; color:#0F172A; border-bottom:1px solid #F1F5F9;">Sup 3,2% (54)<br/>Conf 78,3%<br/>Lift 10,23x</td>
                  <td style="padding:11px 12px; border-bottom:1px solid #F1F5F9;">Kebutuhan desain gudang data hampir selalu disertai kemampuan membangun <em>pipeline</em> ekstraksi dan transformasi data.</td>
                  <td style="padding:11px 12px; border-bottom:1px solid #F1F5F9;"><strong>Kampus &amp; Perusahaan:</strong> Susun jalur peminatan <em>Data Engineering</em> yang memadukan basis data analitik &amp; orkestrasi ETL.</td>
                </tr>
                <tr>
                  <td style="padding:11px 12px; font-weight:600; color:#0F172A;">Aturan Ditolak (Lift &lt; 1)<br/><span style="color:#E11D48;">Python &harr; JavaScript</span></td>
                  <td style="padding:11px 12px; font-family:'JetBrains Mono',monospace; font-size:11px; color:#0F172A;">Sup 9,6% (162)<br/>Conf 30,8%<br/>Lift 0,92x</td>
                  <td style="padding:11px 12px;">Meski sama-sama populer, keduanya jarang berpasangan dibanding peluang acak (terpisah kubu Data/AI vs Frontend).</td>
                  <td style="padding:11px 12px;"><strong>Job Portal (<em>Recruiter Validation</em>):</strong> Cegah sistem menyarankan kombinasi ini sebagai paket wajib; hindari syarat lowongan tidak realistis.</td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
