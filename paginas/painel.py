"""
Página principal do dashboard: filtros, gráficos por partido, voto, tema,
comparação entre legislaturas e lista de iniciativas.
"""

import pandas as pd
import plotly.express as px
import streamlit as st

from comum import (ANOS_LEGISLATURA, BD, CORES_ESTADO, CORES_SENTIDO, FONTE, LEGISLATURAS,
                   ORDEM_AUTORES, ORDEM_ESTADO, ORDEM_PARTIDOS, ORDEM_SENTIDO, carregar,
                   estilo, mostrar_tabela, ordenar)

if not BD.exists():
    st.error("Base de dados não encontrada. Corre primeiro: py scripts/02_processar.py")
    st.stop()

ini, autoria, votacoes, votos = carregar(BD.stat().st_mtime)

st.title("Atividade legislativa por partido")
st.caption("Projetos de Lei e Propostas de Lei da Assembleia da República, legislaturas XIII a XVII "
           f"(2015 até hoje). Dados até {ini['data_entrada'].max():%d/%m/%Y} (última entrada registada).")

# ---------------------------------------------------------------------------
# Filtros (numa linha, por cima dos gráficos)
# ---------------------------------------------------------------------------
c0, c1, c2, c3, c4, c5 = st.columns([2.4, 2, 2, 1.8, 1.2, 2])
f_legs = c0.multiselect("Legislatura", LEGISLATURAS, default=["XVII"],
                        format_func=lambda l: f"{l} ({ANOS_LEGISLATURA[l]})", placeholder="Todas")
legs_escolhidas = f_legs or LEGISLATURAS
ini_legs = ini[ini["legislatura"].isin(legs_escolhidas)]
autores_existentes = ordenar(
    autoria.loc[autoria["legislatura"].isin(legs_escolhidas), "autor"].unique().tolist(), ORDEM_AUTORES)
f_autores = c1.multiselect("Partido / autor", autores_existentes, placeholder="Todos")
f_temas = c2.multiselect("Tema", sorted(ini["tema"].unique()), placeholder="Todos")
f_estados = c3.multiselect("Estado", ordenar(ini["estado_resumo"].unique().tolist(), ORDEM_ESTADO),
                           placeholder="Todos")
f_tipo = c4.selectbox("Tipo", ["Todos", "Projeto de Lei", "Proposta de Lei"])
data_min, data_max = ini_legs["data_entrada"].min().date(), ini_legs["data_entrada"].max().date()
f_periodo = c5.date_input("Período (data de entrada)", (data_min, data_max),
                          min_value=data_min, max_value=data_max, format="DD/MM/YYYY",
                          key="periodo_" + "-".join(legs_escolhidas))


def aplicar_filtros(df, com_legislatura=True):
    """Aplica os filtros escolhidos. Sem legislatura/período serve para a aba de comparação."""
    if com_legislatura:
        df = df[df["legislatura"].isin(legs_escolhidas)]
        if isinstance(f_periodo, tuple) and len(f_periodo) == 2:
            inicio, fim = pd.Timestamp(f_periodo[0]), pd.Timestamp(f_periodo[1])
            df = df[df["data_entrada"].between(inicio, fim)]
    if f_autores:
        df = df[df["ini_id"].isin(autoria.loc[autoria["autor"].isin(f_autores), "ini_id"])]
    if f_temas:
        df = df[df["tema"].isin(f_temas)]
    if f_estados:
        df = df[df["estado_resumo"].isin(f_estados)]
    if f_tipo != "Todos":
        df = df[df["tipo"] == f_tipo]
    return df


def autoria_de(iniciativas):
    """Autoria das iniciativas (uma linha por autor; coautorias contam para cada um)."""
    a = autoria.drop(columns="legislatura").merge(
        iniciativas[["ini_id", "legislatura", "estado_resumo", "tema"]], on="ini_id")
    return a[a["autor"].isin(f_autores)] if f_autores else a


sel = aplicar_filtros(ini)
aut_sel = autoria_de(sel)

