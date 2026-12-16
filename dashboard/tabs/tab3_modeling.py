from html import escape
import math
from typing import Any

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st


SEGMENT_KEYS = {
    "ALL": "ALL",
    "SE": "SE",
    "DS": "DS",
    "NICHE": "ALL",
}
CORE_SKILLS = [
    ("React", "React"),
    ("JS", "JavaScript"),
    ("Git", "Git"),
    ("REST API", "REST API"),
    ("Postgres", "PostgreSQL"),
    ("MySQL", "MySQL"),
]
RULE_COLORS = {
    "High Lift (≥5x)": "#7C3AED",
    "High Lift (4x–5x)": "#10B981",
    "Core Rules (Sup ≥8%)": "#2563EB",
    "Core / Moderate Positive": "#0D9488",
    "Di Bawah Conf 50% / Lift < 1": "#E11D48",
}


def _number(value: int) -> str:
    return f"{value:,}".replace(",", ".")


def _decimal(value: float, digits: int = 2) -> str:
    return f"{value:.{digits}f}".replace(".", ",")


def _percent(value: float) -> str:
    return f"{value * 100:.1f}".replace(".", ",") + "%"


def _sensitivity_for_segment(summary: dict, segment_id: str) -> list[dict]:
    segment_key = SEGMENT_KEYS.get(segment_id, "ALL")
    rows = summary.get("sensitivity_table", [])
    matching = [
        row
        for row in rows
        if str(row.get("Segmen", "")).startswith(f"{segment_key} (")
    ]
    if not matching:
        matching = [
            row
            for row in rows
            if str(row.get("Segmen", "")).startswith("ALL (")
        ]
    return sorted(matching, key=lambda row: row["min_support"], reverse=True)


def _transactions(df_clean: pd.DataFrame) -> list[set[str]]:
    if "skills_extracted" not in df_clean.columns:
        return []
    return [
        {skill.strip() for skill in str(value).replace("|", ";").split(";") if skill.strip()}
        for value in df_clean["skills_extracted"].fillna("")
    ]


def _pair_metrics(
    transactions: list[set[str]], antecedent: str, consequent: str
) -> dict | None:
    if not transactions:
        return None
    ant_count = sum(antecedent in row for row in transactions)
    con_count = sum(consequent in row for row in transactions)
    together = sum(antecedent in row and consequent in row for row in transactions)
    if not ant_count or not con_count:
        return None
    total = len(transactions)
    return {
        "support": together / total,
        "support_count": together,
        "confidence": together / ant_count,
        "lift": (together * total) / (ant_count * con_count),
    }


def _to_float(value: Any, default: float = 0.0) -> float:
    return default if value is None else float(value)


def _to_int(value: Any, default: int = 0) -> int:
    return default if value is None else int(value)


def _rule_category(row: Any) -> str:
    confidence = _to_float(row.get("confidence", 0))
    lift = _to_float(row.get("lift", 0))
    support = _to_float(row.get("support", 0))
    if confidence < 0.5 or lift < 1:
        return "Di Bawah Conf 50% / Lift < 1"
    if lift >= 5:
        return "High Lift (≥5x)"
    if lift >= 4:
        return "High Lift (4x–5x)"
    if support >= 0.08:
        return "Core Rules (Sup ≥8%)"
    return "Core / Moderate Positive"


def _combined_rules(
    rules_raw: pd.DataFrame,
    rules_niche: pd.DataFrame,
    segment_id: str,
) -> pd.DataFrame:
    parts = []
    if not rules_raw.empty:
        main_rules = rules_raw.copy()
        main_rules["dataset_source"] = "Rules diekspor"
        parts.append(main_rules)
    if segment_id == "ALL" and not rules_niche.empty:
        niche_rules = rules_niche.copy()
        niche_rules["dataset_source"] = "Niche specialized"
        parts.append(niche_rules)
    if not parts:
        return pd.DataFrame()
    combined = pd.concat(parts, ignore_index=True)
    combined["category_label"] = combined.apply(
        lambda row: (
            "Niche Specialized"
            if row["dataset_source"] == "Niche specialized"
            else _rule_category(row)
        ),
        axis=1,
    )
    return combined


