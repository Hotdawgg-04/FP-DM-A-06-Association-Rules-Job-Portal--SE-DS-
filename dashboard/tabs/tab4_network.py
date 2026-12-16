import math
from html import escape
from typing import Any

import networkx as nx
import pandas as pd
import plotly.graph_objects as go
import streamlit as st


COMMUNITY_COLORS = {
    "Programming & Web": "#3B82F6",
    "Databases": "#10B981",
    "Cloud, DevOps & Infra": "#14B8A6",
    "Data Science & AI": "#A855F7",
}
COMMUNITY_LAYOUT = {
    "Programming & Web": {
        "center": (-1.34, 0.94),
        "label": "KOMUNITAS WEB & API",
        "fill": "rgba(37,99,235,.10)",
    },
    "Data Science & AI": {
        "center": (1.34, 0.94),
        "label": "KOMUNITAS DATA SCIENCE & AI",
        "fill": "rgba(124,58,237,.12)",
    },
    "Databases": {
        "center": (-1.34, -0.94),
        "label": "DB & CLOUD DEVOPS",
        "fill": "rgba(13,148,136,.12)",
    },
    "Cloud, DevOps & Infra": {
        "center": (1.34, -0.94),
        "label": "CLOUD, DEVOPS & INFRA",
        "fill": "rgba(217,119,6,.10)",
    },
}
DATABASE_SKILLS = {
    "bigquery",
    "mongodb",
    "mysql",
    "nosql",
    "postgresql",
    "redis",
    "sql",
    "sql server",
    "sqlite",
}
DATA_SCIENCE_SKILLS = {
    "artificial intelligence",
    "generative ai / llm",
    "machine learning",
    "pandas",
    "python",
    "pytorch",
    "scikit-learn",
    "statistics",
    "tensorflow",
}
PROGRAMMING_SKILLS = {
    ".net",
    "c#",
    "c++",
    "css",
    "git",
    "go",
    "html",
    "java",
    "javascript",
    "node.js",
    "react",
    "rest api",
    "typescript",
}


def _format_number(value: int) -> str:
    return f"{value:,}".replace(",", ".")


def _format_percent(value: float) -> str:
    return f"{value * 100:.1f}".replace(".", ",") + "%"


def _format_lift(value: float) -> str:
    return f"{value:.2f}".replace(".", ",") + "x"


def _skill_counts(df_clean: pd.DataFrame) -> pd.Series:
    if "skills_extracted" not in df_clean.columns:
        return pd.Series(dtype="int64")
    skills = (
        df_clean["skills_extracted"]
        .fillna("")
        .astype(str)
        .str.replace("|", ";", regex=False)
        .str.split(";")
        .explode()
        .str.strip()
    )
    return skills.loc[skills.ne("")].value_counts()


def _community(skill: str) -> str:
    normalized = skill.strip().lower()
    if normalized in DATA_SCIENCE_SKILLS:
        return "Data Science & AI"
    if normalized in DATABASE_SKILLS:
        return "Databases"
    if normalized in PROGRAMMING_SKILLS:
        return "Programming & Web"
    return "Cloud, DevOps & Infra"


def _skill_tokens(value: object) -> list[str]:
    return [skill.strip() for skill in str(value).split(",") if skill.strip()]


def _to_float(value: Any, default: float = 0.0) -> float:
    return default if value is None else float(value)


def _to_int(value: Any, default: int = 0) -> int:
    return default if value is None else int(value)


def _skill_count_dict(skill_counts: pd.Series) -> dict[str, int]:
    return {str(skill): _to_int(cnt) for skill, cnt in skill_counts.items()}