# ---------------------------------------------------------------------------
# Números principais
# ---------------------------------------------------------------------------
n_aprov = (sel["estado_resumo"] == "Aprovada").sum()
n_rej = (sel["estado_resumo"] == "Rejeitada").sum()
k1, k2, k3, k4 = st.columns(4)
k1.metric("Iniciativas", f"{len(sel)}")
k2.metric("Aprovadas", f"{n_aprov}")
k3.metric("Rejeitadas", f"{n_rej}")
k4.metric("Taxa de aprovação", f"{n_aprov / (n_aprov + n_rej):.0%}" if (n_aprov + n_rej) else "—",
          help="Aprovadas ÷ (aprovadas + rejeitadas). As iniciativas em curso, caducadas, "
               "vetadas, retiradas ou não admitidas não entram na conta.")

if sel.empty:
    st.info("Nenhuma iniciativa corresponde aos filtros escolhidos.")
    st.stop()

aba1, aba2, aba3, aba5, aba4 = st.tabs(["Por partido", "Sentido de voto", "Por tema",
                                        "Comparar legislaturas", "Lista de iniciativas"])

# ---------------------------------------------------------------------------
# Aba 1 — Por partido
# ---------------------------------------------------------------------------
with aba1:
    st.subheader("Iniciativas apresentadas, por estado")
    contagem = aut_sel.groupby(["autor", "estado_resumo"]).size().reset_index(name="n")
    ordem_x = ordenar(contagem["autor"].unique().tolist(), ORDEM_AUTORES)
    fig = px.bar(contagem, x="autor", y="n", color="estado_resumo",
                 category_orders={"autor": ordem_x, "estado_resumo": ORDEM_ESTADO},
                 color_discrete_map=CORES_ESTADO,
                 labels={"autor": "Autor", "n": "Iniciativas", "estado_resumo": "Estado"})
    st.plotly_chart(estilo(fig), width="stretch")
    st.caption("Iniciativas em coautoria contam para cada um dos partidos autores.")

    st.subheader("Taxa de aprovação")
    taxa = (aut_sel.assign(aprovada=aut_sel["estado_resumo"] == "Aprovada",
                           decidida=aut_sel["estado_resumo"].isin(["Aprovada", "Rejeitada"]))
            .groupby("autor")[["aprovada", "decidida"]].sum().reset_index())
    taxa = taxa[taxa["decidida"] > 0]
    taxa["taxa"] = taxa["aprovada"] / taxa["decidida"]
    taxa["rotulo"] = taxa.apply(lambda r: f"{r.taxa:.0%} ({int(r.aprovada)}/{int(r.decidida)})", axis=1)
    fig = px.bar(taxa, x="autor", y="taxa", text="rotulo",
                 category_orders={"autor": ordenar(taxa["autor"].tolist(), ORDEM_AUTORES)},
                 color_discrete_sequence=["#1baf7a"],
                 labels={"autor": "Autor", "taxa": "Taxa de aprovação"},
                 hover_data={"aprovada": True, "decidida": True, "rotulo": False})
    fig.update_yaxes(tickformat=".0%", range=[0, 1.08])
    fig.update_traces(textposition="outside")
    st.plotly_chart(estilo(fig, 340), width="stretch")
    st.caption("Aprovadas ÷ (aprovadas + rejeitadas). Entre parêntesis: aprovadas / decididas. "
               "Atenção: com poucas iniciativas decididas, a percentagem é pouco fiável.")

    st.subheader("Entrada de iniciativas por mês")
    mensal = sel.groupby(sel["data_entrada"].dt.to_period("M").dt.to_timestamp()).size().reset_index(name="n")
    fig = px.bar(mensal, x="data_entrada", y="n", color_discrete_sequence=["#2a78d6"],
                 labels={"data_entrada": "Mês", "n": "Iniciativas"})
    fig.update_xaxes(dtick="M1", tickformat="%b %Y")
    st.plotly_chart(estilo(fig, 280), width="stretch")