def _format_sup(value: float) -> str:
    decimals = 3 if not math.isclose(value * 100, round(value * 100)) else 2
    return f"{value:.{decimals}f}"


def _kpi_cards(
    summary: dict,
    sensitivity: list[dict],
    rules_raw: pd.DataFrame,
    rules_niche: pd.DataFrame,
    segment_id: str,
    cfg: dict,
) -> tuple[dict, dict | None, float]:
    segment_key = SEGMENT_KEYS.get(segment_id, "ALL")
    is_niche = segment_id == "NICHE"
    segment_metrics = (
        {} if is_niche else summary.get("segment_metrics", {}).get(segment_key, {})
    )
    thresholds = summary.get("thresholds", {})
    niche_cfg = summary.get("niche_scan") or thresholds.get("NICHE_ALL", {})
    segment_thresholds = (
        niche_cfg if is_niche and niche_cfg else thresholds.get(segment_key, {})
    )
    default_support = float(
        segment_metrics.get(
            "min_support",
            segment_thresholds.get("min_support", cfg.get("default_min_sup", 0.03)),
        )
    )
    support_row = next(
        (
            row
            for row in sensitivity
            if math.isclose(float(row["min_support"]), default_support, abs_tol=1e-9)
        ),
        sensitivity[0] if sensitivity else None,
    )

    frequent_itemsets = int(
        segment_metrics.get(
            "frequent_itemsets",
            support_row.get("Frequent_Itemsets", 0) if support_row else 0,
        )
    )
    rules_exported = int(
        len(rules_raw)
        if is_niche
        else segment_metrics.get(
            "rules_exported_conf20",
            support_row.get("Rules_Conf>=0.20", len(rules_raw)) if support_row else len(rules_raw),
        )
    )
    candidate_rules = int(
        support_row.get("Rules_All", rules_exported) if support_row else rules_exported
    )
    strong_rules = int(
        segment_metrics.get(
            "strong_rules",
            (
                (
                    (rules_raw["confidence"] >= 0.5)
                    & (rules_raw["lift"] > 1)
                ).sum()
                if not rules_raw.empty
                else 0
            ),
        )
    )
    cross_domain = int(
        segment_metrics.get(
            "strong_cross_domain",
            (
                (
                    (rules_raw["confidence"] >= 0.5)
                    & (rules_raw["lift"] > 1)
                    & rules_raw.get("is_cross_domain", pd.Series(False, index=rules_raw.index))
                ).sum()
                if not rules_raw.empty
                else 0
            ),
        )
    )
    niche_count = int(
        niche_cfg.get(
            "rules_count",
            summary.get("counts", {}).get("NICHE_specialized_rules", len(rules_niche)),
        )
    )
    niche_min_sup = _to_float(niche_cfg.get("min_support", 0.015), 0.015)
    niche_min_conf = _to_float(niche_cfg.get("min_confidence", 0.6), 0.6)
    niche_min_lift = (
        _to_float(pd.Series(rules_niche["lift"], dtype="float64").min())
        if not rules_niche.empty and "lift" in rules_niche.columns
        else _to_float(niche_cfg.get("min_lift", 3.0), 3.0)
    )
    levels = {
        "L1": int(support_row.get("L1", 0)) if support_row else 0,
        "L2": int(support_row.get("L2", 0)) if support_row else 0,
        "L3": int(support_row.get("L3", 0)) if support_row else 0,
    }
    return (
        {
            "segment_id": segment_id,
            "frequent_itemsets": frequent_itemsets,
            "rules_exported": rules_exported,
            "candidate_rules": candidate_rules,
            "strong_rules": strong_rules,
            "cross_domain": cross_domain,
            "niche_count": niche_count,
            "niche_min_sup": niche_min_sup,
            "niche_min_conf": niche_min_conf,
            "levels": levels,
            "default_support": default_support,
        },
        support_row,
        niche_min_lift,
    )


