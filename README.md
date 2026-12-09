# Quórum Político — atividade legislativa por partido (legislaturas XIII a XVII)

Dashboard interativo sobre os **Projetos de Lei** e as **Propostas de Lei** apresentados
na Assembleia da República desde 2015 (legislaturas XIII, XIV, XV, XVI e a atual XVII):
quantos, de quem, em que estado estão, taxa de aprovação, temas e sentido de voto de
cada partido, e comparação entre legislaturas.

**Fonte dos dados:** Assembleia da República — [Dados Abertos](https://www.parlamento.pt/Cidadania/Paginas/DadosAbertos.aspx)
(uso livre com citação da fonte).

---

## Estrutura

```
data/raw/                  ficheiros JSON originais do Parlamento (não editar)
data/raw/textos/           texto de cada iniciativa (extraído dos PDFs)
data/processed/            quorum.db (SQLite) + as mesmas tabelas em CSV
data/deputados_eleitos.csv deputados eleitos por partido (resultados oficiais das eleições)
scripts/
  01_descarregar.py        descarrega os dados
  02_processar.py          cria as tabelas (iniciativas, autoria, votações, temas...)
  03_textos.py             colunas "O que propõe" e "Efeitos pretendidos"
  temas.py                 regras dos temas (comissão + palavras-chave)
app.py                     abre o dashboard (menu com as páginas)
comum.py                   código partilhado pelas páginas
paginas/painel.py          página principal (filtros, gráficos, lista de iniciativas)
paginas/estatisticas.py    página de estatísticas por partido
paginas/programas.py       página dos programas eleitorais
Programas eleitorais/      PDFs dos programas eleitorais
data/programas/resumos/    resumo e medidas de cada programa (um ficheiro .json por programa)
requirements.txt           bibliotecas Python necessárias
```

## Instalação (só da primeira vez)

Abre um terminal na pasta do projeto e corre:

```bash
py -m pip install -r requirements.txt
```

## Abrir o dashboard

```bash
py -m streamlit run app.py
```

Abre automaticamente no browser (http://localhost:8501). No menu da esquerda há duas
páginas: **Painel** (filtros, gráficos e lista de iniciativas) e **Estatísticas**
(comparação entre partidos: deputados eleitos, iniciativas por deputado, taxa de
aprovação, afinidade de voto, ...) e **Programas eleitorais** (resumo de cada programa e
principais medidas em habitação, economia, pensões, segurança, imigração, educação e
saúde). Por defeito mostra só a XVII
Legislatura; as outras escolhem-se no filtro "Legislatura", e a aba "Comparar
legislaturas" mostra todas lado a lado.

## Atualizar os dados

Os dados do Parlamento parecem ser atualizados quase todos os dias úteis. Para atualizar:

```bash
py scripts/01_descarregar.py
py scripts/02_processar.py
py scripts/03_textos.py
```

O primeiro passo descarrega sempre a XVII. As legislaturas anteriores já terminaram,
por isso só são descarregadas se ainda não existirem (para as voltar a descarregar:
`py scripts/01_descarregar.py --todas`).

O terceiro passo descarrega o texto (PDF) das iniciativas novas e preenche as colunas
"O que propõe" e "Efeitos pretendidos". Da primeira vez demora uns 30 minutos (são
~4400 textos); depois só trata as novas.

O tema é atribuído no segundo passo, sem custos. Para corrigir um tema, muda as
palavras-chave em `scripts/temas.py` e volta a correr o `02_processar.py`.

Para acrescentar outra legislatura (por exemplo a XII), junta-a às listas
`LEGISLATURAS_ANTERIORES` em `01_descarregar.py`, `LEGISLATURAS` em `02_processar.py`
e `LEGISLATURAS`/`ANOS_LEGISLATURA` em `app.py`.

---

## Tabelas (data/processed/quorum.db)

| Tabela | Uma linha por… | Colunas principais |
|---|---|---|
| `iniciativas` | iniciativa | legislatura, referência, título, data de entrada, autor, comissão competente, tema, estado, lei |
| `autoria` | iniciativa × autor | autor (partido, Governo, ALRAM, ALRAA, Cidadãos, Deputados, Não inscritos), coautoria |
| `eventos` | fase do percurso | fase, data |
| `votacoes` | votação em plenário | fase, data, resultado, unânime |
| `votos_partido` | votação × partido | sentido, `dividido`, `inferido`, `erro_fonte` |
| `votos_dissidentes` | deputado(s) que votaram à parte | partido, deputado ou nº de deputados, sentido |
| `partidos` | partido × legislatura | sigla, nome |
| `textos` | iniciativa | `o_que_propoe`, `efeitos_pretendidos`, `texto_disponivel` |

## Regras e decisões

- **Âmbito:** só Projetos de Lei e Propostas de Lei, legislaturas XIII a XVII. Inclui as
  propostas das Assembleias Regionais (ALRAM/ALRAA), as iniciativas de cidadãos, de
  grupos de deputados e de deputados não inscritos, mas estas não contam para nenhum partido.
- **Estado** (calculado a partir do percurso, por esta ordem): Retirada → Não admitida →
  Lei publicada → Vetada → Aprovada em votação final global → Rejeitada na votação final
  global → Rejeitada na generalidade → Caducada → Em especialidade → Baixou à comissão
  sem votação → Discutida, aguarda votação → Aguarda discussão.
- **Caducada:** quando uma legislatura termina, as iniciativas ainda pendentes caducam.
  Nas legislaturas já terminadas, o que ficou "em curso" sem registo de caducidade
  também conta como caducado (e os vetos não confirmados ficam como "Vetada").
- **Tema:** vem da comissão parlamentar competente (classificação oficial). Os nomes das
  comissões mudam de legislatura para legislatura; a correspondência está em
  `scripts/temas.py`. Nas comissões que juntam vários assuntos e nas iniciativas sem
  comissão, o tema é escolhido por palavras-chave no título (a coluna `tema_metodo` diz
  qual regra foi usada). Cerca de 16 iniciativas (0,4%) ficam como "Outro".
- **Taxa de aprovação** = aprovadas ÷ (aprovadas + rejeitadas). As que estão em curso,
  caducadas, vetadas, retiradas ou não admitidas não contam.
- **Coautoria:** uma iniciativa com vários partidos autores conta para cada um.
- **Votos:** o Parlamento regista o voto por grupo parlamentar. Quando há deputados a
  votar de forma diferente do partido, o partido fica marcado como `dividido` e os
  deputados vão para `votos_dissidentes`.
- **Unanimidades sem detalhe:** em parte das votações a fonte só diz "unânime". Nesses
  casos considerou-se que todos os grupos parlamentares em funções votaram a favor
  (exceto os ausentes indicados), marcados como `inferido`.
- **Erros na fonte:** em 3 votações, o mesmo partido aparece em dois sentidos; ficam como
  `Indeterminado` (`erro_fonte` = 1).
- Não foram incluídas as votações feitas nas comissões (só as do plenário).
- **"O que propõe" e "Efeitos pretendidos (segundo os autores)":** não são resumos nem
  avaliações independentes. São frases curtas (até ~200 caracteres) tiradas automaticamente do texto da própria
  iniciativa: o Artigo 1.º (Objeto) da lei proposta e, da exposição de motivos, as frases
  em que os autores dizem o que querem alcançar ("visa", "pretende", "permitirá"...).
  Quando nenhuma frase serve, a coluna fica vazia.
- **Deputados eleitos** (página Estatísticas): vêm dos resultados oficiais das eleições,
  guardados em `data/deputados_eleitos.csv`, e não dos dados abertos. Os dados abertos
  não registam bem os deputados que, logo no início, ficaram suspensos para ir para o
  Governo. Numa legislatura nova, acrescenta as linhas a este ficheiro.

## Programas eleitorais

Os resumos e as medidas de cada programa estão em `data/programas/resumos/` (um `.json`
por programa). Foram escritos a partir dos PDFs da pasta `Programas eleitorais`, e cada
medida indica a página do PDF onde aparece. São uma seleção das medidas principais, não
uma lista completa. Para corrigir ou acrescentar uma medida, basta editar o `.json`
correspondente: o dashboard lê estes ficheiros diretamente.

Programas incluídos: PS e PSD (2019 e 2022), AD (2024 e 2025), IL e LIVRE (2025).

## Nota técnica: tabelas

O Controlo Inteligente de Aplicações do Windows (Smart App Control) bloqueia neste PC a
biblioteca `pyarrow`, que o Streamlit usa nas tabelas interativas (`st.dataframe`). Por
isso, as tabelas do dashboard são desenhadas em HTML simples (função `mostrar_tabela` em
`comum.py`). Não use `st.dataframe` enquanto essa proteção estiver ativa.