def _network_edges(
    rules_raw: pd.DataFrame,
    rules_niche: pd.DataFrame,
    segment_id: str,
    limit: int,
) -> pd.DataFrame:
    parts = [rules_raw] if not rules_raw.empty else []
    if segment_id == "ALL" and not rules_niche.empty:
        parts.append(rules_niche)
    if not parts:
        return pd.DataFrame()

    rules = pd.concat(parts, ignore_index=True)
    rules = rules.loc[rules["lift"] > 1].copy()
    edges: list[dict[str, Any]] = []
    for row in rules.to_dict("records"):
        antecedents = _skill_tokens(row.get("antecedents_str", ""))
        consequents = _skill_tokens(row.get("consequents_str", ""))
        if len(antecedents) != 1 or len(consequents) != 1:
            continue
        source, target = antecedents[0], consequents[0]
        if source == target:
            continue
        edges.append(
            {
                "source": source,
                "target": target,
                "support_count": _to_int(row.get("support_count", 0)),
                "confidence": _to_float(row.get("confidence", 0)),
                "lift": _to_float(row.get("lift", 0)),
                "support": _to_float(row.get("support", 0)),
            }
        )
    if not edges:
        return pd.DataFrame()

    edge_data = pd.DataFrame(edges)
    edge_data["score"] = edge_data["support_count"] * edge_data["lift"].map(math.log1p)
    edge_data = edge_data.sort_values(
        ["score", "support_count", "lift"], ascending=False
    ).drop_duplicates(["source", "target"])

    selected: dict[tuple[str, str], dict[str, Any]] = {}
    for community in COMMUNITY_COLORS:
        candidates = edge_data.loc[
            edge_data.apply(
                lambda edge: (
                    _community(str(edge["source"])) == community
                    or _community(str(edge["target"])) == community
                ),
                axis=1,
            )
        ]
        cand_records = [{str(k): v for k, v in rec.items()} for rec in candidates.to_dict("records")]
        if cand_records:
            highest_lift = max(cand_records, key=lambda rec: _to_float(rec.get("lift", 0)))
            selected[(str(highest_lift["source"]), str(highest_lift["target"]))] = highest_lift
        seen_pairs: set[frozenset[str]] = set()
        for edge_rec in cand_records:
            src_s = str(edge_rec["source"])
            tgt_s = str(edge_rec["target"])
            undirected_pair = frozenset((src_s, tgt_s))
            if undirected_pair in seen_pairs:
                continue
            seen_pairs.add(undirected_pair)
            selected[(src_s, tgt_s)] = edge_rec
            if len(seen_pairs) == 3:
                break

    for edge_rec in edge_data.to_dict("records"):
        if len(selected) >= limit:
            break
        src_s = str(edge_rec["source"])
        tgt_s = str(edge_rec["target"])
        selected.setdefault((src_s, tgt_s), {str(k): v for k, v in edge_rec.items()})
    chosen = pd.DataFrame(list(selected.values()))
    return chosen.sort_values(
        ["score", "support_count", "lift"], ascending=False
    ).head(limit).reset_index(drop=True)


def _graph_layout(graph: nx.DiGraph, count_map: dict[str, int]) -> dict[str, tuple[float, float]]:
    positions: dict[str, tuple[float, float]] = {}
    for community, details in COMMUNITY_LAYOUT.items():
        nodes = sorted(
            [str(node) for node in graph.nodes if _community(str(node)) == community],
            key=lambda n: (-count_map.get(n, 0), n),
        )
        if not nodes:
            continue
        cx, cy = details["center"]
        n_nodes = len(nodes)
        if n_nodes == 1:
            positions[nodes[0]] = (cx, cy)
            continue
        for idx, node in enumerate(nodes):
            ring = 1 if (n_nodes > 7 and idx % 2 == 1) else 0
            rx = 0.64 if ring == 0 else 0.30
            ry = 0.39 if ring == 0 else 0.18
            angle = (2 * math.pi * idx) / n_nodes - math.pi / 2
            positions[node] = (cx + rx * math.cos(angle), cy + ry * math.sin(angle))
    return positions