def _render_kpis(metrics: dict, niche_min_lift: float) -> None:
    sup_fmt = _format_sup(float(metrics["default_support"]))
    niche_sup_pct = f"{float(metrics['niche_min_sup']) * 100:.1f}".rstrip("0").rstrip(".").replace(".", ",")
    niche_conf_pct = f"{round(float(metrics['niche_min_conf']) * 100)}"
    cards = [
        (
            "FREQUENT ITEMSETS",
            _number(metrics["frequent_itemsets"]),
            f"Apriori {metrics['segment_id']} (min_sup={sup_fmt}, max_len=3)",
            "L1: {L1}  L2: {L2}  L3: {L3}".format(**metrics["levels"]),
            "#2563EB",
            "#EFF6FF",
        ),
        (
            "ATURAN DIEKSPOR",
            _number(metrics["rules_exported"]),
            f"Dari {_number(metrics['candidate_rules'])} kandidat aturan asosiasi",
            "Conf ≥ 20%",
            "#0D9488",
            "#ECFDF5",
        ),
        (
            "STRONG RULES (LIFT > 1)",
            _number(metrics["strong_rules"]),
            "Memenuhi Conf ≥ 50% & asosiasi positif",
            f"{_number(metrics['cross_domain'])} Cross-Domain",
            "#2563EB",
            "#EFF6FF",
        ),
        (
            "NICHE SPECIALIZED RULES",
            _number(metrics["niche_count"]),
            f"Paket skill spesialis (sup≥{niche_sup_pct}%, conf≥{niche_conf_pct}%)",
            f"Lift ≥ {_decimal(niche_min_lift, 1)}x",
            "#7C3AED",
            "#F5F3FF",
        ),
    ]
    html_cards = "".join(
        f'<div style="background:#FFFFFF;border:1px solid #E2E8F0;border-radius:14px;padding:15px 16px;min-width:0;box-shadow:0 2px 8px rgba(15,23,42,.04);">'
        f'<div style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:6px;margin-bottom:9px;">'
        f'<span style="font-size:10.5px;font-weight:700;letter-spacing:.04em;color:#475569;border-left:3.5px solid {color};padding-left:8px;">{escape(title)}</span>'
        f'<span style="font-size:10.5px;font-weight:700;padding:3px 8px;border-radius:999px;background:{badge_bg};color:{color};white-space:nowrap;">{escape(badge)}</span>'
        f'</div><div style="font:700 28px \'JetBrains Mono\',monospace;color:#0F172A;line-height:1.15;">{escape(value)}</div>'
        f'<div style="font-size:12px;color:#475569;margin-top:6px;line-height:1.45;">{escape(description)}</div></div>'
        for title, value, description, badge, color, badge_bg in cards
    )
    st.markdown(
        f'<div style="display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px;margin:0 0 16px;">{html_cards}</div>',
        unsafe_allow_html=True,
    )


