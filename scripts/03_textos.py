"""
PASSO 3 — Explicar cada iniciativa a partir do seu próprio texto (sem IA, sem custos).

Para cada projeto/proposta de lei:
1. descarrega o texto oficial (PDF) e guarda só o texto extraído em data/raw/textos/;
2. preenche duas colunas, sempre com frases tiradas do próprio documento:
   - "o_que_propoe":         o Artigo 1.º (Objeto) da lei proposta; se não existir,
                             as frases da exposição de motivos que apresentam a iniciativa;
   - "efeitos_pretendidos":  frases da exposição de motivos onde os autores dizem o que
                             querem alcançar ("visa", "pretende", "permitirá", ...).

ATENÇÃO: não são resumos nem avaliações independentes. São excertos do texto dos
autores, escolhidos por regras simples, por isso às vezes ficam longos ou imperfeitos.

Os textos já descarregados não voltam a ser descarregados (o passo demora só da
primeira vez: são ~4400 PDFs).

Como correr (depois do 02_processar.py):
    py scripts/03_textos.py
"""

import io
import re
import sqlite3
import unicodedata
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd
from pypdf import PdfReader

RAIZ = Path(__file__).resolve().parent.parent
PASTA_TEXTOS = RAIZ / "data" / "raw" / "textos"
BD = RAIZ / "data" / "processed" / "quorum.db"

TAMANHO_MAX = 200  # nº máximo de caracteres em cada coluna

# Palavras que costumam aparecer quando os autores explicam o que querem alcançar
PISTAS_EFEITOS = re.compile(
    r"\b(visa|visam|pretende|pretendem|pretende-se|permitir[aá]|permitindo|permitam|objetivo|"
    r"objectivo|garantir|garantindo|assegurar|contribuir|contribuindo|reduzir|aumentar|"
    r"combater|melhorar|refor[cç]ar|evitar|promover|proteger)\b", re.IGNORECASE)
PISTAS_INICIATIVA = re.compile(
    r"\b(presente (projeto|proposta|iniciativa|lei)|esta (iniciativa|proposta|medida)|"
    r"propomos|prop[õo]e|propor)\b", re.IGNORECASE)


# ---------------------------------------------------------------------------
# 1. Descarregar e extrair texto
# ---------------------------------------------------------------------------

def obter_texto(ini_id, url):
    """Devolve o texto da iniciativa (usa a cópia guardada se já existir)."""
    ficheiro = PASTA_TEXTOS / f"{ini_id}.txt"
    if ficheiro.exists():
        return ficheiro.read_text(encoding="utf-8")
    texto = ""
    try:
        pedido = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(pedido, timeout=120) as resposta:
            conteudo = resposta.read()
        if conteudo.startswith(b"%PDF"):
            leitor = PdfReader(io.BytesIO(conteudo))
            texto = "\n".join((pagina.extract_text() or "") for pagina in leitor.pages)
    except Exception as erro:  # rede, PDF estragado, etc.: fica sem texto
        print(f"   aviso: iniciativa {ini_id} sem texto ({type(erro).__name__})")
        return ""
    ficheiro.write_text(texto, encoding="utf-8")
    return texto


# ---------------------------------------------------------------------------
# 2. Escolher as frases
# ---------------------------------------------------------------------------

def limpar(texto):
    """Junta as linhas num só parágrafo e tira notas de rodapé e números de página."""
    linhas = []
    for linha in texto.splitlines():
        l = linha.strip()
        if not l or re.fullmatch(r"\d{1,3}", l):            # linha vazia ou nº de página
            continue
        if re.match(r"^\d{1,3}\s", l) and ("http" in l or "[" in l or "Disponível" in l):
            continue                                        # nota de rodapé
        if re.search(r"Telefone|Fax|@|www\.|https?://", l):
            continue                                        # cabeçalho/rodapé com contactos
        linhas.append(l)
    texto = " ".join(linhas)
    # acentos soltos que alguns PDFs separam da letra ("alteraça ̃ o" -> "alteração")
    texto = re.sub(r"\s*([̀-ͯ])\s*", r"\1", texto)
    texto = unicodedata.normalize("NFC", texto)
    texto = re.sub(r"(\w)-\s+(\w)", r"\1\2", texto)          # palavras partidas no fim da linha
    texto = re.sub(r"\s+-(se|lhe|lhes|o|a|os|as)\b", r"-\1", texto)  # "cifrou -se" -> "cifrou-se"
    # cabeçalhos em maiúsculas (ex.: "PRESIDÊNCIA DO CONSELHO DE MINISTROS")
    texto = re.sub(r"\b(?:[A-ZÁÉÍÓÚÂÊÔÃÕÇ]{2,}\s+){2,}[A-ZÁÉÍÓÚÂÊÔÃÕÇ]{2,}\b", " ", texto)
    return re.sub(r"\s{2,}", " ", texto)


