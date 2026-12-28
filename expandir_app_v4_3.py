"""
═══════════════════════════════════════════════════════════════
  EXPANDIR FRANQUIAS — Lead Intelligence System
  Interface v4 · Design Profissional Final
  Identidade visual alinhada à marca Expandir Franquias
═══════════════════════════════════════════════════════════════
"""

import streamlit as st
import pandas as pd
import numpy as np
import joblib
import json
import plotly.graph_objects as go

# ─────────────────────────────────────────────
# CONFIG
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="Expandir — Lead Intelligence",
    page_icon="◆",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─────────────────────────────────────────────
# DESIGN SYSTEM — PALETA EXPANDIR
# Inspirada na identidade real: teal (Expandir) +
# carmim (Clínica da Cidade) sobre dark navy
# Commitamos em UMA família de cores. Sem mistura.
# ─────────────────────────────────────────────
COLORS = {
    # Backgrounds — gradiente navy profundo
    "bg_0":      "#050b14",   # mais escuro (página)
    "bg_1":      "#0a1626",   # cards
    "bg_2":      "#0f1e33",   # hover/borda interna
    "bg_3":      "#162840",   # elevated

    # Bordas
    "border_1":  "#1a2d47",   # padrão
    "border_2":  "#2a4163",   # destacada
    "border_3":  "#0d9488",   # ativa (teal escuro)

    # Texto
    "text_0":    "#f1f5f9",   # primário
    "text_1":    "#94a3b8",   # secundário
    "text_2":    "#64748b",   # terciário
    "text_3":    "#475569",   # disabled

    # Marca — teal (Expandir)
    "teal":      "#14b8a6",   # primário
    "teal_d":    "#0d9488",   # hover
    "teal_l":    "#5eead4",   # accent claro
    "teal_bg":   "#042f2e",   # background tint

    # Carmim (Clínica da Cidade)
    "crimson":   "#dc2626",   # critical
    "crimson_l": "#fca5a5",
    "crimson_bg":"#2a0a0a",

    # Âmbar (warning / morno)
    "amber":     "#f59e0b",
    "amber_l":   "#fcd34d",
    "amber_bg":  "#2a1a00",

    # Verde (sucesso / positivo - usado com moderação)
    "green":     "#22c55e",
    "green_bg":  "#0a2a12",
}

# Fontes
FONT_DISPLAY = "Syne"      # títulos
FONT_BODY    = "Inter"     # corpo
FONT_MONO    = "JetBrains Mono"  # números/dados

# ─────────────────────────────────────────────
# CSS GLOBAL
# ─────────────────────────────────────────────
st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@500;600;700;800&family=Inter:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500;700&display=swap');

*, *::before, *::after {{
  font-family: '{FONT_BODY}', sans-serif;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
}}

h1, h2, h3, h4, h5 {{
  font-family: '{FONT_DISPLAY}', sans-serif !important;
  letter-spacing: -0.02em;
  font-weight: 700;
}}

.stApp {{
  background: {COLORS["bg_0"]} !important;
  color: {COLORS["text_0"]};
}}

/* SIDEBAR */
[data-testid="stSidebar"] {{
  background: linear-gradient(180deg, {COLORS["bg_1"]} 0%, {COLORS["bg_0"]} 100%) !important;
  border-right: 1px solid {COLORS["border_1"]} !important;
}}
[data-testid="stSidebar"] > div {{
  padding-top: 1rem;
}}

/* INPUTS */
[data-testid="stSelectbox"] > div > div,
[data-testid="stNumberInput"] input,
.stTextInput input {{
  background: {COLORS["bg_1"]} !important;
  border: 1px solid {COLORS["border_1"]} !important;
  border-radius: 6px !important;
  color: {COLORS["text_0"]} !important;
  font-family: '{FONT_BODY}', sans-serif !important;
  font-size: 0.9rem !important;
  transition: all 0.15s ease;
}}
[data-testid="stSelectbox"] > div > div:focus-within,
[data-testid="stNumberInput"] input:focus {{
  border-color: {COLORS["teal"]} !important;
  box-shadow: 0 0 0 3px rgba(20,184,166,0.12) !important;
}}
[data-testid="stSelectbox"] svg {{ fill: {COLORS["teal"]} !important; }}

/* Labels */
label, .stRadio label {{
  color: {COLORS["text_1"]} !important;
  font-size: 0.78rem !important;
  font-weight: 500 !important;
  text-transform: uppercase;
  letter-spacing: 0.05em;
}}

/* RADIO (navegação) */
.stRadio > div {{ gap: 4px !important; }}
.stRadio label {{
  background: transparent !important;
  border: 1px solid transparent !important;
  color: {COLORS["text_1"]} !important;
  padding: 10px 14px !important;
  border-radius: 6px !important;
  transition: all 0.15s ease !important;
  cursor: pointer !important;
  width: 100% !important;
  text-transform: none !important;
  letter-spacing: 0 !important;
  font-size: 0.88rem !important;
}}
.stRadio label:hover {{
  background: {COLORS["bg_1"]} !important;
  color: {COLORS["text_0"]} !important;
}}
.stRadio [role="radiogroup"] label[aria-checked="true"] {{
  background: {COLORS["bg_2"]} !important;
  color: {COLORS["teal"]} !important;
  border-left: 2px solid {COLORS["teal"]} !important;
}}
.stRadio label > div:first-child {{ display: none !important; }}

/* BOTÃO PRIMÁRIO */
.stButton > button {{
  background: {COLORS["teal"]} !important;
  color: {COLORS["bg_0"]} !important;
  font-family: '{FONT_BODY}', sans-serif !important;
  font-weight: 600 !important;
  font-size: 0.9rem !important;
  border: none !important;
  border-radius: 6px !important;
  padding: 12px 24px !important;
  letter-spacing: 0.02em !important;
  transition: all 0.15s ease !important;
}}
.stButton > button:hover {{
  background: {COLORS["teal_l"]} !important;
  transform: translateY(-1px);
  box-shadow: 0 6px 16px rgba(20,184,166,0.25) !important;
}}