def _render_sensitivity(sensitivity: list[dict], default_support: float) -> None:
    with st.container(border=True):
        st.markdown("#### Sensitivitas Parameter min_support (0.10 → 0.01)")
        st.caption("Perbandingan jumlah frequent itemsets dan strong rules untuk tiap ambang support.")
        if not sensitivity:
            st.info("Ringkasan sensitivitas belum tersedia untuk segmen ini.")
            return

        ordered = sorted(sensitivity, key=lambda row: row["min_support"], reverse=True)
        supports = [float(row["min_support"]) for row in ordered]
        tick_labels = []
        for support in supports:
            decimals = 3 if not math.isclose(support * 100, round(support * 100)) else 2
            label = f"{support:.{decimals}f}"
            if math.isclose(support, default_support, abs_tol=1e-9):
                label += " *"
            tick_labels.append(label)
        itemsets = [int(row["Frequent_Itemsets"]) for row in ordered]
        strong_rules = [int(row["Rules_Strong(C>=0.5,L>1)"]) for row in ordered]
        max_bar = max([*itemsets, *strong_rules, 1])
        segment_label = str(ordered[0].get("Segmen", ""))
        sample_count_text = segment_label.rsplit("N=", 1)[-1].split(")", 1)[0]
        fallback_count = int(sample_count_text.replace(",", "").replace(".", "") or 0)
        optimal_count = next(
            (
                int(row["min_count"])
                for row in ordered
                if math.isclose(float(row["min_support"]), default_support, abs_tol=1e-9)
            ),
            round(default_support * fallback_count),
        )
        st.markdown(
            f"""
            <div style="padding:10px 13px;margin:0 0 10px;border-radius:9px;background:#EFF6FF;border:1px solid #BFDBFE;color:#1D4ED8;font-size:12px;line-height:1.45;">
              <strong>Titik Optimal (*)</strong> &nbsp; min_support = {_format_sup(default_support)} (≥{_number(optimal_count)} job)
              &nbsp; — keseimbangan antara cakupan frequent itemsets dan kekuatan aturan.
            </div>
            """,
            unsafe_allow_html=True,
        )
        fig = go.Figure()
        itemset_colors = [
            "#1D4ED8" if math.isclose(value, default_support, abs_tol=1e-9) else "#93C5FD"
            for value in supports
        ]
        strong_colors = [
            "#059669" if math.isclose(value, default_support, abs_tol=1e-9) else "#5EEAD4"
            for value in supports
        ]
        fig.add_bar(
            name="Frequent Itemsets",
            x=tick_labels,
            y=itemsets,
            marker_color=itemset_colors,
            text=itemsets,
            textposition="outside",
            cliponaxis=False,
        )
        fig.add_bar(
            name="Strong Rules",
            x=tick_labels,
            y=strong_rules,
            marker_color=strong_colors,
            text=strong_rules,
            textposition="outside",
            cliponaxis=False,
        )
        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            barmode="group",
            bargap=0.22,
            bargroupgap=0.10,
            height=310,
            margin=dict(l=8, r=8, t=22, b=58),
            legend=dict(orientation="h", y=-0.26, x=0, font=dict(color="#334155", size=11.5)),
            xaxis=dict(
                title=None,
                type="category",
                categoryorder="array",
                categoryarray=tick_labels,
                tickfont=dict(size=11, color="#334155"),
            ),
            yaxis=dict(
                title=None,
                range=[0, max_bar * 1.18],
                showgrid=True,
                gridcolor="#E2E8F0",
                tickfont=dict(size=11, color="#475569"),
                zeroline=False,
            ),
            font=dict(color="#0F172A", size=11.5),
        )
        st.plotly_chart(fig, width="stretch", key="model_sensitivity")
        st.caption("Bar kiri: Frequent Itemsets  •  Bar kanan: Strong Rules (Conf ≥50%, Lift >1)")


def _rules_for_scatter(
    rules_raw: pd.DataFrame,
    rules_niche: pd.DataFrame,
    comparison_rules: pd.DataFrame,
    track_id: str,
    segment_id: str,
) -> pd.DataFrame:
    parts = []
    if not rules_raw.empty:
        active = rules_raw.copy()
        active["Dataset"] = "Jalur aktif"
        parts.append(active)
    if segment_id == "ALL" and not rules_niche.empty:
        niche = rules_niche.copy()
        niche["Dataset"] = "Niche"
        parts.append(niche)
    if not parts:
        return pd.DataFrame()

    rules = pd.concat(parts, ignore_index=True)
    rules = rules.drop_duplicates(
        subset=["antecedents_str", "consequents_str", "support", "confidence", "lift", "Dataset"]
    )
    rules["Kategori"] = rules.apply(_rule_category, axis=1)
    rules.loc[rules["Dataset"] == "Niche", "Kategori"] = rules.loc[
        rules["Dataset"] == "Niche", "lift"
    ].map(lambda lift: "High Lift (≥5x)" if lift >= 5 else "High Lift (4x–5x)")
    return rules


