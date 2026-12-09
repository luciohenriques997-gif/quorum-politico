"""
PASSO 2 — Transformar os JSON brutos em tabelas simples (SQLite + CSV).

Lê, para cada legislatura (XIII a XVII):
      data/raw/Iniciativas<LEG>_json.txt
      data/raw/Diplomas<LEG>_json.txt
      data/raw/InformacaoBase<LEG>_json.txt
Grava: data/processed/quorum.db   (base de dados SQLite, já com o tema de cada iniciativa)
       data/processed/*.csv        (as mesmas tabelas em CSV, para abrir no Excel)

Âmbito: só Projetos de Lei e Propostas de Lei.

Como correr:
    py scripts/02_processar.py
"""

import json
import re
import sqlite3
from pathlib import Path

import pandas as pd

from temas import tema_de  # regras de classificação por tema (scripts/temas.py)

RAIZ = Path(__file__).resolve().parent.parent
PASTA_RAW = RAIZ / "data" / "raw"
PASTA_PROC = RAIZ / "data" / "processed"

TIPOS_INCLUIDOS = ["Projeto de Lei", "Proposta de Lei"]

# Legislaturas a processar (da mais antiga para a mais recente)
LEGISLATURAS = ["XIII", "XIV", "XV", "XVI", "XVII"]

# Nomes dos autores "não partidários" tal como aparecem nos dados -> nome curto
AUTORES_OUTROS = {
    "Governo": "Governo",
    "Assembleia Legislativa da Região Autónoma da Madeira": "ALRAM",
    "Assembleia Legislativa da Região Autónoma dos Açores": "ALRAA",
    "Cidadãos": "Cidadãos",
    "Deputados": "Deputados",
}

# Fases (do percurso da iniciativa) que contam para as votações em plenário
FASES_VOTACAO_LEI = {
    "Votação na generalidade": "Generalidade",
    "Votação na especialidade": "Especialidade",
    "Votação final global": "Votação final global",
    "Votação novo decreto": "Novo decreto (após veto)",
    "Confirmação do decreto": "Confirmação (após veto)",
}


# ---------------------------------------------------------------------------
# Funções auxiliares
# ---------------------------------------------------------------------------

def ler_json(nome):
    with open(PASTA_RAW / nome, encoding="utf-8-sig") as f:
        return json.load(f)


def eventos_ordenados(iniciativa):
    """Eventos da iniciativa por ordem cronológica."""
    eventos = iniciativa.get("IniEventos") or []
    return sorted(eventos, key=lambda e: (e.get("DataFase") or "", int(e.get("OevId") or 0)))


def tem_fase(iniciativa, nome_fase):
    return any(e["Fase"] == nome_fase for e in iniciativa.get("IniEventos") or [])


def ultima_votacao(iniciativa, nome_fase):
    """Devolve (resultado, data) da última votação numa fase, ou (None, None)."""
    resultado, data = None, None
    for e in eventos_ordenados(iniciativa):
        if e["Fase"] == nome_fase:
            for v in e.get("Votacao") or []:
                resultado, data = v.get("resultado"), v.get("data") or e.get("DataFase")
    return resultado, data


def data_da_fase(iniciativa, nome_fase):
    """Data da primeira ocorrência de uma fase."""
    for e in eventos_ordenados(iniciativa):
        if e["Fase"] == nome_fase:
            return e.get("DataFase")
    return None


def calcular_estado(ini, leis_publicadas):
    """
    Deduz o estado da iniciativa a partir do seu percurso.
    As regras são aplicadas por ordem: a primeira que se verifica ganha.
    Devolve (estado_detalhado, estado_resumo, data_estado).
    """
    ini_id = int(ini["IniId"])
    res_ger, data_ger = ultima_votacao(ini, "Votação na generalidade")
    res_vfg, data_vfg = ultima_votacao(ini, "Votação final global")

    if tem_fase(ini, "Retirada da iniciativa"):
        return "Retirada", "Retirada", data_da_fase(ini, "Retirada da iniciativa")
    if tem_fase(ini, "Não admissão"):
        return "Não admitida", "Não admitida", data_da_fase(ini, "Não admissão")
    if tem_fase(ini, "Lei (Publicação DR)") or ini_id in leis_publicadas:
        return "Lei publicada", "Aprovada", data_da_fase(ini, "Lei (Publicação DR)") or data_vfg
    if tem_fase(ini, "Veto (Receção)"):
        return "Vetada", "Em curso", data_da_fase(ini, "Veto (Receção)")
    if res_vfg == "Aprovado":
        return "Aprovada (aguarda promulgação/publicação)", "Aprovada", data_vfg
    if res_vfg == "Rejeitado":
        return "Rejeitada na votação final global", "Rejeitada", data_vfg
    if res_ger == "Rejeitado":
        return "Rejeitada na generalidade", "Rejeitada", data_ger
    if tem_fase(ini, "Iniciativa Caducada"):
        # A legislatura acabou sem a iniciativa ter sido decidida
        return "Caducada", "Caducada", data_da_fase(ini, "Iniciativa Caducada")
    if res_ger == "Aprovado":
        return "Em especialidade (comissão)", "Em curso", data_ger
    if res_ger == "Prejudicado":
        return "Prejudicada", "Rejeitada", data_ger
    if tem_fase(ini, "Requerimento Baixa Comissão sem Votação (Generalidade)"):
        return "Baixou à comissão sem votação", "Em curso", data_da_fase(
            ini, "Requerimento Baixa Comissão sem Votação (Generalidade)")
    if tem_fase(ini, "Discussão generalidade"):
        return "Discutida na generalidade, aguarda votação", "Em curso", data_da_fase(
            ini, "Discussão generalidade")
    ultimo = eventos_ordenados(ini)[-1]
    return "Aguarda discussão na generalidade", "Em curso", ultimo.get("DataFase")


