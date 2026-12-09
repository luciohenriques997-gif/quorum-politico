"""
Página de estatísticas: comparação entre partidos numa legislatura
(deputados eleitos, iniciativas, aprovação, afinidade de voto, ...) e entre legislaturas.
"""

import pandas as pd
import plotly.express as px
import streamlit as st

from comum import (ANOS_LEGISLATURA, BD, FONTE, LEGISLATURAS, ORDEM_AUTORES, ORDEM_PARTIDOS,
                   carregar, carregar_eleitos, estilo, mostrar_tabela, ordenar)

if not BD.exists():
    st.error("Base de dados não encontrada. Corre primeiro: py scripts/02_processar.py")
    st.stop()

ini, autoria, votacoes, votos = carregar(BD.stat().st_mtime)
eleitos = carregar_eleitos()

AZUL = "#2a78d6"
ESCALA = ["#f0efec", "#86b6ef", "#2a78d6", "#104281"]

st.title("Estatísticas por partido")
leg = st.selectbox("Legislatura", LEGISLATURAS[::-1],
                   format_func=lambda l: f"{l} ({ANOS_LEGISLATURA[l]})")

ini_leg = ini[ini["legislatura"] == leg]
aut_leg = autoria[autoria["legislatura"] == leg].merge(
    ini_leg[["ini_id", "estado_resumo", "estado", "data_entrada", "data_estado"]], on="ini_id")
eleitos_leg = eleitos[eleitos["legislatura"] == leg].set_index("partido")["deputados"]

# Votações de plenário sobre as iniciativas desta legislatura (sem requerimentos)
vot_leg = votacoes[(votacoes["legislatura"] == leg) &
                   (votacoes["fase_curta"] != "Requerimento/procedimento")]
vp_leg = votos.merge(vot_leg[["votacao_id", "ini_id", "resultado"]].drop_duplicates("votacao_id"),
                     on="votacao_id")
vp_leg = vp_leg[vp_leg["partido"].isin(ORDEM_PARTIDOS)]

# ---------------------------------------------------------------------------
# Tabela resumo
# ---------------------------------------------------------------------------
st.subheader("Resumo por partido")

linhas = []
autores = ordenar([a for a in aut_leg["autor"].unique() if a in ORDEM_PARTIDOS + ["Governo"]]
                  + [p for p in eleitos_leg.index if p not in aut_leg["autor"].unique()], ORDEM_AUTORES)
total_iniciativas = ini_leg["ini_id"].nunique()
for autor in autores:
    a = aut_leg[aut_leg["autor"] == autor]
    aprovadas = (a["estado_resumo"] == "Aprovada").sum()
    rejeitadas = (a["estado_resumo"] == "Rejeitada").sum()
    deputados = eleitos_leg.get(autor)
    v = vp_leg[vp_leg["partido"] == autor]
    venceu = ((v["sentido"] == "A Favor") & (v["resultado"] == "Aprovado")) | \
             ((v["sentido"] == "Contra") & (v["resultado"] == "Rejeitado"))
    linhas.append({
        "Partido": autor,
        "Deputados eleitos": deputados,
        "% dos deputados": deputados / 230 if deputados else None,
        "Iniciativas apresentadas": len(a),
        "% das iniciativas": len(a) / total_iniciativas if total_iniciativas else None,
        "Iniciativas por deputado": len(a) / deputados if deputados else None,
        "Aprovadas": aprovadas,
        "Rejeitadas": rejeitadas,
        "Taxa de aprovação": aprovadas / (aprovadas + rejeitadas) if aprovadas + rejeitadas else None,
        "Do lado vencedor nas votações": venceu.mean() if len(v) else None,
    })
resumo = pd.DataFrame(linhas)

percentagem = "{:.0%}".format
mostrar_tabela(resumo, formatos={
    "Deputados eleitos": "{:.0f}".format,
    "% dos deputados": percentagem,
    "% das iniciativas": percentagem,
    "Iniciativas por deputado": "{:.1f}".format,
    "Taxa de aprovação": percentagem,
    "Do lado vencedor nas votações": percentagem,
})
st.caption("Deputados eleitos: resultados oficiais das eleições (composição inicial dos grupos "
           "parlamentares). Iniciativas em coautoria contam para cada partido. O Governo não tem "
           "deputados: as suas iniciativas são as Propostas de Lei. Taxa de aprovação = aprovadas ÷ "
           "(aprovadas + rejeitadas). Do lado vencedor = % das votações em que o partido votou a "
           "favor do que foi aprovado ou contra o que foi rejeitado.")

partidos = resumo[resumo["Partido"].isin(ORDEM_PARTIDOS)]
ordem = partidos["Partido"].tolist()

# ---------------------------------------------------------------------------
# Peso no parlamento vs peso nas iniciativas
# ---------------------------------------------------------------------------
c1, c2 = st.columns(2)
with c1:
    st.subheader("Iniciativas por deputado")
    fig = px.bar(partidos, x="Partido", y="Iniciativas por deputado", text_auto=".1f",
                 category_orders={"Partido": ordem}, color_discrete_sequence=[AZUL])
    fig.update_traces(textposition="outside")
    st.plotly_chart(estilo(fig, 340), width="stretch")
    st.caption("Partidos pequenos apresentam muito mais iniciativas por deputado.")

with c2:
    st.subheader("Peso nos deputados vs peso nas iniciativas")
    peso = partidos.melt(id_vars="Partido", value_vars=["% dos deputados", "% das iniciativas"],
                         var_name="Medida", value_name="Percentagem")
    fig = px.bar(peso, x="Partido", y="Percentagem", color="Medida", barmode="group",
                 category_orders={"Partido": ordem},
                 color_discrete_map={"% dos deputados": "#86b6ef", "% das iniciativas": "#104281"})
    fig.update_yaxes(tickformat=".0%")
    st.plotly_chart(estilo(fig, 340), width="stretch")

