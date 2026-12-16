import streamlit as st


def inject_global_styles() -> None:
    """Inject the Figma Design System tokens: Dark Navy Sidebar + Crisp Light Canvas UI."""
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600;700&display=swap');

        :root {
            --bg-canvas: #F8FAFC;
            --bg-surface: #FFFFFF;
            --bg-subtle: #F1F5F9;
            --bg-sidebar: #0F172A;
            --bg-sidebar-card: #1E293B;
            --brand-primary: #2563EB;
            --brand-hover: #1D4ED8;
            --brand-bright: #3B82F6;
            --brand-soft: #EFF6FF;
            --accent-teal: #0D9488;
            --accent-emerald: #059669;
            --accent-amber: #D97706;
            --accent-rose: #E11D48;
            --accent-violet: #7C3AED;
            --text-primary: #0F172A;
            --text-secondary: #334155;
            --text-muted: #475569;
            --border-default: #E2E8F0;
            --border-dark: #334155;
            --st-primary-color: #2563EB;
            accent-color: #2563EB;
        }

        html, body, [class*="css"] {
            font-family: "Plus Jakarta Sans", -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
            color: var(--text-primary);
        }

        code, pre, [data-testid="stMetricValue"] {
            font-family: "JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
            font-variant-numeric: tabular-nums;
        }

        /* 1. Clean Light Canvas Background (Figma Semantic color/bg/canvas) */
        .stApp,
        [data-testid="stAppViewContainer"],
        [data-testid="stMain"] {
            background-color: #F8FAFC !important;
            color: #0F172A !important;
        }

        /* Hide default top Streamlit chrome & footer, preserve layout */
        header[data-testid="stHeader"],
        #MainMenu,
        footer {
            display: none !important;
        }

        .block-container {
            padding-top: 1rem !important;
            padding-bottom: 1.75rem !important;
            padding-left: 1.75rem !important;
            padding-right: 1.75rem !important;
            max-width: 1480px !important;
        }

        [data-testid="stVerticalBlock"] {
            gap: 0.75rem;
        }

        /* 2. Proportional Typography Scale (H1 > H2 > H3/Card > Sublabel > Body > Caption) */
        .block-container h1,
        .block-container h2,
        .block-container h3,
        .block-container h4,
        .block-container h5 {
            color: #0F172A !important;
            font-family: "Plus Jakarta Sans", sans-serif !important;
            letter-spacing: -0.01em !important;
        }
        .block-container h1 {
            font-size: 22px !important;
            font-weight: 800 !important;
            line-height: 1.25 !important;
        }
        .block-container h2 {
            font-size: 18px !important;
            font-weight: 700 !important;
            line-height: 1.3 !important;
        }
        .block-container h3,
        .block-container h4 {
            font-size: 16px !important;
            font-weight: 700 !important;
            line-height: 1.35 !important;
            margin-top: 0 !important;
            margin-bottom: 2px !important;
        }
        .block-container h5 {
            font-size: 12.5px !important;
            font-weight: 700 !important;
            line-height: 1.35 !important;
            color: #334155 !important;
        }
        .block-container p,
        .block-container li {
            font-size: 13px;
            line-height: 1.5;
            color: #334155;
        }
        .block-container .stCaption,
        .block-container [data-testid="stCaptionContainer"],
        .block-container [data-testid="stCaptionContainer"] p {
            color: #475569 !important;
            font-size: 12.5px !important;
            line-height: 1.45 !important;
            opacity: 1 !important;
        }
        .block-container [data-testid="stWidgetLabel"] p,
        .block-container [data-testid="stWidgetLabel"] label {
            color: #1E293B !important;
            font-size: 12.5px !important;
            font-weight: 600 !important;
        }

        .fp-sublabel {
            font-size: 11.5px;
            font-weight: 700;
            letter-spacing: 0.05em;
            text-transform: uppercase;
            color: #475569;
            margin: 6px 0 8px 0;
        }

        /* 3. Dark Navy Global Sidebar (#0F172A — Compact, Top-Aligned, Zero Scroll, Zero Overlap) */
        section[data-testid="stSidebar"] {
            background: #0F172A !important;
            border-right: 1px solid #1E293B !important;
        }
        section[data-testid="stSidebar"] > div {
            background: #0F172A !important;
            padding-top: 0 !important;
            padding-bottom: 0.5rem !important;
        }
        section[data-testid="stSidebar"] [data-testid="stSidebarHeader"] {
            height: auto !important;
            min-height: 0 !important;
            padding: 0.45rem 0.75rem 0 0.75rem !important;
            margin-bottom: 0 !important;
        }
        section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] {
            padding: 0.15rem 0.9rem 0.6rem 0.9rem !important;
        }
        section[data-testid="stSidebar"] [data-testid="stVerticalBlock"] {
            gap: 0.48rem !important;
        }
        section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] {
            margin: 0 !important;
            padding: 0 !important;
        }
        section[data-testid="stSidebar"] .fp-sb-section {
            display: block;
            color: #CBD5E1 !important;
            font-size: 10.5px !important;
            font-weight: 700 !important;
            letter-spacing: 0.06em !important;
            text-transform: uppercase !important;
            margin: 2px 0 4px 0 !important;
            line-height: 1.3 !important;
        }
        section[data-testid="stSidebar"] p,
        section[data-testid="stSidebar"] label,
        section[data-testid="stSidebar"] span {
            color: #F8FAFC;
        }
        section[data-testid="stSidebar"] [data-testid="stWidgetLabel"] p {
            color: #E2E8F0 !important;
            font-size: 12.5px !important;
            font-weight: 600 !important;
            margin-bottom: 2px !important;
        }
        section[data-testid="stSidebar"] .stCaption,
        section[data-testid="stSidebar"] [data-testid="stCaptionContainer"],
        section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] * {
            color: #CBD5E1 !important;
            font-size: 11.5px !important;
            font-family: "JetBrains Mono", monospace !important;
            opacity: 1 !important;
            margin-top: 0 !important;
            margin-bottom: 0 !important;
        }
        section[data-testid="stSidebar"] [data-baseweb="select"] > div,
        section[data-testid="stSidebar"] [data-baseweb="base-input"],
        section[data-testid="stSidebar"] [data-baseweb="input"] > div,
        section[data-testid="stSidebar"] input {
            background-color: #1E293B !important;
            color: #F8FAFC !important;
            -webkit-text-fill-color: #F8FAFC !important;
            border-color: #334155 !important;
            border-radius: 9px !important;
            font-size: 12.5px !important;
            min-height: 36px !important;
        }
        section[data-testid="stSidebar"] input::placeholder,
        section[data-testid="stSidebar"] input::-webkit-input-placeholder {
            color: #CBD5E1 !important;
            -webkit-text-fill-color: #CBD5E1 !important;
            opacity: 0.85 !important;
        }
        section[data-testid="stSidebar"] [data-baseweb="select"] span,
        section[data-testid="stSidebar"] [data-baseweb="select"] svg {
            color: #F8FAFC !important;
            fill: #CBD5E1 !important;
        }

        /* 4. Zero Red on Neutral Controls — Enforce #2563EB Primary Everywhere */
        /* Sliders (Sidebar + Main Canvas) */
        [data-testid="stSlider"] [data-baseweb="slider"] [role="slider"] {
            background-color: #2563EB !important;
            border: 2px solid #FFFFFF !important;
            box-shadow: 0 1px 4px rgba(37, 99, 235, 0.45) !important;
        }
        [data-testid="stSlider"] [data-baseweb="slider"] [role="slider"]:hover,
        [data-testid="stSlider"] [data-baseweb="slider"] [role="slider"]:focus,
        [data-testid="stSlider"] [data-baseweb="slider"] [role="slider"]:active {
            background-color: #1D4ED8 !important;
            box-shadow: 0 0 0 5px rgba(37, 99, 235, 0.25) !important;
        }
        [data-testid="stSlider"] [data-baseweb="slider"] > div > div > div:nth-child(2) {
            background-color: #2563EB !important;
        }
        [data-testid="stSlider"] [data-testid="stThumbValue"] {
            color: #2563EB !important;
            font-family: "JetBrains Mono", monospace !important;
            font-weight: 700 !important;
            font-size: 12px !important;
        }
        section[data-testid="stSidebar"] [data-testid="stSlider"] {
            padding-top: 0 !important;
            padding-bottom: 0 !important;
        }
        section[data-testid="stSidebar"] [data-testid="stSlider"] [data-testid="stThumbValue"] {
            color: #93C5FD !important;
            font-size: 11.5px !important;
        }
        section[data-testid="stSidebar"] [data-testid="stSliderTickBar"] {
            display: none !important;
        }
        section[data-testid="stSidebar"] [data-baseweb="slider"] > div > div {
            background-color: #334155 !important;
        }

        /* Toggle active color (#2563EB) */
        [data-testid="stCheckbox"] input:checked + div,
        [data-baseweb="checkbox"] input:checked + div {
            background-color: #2563EB !important;
            border-color: #2563EB !important;
        }

        /* Multiselect Pill Tags (2. SKILL YANG SUDAH ANDA KUASAI & any multiselect) -> Primary #2563EB */
        [data-baseweb="tag"],
        .block-container [data-baseweb="tag"],
        .st-key-sim_skills_widget [data-baseweb="tag"] {
            background-color: #2563EB !important;
            color: #FFFFFF !important;
            border: 1px solid #1D4ED8 !important;
            border-radius: 999px !important;
            padding: 2px 8px !important;
        }
        [data-baseweb="tag"] span,
        .block-container [data-baseweb="tag"] span,
        .st-key-sim_skills_widget [data-baseweb="tag"] span {
            color: #FFFFFF !important;
            font-weight: 600 !important;
            font-size: 12px !important;
        }
        [data-baseweb="tag"] svg,
        .block-container [data-baseweb="tag"] svg {
            fill: #FFFFFF !important;
            color: #FFFFFF !important;
        }

        /* Select/Multiselect Popover Hover & Focus Border -> #2563EB */
        .block-container [data-baseweb="select"] > div:focus-within,
        .block-container [data-baseweb="input"] > div:focus-within {
            border-color: #2563EB !important;
            box-shadow: 0 0 0 2px rgba(37, 99, 235, 0.16) !important;
        }
        [data-baseweb="popover"] [role="option"]:hover,
        [data-baseweb="popover"] [role="option"][aria-selected="true"] {
            background-color: #EFF6FF !important;
            color: #1D4ED8 !important;
        }

        /* 5. Elevated Surface Cards & Containers (Figma Shadow/Card) */
        [data-testid="stVerticalBlockBorderWrapper"] {
            background: #FFFFFF !important;
            border: 1px solid #E2E8F0 !important;
            border-radius: 14px !important;
            box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04) !important;
            padding: 16px 18px !important;
        }
        [data-testid="stVerticalBlockBorderWrapper"] [data-testid="stVerticalBlockBorderWrapper"] {
            box-shadow: none !important;
            background: #F8FAFC !important;
        }

        [data-testid="stDataFrame"],
        [data-testid="stExpander"] {
            background: #FFFFFF !important;
            border: 1px solid #E2E8F0 !important;
            border-radius: 12px !important;
            box-shadow: 0 1px 4px rgba(15, 23, 42, 0.04) !important;
        }

        .block-container [data-baseweb="select"] > div,
        .block-container [data-baseweb="input"] > div {
            background-color: #FFFFFF !important;
            border-color: #E2E8F0 !important;
            border-radius: 10px !important;
            color: #0F172A !important;
        }

        /* 6. Figma 5-Tab Navigation Bar (Hover = Brand Blue #2563EB, Never Red) */
        .stTabs [data-baseweb="tab-list"] {
            background: #FFFFFF !important;
            border: 1px solid #E2E8F0 !important;
            border-radius: 12px !important;
            padding: 5px 12px 0 12px !important;
            gap: 6px !important;
            box-shadow: 0 1px 4px rgba(15, 23, 42, 0.04) !important;
            margin-bottom: 10px !important;
        }
        .stTabs [data-baseweb="tab-highlight"] {
            background-color: #2563EB !important;
            height: 3px !important;
            border-radius: 2px !important;
        }
        .stTabs [data-baseweb="tab"] {
            border-radius: 8px 8px 0 0 !important;
            padding: 10px 15px 11px 15px !important;
            font-weight: 600 !important;
            font-size: 13px !important;
            color: #475569 !important;
            background: transparent !important;
            transition: color 0.15s ease, background-color 0.15s ease !important;
        }
        .stTabs [data-baseweb="tab"] p,
        .stTabs [data-baseweb="tab"] span {
            color: inherit !important;
            font-size: 13px !important;
        }
        .stTabs [data-baseweb="tab"]:hover,
        .stTabs [data-baseweb="tab"]:focus,
        .stTabs [data-baseweb="tab"]:active {
            background-color: #EFF6FF !important;
            color: #2563EB !important;
        }
        .stTabs [data-baseweb="tab"]:hover *,
        .stTabs [data-baseweb="tab"]:focus * {
            color: #2563EB !important;
        }
        .stTabs [aria-selected="true"],
        .stTabs [aria-selected="true"] * {
            color: #2563EB !important;
            font-weight: 700 !important;
            background: transparent !important;
        }

        /* 7. Clean Accessible Buttons */
        .stButton > button,
        .stDownloadButton > button {
            border-radius: 10px !important;
            font-family: "Plus Jakarta Sans", sans-serif !important;
            font-weight: 600 !important;
            font-size: 12.5px !important;
            transition: all 0.15s ease !important;
        }
        .stButton > button[kind="secondary"],
        .stDownloadButton > button[kind="secondary"] {
            background: #FFFFFF !important;
            color: #334155 !important;
            border: 1px solid #E2E8F0 !important;
        }
        .stButton > button[kind="secondary"]:hover,
        .stDownloadButton > button[kind="secondary"]:hover {
            background: #EFF6FF !important;
            border-color: #93C5FD !important;
            color: #1D4ED8 !important;
        }
        .stButton > button[kind="primary"],
        .stButton > button[kind="primary"] *,
        [data-testid="stBaseButton-primary"],
        [data-testid="stBaseButton-primary"] * {
            background: #2563EB !important;
            color: #FFFFFF !important;
            -webkit-text-fill-color: #FFFFFF !important;
            border-color: #2563EB !important;
        }
        .stButton > button[kind="primary"]:hover,
        .stButton > button[kind="primary"]:hover *,
        [data-testid="stBaseButton-primary"]:hover,
        [data-testid="stBaseButton-primary"]:hover * {
            background: #1D4ED8 !important;
            border-color: #1D4ED8 !important;
            color: #FFFFFF !important;
        }

        /* Subtle HTML table hover in light mode */
        [data-testid="stMarkdownContainer"] table tbody tr:hover td {
            background-color: rgba(239, 246, 255, 0.45);
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