def comissao_competente(ini):
    for e in eventos_ordenados(ini):
        for c in e.get("Comissao") or []:
            if c.get("Competente") == "S":
                return (c.get("Nome") or "").strip()
    return None


# Converte o texto do campo "detalhe" de uma votação em linhas.
# Exemplo: 'A Favor: <I>PSD</I>, <I> 3-PS</I>, <I> Pedro Vaz (PS)</I><BR>Contra:<I>CH</I>'
def ler_detalhe(detalhe):
    """
    Devolve uma lista de dicionários, um por entrada do detalhe:
      {"sentido", "partido", "deputado", "n_deputados"}
    - 'PSD'              -> o grupo parlamentar inteiro (n_deputados = None)
    - '3-PS'             -> 3 deputados do PS
    - 'Pedro Vaz (PS)'   -> um deputado em concreto
    """
    linhas = []
    for bloco in re.split(r"<BR>", detalhe or "", flags=re.IGNORECASE):
        if ":" not in bloco:
            continue
        rotulo, resto = bloco.split(":", 1)
        sentido = normalizar_sentido(rotulo)
        for item in re.findall(r"<I>([^<]*)</I>", resto):
            item = item.strip()
            if not item:
                continue
            m_contagem = re.match(r"^(\d+)-(.+)$", item)
            m_deputado = re.match(r"^(.+?)\s*\(([^)]+)\)$", item)
            if m_contagem:
                linhas.append({"sentido": sentido, "partido": m_contagem.group(2).strip(),
                               "deputado": None, "n_deputados": int(m_contagem.group(1))})
            elif m_deputado:
                linhas.append({"sentido": sentido, "partido": m_deputado.group(2).strip(),
                               "deputado": m_deputado.group(1).strip(), "n_deputados": 1})
            else:
                linhas.append({"sentido": sentido, "partido": item,
                               "deputado": None, "n_deputados": None})
    return linhas


def normalizar_sentido(rotulo):
    r = rotulo.strip().lower()
    if r.startswith("a favor"):
        return "A Favor"
    if r.startswith("contra"):
        return "Contra"
    if r.startswith("absten"):
        return "Abstenção"
    if r.startswith("aus"):
        return "Ausência"
    return rotulo.strip()


def sentido_do_partido(entradas):
    """
    Recebe as entradas de UM partido numa votação e decide o sentido principal.
    - Se o partido aparece como bloco num só sentido -> esse sentido.
    - Se aparece como bloco em dois sentidos -> erro na fonte ("Indeterminado").
    - Se só há contagens (votação nominal) -> o sentido com mais deputados.
    """
    blocos = {e["sentido"] for e in entradas if e["n_deputados"] is None}
    if len(blocos) == 1:
        sentido = blocos.pop()
        erro = False
    elif len(blocos) > 1:
        sentido, erro = "Indeterminado", True
    else:
        totais = {}
        for e in entradas:
            totais[e["sentido"]] = totais.get(e["sentido"], 0) + e["n_deputados"]
        sentido, erro = max(totais, key=totais.get), False
    sentidos_distintos = {e["sentido"] for e in entradas}
    dividido = len(sentidos_distintos) > 1 and not erro
    return sentido, dividido, erro


def partidos_em_funcoes(info_base, data):
    """Grupos parlamentares com pelo menos um deputado em funções numa data."""
    partidos = set()
    for dep in info_base["Deputados"]:
        for gp in dep.get("DepGP") or []:
            inicio, fim = gp.get("gpDtInicio") or "", gp.get("gpDtFim") or "9999"
            if inicio <= data <= fim:
                partidos.add(gp["gpSigla"])
    return partidos