# ---------------------------------------------------------------------------
# Afinidade de voto
# ---------------------------------------------------------------------------
st.subheader("Afinidade de voto entre partidos")
sentidos = vp_leg[vp_leg["sentido"].isin(["A Favor", "Contra", "Abstenção"])] \
    .pivot_table(index="votacao_id", columns="partido", values="sentido", aggfunc="first")
lista_p = ordenar([p for p in sentidos.columns if p in ORDEM_PARTIDOS], ORDEM_PARTIDOS)
afinidade = pd.DataFrame(index=lista_p, columns=lista_p, dtype=float)
for p1 in lista_p:
    for p2 in lista_p:
        if p1 == p2:
            afinidade.loc[p1, p2] = 1.0
            continue
        # votações em que os dois partidos votaram
        ambos = sentidos[[p1, p2]].dropna()
        afinidade.loc[p1, p2] = (ambos[p1] == ambos[p2]).mean() if len(ambos) else None
fig = px.imshow(afinidade, text_auto=".0%", zmin=0, zmax=1, aspect="auto",
                color_continuous_scale=ESCALA,
                labels={"x": "", "y": "", "color": "Mesmo sentido"})
fig.update_traces(hovertemplate="%{y} e %{x} votaram no mesmo sentido em %{z:.0%} das votações<extra></extra>")
fig.update_layout(height=460, margin=dict(l=10, r=10, t=10, b=10))
fig.update_coloraxes(colorbar_tickformat=".0%")
st.plotly_chart(fig, width="stretch")
st.caption(f"% das {len(sentidos)} votações de plenário (generalidade, especialidade e votação final "
           "global dos projetos e propostas de lei) em que os dois partidos votaram da mesma forma "
           "(a favor, contra ou abstenção). Inclui as unanimidades.")

# ---------------------------------------------------------------------------
# Tempo até à decisão e resultado das próprias iniciativas
# ---------------------------------------------------------------------------
c3, c4 = st.columns(2)
with c3:
    st.subheader("Tempo até à decisão (mediana)")
    decididas = aut_leg[aut_leg["estado_resumo"].isin(["Aprovada", "Rejeitada"])].copy()
    decididas["dias"] = (pd.to_datetime(decididas["data_estado"]) - decididas["data_entrada"]).dt.days
    tempo = decididas[decididas["autor"].isin(ORDEM_PARTIDOS + ["Governo"])] \
        .groupby(["autor", "estado_resumo"])["dias"].median().reset_index()
    fig = px.bar(tempo, x="autor", y="dias", color="estado_resumo", barmode="group", text_auto=".0f",
                 category_orders={"autor": ordenar(tempo["autor"].unique().tolist(), ORDEM_AUTORES),
                                  "estado_resumo": ["Aprovada", "Rejeitada"]},
                 color_discrete_map={"Aprovada": "#1baf7a", "Rejeitada": "#eb6834"},
                 labels={"dias": "Dias", "autor": "Autor"})
    st.plotly_chart(estilo(fig, 340), width="stretch")
    st.caption("Dias entre a entrada da iniciativa e a decisão (aprovação final ou rejeição). "
               "Mediana: metade das iniciativas demorou menos do que isto.")

with c4:
    st.subheader("Como votou cada partido nas iniciativas dos outros")
    vp_outros = vp_leg.merge(autoria[["ini_id", "autor"]], on="ini_id")
    vp_outros = vp_outros[vp_outros["autor"] != vp_outros["partido"]].drop_duplicates(["votacao_id", "partido"])
    favor = vp_outros.groupby("partido")["sentido"].apply(lambda s: (s == "A Favor").mean()).reset_index()
    favor.columns = ["Partido", "A favor"]
    fig = px.bar(favor, x="Partido", y="A favor", text_auto=".0%",
                 category_orders={"Partido": ordenar(favor["Partido"].tolist(), ORDEM_PARTIDOS)},
                 color_discrete_sequence=[AZUL])
    fig.update_yaxes(tickformat=".0%", range=[0, 1.08])
    fig.update_traces(textposition="outside")
    st.plotly_chart(estilo(fig, 340), width="stretch")
    st.caption("% das votações de iniciativas de outros autores em que o partido votou a favor.")

# ---------------------------------------------------------------------------
# Entre legislaturas
# ---------------------------------------------------------------------------
st.divider()
st.subheader("Iniciativas por deputado, em todas as legislaturas")
n = autoria[autoria["autor"].isin(ORDEM_PARTIDOS)].groupby(["legislatura", "autor"]).size() \
    .reset_index(name="iniciativas")
n = n.merge(eleitos, left_on=["legislatura", "autor"], right_on=["legislatura", "partido"])
n["por_deputado"] = n["iniciativas"] / n["deputados"]
mapa = n.pivot(index="autor", columns="legislatura", values="por_deputado").reindex(
    index=ordenar(n["autor"].unique().tolist(), ORDEM_PARTIDOS),
    columns=[l for l in LEGISLATURAS if l in set(n["legislatura"])])
fig = px.imshow(mapa, text_auto=".1f", aspect="auto", color_continuous_scale=ESCALA,
                labels={"x": "Legislatura", "y": "Partido", "color": "Por deputado"})
fig.update_layout(height=430, margin=dict(l=10, r=10, t=10, b=10))
st.plotly_chart(fig, width="stretch")
st.caption("Nº de projetos de lei apresentados ÷ deputados eleitos. Atenção: as legislaturas têm "
           "durações diferentes (a XVI durou pouco mais de um ano; a XVII ainda está a decorrer).")

st.divider()
st.caption(FONTE)
