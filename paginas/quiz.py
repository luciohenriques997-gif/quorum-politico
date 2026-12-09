"""
Página "Quiz OE2027": o utilizador vota as mesmas propostas de alteração ao
Orçamento do Estado para 2027 que os partidos votaram e vê com quem concorda mais.

As perguntas estão em data/oe2027/quiz_oe2027.json (criado por scripts/04_quiz_oe2027.py).
As respostas ficam guardadas em data/oe2027/respostas_quiz.json a cada clique, por isso
podes fechar o dashboard e continuar mais tarde.

Como se calcula a concordância, em cada pergunta respondida:
- mesmo sentido de voto                       -> 1 ponto
- um absteve-se e o outro votou a favor/contra -> 0,5 pontos
- sentidos opostos (a favor vs. contra)        -> 0 pontos
A percentagem de cada partido é a média dos pontos nas perguntas respondidas.
"""

import json
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from comum import CORES_SENTIDO, ORDEM_PARTIDOS, estilo, mostrar_tabela, ordenar

RAIZ = Path(__file__).resolve().parent.parent
DADOS = RAIZ / "data" / "oe2027" / "quiz_oe2027.json"
RESPOSTAS = RAIZ / "data" / "oe2027" / "respostas_quiz.json"

NOME = {"L": "LIVRE", "CH": "Chega"}
SALTAR = "Não sei / saltar"
OPCOES = ["A Favor", "Abstenção", "Contra", SALTAR]
COR_PARTIDO = {
    "BE": "#c9184a", "PCP": "#b5121b", "L": "#7cb342", "PAN": "#1d8a8a", "PS": "#e75480",
    "JPP": "#00a19a", "PSD": "#f28c28", "CDS-PP": "#1b4f9c", "IL": "#00b3e3", "CH": "#202b5b",
}
TRIO = ["PSD", "IL", "L"]   # partidos a comparar em detalhe
SIMBOLO = {"A Favor": "✅ Favor", "Contra": "❌ Contra", "Abstenção": "➖ Abst."}


@st.cache_data
def carregar_quiz(data_modificacao):
    # data_modificacao muda sempre que o JSON é recriado, o que obriga a reler as perguntas
    return json.loads(DADOS.read_text(encoding="utf-8"))


