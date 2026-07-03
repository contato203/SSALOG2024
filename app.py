# ==========================================================
# Dashboard de Logística - Base fictícia + Dashboard (Streamlit)
# COM: atualização em tempo real + exportação PDF
# TODOS OS DADOS SÃO FICTÍCIOS, gerados aleatoriamente porém coerentes.
# ==========================================================
# INSTALAR: pip install streamlit pandas numpy faker plotly reportlab streamlit-autorefresh
# RODAR:    streamlit run app.py
# ==========================================================

import streamlit as st

st.set_page_config(
    page_title="Meu Dashboard",
    layout="wide",
    initial_sidebar_state="expanded"
)

import pandas as pd

aba1, aba2, aba3 = st.tabs(["Visão Geral", "Detalhes", "Relatórios"])

    col1, col2, col3 = st.columns(3)

    col1.metric("Faturamento", "R$ 120 mil", "+12%")
    col2.metric("Clientes", "1.340", "-3%")
    col3.metric("Ticket Médio", "R$ 89", "+5%")

csv = df_filtrado.to_csv(index=False).encode("utf-8")

st.download_button(
    label="Baixar CSV",
    data=csv,
    file_name="dados.csv",
    mime="text/csv"
)

import numpy as np
from faker import Faker
from datetime import timedelta, datetime
import plotly.express as px
import io
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from streamlit_autorefresh import st_autorefresh

st.set_page_config(page_title="Dashboard Logística", layout="wide", page_icon="🚚")

fake = Faker("pt_BR")
CIDADES = [
    ("São Paulo", "SP"), ("Campinas", "SP"), ("Rio de Janeiro", "RJ"),
    ("Belo Horizonte", "MG"), ("Curitiba", "PR"), ("Porto Alegre", "RS"),
    ("Salvador", "BA"), ("Recife", "PE"), ("Fortaleza", "CE"),
    ("Goiânia", "GO"), ("Manaus", "AM"), ("Brasília", "DF"),
    ("Vitória", "ES"), ("Florianópolis", "SC"), ("Belém", "PA"),
]
TIPOS = ["Bitrem", "Carreta", "Truck", "VUC", "Toco", "Rodotrem"]
PROB = [0.15, 0.30, 0.20, 0.10, 0.15, 0.10]
BASE_VALOR = {"VUC": 5000, "Toco": 12000, "Truck": 25000,
              "Carreta": 50000, "Bitrem": 90000, "Rodotrem": 120000}

# ---------- GERADOR DE UM FRETE ----------
def gerar_frete(idx, motoristas, dt=None):
    oi, di = np.random.randint(len(CIDADES)), np.random.randint(len(CIDADES))
    while di == oi:
        di = np.random.randint(len(CIDADES))
    cidade_o, uf_o = CIDADES[oi]
    cidade_d, uf_d = CIDADES[di]
    distancia = np.random.randint(80, 3500)
    tipo = np.random.choice(TIPOS, p=PROB)
    valor_carga = round(np.random.uniform(BASE_VALOR[tipo]*0.5, BASE_VALOR[tipo]*1.5), 2)
    pago = round(valor_carga * np.random.uniform(0.40, 0.65), 2)
    servicos = round(valor_carga * np.random.uniform(0.02, 0.08), 2)
    a_receber = round(valor_carga - pago - servicos, 2)
    if a_receber < valor_carga * 0.05:
        a_receber = round(valor_carga * 0.05, 2)
    margem = round(a_receber / valor_carga * 100, 2)
    carreg = dt if dt else fake.date_time_between(start_date="-24M", end_date="now")
    horas = distancia / np.random.uniform(45, 75) + np.random.uniform(2, 12)
    entrega = carreg + timedelta(hours=horas)
    return {
        "id_frete": idx,
        "data_hora_carregamento": carreg,
        "data_hora_entrega": entrega,
        "motorista": np.random.choice(motoristas),
        "placa_veiculo": f"{fake.random_uppercase_letter()}{fake.random_uppercase_letter()}{fake.random_uppercase_letter()}{np.random.randint(0,9)}{fake.random_uppercase_letter()}{np.random.randint(0,9)}{np.random.randint(0,9)}",
        "tipo_veiculo": tipo,
        "cidade_origem": cidade_o, "uf_origem": uf_o,
        "cidade_destino": cidade_d, "uf_destino": uf_d,
        "distancia_km": distancia,
        "valor_carga": valor_carga,
        "valor_pago_motorista": pago,
        "valor_servicos_adicionais": servicos,
        "valor_a_receber": a_receber,
        "margem_lucro_pct": margem,
        "tempo_execucao_horas": round(horas, 1),
    }

