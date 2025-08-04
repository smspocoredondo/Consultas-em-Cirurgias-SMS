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
    colunas_relevantes = ['Data', 'Unidade Desejada', 'CNS', 'Paciente', 'Procedimento',
                          'Unidade', 'Municipio', 'Situacao']
    df = df.dropna(subset=colunas_relevantes)
    return df

df = load_data()

# Filtros
st.sidebar.header("🔍 Filtros")
municipio = st.sidebar.selectbox("Município", ["Todos"] + sorted(df["Municipio"].dropna().unique().tolist()))
procedimento = st.sidebar.selectbox("Procedimento", ["Todos"] + sorted(df["Procedimento"].dropna().unique().tolist()))
situacao = st.sidebar.selectbox("Situação", ["Todos"] + sorted(df["Situacao"].dropna().unique().tolist()))

# Aplicar filtros
df_filtrado = df.copy()
if municipio != "Todos":
    df_filtrado = df_filtrado[df_filtrado["Municipio"] == municipio]
if procedimento != "Todos":
    df_filtrado = df_filtrado[df_filtrado["Procedimento"] == procedimento]
if situacao != "Todos":
    df_filtrado = df_filtrado[df_filtrado["Situacao"] == situacao]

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
              title="Total por Procedimento")
st.plotly_chart(fig1, use_container_width=True)

# Gráfico de Municípios
st.markdown("### 🗺️ Distribuição por Município")
fig2 = px.pie(df_filtrado, names="Municipio", title="Total por Município")
st.plotly_chart(fig2, use_container_width=True)

# Gráfico de Situação
st.markdown("### ✅ Situação das Consultas")
fig3 = px.histogram(df_filtrado, x="Situacao", color="Situacao", title="Situação Atual")
st.plotly_chart(fig3, use_container_width=True)

# Tabela de dados
st.markdown("### 📄 Dados Filtrados")
st.dataframe(df_filtrado)

# Botão de download
st.download_button("⬇️ Baixar dados filtrados", df_filtrado.to_csv(index=False),
                   file_name="consultas_filtradas.csv", mime="text/csv")