def _render_scatter(
    rules_raw: pd.DataFrame,
    rules_niche: pd.DataFrame,
    comparison_rules: pd.DataFrame,
    df_clean: pd.DataFrame,
    track_id: str,
    segment_id: str,
) -> None:
    with st.container(border=True):
        st.markdown("#### Scatter Plot Evaluasi: Support vs Confidence (Warna = Lift)")
        st.caption("Setiap titik merepresentasikan aturan asosiasi; hover untuk melihat metrik dan pasangan skill.")
        rules = _rules_for_scatter(
            rules_raw, rules_niche, comparison_rules, track_id, segment_id
        )
        if rules.empty:
            st.info("Tidak ada rules untuk diplot.")
            return

        sup_min = float(pd.Series(rules["support"], dtype="float64").min())
        sup_max = float(pd.Series(rules["support"], dtype="float64").max())
        x_min = max(0.0, round(sup_min * 0.85, 3))
        x_max = max(0.12, round(sup_max * 1.12, 2))

        fig = px.scatter(
            rules,
            x="support",
            y="confidence",
            color="Kategori",
            color_discrete_map=RULE_COLORS,
            size="support_count" if "support_count" in rules.columns else None,
            size_max=13,
            hover_data={
                "antecedents_str": True,
                "consequents_str": True,
                "lift": ":.2f",
                "Dataset": True,
                "support_count": True if "support_count" in rules.columns else False,
            },
            labels={
                "support": f"Support ({x_min:.0%} → {x_max:.0%})",
                "confidence": "Confidence",
                "Kategori": "Kategori Rule",
            },
            opacity=0.80,
        )
        fig.add_hline(
            y=0.5,
            line_dash="dash",
            line_color="#E11D48",
            annotation_text="Conf = 50%",
            annotation_position="bottom right",
            annotation_font_color="#E11D48",
        )

        transactions = _transactions(df_clean)
        named_pairs = [
            ("PyTorch", "TensorFlow", "PyTorch ↔ TensorFlow"),
            ("React", "JavaScript", "React → JS"),
            ("C#", ".NET", "C# → .NET"),
            ("MySQL", "PostgreSQL", "MySQL → PostgreSQL"),
            ("Python", "JavaScript", "Python ↔ JS"),
        ]
        annotation_offsets = [(62, 10), (-36, -28), (-18, 30), (10, 28), (24, -26)]
        for (antecedent, consequent, label), (ax, ay) in zip(named_pairs, annotation_offsets):
            metrics = _pair_metrics(transactions, antecedent, consequent)
            if not metrics or not x_min <= metrics["support"] <= x_max:
                continue
            fig.add_annotation(
                x=metrics["support"],
                y=metrics["confidence"],
                text=label,
                showarrow=True,
                arrowhead=1,
                ax=ax,
                ay=ay,
                bgcolor="rgba(255,255,255,0.95)",
                bordercolor="#CBD5E1",
                borderpad=4,
                font=dict(size=10.5, color="#0F172A"),
            )
        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            height=340,
            margin=dict(l=12, r=12, t=14, b=50),
            legend=dict(orientation="h", y=-0.3, x=0, font=dict(size=11, color="#334155")),
            xaxis=dict(range=[x_min, x_max], tickformat=".0%", gridcolor="#E2E8F0", tickfont=dict(size=11, color="#475569"), zeroline=False),
            yaxis=dict(range=[0.18, 1.08], tickformat=".0%", gridcolor="#E2E8F0", tickfont=dict(size=11, color="#475569"), zeroline=False),
            font=dict(color="#0F172A", size=11.5),
            hovermode="closest",
        )
        st.plotly_chart(fig, width="stretch", key="model_support_confidence")
        legend_html = "".join(
            f'<span style="display:inline-flex;align-items:center;gap:5px;padding:4px 10px;margin:2px;border-radius:999px;background:{color}16;color:{color};font-size:11px;font-weight:600;">'
            f'<i style="width:7px;height:7px;border-radius:50%;background:{color};"></i>{escape(label)}</span>'
            for label, color in [
                ("Ungu/Hijau: High Lift (≥4x)", "#7C3AED"),
                ("Biru: Core Rules (Sup ≥8%)", "#2563EB"),
                ("Merah: Conf <50% / Lift <1", "#E11D48"),
            ]
        )
        st.markdown(legend_html, unsafe_allow_html=True)