# ---------------------------------------------------------------------------
# Aba 2 — Sentido de voto
# ---------------------------------------------------------------------------
with aba2:
    fases = {
        "Generalidade": ["Generalidade"],
        "Votação final global": ["Votação final global"],
        "Especialidade": ["Especialidade"],
        "Todas as votações das iniciativas": ["Generalidade", "Especialidade", "Votação final global",
                                               "Novo decreto (após veto)", "Confirmação (após veto)"],
    }
    escolha = st.radio("Que votações considerar?", list(fases), horizontal=True,
                       help="Requerimentos (adiamentos, baixas à comissão, etc.) não são incluídos.")
    vot_sel = votacoes[votacoes["ini_id"].isin(sel["ini_id"]) & votacoes["fase_curta"].isin(fases[escolha])]
    vp = votos.merge(vot_sel[["votacao_id", "ini_id"]], on="votacao_id")
    vp = vp[vp["partido"].isin(ORDEM_PARTIDOS)]

    if vp.empty:
        st.info("Não há votações deste tipo nas iniciativas selecionadas.")
    else:
        st.subheader("Como votou cada partido nas iniciativas selecionadas")
        dist = vp.groupby(["partido", "sentido"]).size().reset_index(name="n")
        dist["pct"] = dist["n"] / dist.groupby("partido")["n"].transform("sum")
        fig = px.bar(dist, y="partido", x="pct", color="sentido", orientation="h",
                     category_orders={"partido": ordenar(dist["partido"].unique().tolist(), ORDEM_PARTIDOS),
                                      "sentido": ORDEM_SENTIDO},
                     color_discrete_map=CORES_SENTIDO, custom_data=["n"],
                     labels={"partido": "Partido", "pct": "% das votações", "sentido": "Sentido"})
        fig.update_traces(hovertemplate="%{y} — %{fullData.name}: %{x:.0%} (%{customdata[0]} votações)<extra></extra>")
        fig.update_xaxes(tickformat=".0%")
        st.plotly_chart(estilo(fig, 400), width="stretch")
        st.caption(f"{vot_sel['votacao_id'].nunique()} votações. Nas votações por unanimidade "
                   "em que a fonte não lista os partidos, considerou-se que todos os grupos "
                   "parlamentares em funções votaram a favor (exceto ausentes indicados).")

        st.subheader("Quem apoia as iniciativas de quem — % de votos a favor")
        cruz = vp.merge(autoria[["ini_id", "autor"]], on="ini_id")
        cruz = cruz[cruz["autor"].isin(f_autores) if f_autores else cruz["autor"].notna()]
        tabela = (cruz.assign(favor=cruz["sentido"] == "A Favor")
                  .groupby(["partido", "autor"])["favor"].agg(["mean", "size"]).reset_index())
        mapa = tabela.pivot(index="partido", columns="autor", values="mean")
        mapa = mapa.reindex(index=ordenar(mapa.index.tolist(), ORDEM_PARTIDOS),
                            columns=ordenar(mapa.columns.tolist(), ORDEM_AUTORES))
        n_mapa = tabela.pivot(index="partido", columns="autor", values="size").reindex_like(mapa)
        fig = px.imshow(mapa, text_auto=".0%", aspect="auto", zmin=0, zmax=1,
                        color_continuous_scale=["#f0efec", "#86b6ef", "#2a78d6", "#104281"],
                        labels={"x": "Autor da iniciativa", "y": "Partido que vota", "color": "% a favor"})
        fig.update_traces(customdata=n_mapa.values,
                          hovertemplate="%{y} nas iniciativas de %{x}: %{z:.0%} a favor "
                                        "(%{customdata} votações)<extra></extra>")
        fig.update_layout(height=430, margin=dict(l=10, r=10, t=10, b=10))
        fig.update_coloraxes(colorbar_tickformat=".0%")
        st.plotly_chart(fig, width="stretch")
        st.caption("Linhas: partido que vota. Colunas: autor da iniciativa votada.")