# ---------------------------------------------------------------------------
# Programa principal
# ---------------------------------------------------------------------------

def processar_legislatura(leg, linhas):
    """Lê os ficheiros de uma legislatura e acrescenta as linhas às tabelas."""
    todas = ler_json(f"Iniciativas{leg}_json.txt")
    diplomas = ler_json(f"Diplomas{leg}_json.txt")
    info_base = ler_json(f"InformacaoBase{leg}_json.txt")

    iniciativas = [x for x in todas if x["IniDescTipo"] in TIPOS_INCLUIDOS]
    print(f"{leg}: {len(todas)} iniciativas no ficheiro, {len(iniciativas)} projetos/propostas de lei")

    # Mapa iniciativa -> lei publicada (a partir dos Diplomas Aprovados)
    lei_de = {}
    for d in diplomas:
        if d["Tipo"] in ("Lei", "Lei Orgânica"):
            nome_lei = f"{d['Tipo']} n.º {d['Numero']}/{d['AnoCivil']}"
            for i in d.get("Iniciativas") or []:
                lei_de[int(i["IniId"])] = nome_lei

    # Sessões legislativas (para saber em que sessão entrou cada iniciativa)
    sessoes = [(s["dataInicio"], s.get("dataFim") or "9999", int(s["numSessao"]))
               for s in info_base["SessoesLegislativas"]]

    def sessao_de(data):
        for inicio, fim, num in sessoes:
            if data and inicio <= data <= fim:
                return num
        return None

    # Uma legislatura já terminada tem data de fim
    legislatura_terminada = bool(info_base["DetalheLegislatura"].get("dtfim"))

    cache_partidos = {}

    for ini in iniciativas:
        ini_id = int(ini["IniId"])
        tipo = ini["IniDescTipo"]
        sigla_tipo = "PJL" if tipo == "Projeto de Lei" else "PPL"
        data_entrada = data_da_fase(ini, "Entrada")

        # ---- Autoria ----
        gps = [g["GP"] for g in ini.get("IniAutorGruposParlamentares") or []]
        nome_outro = (ini.get("IniAutorOutros") or {}).get("nome")
        gps_deputados = {a["GP"] for a in ini.get("IniAutorDeputados") or []}
        if gps:
            autor_tipo = "Partido"
            autores = gps
        elif nome_outro == "Deputados" and gps_deputados == {"Ninsc"}:
            autor_tipo = "Não inscritos"   # deputados sem partido
            autores = [autor_tipo]
        else:
            autor_tipo = AUTORES_OUTROS.get(nome_outro, nome_outro or "Desconhecido")
            autores = [autor_tipo]
        for a in autores:
            linhas["autoria"].append({"legislatura": leg, "ini_id": ini_id, "autor": a,
                                      "autor_tipo": autor_tipo, "coautoria": len(autores) > 1})

        # ---- Estado ----
        estado, estado_resumo, data_estado = calcular_estado(ini, lei_de)
        if legislatura_terminada and estado_resumo == "Em curso":
            # A legislatura já acabou: o que ficou pendente já não avança
            if estado == "Vetada":
                estado_resumo = "Vetada"
            else:
                estado, estado_resumo = "Caducada", "Caducada"

        # ---- Tema ----
        titulo = (ini.get("IniTitulo") or "").strip()
        comissao = comissao_competente(ini)
        tema, tema_metodo = tema_de(titulo, comissao)

        linhas["iniciativas"].append({
            "legislatura": leg,
            "ini_id": ini_id,
            "tipo": tipo,
            "tipo_sigla": sigla_tipo,
            "numero": int(ini["IniNr"]),
            "referencia": f"{sigla_tipo} {ini['IniNr']}/{leg}",
            "titulo": titulo,
            "data_entrada": data_entrada,
            "sessao": sessao_de(data_entrada),
            "autor_tipo": autor_tipo,
            "autores": ", ".join(autores),
            "comissao_competente": comissao,
            "tema": tema,
            "tema_metodo": tema_metodo,
            "estado": estado,
            "estado_resumo": estado_resumo,
            "data_estado": data_estado,
            "lei": lei_de.get(ini_id),
            "link_texto": ini.get("IniLinkTexto"),
            "link_parlamento": f"https://www.parlamento.pt/ActividadeParlamentar/Paginas/DetalheIniciativa.aspx?BID={ini_id}",
        })

        # ---- Eventos (percurso) e votações ----
        for e in eventos_ordenados(ini):
            linhas["eventos"].append({"legislatura": leg, "ini_id": ini_id,
                                      "fase": e["Fase"], "data": e.get("DataFase")})

            for v in e.get("Votacao") or []:
                vot_id = int(v["id"])
                data_vot = v.get("data") or e.get("DataFase")
                unanime = (v.get("unanime") or "").lower() == "unanime"
                linhas["votacoes"].append({
                    "legislatura": leg,
                    "votacao_id": vot_id,
                    "ini_id": ini_id,
                    "fase": e["Fase"],
                    "fase_curta": FASES_VOTACAO_LEI.get(e["Fase"], "Requerimento/procedimento"),
                    "data": data_vot,
                    "resultado": v.get("resultado"),
                    "unanime": unanime,
                    "descricao": (v.get("descricao") or "").strip(),
                })

                entradas = ler_detalhe(v.get("detalhe"))
                inferido = False
                if not entradas and unanime:
                    # Unanimidade sem detalhe: todos os partidos em funções votaram
                    # a favor, exceto os indicados como ausentes.
                    if data_vot not in cache_partidos:
                        cache_partidos[data_vot] = partidos_em_funcoes(info_base, data_vot) - {"Ninsc"}
                    ausentes = set(v.get("ausencias") or [])
                    for p in sorted(cache_partidos[data_vot]):
                        entradas.append({"sentido": "Ausência" if p in ausentes else "A Favor",
                                         "partido": p, "deputado": None, "n_deputados": None})
                    inferido = True

                # Agrupar por partido
                por_partido = {}
                for ent in entradas:
                    por_partido.setdefault(ent["partido"], []).append(ent)
                    if ent["n_deputados"] is not None:
                        linhas["votos_dissidentes"].append({
                            "votacao_id": vot_id, "partido": ent["partido"],
                            "deputado": ent["deputado"], "n_deputados": ent["n_deputados"],
                            "sentido": ent["sentido"]})
                for partido, ents in por_partido.items():
                    sentido, dividido, erro = sentido_do_partido(ents)
                    linhas["votos_partido"].append({
                        "votacao_id": vot_id, "partido": partido, "sentido": sentido,
                        "dividido": dividido, "inferido": inferido, "erro_fonte": erro})

    for g in info_base["GruposParlamentares"]:
        linhas["partidos"].append({"legislatura": leg, "sigla": g["sigla"], "nome": g["nome"]})