def frases(texto):
    return [f.strip() for f in re.split(r"(?<=[.!?;])\s+(?=[A-ZÁÉÍÓÚÂÊÔÀÃÕÇ«\"“])", texto) if len(f.strip()) > 30]


FIM_EXPOSICAO = re.compile(
    r"(Assim,? nos termos|Nestes termos|Nos termos constitucionais|Nos termos da al[ií]nea|"
    r"Nos termos regimentais|Artigo 1\.?\s?[.ºo°])", re.IGNORECASE)


def partes(texto):
    """Separa a exposição de motivos do articulado (os artigos da lei)."""
    inicio = re.search(r"exposi[cç][aã]o\s+de\s+motivos", texto, re.IGNORECASE)
    corpo = texto[inicio.end():] if inicio else texto
    fim = FIM_EXPOSICAO.search(corpo)
    if fim:
        return corpo[:fim.start()], corpo[fim.start():]
    return corpo, ""


def cortar(texto):
    """Encurta para TAMANHO_MAX caracteres, cortando numa palavra inteira."""
    texto = texto.strip().rstrip(",;:")
    if len(texto) <= TAMANHO_MAX:
        return texto
    return texto[:TAMANHO_MAX].rsplit(" ", 1)[0].rstrip(",;:") + "…"


def simplificar(texto):
    """
    Deixa só o essencial de uma frase:
    - tira a numeração ("1 - ") e o início "A presente lei ..." ("A presente lei cria X" -> "Cria X");
    - corta as referências legais no fim ("..., procedendo à alteração do Decreto-Lei n.º ...");
    - tira parêntesis com referências a leis e decretos.
    """
    t = re.sub(r"^\s*\d+\s*[-–.)]\s*", "", texto)
    t = re.sub(r"^(A|O)\s+presente\s+(lei|diploma|proposta de lei|projeto de lei|iniciativa)\s+",
               "", t, flags=re.IGNORECASE)
    t = re.split(r",?\s+(procedendo|alterando|através da (alteração|aprovação)|aprovad[oa] pel[oa]|"
                 r"na sua (atual )?redação|que (aprova|estabelece|regula|define) o)\b", t)[0]
    t = re.sub(r"\s*\([^()]*(Lei|Decreto|n\.º|alteração)[^()]*\)", "", t)
    t = t.strip(" ,;:")
    return t[:1].upper() + t[1:] if t else t


def primeira_frase(texto):
    lista = frases(texto)
    return lista[0] if lista else texto


# Frases do Artigo 1.º que só dizem que lei é alterada, sem explicar o conteúdo
ARTIGO_GENERICO = re.compile(
    r"^(Procede|Altera|Alteração|Fica o Governo|Primeira|Segunda|Terceira|Quarta|Quinta|"
    r"[A-ZÁÉÍÓÚ][a-záéíóú]+ alteração|O artigo|Os artigos)", re.IGNORECASE)

# Verbos com que os autores apresentam a proposta ("o presente projeto de lei propõe ...")
VERBO_PROPOSTA = re.compile(
    r"\b(prop[õo]e-se|prop[õo]e|propõem|propomos|prop[õo]e que|vem propor)\b\s*(que\s+)?", re.IGNORECASE)


def o_que_propoe(exposicao, articulado):
    # 1.º: o Artigo 1.º (normalmente "Objeto"), que diz exatamente o que a lei faz,
    #      desde que não seja só "Procede à alteração do Decreto-Lei n.º ..."
    artigo1 = re.search(r"Artigo 1\.?\s?[.ºo°]\s*(.*?)(?=Artigo 2\.?\s?[.ºo°]|$)", articulado, re.DOTALL)
    if artigo1:
        texto = re.sub(r"^(Objeto|Objecto|[ÂA]mbito|Obje[ct]o e [âa]mbito)\s*", "", artigo1.group(1).strip(),
                       flags=re.IGNORECASE)
        texto = simplificar(primeira_frase(texto))
        if len(texto) > 20 and not ARTIGO_GENERICO.search(texto):
            return cortar(texto)
    # 2.º: a frase da exposição em que os autores dizem o que propõem
    for frase in frases(exposicao):
        verbo = VERBO_PROPOSTA.search(frase)
        if verbo:
            texto = simplificar(limpar_inicio(frase[verbo.end():]))
            if len(texto) > 25:
                return cortar(texto)
    return None