# ---------------------------------------------------------------------------
# Aba 3 — Por tema
# ---------------------------------------------------------------------------
with aba3:
    st.caption("O tema vem da comissão parlamentar competente. Nas comissões que juntam vários "
               "assuntos (e nas iniciativas sem comissão), é escolhido por palavras-chave no título.")
    st.subheader("Iniciativas por tema e estado")
    por_tema = sel.groupby(["tema", "estado_resumo"]).size().reset_index(name="n")
    ordem_temas = sel["tema"].value_counts().index.tolist()[::-1]
    fig = px.bar(por_tema, y="tema", x="n", color="estado_resumo", orientation="h",
                 category_orders={"tema": ordem_temas, "estado_resumo": ORDEM_ESTADO},
                 color_discrete_map=CORES_ESTADO,
                 labels={"tema": "Tema", "n": "Iniciativas", "estado_resumo": "Estado"})
    st.plotly_chart(estilo(fig, max(320, 28 * len(ordem_temas))), width="stretch")

    st.subheader("Temas por partido")
    tp = aut_sel.groupby(["tema", "autor"]).size().reset_index(name="n")
    mapa = tp.pivot(index="tema", columns="autor", values="n").fillna(0)
    mapa = mapa.reindex(columns=ordenar(mapa.columns.tolist(), ORDEM_AUTORES))
    fig = px.imshow(mapa, text_auto=True, aspect="auto",
                    color_continuous_scale=["#f0efec", "#86b6ef", "#2a78d6", "#104281"],
                    labels={"x": "Autor", "y": "Tema", "color": "Iniciativas"})
    fig.update_layout(height=max(360, 30 * len(mapa)), margin=dict(l=10, r=10, t=10, b=10))
    st.plotly_chart(fig, width="stretch")

# ---------------------------------------------------------------------------
# Aba 5 — Comparar legislaturas (usa todos os filtros exceto legislatura e período)
# ---------------------------------------------------------------------------
with aba5:
    comp = aplicar_filtros(ini, com_legislatura=False)
    aut_comp = autoria_de(comp)
    aut_comp = aut_comp[aut_comp["autor"].isin(ORDEM_PARTIDOS + ["Governo"])]
    st.caption("Aqui aparecem todas as legislaturas: os filtros de legislatura e período não se "
               "aplicam. Só são mostrados os partidos e o Governo.")
    escala = ["#f0efec", "#86b6ef", "#2a78d6", "#104281"]

    st.subheader("Taxa de aprovação por partido e legislatura")
    t = (aut_comp.assign(aprovada=aut_comp["estado_resumo"] == "Aprovada",
                         decidida=aut_comp["estado_resumo"].isin(["Aprovada", "Rejeitada"]))
         .groupby(["autor", "legislatura"])[["aprovada", "decidida"]].sum().reset_index())
    t = t[t["decidida"] > 0]
    t["taxa"] = t["aprovada"] / t["decidida"]
    t["texto"] = t["aprovada"].astype(int).astype(str) + "/" + t["decidida"].astype(int).astype(str)
    colunas = [l for l in LEGISLATURAS if l in set(t["legislatura"])]
    linhas = ordenar(t["autor"].unique().tolist(), ORDEM_AUTORES)
    taxa_m = t.pivot(index="autor", columns="legislatura", values="taxa").reindex(index=linhas, columns=colunas)
    texto_m = t.pivot(index="autor", columns="legislatura", values="texto").reindex(index=linhas, columns=colunas)
    fig = px.imshow(taxa_m, text_auto=".0%", aspect="auto", zmin=0, zmax=1,
                    color_continuous_scale=escala,
                    labels={"x": "Legislatura", "y": "Autor", "color": "Taxa"})
    fig.update_traces(customdata=texto_m.values,
                      hovertemplate="%{y} na %{x}: %{z:.0%} (%{customdata} aprovadas/decididas)<extra></extra>")
    fig.update_layout(height=430, margin=dict(l=10, r=10, t=10, b=10))
    fig.update_coloraxes(colorbar_tickformat=".0%")
    st.plotly_chart(fig, width="stretch")
    st.caption("Célula vazia: o partido não tinha deputados ou não teve iniciativas decididas nessa legislatura.")

    st.subheader("Iniciativas apresentadas por partido e legislatura")
    n = aut_comp.groupby(["autor", "legislatura"]).size().reset_index(name="n")
    n_m = n.pivot(index="autor", columns="legislatura", values="n").reindex(
        index=ordenar(n["autor"].unique().tolist(), ORDEM_AUTORES),
        columns=[l for l in LEGISLATURAS if l in set(n["legislatura"])])
    fig = px.imshow(n_m, text_auto=True, aspect="auto", color_continuous_scale=escala,
                    labels={"x": "Legislatura", "y": "Autor", "color": "Iniciativas"})
    fig.update_layout(height=430, margin=dict(l=10, r=10, t=10, b=10))
    st.plotly_chart(fig, width="stretch")
    st.caption("Atenção: as legislaturas têm durações diferentes (a XVI durou pouco mais de um ano).")

    st.subheader("Estado das iniciativas em cada legislatura")
    e = comp.groupby(["legislatura", "estado_resumo"]).size().reset_index(name="n")
    e["pct"] = e["n"] / e.groupby("legislatura")["n"].transform("sum")
    fig = px.bar(e, y="legislatura", x="pct", color="estado_resumo", orientation="h",
                 category_orders={"legislatura": LEGISLATURAS, "estado_resumo": ORDEM_ESTADO},
                 color_discrete_map=CORES_ESTADO, custom_data=["n"],
                 labels={"legislatura": "Legislatura", "pct": "% das iniciativas", "estado_resumo": "Estado"})
    fig.update_traces(hovertemplate="%{y}: %{fullData.name} %{x:.0%} (%{customdata[0]})<extra></extra>")
    fig.update_xaxes(tickformat=".0%")
    st.plotly_chart(estilo(fig, 320), width="stretch")