/* MÉTRICAS NATIVAS */
[data-testid="metric-container"] {{
  background: {COLORS["bg_1"]};
  border: 1px solid {COLORS["border_1"]};
  border-radius: 8px;
  padding: 16px 20px;
}}

/* DATAFRAME */
.stDataFrame {{
  border: 1px solid {COLORS["border_1"]};
  border-radius: 8px;
  overflow: hidden;
}}

/* SCROLLBAR */
::-webkit-scrollbar {{ width: 6px; height: 6px; }}
::-webkit-scrollbar-track {{ background: {COLORS["bg_0"]}; }}
::-webkit-scrollbar-thumb {{ background: {COLORS["border_2"]}; border-radius: 3px; }}

/* DIVIDER */
hr {{ border-color: {COLORS["border_1"]} !important; margin: 1.5rem 0 !important; }}

/* HIDE STREAMLIT BRANDING */
#MainMenu {{ visibility: hidden; }}
footer {{ visibility: hidden; }}
[data-testid="stHeader"] {{ background: transparent; }}

/* ═══ COMPONENTES CUSTOM ═══ */

.page-header {{
  padding: 0 0 24px 0;
  border-bottom: 1px solid {COLORS["border_1"]};
  margin-bottom: 28px;
}}
.page-eyebrow {{
  font-family: '{FONT_MONO}', monospace;
  font-size: 0.7rem;
  color: {COLORS["teal"]};
  letter-spacing: 0.18em;
  text-transform: uppercase;
  margin-bottom: 8px;
  font-weight: 500;
}}
.page-title {{
  font-family: '{FONT_DISPLAY}', sans-serif;
  font-size: 2rem;
  font-weight: 700;
  color: {COLORS["text_0"]};
  letter-spacing: -0.025em;
  line-height: 1.15;
  margin: 0 0 6px 0;
}}
.page-sub {{
  color: {COLORS["text_1"]};
  font-size: 0.95rem;
  line-height: 1.5;
}}

.section-label {{
  font-family: '{FONT_MONO}', monospace;
  font-size: 0.68rem;
  color: {COLORS["text_2"]};
  letter-spacing: 0.16em;
  text-transform: uppercase;
  margin-bottom: 14px;
  padding-bottom: 8px;
  border-bottom: 1px solid {COLORS["border_1"]};
  font-weight: 500;
}}

.kpi-grid {{
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  gap: 1px;
  background: {COLORS["border_1"]};
  border: 1px solid {COLORS["border_1"]};
  border-radius: 10px;
  overflow: hidden;
}}
.kpi-cell {{
  background: {COLORS["bg_1"]};
  padding: 18px 20px;
  position: relative;
}}
.kpi-label {{
  font-family: '{FONT_MONO}', monospace;
  font-size: 0.7rem;
  color: {COLORS["text_2"]};
  text-transform: uppercase;
  letter-spacing: 0.08em;
  margin-bottom: 8px;
  font-weight: 500;
}}
.kpi-value {{
  font-family: '{FONT_MONO}', monospace;
  font-size: 1.55rem;
  font-weight: 700;
  color: {COLORS["text_0"]};
  line-height: 1;
}}
.kpi-sub {{
  font-size: 0.72rem;
  color: {COLORS["text_2"]};
  margin-top: 6px;
}}

.score-display {{
  background: {COLORS["bg_1"]};
  border: 1px solid {COLORS["border_1"]};
  border-radius: 10px;
  overflow: hidden;
}}
.score-display-head {{
  padding: 12px 18px;
  border-bottom: 1px solid {COLORS["border_1"]};
  display: flex;
  align-items: center;
  justify-content: space-between;
}}
.score-display-eyebrow {{
  font-family: '{FONT_MONO}', monospace;
  font-size: 0.7rem;
  color: {COLORS["text_2"]};
  text-transform: uppercase;
  letter-spacing: 0.12em;
}}

.badge {{
  display: inline-block;
  padding: 4px 10px;
  font-family: '{FONT_MONO}', monospace;
  font-size: 0.7rem;
  font-weight: 700;
  letter-spacing: 0.1em;
  text-transform: uppercase;
  border-radius: 4px;
  border: 1px solid;
}}
.badge-quente  {{ background: rgba(220,38,38,0.12);  color: {COLORS["crimson_l"]};  border-color: rgba(220,38,38,0.45); }}
.badge-morno   {{ background: rgba(245,158,11,0.12); color: {COLORS["amber_l"]};    border-color: rgba(245,158,11,0.45); }}
.badge-frio    {{ background: rgba(20,184,166,0.12); color: {COLORS["teal_l"]};     border-color: rgba(20,184,166,0.45); }}

.info-row {{
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 10px 18px;
  border-bottom: 1px solid {COLORS["border_1"]};
  font-size: 0.86rem;
}}
.info-row:last-child {{ border-bottom: none; }}
.info-row-label {{ color: {COLORS["text_1"]}; }}
.info-row-value {{
  font-family: '{FONT_MONO}', monospace;
  font-size: 0.82rem;
  color: {COLORS["text_0"]};
  font-weight: 600;
}}

.insight {{
  background: {COLORS["bg_1"]};
  border-left: 2px solid {COLORS["teal"]};
  border-radius: 0 6px 6px 0;
  padding: 12px 16px;
  margin: 14px 0;
  font-size: 0.85rem;
  color: {COLORS["text_1"]};
  line-height: 1.6;
}}
.insight strong {{ color: {COLORS["text_0"]}; font-weight: 600; }}
.insight-teal {{ color: {COLORS["teal"]} !important; font-weight: 600; }}

.empty-state {{
  border: 1px dashed {COLORS["border_2"]};
  border-radius: 10px;
  padding: 56px 24px;
  text-align: center;
  background: {COLORS["bg_1"]};
}}
.empty-state-icon {{
  font-family: '{FONT_DISPLAY}', sans-serif;
  font-size: 2.5rem;
  color: {COLORS["border_2"]};
  margin-bottom: 16px;
  font-weight: 700;
}}
.empty-state-title {{
  font-family: '{FONT_DISPLAY}', sans-serif;
  font-size: 1rem;
  font-weight: 600;
  color: {COLORS["text_1"]};
  margin-bottom: 8px;
}}
.empty-state-sub {{
  font-size: 0.85rem;
  color: {COLORS["text_2"]};
}}

