"""
Código partilhado pelas páginas do dashboard: cores, ordem dos partidos,
leitura dos dados e aspeto dos gráficos.
"""

import sqlite3
from pathlib import Path

import pandas as pd
import streamlit as st

RAIZ = Path(__file__).resolve().parent
BD = RAIZ / "data" / "processed" / "quorum.db"
ELEITOS = RAIZ / "data" / "deputados_eleitos.csv"

# ---------------------------------------------------------------------------
# Cores (fixas: cada estado/sentido tem sempre a mesma cor, mesmo com filtros)
# ---------------------------------------------------------------------------
CORES_ESTADO = {
    "Aprovada": "#1baf7a",
    "Rejeitada": "#eb6834",
    "Caducada": "#eda100",
    "Vetada": "#e87ba4",
    "Em curso": "#2a78d6",
    "Retirada": "#a3a29b",
    "Não admitida": "#6b6a64",
}
ORDEM_ESTADO = list(CORES_ESTADO)

CORES_SENTIDO = {
    "A Favor": "#2a78d6",
    "Abstenção": "#c3c2b7",
    "Contra": "#eb6834",
    "Ausência": "#e1e0d9",
    "Indeterminado": "#6b6a64",
}
ORDEM_SENTIDO = list(CORES_SENTIDO)

# Ordem dos partidos nos gráficos (da esquerda para a direita no hemiciclo),
# seguida dos autores não partidários
ORDEM_PARTIDOS = ["BE", "PCP", "PEV", "L", "PAN", "PS", "JPP", "PSD", "CDS-PP", "IL", "CH"]
ORDEM_AUTORES = ORDEM_PARTIDOS + ["Governo", "ALRAM", "ALRAA", "Cidadãos", "Deputados", "Não inscritos"]

LEGISLATURAS = ["XIII", "XIV", "XV", "XVI", "XVII"]
ANOS_LEGISLATURA = {"XIII": "2015-2019", "XIV": "2019-2022", "XV": "2022-2024",
                    "XVI": "2024-2025", "XVII": "2025-"}

FONTE = ("Fonte: Assembleia da República — Dados Abertos "
         "([parlamento.pt](https://www.parlamento.pt/Cidadania/Paginas/DadosAbertos.aspx)).")


# ---------------------------------------------------------------------------
# Carregar dados (fica em memória para não reler a cada clique)
# ---------------------------------------------------------------------------
@st.cache_data
def carregar(data_modificacao):
    # data_modificacao muda sempre que a base de dados é recriada, o que obriga a reler os dados
    with sqlite3.connect(BD) as con:
        ini = pd.read_sql("SELECT * FROM iniciativas", con)
        autoria = pd.read_sql("SELECT * FROM autoria", con)
        votacoes = pd.read_sql("SELECT * FROM votacoes", con)
        votos = pd.read_sql("SELECT * FROM votos_partido", con)
        # Colunas explicativas (criadas por scripts/03_textos.py), se já existirem
        tem_textos = con.execute(
            "SELECT 1 FROM sqlite_master WHERE type='table' AND name='textos'").fetchone()
        if tem_textos:
            textos = pd.read_sql("SELECT ini_id, o_que_propoe, efeitos_pretendidos FROM textos", con)
            ini = ini.merge(textos, on="ini_id", how="left")
        else:
            ini["o_que_propoe"] = None
            ini["efeitos_pretendidos"] = None
    ini["data_entrada"] = pd.to_datetime(ini["data_entrada"])
    votacoes["data"] = pd.to_datetime(votacoes["data"])
    return ini, autoria, votacoes, votos


def ordenar(valores, ordem):
    """Ordena uma lista segundo uma ordem de referência (o que não está nela vai para o fim)."""
    return sorted(valores, key=lambda v: ordem.index(v) if v in ordem else len(ordem))


def estilo(fig, altura=380):
    """Aspeto comum a todos os gráficos: barras finas, cantos arredondados, grelha discreta."""
    fig.update_layout(height=altura, margin=dict(l=10, r=10, t=10, b=10),
                      bargap=0.35, barcornerradius=4, legend_title_text="",
                      legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0))
    fig.update_traces(marker_line_width=2, marker_line_color="rgba(0,0,0,0)")
    fig.update_yaxes(gridcolor="rgba(137,135,129,0.25)", title_text="")
    fig.update_xaxes(title_text="")
    return fig


@st.cache_data
def carregar_eleitos():
    """Deputados eleitos por partido no início de cada legislatura (resultados oficiais)."""
    return pd.read_csv(ELEITOS)


def mostrar_tabela(df, formatos=None, links=None, altura=None):
    """
    Mostra uma tabela em HTML simples.

    Usamos isto em vez de st.dataframe porque o st.dataframe precisa da biblioteca
    pyarrow, que o Controlo Inteligente de Aplicações do Windows bloqueia neste PC.
    - formatos: {coluna: função que transforma o valor em texto}, ex. {"Taxa": "{:.0%}".format}
    - links:    {coluna: texto do link}; o valor da coluna é o endereço
    - altura:   altura máxima em píxeis (aparece uma barra de deslocamento)
    """
    import html as html_lib
    formatos, links = formatos or {}, links or {}

    def celula(coluna, valor):
        if valor is None or (not isinstance(valor, str) and pd.isna(valor)):
            return ""
        if coluna in links:
            return f'<a href="{html_lib.escape(str(valor))}" target="_blank">{links[coluna]}</a>'
        texto = formatos[coluna](valor) if coluna in formatos else str(valor)
        return html_lib.escape(texto)

    cabecalho = "".join(f"<th>{html_lib.escape(str(c))}</th>" for c in df.columns)
    corpo = "".join(
        "<tr>" + "".join(f"<td>{celula(c, v)}</td>" for c, v in zip(df.columns, linha)) + "</tr>"
        for linha in df.itertuples(index=False, name=None))
    limite = f"max-height:{altura}px;" if altura else ""
    st.html(f"""
    <style>
      .tabela-q {{ overflow:auto; {limite} border:1px solid rgba(137,135,129,.35); border-radius:6px; }}
      .tabela-q table {{ border-collapse:collapse; width:100%; font-size:14px; font-family:sans-serif; }}
      .tabela-q th {{ position:sticky; top:0; background:rgba(137,135,129,.18); backdrop-filter:blur(4px);
                      text-align:left; padding:6px 8px; font-weight:600; }}
      .tabela-q td {{ padding:6px 8px; border-top:1px solid rgba(137,135,129,.25); vertical-align:top; }}
      .tabela-q a {{ color:#2a78d6; }}
    </style>
    <div class="tabela-q"><table><thead><tr>{cabecalho}</tr></thead><tbody>{corpo}</tbody></table></div>
    """)