# ---------------------------------------------------------------------------
# Aba 4 — Lista
# ---------------------------------------------------------------------------
with aba4:
    st.caption("As colunas \"O que propõe\" e \"Efeitos pretendidos\" são frases tiradas automaticamente "
               "do texto da própria iniciativa: refletem o que os autores dizem, não uma avaliação independente.")
    lista = sel[["referencia", "legislatura", "data_entrada", "autores", "titulo", "o_que_propoe",
                 "efeitos_pretendidos", "tema", "estado", "data_estado", "lei", "link_parlamento"]] \
        .sort_values("data_entrada", ascending=False).reset_index(drop=True)

    # Escolher uma iniciativa para ver a ficha completa
    rotulos = (lista["referencia"] + " — " + lista["titulo"].str.slice(0, 90)).tolist()
    pos = st.selectbox("Ver a ficha de uma iniciativa", range(len(lista)), index=None,
                       format_func=lambda k: rotulos[k], placeholder="Escreve parte do título ou o número…")
    if pos is not None:
        i = lista.iloc[pos]
        with st.container(border=True):
            st.markdown(f"#### {i['referencia']} — {i['titulo']}")
            st.caption(f"Autor: {i['autores']} · Tema: {i['tema']} · Estado: {i['estado']}"
                       + (f" ({i['lei']})" if pd.notna(i["lei"]) else ""))
            st.markdown("**O que propõe**")
            st.write(i["o_que_propoe"] if pd.notna(i["o_que_propoe"]) else "Sem informação no texto disponível.")
            st.markdown("**Efeitos pretendidos (segundo os autores)**")
            st.write(i["efeitos_pretendidos"] if pd.notna(i["efeitos_pretendidos"])
                     else "Sem informação no texto disponível.")
            st.markdown(f"[Ver a iniciativa completa no site do Parlamento]({i['link_parlamento']})")

    MAX_LINHAS = 300
    tabela = lista.head(MAX_LINHAS).rename(columns={
        "referencia": "Iniciativa", "legislatura": "Legislatura", "data_entrada": "Entrada",
        "autores": "Autor", "titulo": "Título", "o_que_propoe": "O que propõe",
        "efeitos_pretendidos": "Efeitos pretendidos (segundo os autores)", "tema": "Tema",
        "estado": "Estado", "data_estado": "Data do estado", "lei": "Lei", "link_parlamento": "Página"})
    mostrar_tabela(tabela, formatos={"Entrada": lambda d: d.strftime("%d/%m/%Y")},
                   links={"Página": "abrir"}, altura=600)
    if len(lista) > MAX_LINHAS:
        st.caption(f"A mostrar as {MAX_LINHAS} mais recentes de {len(lista)}. Usa os filtros ou "
                   "descarrega o CSV para ver todas.")

    st.download_button("Descarregar CSV", lista.to_csv(index=False).encode("utf-8-sig"),
                       "iniciativas_filtradas.csv", "text/csv")

st.divider()
st.caption(FONTE)