# ---------- BASE INICIAL (uma vez por sessão) ----------
@st.cache_data
def gerar_base(n=5000, seed=42):
    Faker.seed(seed); np.random.seed(seed)
    motoristas = [fake.name() for _ in range(80)]
    df = pd.DataFrame([gerar_frete(i, motoristas) for i in range(1, n+1)])
    df["mes"] = df["data_hora_carregamento"].dt.to_period("M").astype(str)
    return df, motoristas

if "df" not in st.session_state:
    df0, mots = gerar_base()
    st.session_state.df = df0
    st.session_state.motoristas = mots

# ---------- GERAÇÃO DE PDF ----------
def gerar_pdf(kpis, tabela_df):
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=landscape(A4),
                            topMargin=1*cm, bottomMargin=1*cm)
    styles = getSampleStyleSheet()
    elems = [Paragraph("Relatório de Logística de Fretes", styles["Title"]),
             Paragraph(f"Gerado em {datetime.now():%d/%m/%Y %H:%M} — Dados fictícios",
                       styles["Normal"]), Spacer(1, 12)]

    kpi_data = [["Indicador", "Valor"]] + [[k, v] for k, v in kpis.items()]
    kt = Table(kpi_data, colWidths=[8*cm, 8*cm])
    kt.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#6366f1")),
        ("TEXTCOLOR", (0,0), (-1,0), colors.white),
        ("GRID", (0,0), (-1,-1), 0.5, colors.grey),
        ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.white, colors.HexColor("#eef2ff")]),
    ]))
    elems += [kt, Spacer(1, 16),
              Paragraph("Amostra dos registros (100 primeiros)", styles["Heading2"])]

    cols = ["id_frete","motorista","tipo_veiculo","cidade_origem",
            "cidade_destino","valor_carga","valor_a_receber","margem_lucro_pct"]
    amostra = tabela_df[cols].head(100)
    data = [cols] + amostra.astype(str).values.tolist()
    t = Table(data, repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#f97316")),
        ("TEXTCOLOR", (0,0), (-1,0), colors.white),
        ("FONTSIZE", (0,0), (-1,-1), 6),
        ("GRID", (0,0), (-1,-1), 0.3, colors.grey),
    ]))
    elems.append(t)
    doc.build(elems)
    buf.seek(0)
    return buf

# ==========================================================
# SIDEBAR
# ==========================================================
st.sidebar.header("Filtros")
categoria = st.sidebar.selectbox("Categoria", df["categoria"].unique())
periodo = st.sidebar.slider("Período", 2020, 2026, (2023, 2026))

df_filtrado = df[df["categoria"] == categoria]

st.sidebar.title("🎛️ Filtros & Controles")

tempo_real = st.sidebar.toggle("🔴 Tempo Real (novos fretes)", value=False)
intervalo = st.sidebar.slider("Intervalo (segundos)", 2, 15, 5, disabled=not tempo_real)
qtd_novos = st.sidebar.slider("Fretes por atualização", 1, 10, 3, disabled=not tempo_real)

if tempo_real:
    st_autorefresh(interval=intervalo*1000, key="refresh")
    novo_id = st.session_state.df["id_frete"].max() + 1
    novos = [gerar_frete(novo_id+i, st.session_state.motoristas, dt=datetime.now())
             for i in range(qtd_novos)]
    dnovo = pd.DataFrame(novos)
    dnovo["mes"] = dnovo["data_hora_carregamento"].dt.to_period("M").astype(str)
    st.session_state.df = pd.concat([st.session_state.df, dnovo], ignore_index=True)

df = st.session_state.df
st.sidebar.divider()

d_min = df["data_hora_carregamento"].min().date()
d_max = df["data_hora_carregamento"].max().date()
periodo = st.sidebar.date_input("Período", [d_min, d_max], min_value=d_min, max_value=d_max)
tipos_sel = st.sidebar.multiselect("Tipo de veículo", sorted(df["tipo_veiculo"].unique()),
                                   default=sorted(df["tipo_veiculo"].unique()))