def ler_respostas():
    if RESPOSTAS.exists():
        try:
            return json.loads(RESPOSTAS.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            return {}
    return {}


def gravar_respostas(respostas):
    RESPOSTAS.write_text(json.dumps(respostas, ensure_ascii=False, indent=1), encoding="utf-8")


def ao_responder(pa):
    """Chamada sempre que se muda uma resposta: atualiza e grava logo no disco."""
    valor = st.session_state[f"r_{pa}"]
    respostas = st.session_state["respostas"]
    if valor == SALTAR:
        respostas.pop(pa, None)
    else:
        respostas[pa] = valor
    gravar_respostas(respostas)


def pontos(meu, deles):
    if meu == deles:
        return 1.0
    if "Abstenção" in (meu, deles):
        return 0.5
    return 0.0


def nome(p):
    return NOME.get(p, p)


def separa_trio(q):
    votos = [q["votos"].get(p) for p in TRIO]
    return None not in votos and len(set(votos)) > 1


def separa_psd_il(q):
    """PSD e IL votam muitas vezes igual (e o LIVRE ao contrário): estas são as que os distinguem."""
    return q["votos"].get("PSD") != q["votos"].get("IL")


quiz = carregar_quiz(DADOS.stat().st_mtime)
perguntas = quiz["perguntas"]
por_pa = {q["proposta"]: q for q in perguntas}
partidos = ordenar({p for q in perguntas for p in q["votos"]}, ORDEM_PARTIDOS)
temas = list(dict.fromkeys(q["tema"] for q in perguntas))

if "respostas" not in st.session_state:
    # Só respostas a perguntas que ainda existem
    st.session_state["respostas"] = {pa: r for pa, r in ler_respostas().items() if pa in por_pa}
respostas = st.session_state["respostas"]

st.title("Quiz: de que lado estás no OE2027?")
st.caption(
    f"{len(perguntas)} propostas de alteração ao Orçamento do Estado para 2027, votadas no Parlamento "
    "entre 18 e 24 de novembro de 2026. Vota como se fosses deputado e vê com que partidos concordas mais. "
    "Não vês quem propôs nem como os partidos votaram enquanto respondes. Os argumentos “a favor” e "
    "“contra” resumem as posições habituais de cada lado.")

st.progress(len(respostas) / len(perguntas),
            text=f"Respondeste a {len(respostas)} de {len(perguntas)} perguntas · "
                 "as respostas ficam guardadas automaticamente")

aba_perguntas, aba_resultado = st.tabs(["📝 Perguntas", "📊 O teu resultado"])

# ---------------------------------------------------------------------------
# Perguntas (um tema de cada vez, para a página ser rápida)
# ---------------------------------------------------------------------------
with aba_perguntas:
    c1, c2 = st.columns(2)
    so_por_responder = c1.toggle("Mostrar só as que ainda não respondi", value=True)
    so_trio = c2.toggle("Só perguntas em que PSD e IL votaram diferente",
                        help="O LIVRE costuma votar ao contrário dos dois; estas são as que ajudam a distinguir PSD de IL.")

    def contagem(tema):
        qs = [q for q in perguntas if q["tema"] == tema and (not so_trio or separa_psd_il(q))]
        feitas = sum(q["proposta"] in respostas for q in qs)
        return feitas, len(qs)

    tema = st.radio(
        "Tema", temas, horizontal=True, key="tema",
        format_func=lambda t: "{} ({}/{})".format(t, *contagem(t)))

    lista = [q for q in perguntas if q["tema"] == tema
             and (not so_trio or separa_psd_il(q))
             and (not so_por_responder or q["proposta"] not in respostas)]

    if not lista:
        st.success("Já respondeste a todas as perguntas deste tema. Escolhe outro tema acima "
                   "ou desliga “Mostrar só as que ainda não respondi” para rever as respostas.")
    for q in lista:
        pa = q["proposta"]
        st.markdown(f"**{q['pergunta']}**")
        st.markdown(
            f"<div style='font-size:0.92rem;line-height:1.45;opacity:.85;margin:-4px 0 6px 0'>"
            f"{q['explicacao']}<br>"
            f"<span style='color:#2a78d6'>● <b>A favor</b></span> — {q['favor']}<br>"
            f"<span style='color:#eb6834'>● <b>Contra</b></span> — {q['contra']}"
            f"</div>", unsafe_allow_html=True)
        atual = respostas.get(pa, SALTAR)
        st.radio(q["pergunta"], OPCOES, index=OPCOES.index(atual), horizontal=True,
                 key=f"r_{pa}", label_visibility="collapsed", on_change=ao_responder, args=(pa,),
                 help=f"Título oficial: {q['titulo_oficial']} (proposta {pa})")
        st.write("")

    if so_por_responder and lista:
        st.caption("Cada pergunta que respondes sai desta lista e fica guardada. Desliga "
                   "“Mostrar só as que ainda não respondi” para rever ou mudar respostas.")

    with st.expander("Apagar todas as respostas"):
        st.write("Isto apaga as respostas guardadas e recomeça o quiz do zero.")
        if st.button("Apagar respostas", type="secondary"):
            st.session_state["respostas"] = {}
            gravar_respostas({})
            for chave in [k for k in st.session_state if k.startswith("r_")]:
                del st.session_state[chave]
            st.rerun()

# ---------------------------------------------------------------------------
# Resultado
# ---------------------------------------------------------------------------
with aba_resultado:
    respondidas = {pa: r for pa, r in respostas.items() if pa in por_pa}
    if len(respondidas) < 3:
        st.info("Responde a pelo menos 3 perguntas para veres o resultado.")
        st.stop()

    linhas = []
    for p in partidos:
        comuns = [(r, por_pa[pa]["votos"][p]) for pa, r in respondidas.items() if p in por_pa[pa]["votos"]]
        if not comuns:
            continue
        linhas.append({"Partido": nome(p), "sigla": p,
                       "Concordância": sum(pontos(a, b) for a, b in comuns) / len(comuns),
                       "Votos iguais": f"{sum(a == b for a, b in comuns)} de {len(comuns)}"})
    res = pd.DataFrame(linhas).sort_values("Concordância", ascending=False)

    topo = res.iloc[0]
    st.markdown(f"Com base em **{len(respondidas)}** respostas, o partido que votou mais parecido contigo "
                f"foi o **{topo['Partido']}** ({topo['Concordância']:.0%} de concordância).")

    fig = px.bar(res, x="Concordância", y="Partido", orientation="h", color="sigla",
                 color_discrete_map=COR_PARTIDO, text=res["Concordância"].map("{:.0%}".format))
    fig = estilo(fig, altura=40 * len(res) + 40)
    fig.update_layout(showlegend=False)
    fig.update_xaxes(range=[0, 1], tickformat=".0%")
    fig.update_yaxes(categoryorder="total ascending")
    st.plotly_chart(fig, use_container_width=True)
    st.caption("Mesmo voto = 1 ponto; tu ou o partido abstiveram-se e o outro não = 0,5; votos opostos = 0. "
               "O JPP não está na Comissão de Orçamento, por isso só conta nas propostas votadas em plenário.")

    # --- PSD vs IL vs LIVRE ---
    st.subheader("PSD, IL ou LIVRE?")
    trio = [pa for pa in respondidas if separa_trio(por_pa[pa])]
    if not trio:
        st.info("Ainda não respondeste a perguntas em que estes três partidos votaram de forma diferente. "
                "Responde a mais perguntas na aba Perguntas.")
    else:
        cols = st.columns(3)
        for col, p in zip(cols, TRIO):
            pts = [pontos(respondidas[pa], por_pa[pa]["votos"][p]) for pa in trio]
            iguais = sum(respondidas[pa] == por_pa[pa]["votos"][p] for pa in trio)
            col.metric(nome(p), f"{sum(pts) / len(pts):.0%}", help=f"Votaste igual em {iguais} de {len(trio)}")
        n_psd_il = sum(separa_psd_il(por_pa[pa]) for pa in respondidas)
        st.caption(f"Contas feitas nas {len(trio)} perguntas que respondeste em que PSD, IL e LIVRE não votaram "
                   f"todos igual. Dessas, {n_psd_il} separam o PSD da IL (há "
                   f"{sum(separa_psd_il(q) for q in perguntas)} no quiz): para decidir entre os dois, liga "
                   "“Só perguntas em que PSD e IL votaram diferente” na aba Perguntas.")

        # Em que temas estás mais perto de cada um
        por_tema = []
        for pa in trio:
            q = por_pa[pa]
            for p in TRIO:
                por_tema.append({"Tema": q["tema"], "Partido": nome(p),
                                 "pts": pontos(respondidas[pa], q["votos"][p])})
        tabela_tema = (pd.DataFrame(por_tema).groupby(["Tema", "Partido"])["pts"].mean()
                       .unstack().reindex(columns=[nome(p) for p in TRIO]))
        tabela_tema.insert(0, "Perguntas", pd.DataFrame(por_tema).groupby("Tema").size() // 3)
        st.markdown("**Por tema** — percentagem de concordância com cada um")
        mostrar_tabela(tabela_tema.reset_index(),
                       formatos={nome(p): "{:.0%}".format for p in TRIO})

        st.markdown("**Pergunta a pergunta**")
        mostrar_tabela(pd.DataFrame([{
            "Proposta": por_pa[pa]["pergunta"], "Tema": por_pa[pa]["tema"], "Tu": SIMBOLO[respondidas[pa]],
            **{nome(p): SIMBOLO[por_pa[pa]["votos"][p]] for p in TRIO}} for pa in trio]), altura=420)

    # --- Todos os partidos, pergunta a pergunta ---
    with st.expander("Todas as tuas respostas, com o voto de todos os partidos"):
        tabela = []
        for pa, r in respondidas.items():
            q = por_pa[pa]
            linha = {"Proposta": q["pergunta"], "Quem propôs": nome(q["proponente"]),
                     "Resultado": q["resultado"], "Tu": SIMBOLO[r]}
            linha.update({nome(p): SIMBOLO.get(q["votos"].get(p), "—") for p in partidos})
            tabela.append(linha)
        mostrar_tabela(pd.DataFrame(tabela), altura=520)

    with st.expander("Como os partidos votaram em todas as perguntas do quiz"):
        contagem_votos = (pd.DataFrame([{"Partido": nome(p), "Sentido": q["votos"][p]}
                                        for q in perguntas for p in partidos if p in q["votos"]])
                          .value_counts().rename("Votos").reset_index())
        fig2 = px.bar(contagem_votos, x="Votos", y="Partido", color="Sentido", orientation="h",
                      color_discrete_map=CORES_SENTIDO,
                      category_orders={"Sentido": ["A Favor", "Abstenção", "Contra"],
                                       "Partido": [nome(p) for p in partidos]})
        st.plotly_chart(estilo(fig2, altura=420), use_container_width=True)

    st.caption(
        "Fonte: Assembleia da República — resultados das votações do OE2027 "
        f"([página da Comissão de Orçamento e Finanças]({quiz['pagina']})). Cada proposta tem o título oficial "
        "na ajuda (ícone ?). A votação final global não está incluída.")