def _render_heatmap(df_clean: pd.DataFrame) -> None:
    with st.container(border=True):
        st.markdown("#### Heatmap Asosiasi 1 - 1 (Confidence % pada Core Skills)")
        st.caption("Baris (Antecedent X) - Kolom (Consequent Y); confidence dihitung langsung dari transaksi.")
        transactions = _transactions(df_clean)
        labels = [label for label, _ in CORE_SKILLS]
        skills = [skill for _, skill in CORE_SKILLS]
        confidence_matrix = []
        count_matrix = []
        text_matrix = []
        for antecedent in skills:
            row_values = []
            row_counts = []
            row_text = []
            for consequent in skills:
                metrics = (
                    None
                    if antecedent == consequent
                    else _pair_metrics(transactions, antecedent, consequent)
                )
                value = metrics["confidence"] if metrics else None
                row_values.append(value)
                row_counts.append(metrics["support_count"] if metrics else 0)
                row_text.append("—" if value is None else _percent(value))
            confidence_matrix.append(row_values)
            count_matrix.append(row_counts)
            text_matrix.append(row_text)

        fig = go.Figure(
            data=go.Heatmap(
                z=confidence_matrix,
                x=labels,
                y=labels,
                zmin=0,
                zmax=1,
                colorscale=[
                    [0, "#EFF6FF"],
                    [0.35, "#93C5FD"],
                    [0.7, "#3B82F6"],
                    [1, "#1D4ED8"],
                ],
                text=text_matrix,
                texttemplate="%{text}",
                customdata=count_matrix,
                colorbar=dict(title="Conf.", tickformat=".0%", thickness=9, len=0.78),
                hovertemplate="Antecedent: %{y}<br>Consequent: %{x}<br>Confidence: %{z:.1%}<br>Co-occur: %{customdata} jobs<extra></extra>",
            )
        )
        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            height=310,
            margin=dict(l=4, r=20, t=6, b=36),
            xaxis=dict(title="Kolom (Consequent Y)", side="bottom", tickfont=dict(size=11, color="#334155")),
            yaxis=dict(title="Baris (Antecedent X)", autorange="reversed", tickfont=dict(size=11, color="#334155")),
            font=dict(color="#0F172A", size=11),
        )
        st.plotly_chart(fig, width="stretch", key="model_core_heatmap")


def _exact_rule(rules: pd.DataFrame, antecedent: str, consequent: str) -> dict[str, Any] | None:
    if rules.empty:
        return None
    matched = rules.loc[
        rules["antecedents_str"].str.strip().eq(antecedent)
        & rules["consequents_str"].str.strip().eq(consequent)
    ]
    if matched.empty:
        return None
    return {str(k): v for k, v in matched.iloc[0].to_dict().items()}


def _rule_detail(rule: dict[str, Any] | None) -> str:
    if rule is None:
        return "tidak tersedia"
    return f"Conf {_percent(_to_float(rule['confidence']))}, Lift {_decimal(_to_float(rule['lift']), 2)}x"