/* SIDEBAR BRAND */
.brand {{
  padding: 0 0 16px 0;
  border-bottom: 1px solid {COLORS["border_1"]};
  margin-bottom: 16px;
}}
.brand-mark {{
  display: flex;
  align-items: baseline;
  gap: 8px;
  font-family: '{FONT_DISPLAY}', sans-serif;
  font-weight: 800;
  font-size: 1.3rem;
  letter-spacing: -0.02em;
  line-height: 1;
}}
.brand-mark .e {{ color: {COLORS["teal"]}; }}
.brand-mark .f {{ color: {COLORS["text_1"]}; font-size: 0.85rem; font-weight: 600; }}
.brand-tag {{
  font-family: '{FONT_MONO}', monospace;
  font-size: 0.65rem;
  color: {COLORS["text_2"]};
  letter-spacing: 0.15em;
  text-transform: uppercase;
  margin-top: 6px;
}}

.nav-section {{
  font-family: '{FONT_MONO}', monospace;
  font-size: 0.62rem;
  color: {COLORS["text_3"]};
  text-transform: uppercase;
  letter-spacing: 0.18em;
  padding: 0 0 6px 0;
  margin: 14px 0 4px 0;
  font-weight: 600;
}}

.sidebar-card {{
  background: {COLORS["bg_2"]};
  border: 1px solid {COLORS["border_1"]};
  border-radius: 6px;
  padding: 10px 12px;
  margin-bottom: 6px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  font-size: 0.78rem;
}}
.sidebar-card-label {{ color: {COLORS["text_2"]}; }}
.sidebar-card-value {{
  font-family: '{FONT_MONO}', monospace;
  font-weight: 600;
  color: {COLORS["text_0"]};
}}
.sidebar-card-value.teal {{ color: {COLORS["teal"]}; }}

.sidebar-note {{
  background: {COLORS["bg_2"]};
  border-left: 2px solid {COLORS["teal"]};
  border-radius: 0 4px 4px 0;
  padding: 10px 12px;
  font-size: 0.75rem;
  color: {COLORS["text_1"]};
  line-height: 1.5;
  margin-top: 8px;
}}
.sidebar-note strong {{ color: {COLORS["text_0"]}; }}

.priority-bar {{
  background: {COLORS["bg_1"]};
  border: 1px solid {COLORS["border_1"]};
  border-radius: 8px;
  padding: 14px 18px;
  margin-top: 14px;
}}
.priority-bar-label {{
  font-family: '{FONT_MONO}', monospace;
  font-size: 0.68rem;
  color: {COLORS["text_2"]};
  text-transform: uppercase;
  letter-spacing: 0.12em;
  margin-bottom: 6px;
}}
.priority-bar-value {{
  font-family: '{FONT_MONO}', monospace;
  font-size: 1.4rem;
  font-weight: 700;
  color: {COLORS["teal"]};
}}

/* footer */
.footer-bar {{
  margin-top: 48px;
  padding-top: 16px;
  border-top: 1px solid {COLORS["border_1"]};
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-family: '{FONT_MONO}', monospace;
  font-size: 0.7rem;
  color: {COLORS["text_3"]};
  letter-spacing: 0.05em;
}}