def _ecosystem_figure(
    edges: pd.DataFrame,
    skill_counts: pd.Series,
    transaction_count: int,
    revision_key: str,
) -> go.Figure | None:
    if edges.empty:
        return None

    edge_records = [{str(k): v for k, v in rec.items()} for rec in edges.to_dict("records")]
    count_map = _skill_count_dict(skill_counts)
    graph = nx.DiGraph()
    for edge in edge_records:
        graph.add_edge(
            str(edge["source"]),
            str(edge["target"]),
            lift=_to_float(edge["lift"]),
            confidence=_to_float(edge["confidence"]),
            support_count=_to_int(edge["support_count"]),
        )
    positions = _graph_layout(graph, count_map)
    max_lift = max(_to_float(edge["lift"]) for edge in edge_records)
    max_support = max(count_map.get(str(node), 0) for node in graph.nodes) or 1

    fig = go.Figure()
    for community, details in COMMUNITY_LAYOUT.items():
        if not any(_community(str(node)) == community for node in graph.nodes):
            continue
        cx, cy = details["center"]
        fig.add_shape(
            type="circle",
            x0=cx - 0.92,
            y0=cy - 0.68,
            x1=cx + 0.92,
            y1=cy + 0.68,
            fillcolor=details["fill"],
            line=dict(color="rgba(148,163,184,.18)", width=1),
            layer="below",
        )
        fig.add_annotation(
            x=cx,
            y=cy + 0.63,
            text=details["label"],
            showarrow=False,
            font=dict(size=10.5, color="#CBD5E1"),
        )

    for edge in edge_records:
        source = str(edge["source"])
        target = str(edge["target"])
        x0, y0 = positions[source]
        x1, y1 = positions[target]
        community_color = COMMUNITY_COLORS[_community(source)]
        lift = _to_float(edge["lift"])
        sup_cnt = _to_int(edge["support_count"])
        conf_val = _to_float(edge["confidence"])
        line_width = 1 + 3.2 * math.sqrt(lift / max_lift)
        hover = (
            f"{source} → {target}<br>"
            f"Support: {_format_number(sup_cnt)} lowongan<br>"
            f"Confidence: {_format_percent(conf_val)}<br>"
            f"Lift: {_format_lift(lift)}"
        )
        fig.add_trace(
            go.Scatter(
                x=[x0, x1],
                y=[y0, y1],
                mode="lines",
                line=dict(color=community_color, width=line_width),
                opacity=0.60,
                hovertext=[hover, hover],
                hoverinfo="text",
                showlegend=False,
            )
        )
        fig.add_annotation(
            x=x1,
            y=y1,
            ax=x0,
            ay=y0,
            xref="x",
            yref="y",
            axref="x",
            ayref="y",
            showarrow=True,
            arrowhead=2,
            arrowsize=0.75,
            arrowwidth=max(1.0, line_width * 0.75),
            arrowcolor=community_color,
            text="",
        )

    for edge in edges.nlargest(4, "score").to_dict("records"):
        x0, y0 = positions[str(edge["source"])]
        x1, y1 = positions[str(edge["target"])]
        fig.add_annotation(
            x=(x0 + x1) / 2,
            y=(y0 + y1) / 2,
            text=_format_lift(_to_float(edge["lift"])),
            showarrow=False,
            bgcolor="rgba(15,23,42,.92)",
            bordercolor="rgba(148,163,184,0.35)",
            borderpad=3,
            font=dict(size=10.5, color="#F8FAFC"),
        )

    for community, color in COMMUNITY_COLORS.items():
        community_nodes = [
            str(node) for node in graph.nodes if _community(str(node)) == community
        ]
        if not community_nodes:
            continue
        node_counts = [count_map.get(node, 0) for node in community_nodes]
        cy = COMMUNITY_LAYOUT[community]["center"][1]
        text_positions = [
            "top center" if positions[node][1] >= cy else "bottom center"
            for node in community_nodes
        ]
        fig.add_trace(
            go.Scatter(
                x=[positions[node][0] for node in community_nodes],
                y=[positions[node][1] for node in community_nodes],
                mode="markers+text",
                name=community,
                text=community_nodes,
                textposition=text_positions,
                textfont=dict(size=11.5, color="#F8FAFC"),
                hovertext=[
                    f"{node}<br>Support: {_format_number(count)} lowongan"
                    f" ({_format_percent(count / transaction_count)})<br>{community}"
                    for node, count in zip(community_nodes, node_counts)
                ],
                hoverinfo="text",
                cliponaxis=False,
                marker=dict(
                    size=[
                        11 + 14 * math.sqrt(count / max_support)
                        for count in node_counts
                    ],
                    color=color,
                    line=dict(width=1.5, color="#F8FAFC"),
                    opacity=0.98,
                ),
                showlegend=False,
            )
        )

    fig.update_layout(
        height=560,
        margin=dict(l=8, r=8, t=8, b=8),
        hovermode="closest",
        uirevision=revision_key,
        paper_bgcolor="#0F172A",
        plot_bgcolor="#0F172A",
        xaxis=dict(
            range=[-2.60, 2.60],
            autorange=False,
            visible=False,
            fixedrange=True,
        ),
        yaxis=dict(
            range=[-1.85, 1.85],
            autorange=False,
            visible=False,
            fixedrange=True,
        ),
        showlegend=False,
    )
    return fig