def _render_insights(
    df_clean: pd.DataFrame,
    comparison_rules: pd.DataFrame,
    track_id: str,
) -> None:
    transactions = _transactions(df_clean)
    react_to_js = _pair_metrics(transactions, "React", "JavaScript")
    js_to_react = _pair_metrics(transactions, "JavaScript", "React")
    swift_to_ios = _pair_metrics(transactions, "Swift", "iOS")
    ios_to_swift = _pair_metrics(transactions, "iOS", "Swift")

    def direction(label: str, metrics: dict | None) -> str:
        value = _percent(metrics["confidence"]) if metrics else "—"
        return f"<strong>{escape(label)}</strong> {value}"

    asymmetry = (
        direction("React → JavaScript:", react_to_js)
        + " &nbsp;vs&nbsp; "
        + direction("JavaScript → React:", js_to_react)
        + "<br/>"
        + direction("Swift → iOS:", swift_to_ios)
        + " &nbsp;vs&nbsp; "
        + direction("iOS → Swift:", ios_to_swift)
        + "<br/><span style=\"color:#64748B;\">Support pasangan sama, tetapi confidence bergantung pada arah aturan.</span>"
    )

    python_js = (
        _rule_detail(_exact_rule(comparison_rules, "Python", "JavaScript")),
        _rule_detail(_exact_rule(comparison_rules, "JavaScript", "Python")),
    )
    sql_js = (
        _rule_detail(_exact_rule(comparison_rules, "SQL", "JavaScript")),
        _rule_detail(_exact_rule(comparison_rules, "JavaScript", "SQL")),
    )
    source_label = "Jalur A (SE & DS)"
    substitution = (
        f"<strong>Python ↔ JavaScript</strong>: {escape(python_js[0])} vs {escape(python_js[1])}.<br/>"
        f"<strong>SQL ↔ JavaScript</strong>: {escape(sql_js[0])} vs {escape(sql_js[1])}.<br/>"
        f"<span style=\"color:#64748B;\">Contoh metrik berasal dari {source_label}; lift &lt;1 berarti ko-kemunculan di bawah ekspektasi independen.</span>"
    )

    insight_cards = [
        (
            "1. Asimetri Confidence (A ⇒ B ≠ B ⇒ A)",
            asymmetry,
            "#EFF6FF",
            "#2563EB",
        ),
        (
            "2. Jebakan Support Tinggi namun Lift < 1 (Substitusi)",
            substitution,
            "#FFF1F2",
            "#E11D48",
        ),
    ]
    cards_html = "".join(
        f'<div style="padding:14px 16px;border-radius:10px;background:{bg};border-left:3.5px solid {color};margin-bottom:10px;">'
        f'<div style="font-size:13.5px;font-weight:700;color:{color};margin-bottom:6px;">{escape(title)}</div>'
        f'<div style="font-size:12.5px;color:#334155;line-height:1.55;">{body}</div></div>'
        for title, body, bg, color in insight_cards
    )
    with st.container(border=True):
        st.markdown("#### Temuan Evaluasi Kritis: Asimetri Arah & Jebakan Lift < 1")
        st.caption("Interpretasi arah aturan & penyaringan aturan semu (spurious/substitusi) pada Apriori.")
        st.markdown(cards_html, unsafe_allow_html=True)