mot_sel = st.sidebar.multiselect("Motorista", sorted(df["motorista"].unique()))
uf_sel = st.sidebar.multiselect("UF destino", sorted(df["uf_destino"].unique()))

f = df[df["tipo_veiculo"].isin(tipos_sel)].copy()
if len(periodo) == 2:
    f = f[(f["data_hora_carregamento"].dt.date >= periodo[0]) &
          (f["data_hora_carregamento"].dt.date <= periodo[1])]
if mot_sel: f = f[f["motorista"].isin(mot_sel)]
if uf_sel:  f = f[f["uf_destino"].isin(uf_sel)]

# ==========================================================
# CABEÇALHO + KPIs
# ==========================================================
titulo = "🚚 Dashboard de Logística de Fretes"
if tempo_real:
    titulo += "  🟢 AO VIVO"
st.title(titulo)
st.caption(f"⚠️ Dados fictícios | Total na base: {len(df):,} fretes".replace(",", "."))

kpis = {
    "Total de Fretes": f"{len(f):,}".replace(",", "."),
    "Receita Total": f"R$ {f['valor_carga'].sum():,.0f}".replace(",", "."),
    "Lucro Total": f"R$ {f['valor_a_receber'].sum():,.0f}".replace(",", "."),
    "Margem Média": f"{f['margem_lucro_pct'].mean():.1f}%",
    "Tempo Médio": f"{f['tempo_execucao_horas'].mean():.1f} h",
}

cols = st.columns(5)
for c, (k, v) in zip(cols, kpis.items()):
    c.metric(k, v)

st.divider()

# ==========================================================
# GRÁFICOS
# ==========================================================
g1, g2 = st.columns(2)
with g1:
    serie = f.groupby("mes").agg(Receita=("valor_carga","sum"),
                                 Lucro=("valor_a_receber","sum")).reset_index()
    fig = px.line(serie, x="mes", y=["Receita","Lucro"], markers=True,
                  title="Evolução de Receita e Lucro",
                  color_discrete_sequence=["#6366f1","#f97316"])
    st.plotly_chart(fig, use_container_width=True)
with g2:
    porv = f.groupby("tipo_veiculo")["valor_carga"].sum().reset_index()
    fig = px.pie(porv, names="tipo_veiculo", values="valor_carga", hole=0.5,
                 title="Faturamento por Tipo de Veículo",
                 color_discrete_sequence=px.colors.sequential.Agsunset)
    st.plotly_chart(fig, use_container_width=True)

g3, g4 = st.columns(2)
with g3:
    poruf = f.groupby("uf_destino")["valor_carga"].sum().reset_index().sort_values("valor_carga")
    fig = px.bar(poruf, x="valor_carga", y="uf_destino", orientation="h",
                 title="Faturamento por UF de Destino",
                 color="valor_carga", color_continuous_scale="Viridis")
    st.plotly_chart(fig, use_container_width=True)
with g4:
    f["rota"] = f["cidade_origem"] + " → " + f["cidade_destino"]
    top = f.groupby("rota")["valor_a_receber"].sum().nlargest(10).reset_index()
    fig = px.bar(top, x="valor_a_receber", y="rota", orientation="h",
                 title="Top 10 Rotas Mais Lucrativas",
                 color="valor_a_receber", color_continuous_scale="Turbo")
    st.plotly_chart(fig, use_container_width=True)

st.divider()

# ==========================================================
# TABELA + EXPORTAÇÃO (CSV + PDF)
# ==========================================================
st.subheader("📋 Registros Detalhados")
st.dataframe(f, use_container_width=True, height=350)

e1, e2 = st.columns(2)
with e1:
    csv = f.to_csv(index=False).encode("utf-8")
    st.download_button("⬇️ Exportar Excel/CSV", csv,
                       "fretes_filtrados.csv", "text/csv", use_container_width=True)
with e2:
    pdf = gerar_pdf(kpis, f)
    st.download_button("📄 Exportar PDF", pdf,
                       "relatorio_logistica.pdf", "application/pdf",
                       use_container_width=True)
