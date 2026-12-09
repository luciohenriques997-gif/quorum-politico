"""
Regras para atribuir um TEMA a cada iniciativa (sem usar nenhuma API).

Como funciona:
1. Se a iniciativa tem comissão competente, o tema vem da comissão
   (é a classificação oficial do Parlamento).
2. Três comissões juntam assuntos muito diferentes; nessas, o título é
   procurado por palavras-chave para escolher o tema mais fino:
     - Assuntos Constitucionais -> Justiça / Imigração / Segurança / Animais / Direitos
     - Orçamento e Finanças     -> Finanças / Administração Pública
     - Infraestruturas e Habitação -> Habitação / Transportes
3. Se não há comissão, procura palavras-chave em todos os temas.
   Se nada corresponder, o tema fica "Outro".

Este ficheiro é usado pelo scripts/02_processar.py. Para corrigir uma
classificação, basta acrescentar ou mudar palavras-chave nas listas abaixo
e voltar a correr o 02_processar.py.
"""

import re
import unicodedata

# ---------------------------------------------------------------------------
# Temas e palavras-chave
# Escrever as palavras SEM acentos e em minúsculas.
# Uma palavra sem * tem de aparecer inteira ("iva" não apanha "ativa").
# Uma palavra com * no fim apanha tudo o que começa assim
# ("tribut*" apanha "tributação" e "tributário").
# A ORDEM conta: ganha o primeiro tema com uma palavra-chave no título.
# ---------------------------------------------------------------------------
PALAVRAS_CHAVE = {
    "Imigração e Nacionalidade": [
        "nacionalidade*", "estrangeiros*", "asilo*", "apatrida*", "migrant*", "imigra*",
        "refugiad*", "fronteira*", "aima", "vistos*", "lei n.o 23/2007",
        "centros de instalacao temporaria", "residencia legal", "procedimento de regresso",
    ],
    "Segurança e Administração Interna": [
        "psp", "gnr", "policia*", "policial", "forcas de seguranca", "forcas e servicos de seguranca",
        "guarda nacional", "bombeiro*", "protecao civil", "armas de fogo", "seguranca privada",
        "ciberseguranca", "tempestade*", "ocultacao do rosto", "comissao tecnica independente",
    ],
    "Finanças e Fiscalidade": [
        "irs", "irc", "iva", "imposto*", "fiscal*", "tribut*", "consignacao*", "sifide", "orcament*", "imt",
        "banca", "bancari*", "seguros*", "rendimento patrimonial",
    ],
    "Trabalho e Segurança Social": [
        "codigo do trabalho", "trabalh*", "laboral*", "parentalidade", "subsidio*", "abono*",
        "pensao", "pensoes", "pensionista*", "reformad*", "protecao social", "seguranca social",
        "licenca parental", "deficiencia*", "flexisseguranca", "banco de horas", "desempreg*", "idosos", "licenca*",
    ],
    "Agricultura, Pescas e Animais": [
        "animal*", "animais", "zoofilia", "equideos", "agricult*", "agricola", "pesca*",
        "veterinari*",
    ],
    "Saúde": [
        "saude*", "sns", "medic*", "inem", "clinic*", "enferm*", "hospital*", "farmac*", "oncolog*", "puberdade",
        "taxas moderadoras", "parto", "nascimento*", "gestacao de substituicao", "testamento vital",
        "mascara*", "canabis",
    ],
    "Educação e Ciência": [
        "escola*", "ensino", "educa*", "creche*", "professor*", "docente*", "universidade*", "ciencia*",
        "investigacao cientifica", "bolsas de investigacao", "bolseiro*",
    ],
    "Habitação": [
        "habitacao*", "arrendamento*", "renda", "alojamento*", "senhorio*", "inquilin*", "arrendat*", "rendas", "devolutos",
    ],
    "Transportes e Infraestruturas": [
        "transporte*", "tvde", "ferrovi*", "rodovi*", "aeroporto*", "portagem*", "mobilidade*",
        "embarcac*", "obras publicas",
    ],
    "Justiça e Direito Penal": [
        "codigo penal", "penal*", "crime*", "criminal", "crimin*", "processo civil", "tribuna*",
        "magistrad*", "ministerio publico", "custas*", "justica*", "advogad*", "penas*", "prisao*",
        "codigo civil", "julgados de paz", "heranca*", "divorcio*", "violencia domestica",
        "vitimas*", "arbitragem*", "tutelar educativa", "corrupcao*", "arguido*", "estupefacientes*",
        "registo civil", "legitima defesa", "prescricao*", "prazos processuais",
    ],
    "Ambiente e Energia": [
        "ambient*", "energia*", "eletric*", "gas", "combustive*", "clima*", "agua*", "residuos*",
        "ecocidio", "natureza*",
    ],
    "Economia e Consumo": [
        "comerci*", "consumidor*", "empresa*", "turismo*", "industria*", "superficies comerciais",
        "pagamento em atraso", "cabaz", "ctt", "novo banco", "nacionalizacao*",
    ],
    "Poder Local e Reforma do Estado": [
        "autarqu*", "municip*", "freguesi*", "regioes administrativas", "descentraliza*", "transfere a sede", "deslocalizacao",
    ],
    "Administração Pública": [
        "administracao publica", "funcao publica", "funcionarios*", "carreira*", "dirigentes*", "gestor publico",
    ],
    "Transparência e Estatuto dos Deputados": [
        "transparencia*", "incompatibilidade*", "representacao de interesses", "lobbying*",
        "funcionarios parlamentares", "estatuto dos deputados", "cargos politicos", "altos cargos",
    ],
    "Cultura, Comunicação Social, Juventude e Desporto": [
        "cultur*", "desport*", "jornalis*", "comunicacao social", "juventude*", "patrimonio*",
        "radio*", "televis*", "arquivo sonoro",
    ],
    "Defesa, Negócios Estrangeiros e Europa": [
        "militar*", "forcas armadas", "defesa nacional", "comunidades portuguesas",
    ],
    "Direitos, Igualdade e Sistema Político": [
        "eleitora*", "eleic*", "partidos politicos", "igualdade*", "discrimina*", "direitos*",
        "constitucional*", "referendo*", "sufragio*", "voto*",
        "identidade de genero", "lei n.o 38/2018", "direito de peticao", "inqueritos parlamentares",
        "iniciativa legislativa de cidadaos",
    ],
}