/* FILE UPLOADER — paleta Expandir */
[data-testid="stFileUploader"] {{
  background: #0f1e33 !important;
  border: 1px solid #1a2d47 !important;
  border-radius: 8px !important;
  padding: 4px !important;
}}
[data-testid="stFileUploader"] section {{
  background: #0f1e33 !important;
  border: 1px dashed #2a4163 !important;
  border-radius: 6px !important;
  padding: 8px 12px !important;
  min-height: unset !important;
}}
[data-testid="stFileUploader"] section > div {{
  gap: 4px !important;
}}
[data-testid="stFileUploaderDropzone"] {{
  background: #0f1e33 !important;
}}
[data-testid="stFileUploader"] button {{
  background: #162840 !important;
  color: #14b8a6 !important;
  border: 1px solid #2a4163 !important;
  border-radius: 4px !important;
  font-size: 0.78rem !important;
  padding: 4px 10px !important;
  height: auto !important;
  min-height: unset !important;
}}
[data-testid="stFileUploader"] button:hover {{
  border-color: #14b8a6 !important;
  background: #042f2e !important;
}}
[data-testid="stFileUploader"] span,
[data-testid="stFileUploader"] p,
[data-testid="stFileUploader"] small {{
  color: #64748b !important;
  font-size: 0.72rem !important;
}}
</style>
""", unsafe_allow_html=True)


# ═════════════════════════════════════════════
# CARREGAMENTO
# ═════════════════════════════════════════════
@st.cache_resource
def carregar_modelo():
    try:
        rf   = joblib.load("modelo_rf_final.pkl")
        meta = json.load(open("modelo_meta_final.json", encoding="utf-8"))
        return rf, meta
    except FileNotFoundError as e:
        st.error(f"Arquivo não encontrado: {e}")
        st.stop()

@st.cache_data
def carregar_base_padrao():
    try:
        return pd.read_excel("leads_scoring_BI.xlsx")
    except Exception:
        return None

@st.cache_data
def carregar_base_upload(conteudo_bytes: bytes):
    import io
    return pd.read_excel(io.BytesIO(conteudo_bytes))

rf, meta = carregar_modelo()

if "df_base" not in st.session_state:
    st.session_state["df_base"]     = carregar_base_padrao()
    st.session_state["base_nome"]   = "leads_scoring_BI.xlsx"
    st.session_state["base_linhas"] = len(st.session_state["df_base"]) if st.session_state["df_base"] is not None else 0
    st.session_state["base_origem"] = "padrao"

df_base = st.session_state["df_base"]


# ═════════════════════════════════════════════
# CONSTANTES
# ═════════════════════════════════════════════
LTV_REAL = {
    "Clínica da Cidade": {"ltv_36m": 207_000, "capital_min": 770_000, "capital_ideal": 900_000},
    "Cogni Academy":     {"ltv_36m": 169_000, "capital_min":  50_000, "capital_ideal": 150_000},
}

ESTADOS_BR = [
    "AC","AL","AM","AP","BA","CE","DF","ES","GO",
    "MA","MG","MS","MT","PA","PB","PE","PI","PR",
    "RJ","RN","RO","RR","RS","SC","SE","SP","TO"
]

LE_ESTADO_CLASSES = meta["le_estado_classes"]
LE_UTM_CLASSES    = meta["le_utm_classes"]


# ═════════════════════════════════════════════
# HELPERS
# ═════════════════════════════════════════════
def encode_estado(estado):
    return LE_ESTADO_CLASSES.index(estado) if estado in LE_ESTADO_CLASSES else 0

def encode_utm(utm):
    utm = utm.lower()
    return LE_UTM_CLASSES.index(utm) if utm in LE_UTM_CLASSES else 0

def encontrar_match(capital):
    if capital >= LTV_REAL["Clínica da Cidade"]["capital_min"]:
        if capital >= LTV_REAL["Clínica da Cidade"]["capital_ideal"]:
            return "Clínica da Cidade", "PERFEITO"
        return "Clínica da Cidade", "PARCIAL"
    elif capital >= LTV_REAL["Cogni Academy"]["capital_min"]:
        return "Cogni Academy", "PARCIAL"
    return "Sem match", "FORA"

def calcular_score(capital, tempo_idx, temperatura_idx, estado, utm, pipeline):
    X = pd.DataFrame([{
        "capital_num":  capital,
        "tempo_cod":    tempo_idx,
        "temp_cod":     temperatura_idx,
        "estado_cod":   encode_estado(estado),
        "utm_cod":      encode_utm(utm),
        "pipeline_cod": pipeline,
    }])
    prob = rf.predict_proba(X)[0, 1]
    return int(round(prob * 100))

def faixa_score(score):
    if score >= 70: return "QUENTE", COLORS["crimson"], COLORS["crimson_l"]
    if score >= 45: return "MORNO",  COLORS["amber"],   COLORS["amber_l"]
    return                "FRIO",   COLORS["teal"],    COLORS["teal_l"]

def fmt_brl(valor):
    return f"R$ {valor:,.0f}".replace(",", ".")

def fmt_int(valor):
    return f"{valor:,.0f}".replace(",", ".")


# ═════════════════════════════════════════════
# CHARTS — tema unificado
# ═════════════════════════════════════════════
def chart_theme(fig, height=300):
    fig.update_layout(
        paper_bgcolor=COLORS["bg_0"],
        plot_bgcolor=COLORS["bg_1"],
        font=dict(family=FONT_BODY, color=COLORS["text_1"], size=11),
        height=height,
        margin=dict(l=10, r=10, t=20, b=10),
        xaxis=dict(gridcolor=COLORS["border_1"], zeroline=False, linecolor=COLORS["border_1"]),
        yaxis=dict(gridcolor=COLORS["border_1"], zeroline=False, linecolor=COLORS["border_1"]),
        legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color=COLORS["text_1"], size=10)),
    )
    return fig


def gauge_score(score, cor):
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=score,
        domain={"x": [0, 1], "y": [0, 1]},
        gauge={
            "axis": {
                "range": [0, 100],
                "tickcolor": COLORS["border_2"],
                "tickfont": {"color": COLORS["text_2"], "size": 10, "family": FONT_MONO},
                "tickwidth": 0,
                "nticks": 6,
            },
            "bar": {"color": cor, "thickness": 0.25},
            "bgcolor": COLORS["bg_1"],
            "bordercolor": COLORS["border_1"],
            "borderwidth": 0,
            "steps": [
                {"range": [0, 45],  "color": COLORS["bg_1"]},
                {"range": [45, 70], "color": COLORS["bg_2"]},
                {"range": [70, 100],"color": COLORS["bg_3"]},
            ],
            "threshold": {"line": {"color": cor, "width": 2}, "thickness": 0.78, "value": score},
        },
        number={"font": {"color": cor, "family": FONT_MONO, "size": 48}},
    ))
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        font={"color": COLORS["text_0"]},
        height=200,
        margin=dict(t=10, b=0, l=20, r=20),
    )
    return fig


# ═════════════════════════════════════════════
# SIDEBAR
# ═════════════════════════════════════════════
with st.sidebar:
    st.markdown(f"""
    <div class="brand">
      <div class="brand-mark">
        <span class="e">EXPANDIR</span><span class="f">FRANQUIAS</span>
      </div>
      <div class="brand-tag">Lead Intelligence · v4.0</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="nav-section">Navegação</div>', unsafe_allow_html=True)
    pagina = st.radio(
        "nav",
        ["Score de Lead", "Dashboard", "Modelo"],
        label_visibility="collapsed"
    )

    st.markdown('<div class="nav-section">Sistema</div>', unsafe_allow_html=True)

    # Status cards
    st.markdown(f"""
    <div class="sidebar-card">
      <span class="sidebar-card-label">Modelo</span>
      <span class="sidebar-card-value teal">● online</span>
    </div>
    <div class="sidebar-card">
      <span class="sidebar-card-label">Algoritmo</span>
      <span class="sidebar-card-value">Random Forest</span>
    </div>
    <div class="sidebar-card">
      <span class="sidebar-card-label">AUC-ROC</span>
      <span class="sidebar-card-value teal">{meta['metricas']['auc_teste']}</span>
    </div>
    <div class="sidebar-card">
      <span class="sidebar-card-label">Leads</span>
      <span class="sidebar-card-value">{fmt_int(meta['metricas']['total_leads'])}</span>
    </div>
    <div class="sidebar-card">
      <span class="sidebar-card-label">CV 5-Fold</span>
      <span class="sidebar-card-value">{meta['metricas']['cv_auc_media']}</span>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(f"""
    <div class="sidebar-note">
      <strong>LTV de referência</strong><br>
      <span style="color:{COLORS['teal']}">CDC R$ 207.000</span> · Cogni R$ 169.000<br>
      <span style="color:{COLORS['text_2']};font-size:0.7rem">Fonte: Planilha 2025 · Cogni estimado</span>
    </div>
    """, unsafe_allow_html=True)

    # ─── UPLOAD DE BASE ───────────────────────────
    st.markdown('<div class="nav-section">Base de Leads</div>', unsafe_allow_html=True)

    origem_label = "upload" if st.session_state["base_origem"] == "upload" else "padrão"
    cor_origem   = COLORS["teal"] if origem_label == "upload" else COLORS["text_3"]

    st.markdown(f"""
    <div class="sidebar-card">
      <span class="sidebar-card-label" style="overflow:hidden;text-overflow:ellipsis;white-space:nowrap;max-width:140px">{st.session_state["base_nome"]}</span>
      <span class="sidebar-card-value" style="color:{cor_origem};font-size:0.7rem">{fmt_int(st.session_state["base_linhas"])} leads</span>
    </div>
    """, unsafe_allow_html=True)

    arquivo_upload = st.file_uploader(
        "Substituir base",
        type=["xlsx"],
        key="uploader_base",
        label_visibility="collapsed"
    )

    COLUNAS_OBRIGATORIAS = ["Score_RF", "Faixa", "Melhor_Match", "LTV_36m_R$", "Prioridade"]

    if arquivo_upload is not None:
        try:
            conteudo = arquivo_upload.read()
            df_novo  = carregar_base_upload(conteudo)
            faltando = [c for c in COLUNAS_OBRIGATORIAS if c not in df_novo.columns]
            if faltando:
                st.markdown(f"""
                <div style="font-size:0.72rem;color:{COLORS['crimson_l']};padding:4px 0">
                  ❌ Colunas faltando: {', '.join(faltando)}
                </div>""", unsafe_allow_html=True)
            else:
                st.session_state["df_base"]     = df_novo
                st.session_state["base_nome"]   = arquivo_upload.name
                st.session_state["base_linhas"] = len(df_novo)
                st.session_state["base_origem"] = "upload"
                df_base = df_novo
                st.markdown(f"""
                <div style="font-size:0.72rem;color:{COLORS['teal_l']};padding:4px 0">
                  ✅ {fmt_int(len(df_novo))} leads carregados
                </div>""", unsafe_allow_html=True)
        except Exception as e:
            st.markdown(f"""
            <div style="font-size:0.72rem;color:{COLORS['crimson_l']};padding:4px 0">
              ❌ Erro: {str(e)[:60]}
            </div>""", unsafe_allow_html=True)

    if st.button("↺ Base padrão", use_container_width=True):
        base_padrao = carregar_base_padrao()
        st.session_state["df_base"]     = base_padrao
        st.session_state["base_nome"]   = "leads_scoring_BI.xlsx"
        st.session_state["base_linhas"] = len(base_padrao) if base_padrao is not None else 0
        st.session_state["base_origem"] = "padrao"
        df_base = base_padrao
        st.rerun()


# ═════════════════════════════════════════════
# Sincroniza df_base com session_state antes das páginas
# ═════════════════════════════════════════════
df_base = st.session_state.get("df_base", None)

# ═════════════════════════════════════════════
# PÁGINA 1 — SCORE DE LEAD
# ═════════════════════════════════════════════
if "Score" in pagina:
    st.markdown(f"""
    <div class="page-header">
      <div class="page-eyebrow">◆ Tela 01 · Score Engine</div>
      <h1 class="page-title">Score de Lead</h1>
      <p class="page-sub">Insira os dados do lead — o modelo Random Forest devolve probabilidade de conversão, match de franquia e LTV em tempo real.</p>
    </div>
    """, unsafe_allow_html=True)

    col_form, col_resultado = st.columns([1, 1], gap="large")

    # ─── FORMULÁRIO ───
    with col_form:
        st.markdown('<div class="section-label">Entrada · Dados do Lead</div>', unsafe_allow_html=True)

        pipeline = st.selectbox(
            "Franquia de origem",
            ["Clínica da Cidade (CDC)", "Cogni Academy"],
            key="form_pipeline"
        )
        pipeline_cod = 1 if "CDC" in pipeline else 0

        estado = st.selectbox(
            "Estado do investidor",
            ESTADOS_BR,
            index=ESTADOS_BR.index("SP"),
            key="form_estado"
        )

        capital = st.number_input(
            "Capital disponível (R$)",
            min_value=50_000, max_value=5_000_000,
            value=770_000, step=50_000,
            format="%d",
            key="form_capital"
        )

        tempo = st.selectbox(
            "Prazo para abertura",
            ["0 a 3 meses", "3 a 6 meses", "6 a 12 meses", "Acima de 1 ano"],
            key="form_tempo"
        )
        tempo_map = {"0 a 3 meses": 0, "3 a 6 meses": 1, "6 a 12 meses": 2, "Acima de 1 ano": 3}

        temperatura = st.selectbox(
            "Temperatura SDR",
            ["Quente", "Morno", "Frio", "Não classificado"],
            key="form_temp"
        )
        temp_map = {"Quente": 2, "Morno": 1, "Frio": 0, "Não classificado": 0}

        utm = st.selectbox(
            "Origem do lead",
            ["google", "meta", "outro"],
            key="form_utm"
        )

        st.markdown("<br>", unsafe_allow_html=True)
        calcular = st.button("Calcular Score →", use_container_width=True)

    # ─── RESULTADO ───
    with col_resultado:
        st.markdown('<div class="section-label">Output · Análise</div>', unsafe_allow_html=True)

        if calcular:
            score = calcular_score(capital, tempo_map[tempo], temp_map[temperatura], estado, utm, pipeline_cod)
            match, fit = encontrar_match(capital)
            ltv = LTV_REAL.get(match, {}).get("ltv_36m", 0)
            classificacao, cor, cor_l = faixa_score(score)

            # GAUGE
            st.plotly_chart(gauge_score(score, cor), use_container_width=True, config={"displayModeBar": False})

            # Badge centralizado abaixo do gauge
            badge_class = f"badge-{classificacao.lower()}"
            st.markdown(f"""
            <div style="text-align:center; margin: -8px 0 18px 0;">
              <span class="badge {badge_class}">{classificacao}</span>
            </div>
            """, unsafe_allow_html=True)

            # Detalhes em rows
            prioridade = round(score * 0.7 + (ltv / 207_000) * 100 * 0.3, 1) if ltv else score
            st.markdown(f"""
            <div class="score-display">
              <div class="info-row">
                <span class="info-row-label">Score RF</span>
                <span class="info-row-value" style="color:{cor}">{score}</span>
              </div>
              <div class="info-row">
                <span class="info-row-label">Match · {fit}</span>
                <span class="info-row-value">{match}</span>
              </div>
              <div class="info-row">
                <span class="info-row-label">LTV 36 meses</span>
                <span class="info-row-value" style="color:{COLORS['teal']}">{fmt_brl(ltv)}</span>
              </div>
              <div class="info-row">
                <span class="info-row-label">Capital declarado</span>
                <span class="info-row-value">{fmt_brl(capital)}</span>
              </div>
              <div class="info-row">
                <span class="info-row-label">Estado · Origem</span>
                <span class="info-row-value">{estado} · {utm.upper()}</span>
              </div>
              <div class="info-row">
                <span class="info-row-label">Prioridade composta</span>
                <span class="info-row-value" style="color:{COLORS['teal']}">{prioridade}</span>
              </div>
            </div>
            """, unsafe_allow_html=True)

            # Recomendação
            if score >= 70:
                msg = "<strong>Lead prioritário.</strong> Acima do limiar de 70 pontos. Contato em até 24h — leads quentes resfriados perdem conversão rapidamente."
            elif score >= 45:
                msg = "<strong>Lead com potencial moderado.</strong> Manter em nutrição ativa e agendar follow-up para a próxima semana."
            else:
                msg = "<strong>Lead de baixa prioridade.</strong> Probabilidade reduzida de conversão. Manter em cadência automática."

            st.markdown(f'<div class="insight">{msg}</div>', unsafe_allow_html=True)

        else:
            st.markdown(f"""
            <div class="empty-state">
              <div class="empty-state-icon">◆</div>
              <div class="empty-state-title">Aguardando dados do lead</div>
              <div class="empty-state-sub">O modelo analisa 6 variáveis e devolve score,<br>match e LTV em menos de 1 segundo.</div>
            </div>
            """, unsafe_allow_html=True)


# ═════════════════════════════════════════════
# PÁGINA 2 — DASHBOARD
# ═════════════════════════════════════════════
elif "Dashboard" in pagina:
    st.markdown(f"""
    <div class="page-header">
      <div class="page-eyebrow">▦ Tela 02 · Visão Executiva</div>
      <h1 class="page-title">Dashboard de Leads</h1>
      <p class="page-sub">Visão consolidada da base de 1.302 leads processados — distribuição, geografia e ranking de prioridade.</p>
    </div>
    """, unsafe_allow_html=True)

    if df_base is None:
        st.markdown(f"""
        <div class="empty-state">
          <div class="empty-state-icon">▦</div>
          <div class="empty-state-title">Base não encontrada</div>
          <div class="empty-state-sub">Coloque <code>leads_scoring_BI.xlsx</code> na pasta do app.</div>
        </div>
        """, unsafe_allow_html=True)
    else:
        total   = len(df_base)
        quentes = int((df_base["Faixa"] == "QUENTE").sum())
        mornos  = int((df_base["Faixa"] == "MORNO").sum())
        frios   = int((df_base["Faixa"] == "FRIO").sum())
        ltv_pot = float(df_base["LTV_36m_R$"].sum())

        # ─── KPI Grid horizontal ───
        st.markdown(f"""
        <div class="kpi-grid">
          <div class="kpi-cell">
            <div class="kpi-label">Total Base</div>
            <div class="kpi-value">{fmt_int(total)}</div>
            <div class="kpi-sub">leads processados</div>
          </div>
          <div class="kpi-cell">
            <div class="kpi-label">Quentes</div>
            <div class="kpi-value" style="color:{COLORS['crimson_l']}">{quentes}</div>
            <div class="kpi-sub">score ≥ 70</div>
          </div>
          <div class="kpi-cell">
            <div class="kpi-label">Mornos</div>
            <div class="kpi-value" style="color:{COLORS['amber_l']}">{mornos}</div>
            <div class="kpi-sub">score 45–69</div>
          </div>
          <div class="kpi-cell">
            <div class="kpi-label">Frios</div>
            <div class="kpi-value" style="color:{COLORS['teal_l']}">{frios}</div>
            <div class="kpi-sub">score &lt; 45</div>
          </div>
          <div class="kpi-cell">
            <div class="kpi-label">LTV Potencial</div>
            <div class="kpi-value" style="color:{COLORS['teal']}">R$ {ltv_pot/1e6:.0f}M</div>
            <div class="kpi-sub">base completa</div>
          </div>
        </div>
        <br>
        """, unsafe_allow_html=True)

        # ─── Linha 1: Distribuição + Top Estados ───
        c1, c2 = st.columns(2, gap="large")

        with c1:
            st.markdown('<div class="section-label">Distribuição por Faixa</div>', unsafe_allow_html=True)
            faixa_counts = df_base["Faixa"].value_counts().reindex(["QUENTE","MORNO","FRIO"]).fillna(0)
            cores_faixa = [COLORS["crimson"], COLORS["amber"], COLORS["teal"]]
            fig = go.Figure(go.Bar(
                x=faixa_counts.index, y=faixa_counts.values,
                marker_color=cores_faixa, marker_line_width=0,
                text=[fmt_int(v) for v in faixa_counts.values],
                textposition="outside",
                textfont={"color": COLORS["text_1"], "family": FONT_MONO, "size": 11},
            ))
            chart_theme(fig, height=280)
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

        with c2:
            st.markdown('<div class="section-label">Top 10 Estados · Volume</div>', unsafe_allow_html=True)
            top_estados = df_base["Estado"].value_counts().head(10).sort_values()
            fig = go.Figure(go.Bar(
                x=top_estados.values, y=top_estados.index,
                orientation="h", marker_color=COLORS["teal"], marker_line_width=0,
                text=[fmt_int(v) for v in top_estados.values],
                textposition="outside",
                textfont={"color": COLORS["text_1"], "family": FONT_MONO, "size": 10},
            ))
            chart_theme(fig, height=280)
            fig.update_layout(xaxis_range=[0, max(top_estados.values) * 1.18])
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

        # ─── Linha 2: Match + Histograma ───
        c3, c4 = st.columns(2, gap="large")

        with c3:
            st.markdown('<div class="section-label">Distribuição por Match</div>', unsafe_allow_html=True)
            match_counts = df_base["Melhor_Match"].value_counts()
            cor_match = [COLORS["teal"], COLORS["crimson"], COLORS["text_2"]]
            fig = go.Figure(go.Pie(
                labels=match_counts.index,
                values=match_counts.values,
                hole=0.62,
                marker=dict(colors=cor_match, line=dict(color=COLORS["bg_0"], width=2)),
                textfont=dict(family=FONT_MONO, size=11, color=COLORS["text_0"]),
                textinfo="percent",
                hovertemplate="<b>%{label}</b><br>%{value} leads<extra></extra>",
            ))
            fig.add_annotation(
                text=f"<b>{fmt_int(total)}</b><br><span style='font-size:10px'>leads</span>",
                x=0.5, y=0.5, showarrow=False,
                font=dict(family=FONT_MONO, size=18, color=COLORS["text_0"]),
            )
            fig.update_layout(
                paper_bgcolor=COLORS["bg_0"],
                font=dict(family=FONT_BODY, color=COLORS["text_1"]),
                height=280,
                margin=dict(l=10, r=10, t=20, b=10),
                showlegend=True,
                legend=dict(
                    orientation="h", x=0.5, xanchor="center", y=-0.05,
                    bgcolor="rgba(0,0,0,0)", font=dict(color=COLORS["text_1"], size=10)
                ),
            )
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

        with c4:
            st.markdown('<div class="section-label">Distribuição de Scores</div>', unsafe_allow_html=True)
            fig = go.Figure()
            fig.add_trace(go.Histogram(
                x=df_base["Score_RF"], nbinsx=24,
                marker_color=COLORS["bg_3"],
                marker_line_color=COLORS["border_1"], marker_line_width=1,
            ))
            fig.add_vline(x=45, line_dash="dash", line_color=COLORS["amber"], line_width=1,
                          annotation_text="MORNO", annotation_font_color=COLORS["amber"],
                          annotation_font_size=10)
            fig.add_vline(x=70, line_dash="dash", line_color=COLORS["crimson"], line_width=1,
                          annotation_text="QUENTE", annotation_font_color=COLORS["crimson"],
                          annotation_font_size=10)
            chart_theme(fig, height=280)
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

        # ─── Top 15 ───
        st.markdown('<div class="section-label">Top 15 Leads Mais Valiosos</div>', unsafe_allow_html=True)
        top15 = df_base.head(15)[[
            "ID", "Pipeline", "Estado", "Capital_R$",
            "Score_RF", "Faixa", "Melhor_Match", "LTV_36m_R$", "Prioridade"
        ]].copy()
        top15["Capital_R$"] = top15["Capital_R$"].apply(lambda x: f"R$ {x:,.0f}".replace(",", "."))
        top15["LTV_36m_R$"] = top15["LTV_36m_R$"].apply(lambda x: f"R$ {x:,.0f}".replace(",", "."))
        top15.columns = ["ID", "Pipeline", "UF", "Capital", "Score", "Faixa", "Match", "LTV 36m", "Prioridade"]
        st.dataframe(top15, use_container_width=True, hide_index=True)


# ═════════════════════════════════════════════
# PÁGINA 3 — MODELO
# ═════════════════════════════════════════════
elif "Modelo" in pagina:
    st.markdown(f"""
    <div class="page-header">
      <div class="page-eyebrow">⊞ Tela 03 · Transparência Técnica</div>
      <h1 class="page-title">Detalhes do Modelo</h1>
      <p class="page-sub">Metodologia, métricas de performance, feature importance e fonte dos dados de LTV.</p>
    </div>
    """, unsafe_allow_html=True)

    m = meta["metricas"]

    # KPIs do modelo
    st.markdown(f"""
    <div class="kpi-grid" style="grid-template-columns: repeat(4, 1fr);">
      <div class="kpi-cell">
        <div class="kpi-label">AUC-ROC Teste</div>
        <div class="kpi-value" style="color:{COLORS['teal']}">{m['auc_teste']}</div>
        <div class="kpi-sub">acurácia · separação</div>
      </div>
      <div class="kpi-cell">
        <div class="kpi-label">CV 5-Fold</div>
        <div class="kpi-value">{m['cv_auc_media']}</div>
        <div class="kpi-sub">± {m['cv_auc_std']}</div>
      </div>
      <div class="kpi-cell">
        <div class="kpi-label">Convertidos</div>
        <div class="kpi-value">{m['positivos']}<span style="color:{COLORS['text_2']};font-size:1rem">/{m['total_leads']}</span></div>
        <div class="kpi-sub">positivos · total</div>
      </div>
      <div class="kpi-cell">
        <div class="kpi-label">Taxa Conversão</div>
        <div class="kpi-value">{m['taxa_conversao_pct']}%</div>
        <div class="kpi-sub">histórica real</div>
      </div>
    </div>
    <br>
    """, unsafe_allow_html=True)

    c1, c2 = st.columns([3, 2], gap="large")

    with c1:
        st.markdown('<div class="section-label">Feature Importance</div>', unsafe_allow_html=True)
        fi = meta["feature_importance"]
        labels_pt = {
            "temp_cod":     "Temperatura (engajamento)",
            "estado_cod":   "Estado do investidor",
            "pipeline_cod": "Pipeline (CDC vs Cogni)",
            "tempo_cod":    "Prazo para abrir",
            "utm_cod":      "Origem do lead (UTM)",
            "capital_num":  "Capital disponível",
        }

        # Ordena por importância e usa intensidade decrescente
        fi_sorted = dict(sorted(fi.items(), key=lambda x: x[1]))
        labels = [labels_pt[k] for k in fi_sorted.keys()]
        values = [round(v * 100, 1) for v in fi_sorted.values()]

        # cor por relevância — destaca o capital (insight contradição)
        cores_fi = []
        for k, v in fi_sorted.items():
            if k == "capital_num":
                cores_fi.append(COLORS["crimson"])  # destaca o insight
            elif v >= 0.20:
                cores_fi.append(COLORS["teal"])
            else:
                cores_fi.append(COLORS["border_2"])

        fig = go.Figure(go.Bar(
            x=values, y=labels,
            orientation="h",
            marker_color=cores_fi,
            marker_line_width=0,
            text=[f"{v:.1f}%" for v in values],
            textposition="outside",
            textfont={"color": COLORS["text_1"], "family": FONT_MONO, "size": 11},
        ))
        chart_theme(fig, height=320)
        fig.update_layout(
            xaxis=dict(range=[0, max(values) * 1.28], ticksuffix="%", gridcolor=COLORS["border_1"]),
            margin=dict(l=10, r=50, t=10, b=10),
        )
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

        st.markdown(f"""
        <div class="insight">
          <span class="insight-teal">Insight crítico ·</span>
          <strong>Capital disponível</strong> é o fator MENOS relevante (6,8%) — mas é o critério
          principal de filtragem atual da empresa. Engajamento (33,8%) e localização (27,8%) pesam
          <strong>5× mais</strong>. Leads de PI com R$ 1M quentes convertem mais que leads de SP
          com R$ 2M frios. Isso contradiz o processo de qualificação vigente.
        </div>
        """, unsafe_allow_html=True)

    with c2:
        st.markdown('<div class="section-label">LTV por Franquia</div>', unsafe_allow_html=True)

        st.markdown(f"""
        <div class="score-display" style="margin-bottom:12px">
          <div class="score-display-head">
            <span class="score-display-eyebrow">Clínica da Cidade</span>
            <span style="font-family:{FONT_MONO}; font-size:0.68rem; color:{COLORS['teal']}">✓ DADO REAL</span>
          </div>
          <div style="padding: 16px 18px;">
            <div style="font-family:{FONT_MONO}; font-size:1.7rem; font-weight:700; color:{COLORS['teal']}; line-height:1;">
              R$ 207.000
            </div>
            <div style="color:{COLORS['text_2']}; font-size:0.78rem; margin-top:6px; font-family:{FONT_MONO}">
              36 meses · Planilha Preço 2025
            </div>
          </div>
          <div class="info-row">
            <span class="info-row-label">Entrada</span>
            <span class="info-row-value">R$ 45.000</span>
          </div>
          <div class="info-row">
            <span class="info-row-label">Fee 2,5%/mês × 36</span>
            <span class="info-row-value">R$ 90.000</span>
          </div>
          <div class="info-row">
            <span class="info-row-label">Mídia 2%/mês × 36</span>
            <span class="info-row-value">R$ 72.000</span>
          </div>
        </div>

        <div class="score-display">
          <div class="score-display-head">
            <span class="score-display-eyebrow">Cogni Academy</span>
            <span style="font-family:{FONT_MONO}; font-size:0.68rem; color:{COLORS['amber']}">⚠ ESTIMADO</span>
          </div>
          <div style="padding: 16px 18px;">
            <div style="font-family:{FONT_MONO}; font-size:1.7rem; font-weight:700; color:{COLORS['amber']}; line-height:1;">
              R$ 169.000
            </div>
            <div style="color:{COLORS['text_2']}; font-size:0.78rem; margin-top:6px; line-height:1.5;">
              Planilha real não fornecida.<br>
              Estimado por proporcionalidade com CDC.<br>
              Atualizável sem retreinar o modelo.
            </div>
          </div>
        </div>

        <div class="priority-bar">
          <div class="priority-bar-label">Fórmula de priorização</div>
          <div class="priority-bar-value">70% Score · 30% LTV</div>
        </div>
        """, unsafe_allow_html=True)

    # Validação cruzada
    cv_scores = meta["metricas"]["cv_scores"]
    st.markdown('<br><div class="section-label">Validação Cruzada · 5-Fold</div>', unsafe_allow_html=True)

    cv_mean = sum(cv_scores) / len(cv_scores)
    cores_cv = [COLORS["teal"] if s == max(cv_scores) else COLORS["border_2"] for s in cv_scores]
    fig = go.Figure(go.Bar(
        x=[f"Fold {i+1}" for i in range(len(cv_scores))],
        y=cv_scores,
        marker_color=cores_cv, marker_line_width=0,
        text=[f"{s:.3f}" for s in cv_scores],
        textposition="outside",
        textfont={"color": COLORS["text_1"], "family": FONT_MONO, "size": 11},
    ))
    fig.add_hline(
        y=cv_mean, line_dash="dash", line_color=COLORS["text_2"], line_width=1,
        annotation_text=f"média {cv_mean:.3f}",
        annotation_font_color=COLORS["text_2"], annotation_font_size=10,
    )
    chart_theme(fig, height=220)
    fig.update_layout(yaxis=dict(range=[0.5, 0.85], gridcolor=COLORS["border_1"]))
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})


# ═════════════════════════════════════════════
# FOOTER
# ═════════════════════════════════════════════
st.markdown(f"""
<div class="footer-bar">
  <span>Expandir Franquias · Lead Intelligence v4.0</span>
  <span>Random Forest · AUC-ROC {meta['metricas']['auc_teste']} · {fmt_int(meta['metricas']['total_leads'])} leads</span>
  <span>Maio 2026</span>
</div>
""", unsafe_allow_html=True)
