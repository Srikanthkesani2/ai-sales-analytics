"""Theme management and custom CSS injection."""

import streamlit as st


def get_theme_colors(theme: str) -> dict[str, str]:
    if theme == "dark":
        return {
            "bg_primary": "#0f1117",
            "bg_secondary": "#1a1d27",
            "bg_card": "#1e2130",
            "text_primary": "#f0f2f6",
            "text_secondary": "#a0a4b8",
            "accent": "#6366f1",
            "accent_hover": "#818cf8",
            "success": "#10b981",
            "warning": "#f59e0b",
            "error": "#ef4444",
            "border": "#2d3148",
            "sidebar_bg": "#13151f",
        }
    return {
        "bg_primary": "#f8fafc",
        "bg_secondary": "#ffffff",
        "bg_card": "#ffffff",
        "text_primary": "#0f172a",
        "text_secondary": "#64748b",
        "accent": "#4f46e5",
        "accent_hover": "#4338ca",
        "success": "#059669",
        "warning": "#d97706",
        "error": "#dc2626",
        "border": "#e2e8f0",
        "sidebar_bg": "#ffffff",
    }


def inject_custom_css(theme: str) -> None:
    colors = get_theme_colors(theme)
    css = f"""
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

        html, body, [class*="css"] {{
            font-family: 'Inter', sans-serif;
        }}

        .stApp {{
            background-color: {colors['bg_primary']};
        }}

        [data-testid="stSidebar"] {{
            background-color: {colors['sidebar_bg']};
            border-right: 1px solid {colors['border']};
        }}

        [data-testid="stSidebar"] .stMarkdown h1 {{
            font-size: 1.1rem;
            font-weight: 700;
            color: {colors['accent']};
            letter-spacing: -0.02em;
        }}

        .main-header {{
            font-size: 1.75rem;
            font-weight: 700;
            color: {colors['text_primary']};
            margin-bottom: 0.25rem;
            letter-spacing: -0.03em;
        }}

        .sub-header {{
            font-size: 0.95rem;
            color: {colors['text_secondary']};
            margin-bottom: 1.5rem;
        }}

        .kpi-card {{
            background: {colors['bg_card']};
            border: 1px solid {colors['border']};
            border-radius: 12px;
            padding: 1.25rem 1.5rem;
            box-shadow: 0 1px 3px rgba(0,0,0,0.06);
            transition: transform 0.15s ease, box-shadow 0.15s ease;
            height: 100%;
        }}

        .kpi-card:hover {{
            transform: translateY(-2px);
            box-shadow: 0 4px 12px rgba(0,0,0,0.08);
        }}

        .kpi-label {{
            font-size: 0.78rem;
            font-weight: 500;
            color: {colors['text_secondary']};
            text-transform: uppercase;
            letter-spacing: 0.05em;
            margin-bottom: 0.5rem;
        }}

        .kpi-value {{
            font-size: 1.75rem;
            font-weight: 700;
            color: {colors['text_primary']};
            line-height: 1.2;
        }}

        .kpi-delta {{
            font-size: 0.8rem;
            font-weight: 500;
            margin-top: 0.35rem;
        }}

        .kpi-delta.positive {{ color: {colors['success']}; }}
        .kpi-delta.negative {{ color: {colors['error']}; }}
        .kpi-delta.neutral {{ color: {colors['text_secondary']}; }}

        .health-score {{
            font-size: 2.5rem;
            font-weight: 700;
            text-align: center;
        }}

        .health-excellent {{ color: {colors['success']}; }}
        .health-good {{ color: #22c55e; }}
        .health-fair {{ color: {colors['warning']}; }}
        .health-poor {{ color: {colors['error']}; }}

        .issue-badge {{
            display: inline-block;
            padding: 0.2rem 0.6rem;
            border-radius: 999px;
            font-size: 0.72rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.04em;
        }}

        .issue-high {{ background: #fef2f2; color: {colors['error']}; }}
        .issue-medium {{ background: #fffbeb; color: {colors['warning']}; }}
        .issue-low {{ background: #f0fdf4; color: {colors['success']}; }}

        .notification-success {{
            background: #ecfdf5;
            border: 1px solid #a7f3d0;
            border-radius: 8px;
            padding: 0.75rem 1rem;
            color: #065f46;
            font-weight: 500;
            margin-bottom: 1rem;
        }}

        .notification-error {{
            background: #fef2f2;
            border: 1px solid #fecaca;
            border-radius: 8px;
            padding: 0.75rem 1rem;
            color: #991b1b;
            font-weight: 500;
            margin-bottom: 1rem;
        }}

        .notification-info {{
            background: #eff6ff;
            border: 1px solid #bfdbfe;
            border-radius: 8px;
            padding: 0.75rem 1rem;
            color: #1e40af;
            font-weight: 500;
            margin-bottom: 1rem;
        }}

        .nav-item {{
            padding: 0.55rem 0.75rem;
            border-radius: 8px;
            margin-bottom: 0.15rem;
            cursor: pointer;
            font-weight: 500;
            font-size: 0.9rem;
            color: {colors['text_secondary']};
            transition: all 0.15s ease;
        }}

        .nav-item:hover {{
            background: {colors['bg_primary']};
            color: {colors['text_primary']};
        }}

        .nav-item.active {{
            background: {colors['accent']};
            color: white;
        }}

        .upload-zone {{
            border: 2px dashed {colors['border']};
            border-radius: 12px;
            padding: 2.5rem;
            text-align: center;
            background: {colors['bg_secondary']};
            transition: border-color 0.2s ease;
        }}

        .upload-zone:hover {{
            border-color: {colors['accent']};
        }}

        .coming-soon-banner {{
            background: linear-gradient(135deg, {colors['accent']}15, {colors['accent']}05);
            border: 1px solid {colors['border']};
            border-radius: 12px;
            padding: 3rem;
            text-align: center;
        }}

        div[data-testid="stFileUploader"] section {{
            border-radius: 12px;
        }}

        .stButton > button {{
            border-radius: 8px;
            font-weight: 500;
        }}

        .block-container {{
            padding-top: 2rem;
            max-width: 1400px;
        }}

        .dashboard-section {{
            margin-bottom: 1.5rem;
        }}

        .stTabs [data-baseweb="tab-list"] {{
            gap: 0.5rem;
        }}

        .stTabs [data-baseweb="tab"] {{
            border-radius: 8px 8px 0 0;
            font-weight: 500;
            padding: 0.5rem 1rem;
        }}

        [data-testid="stMetricValue"] {{
            font-size: 1.5rem;
        }}

        .js-plotly-plot .plotly .modebar {{
            opacity: 0.3;
            transition: opacity 0.2s;
        }}

        .js-plotly-plot:hover .plotly .modebar {{
            opacity: 1;
        }}
    </style>
    """
    st.markdown(css, unsafe_allow_html=True)
