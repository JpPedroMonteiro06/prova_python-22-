
import pandas as pd
import plotly as px
import streamlit as st

ARQUIVO = "numero_veiculos.csv"
CIDADES = ["Belo Horizonte", "Betim", "Contagem"]
FONTE = "https://basedosdados.org/"

st.set_page_config(page_title="Frota de veículos - BH, Betim e Contagem", layout="wide")


@st.cache_data
def carregar_dados():
    
    try:
        df = pd.read_csv(ARQUIVO, sep=None, engine="python", encoding="utf-8")
    except UnicodeDecodeError:
        df = pd.read_csv(ARQUIVO, sep=None, engine="python", encoding="latin-1")

    df.columns = df.columns.str.strip().str.lower()


    df["ano"] = pd.to_numeric(df["ano"], errors="coerce")
    df["mes"] = pd.to_numeric(df["mes"], errors="coerce")
    df["quantidade"] = pd.to_numeric(df["quantidade"], errors="coerce").fillna(0)
    df["id_municipio_nome"] = df["id_municipio_nome"].astype(str).str.strip()
    df["tipo_veiculo"] = df["tipo_veiculo"].astype(str).str.strip()

    
    df = df[df["id_municipio_nome"].isin(CIDADES)]
    df = df[(df["ano"] == 2025) & (df["mes"] == 12)]


    df = (
        df.groupby(["id_municipio_nome", "tipo_veiculo"], as_index=False)["quantidade"]
        .sum()
    )

   
    df = df[df["quantidade"] > 0]
    df["quantidade"] = df["quantidade"].astype(int)

    return df.sort_values(["id_municipio_nome", "quantidade"], ascending=[True, False]).reset_index(drop=True)


dados = carregar_dados()

st.title("Painel da frota de veículos - Belo Horizonte, Betim e Contagem")

st.sidebar.header("Visualização")
opcao = st.sidebar.radio("Escolha o que exibir:", ["Tabela", "Gráficos"])
st.sidebar.markdown(f"Fonte dos dados: [{FONTE}]({FONTE})")

if opcao == "Tabela":
    st.header("Tabela - frota em dezembro de 2025")
    st.dataframe(dados, hide_index=True)
else:
    st.header("Gráficos - frota por tipo de veículo (dezembro de 2025)")
    for cidade in CIDADES:
        df_cidade = dados[dados["id_municipio_nome"] == cidade]
        fig = px.pie(
            df_cidade,
            names="tipo_veiculo",
            values="quantidade",
            title=f"{cidade} - total de {df_cidade['quantidade'].sum():,}".replace(",", ".") + " veículos",
        )
        fig.update_traces(textposition="inside", textinfo="percent+label")
        st.plotly_chart(fig)

st.caption(f"Fonte dos dados: {FONTE}")