def limpar_inicio(texto):
    """Tira conectores no início ("Assim, ...") e corta antes de listas ("os seguintes: ...")."""
    texto = re.sub(r"^[\s,;.]*(assim|deste modo|desta forma|neste sentido|por isso|portanto|"
                   r"nesse sentido|em suma|igualmente|também|ainda)\s*,?\s*", "", texto, flags=re.IGNORECASE)
    return texto.split(":")[0]


# Verbos a partir dos quais está o efeito pretendido ("a presente lei visa REFORÇAR ...")
VERBO_OBJETIVO = re.compile(
    r"\b(visa|visam|pretende|pretendem|pretende-se|procura|procuram|tem como objetivo|"
    r"tem por objetivo|com o objetivo de|com vista a|permitir[aá]|permitindo)\b\s*(também\s+|ainda\s+|assim\s+)?",
    re.IGNORECASE)


def efeitos_pretendidos(exposicao):
    """
    O que os autores dizem que a iniciativa vai conseguir, numa frase curta.
    Procura frases que falam da própria iniciativa ("a presente lei visa ...") e guarda
    só o que vem depois do verbo ("visa reforçar X" -> "Reforçar X").
    Se nada servir, fica vazio (é melhor do que mostrar uma frase de contexto).
    """
    todas = frases(exposicao)
    fortes = [f for f in todas if PISTAS_INICIATIVA.search(f) and VERBO_OBJETIVO.search(f)]
    fim = todas[len(todas) * 2 // 3:]
    fracas = [f for f in fim if VERBO_OBJETIVO.search(f)]
    for frase in fortes + fracas[::-1]:
        depois = frase[VERBO_OBJETIVO.search(frase).end():]
        depois = re.sub(r"^que\s+", "", depois.strip())
        texto = simplificar(limpar_inicio(depois))
        if len(texto) > 25:
            return cortar(texto)
    return None


# ---------------------------------------------------------------------------
# Programa principal
# ---------------------------------------------------------------------------

def tratar(linha):
    ini_id, url = linha
    texto = obter_texto(ini_id, url) if url else ""
    if not texto.strip():
        return {"ini_id": ini_id, "texto_disponivel": False,
                "o_que_propoe": None, "efeitos_pretendidos": None}
    exposicao, articulado = partes(limpar(texto))
    return {"ini_id": ini_id, "texto_disponivel": True,
            "o_que_propoe": o_que_propoe(exposicao, articulado),
            "efeitos_pretendidos": efeitos_pretendidos(exposicao)}


def main():
    PASTA_TEXTOS.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(BD) as con:
        iniciativas = pd.read_sql("SELECT ini_id, link_texto FROM iniciativas", con)

    em_falta = sum(not (PASTA_TEXTOS / f"{i}.txt").exists() for i in iniciativas["ini_id"])
    print(f"{len(iniciativas)} iniciativas; {em_falta} textos por descarregar.")
    if em_falta > 500:
        print("Isto pode demorar 10 a 30 minutos (só acontece da primeira vez).")

    resultados = []
    linhas = list(iniciativas.itertuples(index=False, name=None))
    # 8 downloads ao mesmo tempo, para ser mais rápido
    with ThreadPoolExecutor(max_workers=8) as grupo:
        for n, resultado in enumerate(grupo.map(tratar, linhas), start=1):
            resultados.append(resultado)
            if n % 250 == 0:
                print(f"   {n}/{len(linhas)} ...")

    tabela = pd.DataFrame(resultados)
    with sqlite3.connect(BD) as con:
        tabela.to_sql("textos", con, if_exists="replace", index=False)
    tabela.to_csv(RAIZ / "data" / "processed" / "textos.csv", index=False, encoding="utf-8-sig")

    print(f"\nCom texto: {tabela['texto_disponivel'].sum()} de {len(tabela)}")
    print(f"Com 'o que propõe': {tabela['o_que_propoe'].notna().sum()}")
    print(f"Com 'efeitos pretendidos': {tabela['efeitos_pretendidos'].notna().sum()}")


if __name__ == "__main__":
    main()
