"""
Página "Programas eleitorais": resumo de cada programa e principais medidas em
7 temas (habitação, economia, pensões, segurança, imigração, educação, saúde),
com comparação entre partidos e ligação à atividade legislativa.

Os resumos estão em data/programas/resumos/*.json. Foram escritos a partir dos
PDFs da pasta "Programas eleitorais"; cada medida indica a página do PDF.
"""

import json
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from comum import BD, FONTE, carregar, estilo, mostrar_tabela

RAIZ = Path(__file__).resolve().parent.parent
PASTA_RESUMOS = RAIZ / "data" / "programas" / "resumos"
PASTA_PDF = RAIZ / "Programas eleitorais"

TEMAS = ["Habitação", "Economia", "Pensões e reforma", "Segurança", "Imigração", "Educação", "Saúde"]

# Como cada tema dos programas corresponde aos temas das iniciativas no Parlamento
TEMAS_PARLAMENTO = {
    "Habitação": ["Habitação"],
    "Economia": ["Finanças e Fiscalidade", "Economia e Consumo"],
    "Pensões e reforma": ["Trabalho e Segurança Social"],
    "Segurança": ["Segurança e Administração Interna"],
    "Imigração": ["Imigração e Nacionalidade"],
    "Educação": ["Educação e Ciência"],
    "Saúde": ["Saúde"],
}

# Que grupos parlamentares correspondem a cada candidatura
GRUPOS = {"PS": ["PS"], "PSD": ["PSD"], "AD (PSD/CDS-PP)": ["PSD", "CDS-PP"], "IL": ["IL"], "L": ["L"]}
NOME = {"L": "LIVRE"}


@st.cache_data
def carregar_programas():
    programas = [json.loads(f.read_text(encoding="utf-8")) for f in sorted(PASTA_RESUMOS.glob("*.json"))]
    return sorted(programas, key=lambda p: (p["eleicao"], p["partido"]))


def nome_programa(p):
    return f"{NOME.get(p['partido'], p['partido'])} — {p['eleicao']}"


def lista_medidas(medidas):
    """Lista de medidas em markdown, com a página do programa."""
    return "\n".join(f"- {m['medida']} *(p. {m['pagina']})*" for m in medidas)


programas = carregar_programas()

st.title("Programas eleitorais")
st.caption(
    "Resumos e medidas escritos com base nos programas eleitorais (PDF), com a página onde cada "
    "medida aparece. São uma seleção das medidas principais, não uma lista completa. Programas "
    "disponíveis: PS e PSD (2019 e 2022), AD (2024 e 2025), IL e LIVRE (2025). Não há programas "
    "de CH, BE, PCP, PAN, JPP ou CDS-PP isolado.")

aba1, aba2, aba3 = st.tabs(["Por partido", "Comparar por tema", "Da promessa ao Parlamento"])

# ---------------------------------------------------------------------------
# Aba 1 — Um programa de cada vez
# ---------------------------------------------------------------------------
with aba1:
    escolha = st.selectbox("Programa", programas, format_func=nome_programa,
                           index=len(programas) - 1)
    st.subheader(f"{NOME.get(escolha['partido'], escolha['partido'])}: \"{escolha['titulo']}\"")
    st.caption(f"{escolha['eleicao']} · legislatura seguinte: {escolha['legislatura']}")
    st.markdown(escolha["resumo"])

    for tema in TEMAS:
        with st.expander(tema, expanded=tema == "Habitação"):
            st.markdown(lista_medidas(escolha["temas"].get(tema, [])) or "Sem medidas sobre este tema.")

    pdf = PASTA_PDF / escolha["ficheiro"]
    if pdf.exists():
        st.download_button("Descarregar o programa completo (PDF)", pdf.read_bytes(),
                           file_name=pdf.name, mime="application/pdf")

# ---------------------------------------------------------------------------
# Aba 2 — Comparar partidos num tema
# ---------------------------------------------------------------------------
with aba2:
    c1, c2 = st.columns(2)
    eleicoes = sorted({p["eleicao"] for p in programas}, reverse=True)
    eleicao = c1.selectbox("Eleição", eleicoes)
    tema = c2.selectbox("Tema", TEMAS)
    da_eleicao = [p for p in programas if p["eleicao"] == eleicao]
    colunas = st.columns(len(da_eleicao))
    for coluna, p in zip(colunas, da_eleicao):
        with coluna:
            with st.container(border=True):
                st.markdown(f"**{NOME.get(p['partido'], p['partido'])}**")
                st.markdown(lista_medidas(p["temas"].get(tema, [])))

# ---------------------------------------------------------------------------
# Aba 3 — O que o partido apresentou no Parlamento a seguir
# ---------------------------------------------------------------------------
with aba3:
    st.markdown(
        "Quantos projetos e propostas de lei o partido apresentou sobre cada tema na legislatura "
        "que se seguiu à eleição, e quantos foram aprovados. Serve para ver onde o partido "
        "concentrou a atividade parlamentar; **não** mede se cada promessa foi cumprida.")
    if not BD.exists():
        st.error("Base de dados não encontrada. Corre primeiro: py scripts/02_processar.py")
        st.stop()
    ini, autoria, _, _ = carregar(BD.stat().st_mtime)

    escolha3 = st.selectbox("Programa ", programas, format_func=nome_programa,
                            index=len(programas) - 1, key="prog_parlamento")
    grupos = GRUPOS.get(escolha3["partido"], [escolha3["partido"]])
    leg = escolha3["legislatura"]
    ids = autoria.loc[(autoria["legislatura"] == leg) & (autoria["autor"].isin(grupos)), "ini_id"]
    if escolha3["partido"].startswith("AD") or escolha3["partido"] == "PS":
        # Partido no Governo: as Propostas de Lei do Governo também contam
        governo = autoria.loc[(autoria["legislatura"] == leg) & (autoria["autor"] == "Governo"), "ini_id"]
        governou = (escolha3["partido"] == "PS" and leg in ("XIV", "XV")) or \
                   (escolha3["partido"].startswith("AD") and leg in ("XVI", "XVII"))
        if governou:
            ids = pd.concat([ids, governo])
            st.caption("Este partido formou Governo nessa legislatura: incluem-se as Propostas de Lei do Governo.")
    do_partido = ini[ini["ini_id"].isin(ids)]

    linhas = []
    for tema3 in TEMAS:
        sel = do_partido[do_partido["tema"].isin(TEMAS_PARLAMENTO[tema3])]
        linhas.append({"Tema": tema3, "Iniciativas": len(sel),
                       "Aprovadas": int((sel["estado_resumo"] == "Aprovada").sum()),
                       "Medidas no programa": len(escolha3["temas"].get(tema3, []))})
    tabela = pd.DataFrame(linhas)

    fig = px.bar(tabela, y="Tema", x="Iniciativas", orientation="h", text="Iniciativas",
                 category_orders={"Tema": TEMAS}, color_discrete_sequence=["#2a78d6"],
                 hover_data={"Aprovadas": True})
    fig.update_traces(textposition="outside")
    st.plotly_chart(estilo(fig, 320), width="stretch")
    mostrar_tabela(tabela)
    st.caption(f"Legislatura {leg}. Os temas do Parlamento foram agrupados assim: "
               + "; ".join(f"{k} = {', '.join(v)}" for k, v in TEMAS_PARLAMENTO.items())
               + ". \"Pensões e reforma\" inclui toda a área do Trabalho e Segurança Social.")

st.divider()
st.caption("Programas eleitorais fornecidos pelo utilizador (PDF). " + FONTE)