def _focus_rules(
    rules_raw: pd.DataFrame, focus: str
) -> tuple[pd.DataFrame, pd.DataFrame]:
    if rules_raw.empty:
        return pd.DataFrame(), pd.DataFrame()

    incoming: list[dict[str, Any]] = []
    outgoing: list[dict[str, Any]] = []
    for row in rules_raw.to_dict("records"):
        antecedents = _skill_tokens(row.get("antecedents_str", ""))
        consequents = _skill_tokens(row.get("consequents_str", ""))
        if len(antecedents) != 1 or len(consequents) != 1:
            continue
        confidence = _to_float(row.get("confidence", 0))
        lift = _to_float(row.get("lift", 0))
        rec = {str(k): v for k, v in row.items()}
        if consequents[0] == focus and confidence >= 0.5 and lift > 1:
            incoming.append(rec)
        if antecedents[0] == focus and confidence >= 0.25 and lift > 2:
            outgoing.append(rec)

    columns = list(rules_raw.columns)
    incoming_df = pd.DataFrame(incoming, columns=columns)
    outgoing_df = pd.DataFrame(outgoing, columns=columns)
    if not incoming_df.empty:
        incoming_df = (
            incoming_df.sort_values(
                ["confidence", "support_count", "lift"], ascending=False
            )
            .drop_duplicates("antecedents_str")
            .head(4)
        )
    if not outgoing_df.empty:
        outgoing_df = (
            outgoing_df.sort_values(
                ["confidence", "support_count", "lift"], ascending=False
            )
            .drop_duplicates("consequents_str")
            .head(3)
        )
    return incoming_df, outgoing_df


def _ego_figure(
    focus: str,
    focus_count: int,
    incoming: pd.DataFrame,
    outgoing: pd.DataFrame,
) -> go.Figure | None:
    if incoming.empty and outgoing.empty:
        return None

    fig = go.Figure()
    incoming_y = (
        [0.82 - 1.64 * index / max(len(incoming) - 1, 1) for index in range(len(incoming))]
        if not incoming.empty
        else []
    )
    outgoing_y = (
        [0.82 - 1.64 * index / max(len(outgoing) - 1, 1) for index in range(len(outgoing))]
        if not outgoing.empty
        else []
    )

    for direction, frame, y_positions in [
        ("incoming", incoming, incoming_y),
        ("outgoing", outgoing, outgoing_y),
    ]:
        for row, y_pos in zip(frame.to_dict("records"), y_positions):
            neighbor = (
                _skill_tokens(row.get("antecedents_str", ""))[0]
                if direction == "incoming"
                else _skill_tokens(row.get("consequents_str", ""))[0]
            )
            source_x, target_x = (-0.48, -0.10) if direction == "incoming" else (0.10, 0.48)
            color = COMMUNITY_COLORS[_community(neighbor)]
            lift = _to_float(row.get("lift", 0))
            conf = _to_float(row.get("confidence", 0))
            hover = (
                f"{row.get('antecedents_str', '')} → {row.get('consequents_str', '')}<br>"
                f"Confidence: {_format_percent(conf)}<br>"
                f"Lift: {_format_lift(lift)}"
            )
            fig.add_trace(
                go.Scatter(
                    x=[source_x, target_x],
                    y=[y_pos, 0] if direction == "incoming" else [0, y_pos],
                    mode="lines",
                    line=dict(color=color, width=1.3 + min(lift, 10) / 3),
                    hovertext=[hover, hover],
                    hoverinfo="text",
                    showlegend=False,
                )
            )
            fig.add_annotation(
                x=target_x,
                y=0 if direction == "incoming" else y_pos,
                ax=source_x,
                ay=y_pos if direction == "incoming" else 0,
                xref="x",
                yref="y",
                axref="x",
                ayref="y",
                showarrow=True,
                arrowhead=2,
                arrowsize=0.7,
                arrowwidth=1.2 + min(lift, 10) / 3,
                arrowcolor=color,
                text="",
            )

    for frame, y_positions, direction in [
        (incoming, incoming_y, "incoming"),
        (outgoing, outgoing_y, "outgoing"),
    ]:
        for row, y_pos in zip(frame.to_dict("records"), y_positions):
            neighbor = (
                _skill_tokens(row.get("antecedents_str", ""))[0]
                if direction == "incoming"
                else _skill_tokens(row.get("consequents_str", ""))[0]
            )
            x_pos = -0.52 if direction == "incoming" else 0.52
            conf = _to_float(row.get("confidence", 0))
            lift = _to_float(row.get("lift", 0))
            text = (
                f"{neighbor} ({_format_percent(conf)})"
                if direction == "incoming"
                else f"→ {neighbor} ({_format_percent(conf)})"
            )
            fig.add_trace(
                go.Scatter(
                    x=[x_pos],
                    y=[y_pos],
                    mode="markers+text",
                    text=[text],
                    textposition="middle left" if direction == "incoming" else "middle right",
                    textfont=dict(size=11.5, color="#0F172A"),
                    hovertext=[f"{neighbor}<br>Lift: {_format_lift(lift)}"],
                    hoverinfo="text",
                    cliponaxis=False,
                    marker=dict(
                        size=14,
                        color=COMMUNITY_COLORS[_community(neighbor)],
                        line=dict(width=1.5, color="#FFFFFF"),
                    ),
                    showlegend=False,
                )
            )

    fig.add_trace(
        go.Scatter(
            x=[0],
            y=[0],
            mode="markers",
            hovertext=[f"{focus}<br>Support: {_format_number(focus_count)} lowongan"],
            hoverinfo="text",
            marker=dict(size=28, color="#2563EB", line=dict(width=3, color="#FFFFFF")),
            showlegend=False,
        )
    )
    fig.add_annotation(
        x=0,
        y=-0.30,
        text=f"<b>{focus}</b> ({_format_number(focus_count)})",
        showarrow=False,
        bgcolor="#1E40AF",
        bordercolor="#FFFFFF",
        borderpad=4,
        font=dict(size=11, color="#FFFFFF", family="Plus Jakarta Sans"),
    )
    fig.update_layout(
        paper_bgcolor="#F8FAFC",
        plot_bgcolor="#F8FAFC",
        height=260,
        margin=dict(l=16, r=16, t=16, b=24),
        xaxis=dict(range=[-3.10, 3.10], autorange=False, visible=False, fixedrange=True),
        yaxis=dict(range=[-1.22, 1.22], autorange=False, visible=False, fixedrange=True),
        hovermode="closest",
    )
    return fig


