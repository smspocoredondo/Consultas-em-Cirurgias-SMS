import streamlit as st
import pandas as pd
import plotly.express as px

# Configuração da página
st.set_page_config(page_title="Dashboard de Consultas", layout="wide")

st.title("📊 Dashboard de Consultas para Cirurgias - 2025")

# Função para carregar os dados
@st.cache_data
def load_data():
    df = pd.read_excel("CONSULTAS PARA CIRURGIAS - PENDÊNCIAS 2025.xlsx")
    df = df.replace("sem informação", pd.NA)
    df = df.dropna(subset=['Data', 'Unidade Desejada', 'CNS', 'Paciente',
                           'Procedimento', 'Unidade', 'Municipio', 'Situacao'])
    df["Data"] = pd.to_datetime(df["Data"], errors="coerce")
    return df

df = load_data()

# Filtros no sidebar
st.sidebar.header("🔍 Filtros")

# Período
data_min = df["Data"].min()
data_max = df["Data"].max()
data_inicio, data_fim = st.sidebar.date_input("Período", [data_min, data_max])

# Demais filtros
municipio = st.sidebar.selectbox("Município", ["Todos"] + sorted(df["Municipio"].dropna().unique().tolist()))
procedimento = st.sidebar.selectbox("Procedimento", ["Todos"] + sorted(df["Procedimento"].dropna().unique().tolist()))
situacao = st.sidebar.selectbox("Situação", ["Todos"] + sorted(df["Situacao"].dropna().unique().tolist()))

# Aplicação dos filtros
df_filtrado = df.copy()
df_filtrado = df_filtrado[
    (df_filtrado["Data"] >= pd.to_datetime(data_inicio)) &
    (df_filtrado["Data"] <= pd.to_datetime(data_fim))
]

if municipio != "Todos":
    df_filtrado = df_filtrado[df_filtrado["Municipio"] == municipio]
if procedimento != "Todos":
    df_filtrado = df_filtrado[df_filtrado["Procedimento"] == procedimento]
if situacao != "Todos":
    df_filtrado = df_filtrado[df_filtrado["Situacao"] == situacao]

# Remover possíveis "sem informação"
df_filtrado = df_filtrado[~df_filtrado["Procedimento"].isin(["sem informação", "Sem Informação"])]
df_filtrado = df_filtrado[~df_filtrado["Municipio"].isin(["sem informação", "Sem Informação"])]

# KPIs (cards de métricas)
st.markdown("### 🔢 Indicadores Gerais")
kpi1, kpi2, kpi3, kpi4 = st.columns(4)

total_pacientes = len(df_filtrado)
total_procedimentos = df_filtrado["Procedimento"].nunique()
total_unidades = df_filtrado["Unidade Desejada"].nunique()
total_pendentes = df_filtrado[df_filtrado["Situacao"].str.lower() == "pendente"].shape[0]

kpi1.metric("👥 Total de Pacientes", total_pacientes)
kpi2.metric("🏥 Tipos de Procedimentos", total_procedimentos)
kpi3.metric("🏨 Unidades Desejadas", total_unidades)
kpi4.metric("⏳ Pendentes", total_pendentes)

st.markdown("---")

# Gráfico de Procedimentos
st.markdown("### 📈 Distribuição por Procedimento")
proc_counts = df_filtrado["Procedimento"].value_counts().reset_index()
proc_counts.columns = ['Procedimento', 'Total']

fig1 = px.bar(proc_counts, x='Procedimento', y='Total', color='Procedimento',
              title=f"Total por Procedimento ({len(df_filtrado)} registros)")
fig1.update_layout(xaxis_tickangle=-45)
st.plotly_chart(fig1, use_container_width=True)

# Gráfico de Municípios
st.markdown("### 🗺️ Distribuição por Município")
fig2 = px.pie(df_filtrado, names="Municipio",
              title=f"Total por Município ({df_filtrado['Municipio'].nunique()} municípios)")
st.plotly_chart(fig2, use_container_width=True)

# Gráfico de Situação
st.markdown("### ✅ Situação das Consultas")
fig3 = px.histogram(df_filtrado, x="Situacao", color="Situacao",
                    title="Situação Atual das Consultas")
st.plotly_chart(fig3, use_container_width=True)

# Tabela de dados
st.markdown("### 📄 Dados Filtrados")
st.dataframe(df_filtrado)

# Botão de download
st.download_button("⬇️ Baixar dados filtrados",
                   df_filtrado.to_csv(index=False),
                   file_name="consultas_filtradas.csv",
                   mime="text/csv")