TEMAS = list(PALAVRAS_CHAVE) + ["Outro"]

# Comissão competente -> (tema por defeito, temas que as palavras-chave podem escolher)
# Se a lista de temas alternativos estiver vazia, o tema é sempre o da comissão.
# A chave é um pedaço do nome da comissão. Os nomes mudam de legislatura para
# legislatura, por isso usamos pedaços comuns ("Economia" serve para
# "Economia, Obras Públicas e Habitação" e para "Economia e Coesão Territorial").
# A ORDEM conta: "Orçamento" tem de vir antes de "Administração Pública", porque
# "Orçamento, Finanças e Administração Pública" contém as duas.
COMISSOES = {
    "Assuntos Constitucionais": ("Direitos, Igualdade e Sistema Político", [
        "Imigração e Nacionalidade", "Agricultura, Pescas e Animais",
        "Segurança e Administração Interna", "Justiça e Direito Penal"]),
    "Orçamento": ("Finanças e Fiscalidade", ["Administração Pública"]),
    "Infraestruturas": ("Transportes e Infraestruturas", ["Habitação"]),
    "Economia": ("Economia e Consumo", ["Habitação", "Transportes e Infraestruturas"]),
    "Ambiente": ("Ambiente e Energia", ["Habitação", "Poder Local e Reforma do Estado"]),
    "Administração Pública": ("Poder Local e Reforma do Estado", ["Administração Pública"]),
    "Poder Local": ("Poder Local e Reforma do Estado", []),
    "Trabalho": ("Trabalho e Segurança Social", []),
    "Saúde": ("Saúde", []),
    "Educação": ("Educação e Ciência", ["Cultura, Comunicação Social, Juventude e Desporto"]),
    "Agricultura": ("Agricultura, Pescas e Animais", []),
    "Cultura": ("Cultura, Comunicação Social, Juventude e Desporto", []),
    "Transparência": ("Transparência e Estatuto dos Deputados", []),
    "Anticorrupção": ("Justiça e Direito Penal", []),
    "Defesa Nacional": ("Defesa, Negócios Estrangeiros e Europa", []),
    "Negócios Estrangeiros": ("Defesa, Negócios Estrangeiros e Europa", []),
    "Assuntos Europeus": ("Defesa, Negócios Estrangeiros e Europa", []),
}


def normalizar(texto):
    """Minúsculas e sem acentos: 'Habitação' -> 'habitacao'. 'n.º' -> 'n.o'."""
    texto = unicodedata.normalize("NFKD", (texto or "").lower().replace("º", "o"))
    return "".join(c for c in texto if not unicodedata.combining(c))


def procurar(titulo_normalizado, temas_possiveis):
    """Primeiro tema (pela ordem de PALAVRAS_CHAVE) com uma palavra-chave no título."""
    for tema, palavras in PALAVRAS_CHAVE.items():
        if tema not in temas_possiveis:
            continue
        for palavra in palavras:
            if palavra.endswith("*"):
                padrao = r"(?<![a-z0-9])" + re.escape(palavra[:-1])
            else:
                padrao = r"(?<![a-z0-9])" + re.escape(palavra) + r"(?![a-z0-9])"
            if re.search(padrao, titulo_normalizado):
                return tema
    return None


def tema_de(titulo, comissao):
    """
    Devolve (tema, metodo), em que metodo explica de onde veio o tema:
    'comissão', 'comissão + palavra-chave', 'palavra-chave' ou 'sem correspondência'.
    """
    t = normalizar(titulo)
    if comissao:
        for pedaco_nome, (tema_base, alternativos) in COMISSOES.items():
            if pedaco_nome in comissao:
                tema = procurar(t, alternativos) if alternativos else None
                if tema:
                    return tema, "comissão + palavra-chave"
                return tema_base, "comissão"
    tema = procurar(t, TEMAS)
    if tema:
        return tema, "palavra-chave"
    return "Outro", "sem correspondência"