def _render_ego_summary(
    focus: str,
    incoming: pd.DataFrame,
    outgoing: pd.DataFrame,
) -> None:
    in_icon = (
        '<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="#1D4ED8" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round">'
        '<line x1="19" y1="12" x2="5" y2="12"></line><polyline points="12 19 5 12 12 5"></polyline></svg>'
    )
    out_icon = (
        '<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="#047857" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round">'
        '<line x1="5" y1="12" x2="19" y2="12"></line><polyline points="12 5 19 12 12 19"></polyline></svg>'
    )
    rows_html: list[str] = []
    for direction, is_in, frame in [("Masuk", True, incoming), ("Keluar", False, outgoing)]:
        for row in frame.to_dict("records"):
            antecedent = _skill_tokens(row.get("antecedents_str", ""))[0]
            consequent = _skill_tokens(row.get("consequents_str", ""))[0]
            badge_bg = "#EFF6FF" if is_in else "#ECFDF5"
            badge_fg = "#1D4ED8" if is_in else "#047857"
            badge_bd = "#BFDBFE" if is_in else "#A7F3D0"
            icon_svg = in_icon if is_in else out_icon
            rows_html.append(
                "<tr>"
                f"<td><span style=\"display:inline-flex;align-items:center;gap:5px;padding:3px 9px;border-radius:999px;background:{badge_bg};border:1px solid {badge_bd};color:{badge_fg};font-size:11px;font-weight:700;white-space:nowrap;\">{icon_svg}{direction}</span></td>"
                f"<td style=\"font-weight:600;color:#0F172A;\">{escape(antecedent)} &rarr; {escape(consequent)}</td>"
                f"<td style=\"font-family:'JetBrains Mono',monospace;font-weight:600;color:#0F172A;\">{escape(_format_percent(_to_float(row.get('confidence', 0))))}</td>"
                f"<td style=\"font-family:'JetBrains Mono',monospace;font-weight:700;color:#2563EB;\">{escape(_format_lift(_to_float(row.get('lift', 0))))}</td>"
                "</tr>"
            )
    st.markdown(
        f'<div class="fp-sublabel" style="margin-top:10px;">RINGKASAN ATURAN MASUK &amp; KELUAR TERKUAT ({escape(focus.upper())})</div>',
        unsafe_allow_html=True,
    )
    if not rows_html:
        st.info("Tidak ada aturan satu-hop dengan Lift > 1 untuk skill ini.")
        return
    st.markdown(
        f"""
        <div style="overflow-x:auto; background:#FFFFFF; border:1px solid #E2E8F0; border-radius:11px;">
          <table style="width:100%; border-collapse:collapse; font-size:12px;">
            <thead>
              <tr>
                <th style="text-align:left; padding:9px 10px; font-size:10.5px; font-weight:700; color:#475569; background:#F8FAFC; border-bottom:1px solid #E2E8F0;">ARAH</th>
                <th style="text-align:left; padding:9px 10px; font-size:10.5px; font-weight:700; color:#475569; background:#F8FAFC; border-bottom:1px solid #E2E8F0;">PASANGAN SKILL</th>
                <th style="text-align:left; padding:9px 10px; font-size:10.5px; font-weight:700; color:#475569; background:#F8FAFC; border-bottom:1px solid #E2E8F0;">CONF</th>
                <th style="text-align:left; padding:9px 10px; font-size:10.5px; font-weight:700; color:#475569; background:#F8FAFC; border-bottom:1px solid #E2E8F0;">LIFT</th>
              </tr>
            </thead>
            <tbody>{"".join(rows_html)}</tbody>
          </table>
        </div>
        <style>
        .fp-ego-tbl td {{ padding: 8px 10px; border-bottom: 1px solid #F1F5F9; }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def _reset_focus_skill(default_skill: str) -> None:
    st.session_state["network_focus_select"] = default_skill


def _render_focus(
    rules_raw: pd.DataFrame,
    rules_niche: pd.DataFrame,
    segment_id: str,
    skill_counts: pd.Series,
    transaction_count: int,
) -> None:
    st.markdown("#### Focus-Skill Ego Network (Sub-Jaringan 1-Hop)")
    st.caption("Aturan masuk (? → Skill) di kiri dan aturan keluar (Skill → ?) di kanan.")
    if skill_counts.empty:
        st.info("Data skill tidak tersedia untuk membangun ego network.")
        return

    count_map = _skill_count_dict(skill_counts)
    skills = list(count_map.keys())
    default_skill = "Python" if "Python" in count_map else skills[0]
    if str(st.session_state.get("network_focus_select", "")) not in count_map:
        st.session_state["network_focus_select"] = default_skill

    focus_col, button_col = st.columns([4.1, 1.1])
    with focus_col:
        selected_focus = st.selectbox(
            "Fokus Skill",
            options=skills,
            format_func=lambda skill: (
                f"{skill} (Support "
                f"{_format_percent(count_map.get(str(skill), 0) / transaction_count)}"
                f" • {_format_number(count_map.get(str(skill), 0))} Lowongan)"
            ),
            key="network_focus_select",
        )
    with button_col:
        st.markdown("<div style='height:28px'></div>", unsafe_allow_html=True)
        st.button(
            "Reset",
            help=f"Kembalikan ke skill default ({default_skill})",
            key="network_change_focus",
            width="stretch",
            on_click=_reset_focus_skill,
            args=(default_skill,),
        )

    focus = selected_focus if isinstance(selected_focus, str) else default_skill
    focus_count = count_map.get(focus, 0)
    incoming, outgoing = _focus_rules(rules_raw, focus)
    ego = _ego_figure(focus, focus_count, incoming, outgoing)
    if ego is not None:
        st.plotly_chart(ego, width="stretch", key="network_ego_graph")
    else:
        st.info(f"Belum ada relasi satu-hop untuk {focus}.")
    _render_ego_summary(focus, incoming, outgoing)


def _render_controls(top_edges: int) -> None:
    community_labels = [
        ("Programming & Web", "#3B82F6"),
        ("Databases", "#10B981"),
        ("Cloud, DevOps & Infra", "#14B8A6"),
        ("Data Science & AI", COMMUNITY_COLORS["Data Science & AI"]),
    ]
    legend = "".join(
        f'<span style="display:inline-flex;align-items:center;gap:5px;padding:5px 10px;border-radius:999px;background:{color}16;color:{color};font-size:11px;font-weight:600;white-space:nowrap;">'
        f'<i style="width:7px;height:7px;border-radius:50%;background:{color};"></i>{label}</span>'
        for label, color in community_labels
    )
    cols = st.columns([1.2, 1.0, 1.05, 3.35])
    with cols[0]:
        st.select_slider(
            "Top Edges",
            options=[20, 30, 45, 60, 75],
            value=top_edges,
            format_func=lambda value: f"Top {value} Edges (Lift > 1)",
            label_visibility="collapsed",
            key="network_top_edges",
        )
    with cols[1]:
        st.markdown(
            '<div style="padding:7px 10px;border:1px solid #E2E8F0;border-radius:999px;background:#F8FAFC;color:#334155;font-size:11px;font-weight:600;text-align:center;white-space:nowrap;">Tebal Garis = Lift</div>',
            unsafe_allow_html=True,
        )
    with cols[2]:
        st.markdown(
            '<div style="padding:7px 10px;border:1px solid #E2E8F0;border-radius:999px;background:#F8FAFC;color:#334155;font-size:11px;font-weight:600;text-align:center;white-space:nowrap;">Ukuran Node = Support</div>',
            unsafe_allow_html=True,
        )
    with cols[3]:
        st.markdown(
            f'<div style="display:flex;justify-content:flex-end;flex-wrap:wrap;gap:5px;">{legend}</div>',
            unsafe_allow_html=True,
        )


def _render_insight_cards() -> None:
    insights = [
        (
            "Hub Sentralitas #1: Git & REST API",
            "Menghubungkan hampir seluruh rumpun Frontend, Backend, Mobile, hingga DevOps.",
            "#EFF6FF",
            "#2563EB",
        ),
        (
            "Jembatan Lintas Rumpun: Python + SQL",
            "Menjembatani Software Engineering dengan Data Science, ETL, dan analitik.",
            "#F5F3FF",
            "#7C3AED",
        ),
        (
            "Akselerator Infrastruktur: Docker + Cloud",
            "Pengikat utama antara tim pengembang aplikasi modern dengan tim SysAdmin dan DevOps.",
            "#F0FDFA",
            "#0D9488",
        ),
    ]
    cards = "".join(
        f'<div style="padding:15px 17px;border-radius:12px;background:{background};border:1px solid {color}26;">'
        f'<div style="font-size:13.5px;font-weight:700;color:{color};margin-bottom:6px;">{title}</div>'
        f'<div style="font-size:12.5px;color:#334155;line-height:1.5;">{description}</div></div>'
        for title, description, background, color in insights
    )
    st.markdown(
        f'<div style="display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;margin-top:8px;">{cards}</div>',
        unsafe_allow_html=True,
    )


def render_tab4(
    rules_raw: pd.DataFrame,
    rules_niche: pd.DataFrame,
    df_clean: pd.DataFrame,
    segment_id: str,
) -> None:
    """Render the interactive directed skill network and one-hop ego graph."""
    if df_clean.empty:
        st.info("Dataset bersih tidak ditemukan untuk membangun jaringan skill.")
        return

    skill_counts = _skill_counts(df_clean)
    transaction_count = len(df_clean)
    controls = st.container(border=True)
    with controls:
        top_edges = st.session_state.get("network_top_edges", 45)
        _render_controls(top_edges)

    edges = _network_edges(rules_raw, rules_niche, segment_id, top_edges)
    left, right = st.columns([1.16, 0.94])
    with left:
        with st.container(border=True):
            st.markdown("#### Graf Berarah Ekosistem Keahlian IT (Directed Skill Network)")
            st.caption("4 komunitas keahlian yang terbentuk alami dari ko-okurensi lowongan kerja IT Indonesia.")
            network = _ecosystem_figure(edges, skill_counts, transaction_count, f"{segment_id}_{top_edges}")
            if network is None:
                st.info("Tidak ada relasi dengan Lift > 1 untuk divisualisasikan.")
            else:
                st.plotly_chart(network, width="stretch", key="network_ecosystem")

    with right:
        with st.container(border=True):
            _render_focus(
                rules_raw,
                rules_niche,
                segment_id,
                skill_counts,
                transaction_count,
            )

    _render_insight_cards()