def main():
    PASTA_PROC.mkdir(parents=True, exist_ok=True)

    nomes = ["iniciativas", "autoria", "eventos", "votacoes",
             "votos_partido", "votos_dissidentes", "partidos"]
    linhas = {nome: [] for nome in nomes}
    for leg in LEGISLATURAS:
        processar_legislatura(leg, linhas)
    tabelas = {nome: pd.DataFrame(linhas[nome]) for nome in nomes}
    # Uma votação conjunta aparece em várias iniciativas: guardar os votos só uma vez
    tabelas["votos_partido"] = tabelas["votos_partido"].drop_duplicates()
    tabelas["votos_dissidentes"] = tabelas["votos_dissidentes"].drop_duplicates()

    # Gravar em SQLite (substitui as tabelas que já existiam)
    with sqlite3.connect(PASTA_PROC / "quorum.db") as con:
        con.execute("DROP TABLE IF EXISTS temas")  # tabela antiga, já não é usada
        for nome, df in tabelas.items():
            df.to_sql(nome, con, if_exists="replace", index=False)

    # E também em CSV
    for nome, df in tabelas.items():
        df.to_csv(PASTA_PROC / f"{nome}.csv", index=False, encoding="utf-8-sig")

    # Resumo no ecrã
    ini_df = tabelas["iniciativas"]
    print("\nEstado (resumo) por legislatura:")
    print(pd.crosstab(ini_df["estado_resumo"], ini_df["legislatura"])[LEGISLATURAS].to_string())
    print("\nTema por legislatura:")
    print(pd.crosstab(ini_df["tema"], ini_df["legislatura"])[LEGISLATURAS].to_string())
    print("\nDe onde veio o tema:")
    print(ini_df["tema_metodo"].value_counts().to_string())
    vp = tabelas["votos_partido"]
    print(f"\nVotações: {len(tabelas['votacoes'])}  |  votos por partido: {len(vp)}"
          f"  (inferidos: {vp['inferido'].sum()}, divididos: {vp['dividido'].sum()},"
          f" erros na fonte: {vp['erro_fonte'].sum()})")
    sem_detalhe = set(tabelas["votacoes"]["votacao_id"]) - set(vp["votacao_id"])
    print(f"Votações sem qualquer informação por partido: {len(sem_detalhe)}")
    print("\nGravado em", PASTA_PROC)


if __name__ == "__main__":
    main()
