"""
PASSO 1 — Descarregar os dados abertos do Parlamento (legislaturas XIII a XVII).

Fonte: Assembleia da República — Dados Abertos
https://www.parlamento.pt/Cidadania/Paginas/DadosAbertos.aspx

Os links diretos para os ficheiros mudam (são caminhos encriptados), por isso
este script abre a página de cada categoria, encontra a pasta da legislatura
(ex.: "XVII Legislatura") e só depois descarrega o ficheiro JSON que lá estiver.

A legislatura atual (XVII) é descarregada sempre, porque continua a mudar.
As anteriores já terminaram: só são descarregadas se ainda não existirem em
data/raw/ (ou se usares --todas).

Como correr (a partir da pasta do projeto):
    py scripts/01_descarregar.py           # atualização normal
    py scripts/01_descarregar.py --todas   # volta a descarregar tudo
"""

import argparse
import re
import html
import urllib.request
from pathlib import Path

# Pasta onde os ficheiros brutos são guardados
PASTA_RAW = Path(__file__).resolve().parent.parent / "data" / "raw"

SITE = "https://www.parlamento.pt"

# Categorias do portal que nos interessam (nome da página -> prefixo do ficheiro)
CATEGORIAS = {
    "DAIniciativas": "Iniciativas",
    "DADiplomasAprovados": "Diplomas",
    "DAInformacaoBase": "InformacaoBase",
}

LEGISLATURA_ATUAL = "XVII"
LEGISLATURAS_ANTERIORES = ["XIII", "XIV", "XV", "XVI"]


def abrir_pagina(url):
    """Descarrega uma página web e devolve o texto HTML."""
    pedido = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(pedido, timeout=60) as resposta:
        return resposta.read().decode("utf-8", errors="replace")


def encontrar_pasta_legislatura(html_categoria, legislatura):
    """Procura o link da pasta 'XVII Legislatura' (por exemplo) na página da categoria."""
    padrao = r'title="Pasta ' + re.escape(legislatura) + r' Legislatura"[^>]*href="([^"]+)"'
    encontrado = re.search(padrao, html_categoria)
    if not encontrado:
        return None
    return SITE + html.unescape(encontrado.group(1))


def encontrar_ficheiros_json(html_pasta):
    """Devolve uma lista de (nome_ficheiro, url) com os ficheiros JSON da pasta."""
    padrao = r'title="([^"]+)" class="TextoRegular" href="(https://app\.parlamento\.pt[^"]+)"'
    ficheiros = []
    for nome, url in re.findall(padrao, html_pasta):
        if "json" in nome.lower():
            ficheiros.append((nome, html.unescape(url)))
    return ficheiros


def descarregar(url, destino):
    """Grava o conteúdo de um URL num ficheiro."""
    pedido = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(pedido, timeout=300) as resposta:
        destino.write_bytes(resposta.read())


def main():
    parser = argparse.ArgumentParser(description="Descarregar dados abertos do Parlamento")
    parser.add_argument("--todas", action="store_true",
                        help="voltar a descarregar também as legislaturas anteriores")
    args = parser.parse_args()

    PASTA_RAW.mkdir(parents=True, exist_ok=True)

    for pagina, prefixo in CATEGORIAS.items():
        print(f"\n== {prefixo}")
        html_categoria = abrir_pagina(f"{SITE}/Cidadania/Paginas/{pagina}.aspx")

        for leg in LEGISLATURAS_ANTERIORES + [LEGISLATURA_ATUAL]:
            ja_existe = (PASTA_RAW / f"{prefixo}{leg}_json.txt").exists()
            if leg != LEGISLATURA_ATUAL and ja_existe and not args.todas:
                print(f"   {leg}: já existe, não é preciso descarregar")
                continue

            url_pasta = encontrar_pasta_legislatura(html_categoria, leg)
            if url_pasta is None:
                print(f"   AVISO: não encontrei a pasta '{leg} Legislatura'. O site pode ter mudado.")
                continue

            ficheiros = encontrar_ficheiros_json(abrir_pagina(url_pasta))
            if not ficheiros:
                print(f"   AVISO: a pasta da {leg} não tem ficheiros JSON.")
                continue

            for nome, url in ficheiros:
                destino = PASTA_RAW / nome
                print(f"   {leg}: a descarregar {nome} ...", end=" ", flush=True)
                descarregar(url, destino)
                print(f"ok ({destino.stat().st_size / 1_000_000:.1f} MB)")

    print("\nConcluído. Ficheiros em", PASTA_RAW)


if __name__ == "__main__":
    main()