def _render_rules_table(rules: pd.DataFrame, track_id: str, segment_id: str) -> None:
    with st.container(border=True):
        st.markdown("#### Tabel Eksplorasi Association Rules Lengkap")
        st.caption(f"{_number(len(rules))} rules; tabel dapat diurutkan melalui header kolom.")
        if rules.empty:
            st.info("Tidak ada association rules untuk ditampilkan.")
            return

        rows = rules.copy()
        rows = rows.sort_values(
            ["support_count", "confidence", "lift"],
            ascending=[False, False, False],
            kind="stable",
        )
        def badge(row: Any) -> str:
            if row["dataset_source"] == "Niche specialized":
                return "Niche Specialized"
            lift_val = _to_float(row["lift"])
            conf_val = _to_float(row["confidence"])
            if lift_val < 1:
                return "Lift < 1 (Substitusi)"
            if lift_val >= 4:
                return "High-Lift Stack"
            if bool(row.get("is_cross_domain", False)) and conf_val >= 0.5:
                return "Core Cross-Domain"
            if conf_val >= 0.5:
                return "Core Intra-Domain"
            return "Moderate Positive"

        category_series = rows.apply(badge, axis=1)
        base_cols = {
            "ANTECEDENTS (X)": rows["antecedents_str"],
            "CONSEQUENTS (Y)": rows["consequents_str"],
            "PASANGAN DOMAIN": rows["domain_pair"].fillna("—"),
            "SUPPORT": rows.apply(
                lambda row: (
                    f"{_percent(_to_float(row['support']))} "
                    f"({_number(_to_int(row['support_count']))})"
                ),
                axis=1,
            ),
            "CONF": rows["confidence"].map(lambda value: _percent(_to_float(value))),
            "LIFT": rows["lift"].map(lambda value: f"{_decimal(_to_float(value), 2)}x"),
            "CONV": rows["conviction"].map(
                lambda value: "∞" if math.isinf(_to_float(value)) else _decimal(_to_float(value), 2)
            ),
        }
        export_table = pd.DataFrame({**base_cols, "KATEGORI RULE": category_series})
        display_table = pd.DataFrame(
            {**base_cols, "KATEGORI RULE": category_series.map(lambda label: [label])}
        )
        header_col, download_col = st.columns([4, 1])
        with header_col:
            st.caption("Sorting tersedia di header; gunakan toolbar tabel untuk mencari rules.")
        with download_col:
            st.download_button(
                "Unduh CSV",
                data=export_table.to_csv(index=False).encode("utf-8-sig"),
                file_name=f"association_rules_{track_id}_{segment_id}.csv",
                mime="text/csv",
                width="stretch",
                icon=":material/download:",
            )
        st.dataframe(
            display_table,
            width="stretch",
            hide_index=True,
            height=420,
            column_config={
                "ANTECEDENTS (X)": st.column_config.TextColumn(width=125),
                "CONSEQUENTS (Y)": st.column_config.TextColumn(width=125),
                "PASANGAN DOMAIN": st.column_config.TextColumn(width=170),
                "SUPPORT": st.column_config.TextColumn(width=104),
                "CONF": st.column_config.TextColumn(width=68),
                "LIFT": st.column_config.TextColumn(width=66),
                "CONV": st.column_config.TextColumn(width=64),
                "KATEGORI RULE": st.column_config.MultiselectColumn(
                    width=180,
                    options=[
                        "Niche Specialized",
                        "Lift < 1 (Substitusi)",
                        "High-Lift Stack",
                        "Core Cross-Domain",
                        "Core Intra-Domain",
                        "Moderate Positive",
                    ],
                    color=[
                        "#7C3AED",
                        "#E11D48",
                        "#6D28D9",
                        "#2563EB",
                        "#059669",
                        "#D97706",
                    ],
                ),
            },
        )


def render_tab3(
    rules_raw: pd.DataFrame,
    rules_niche: pd.DataFrame,
    comparison_rules: pd.DataFrame,
    df_clean: pd.DataFrame,
    model_summary: dict,
    track_id: str,
    segment_id: str,
    cfg: dict,
) -> None:
    """Render the interactive Apriori evaluation tab."""
    sensitivity = _sensitivity_for_segment(model_summary, segment_id)
    metrics, _, niche_min_lift = _kpi_cards(
        model_summary,
        sensitivity,
        rules_raw,
        rules_niche,
        segment_id,
        cfg,
    )
    _render_kpis(metrics, niche_min_lift)

    first_left, first_right = st.columns(2)
    with first_left:
        _render_sensitivity(sensitivity, metrics["default_support"])
    with first_right:
        _render_scatter(
            rules_raw,
            rules_niche,
            comparison_rules,
            df_clean,
            track_id,
            segment_id,
        )

    second_left, second_right = st.columns(2)
    with second_left:
        _render_heatmap(df_clean)
    with second_right:
        _render_insights(df_clean, comparison_rules, track_id)

    st.markdown("")
    _render_rules_table(
        _combined_rules(rules_raw, rules_niche, segment_id),
        track_id,
        segment_id,
    )


