"""
Cria data/oe2027/quiz_oe2027.json, usado pela página "Quiz OE2027".

Entrada: data/oe2027/votacoes_oe2027.json — todas as votações de propostas de alteração
ao Orçamento do Estado para 2027 (Proposta de Lei 110/XVII), tiradas dos PDFs
"Resultado das votações" (comissão e plenário) da página
https://www.parlamento.pt/sites/COM/XVIILeg/5COFAP/Paginas/OE2027.aspx

As explicações de cada pergunta foram escritas a partir do texto das propostas
(PDFs "Dossier de Acompanhamento de Votação", na mesma página).

Quando uma proposta foi votada em comissão e depois outra vez em plenário (avocação),
conta o voto do plenário, que é o definitivo.

Como correr (a partir da pasta do projeto):
    py scripts/04_quiz_oe2027.py
"""

import json
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
VOTACOES = RAIZ / "data" / "oe2027" / "votacoes_oe2027.json"
SAIDA = RAIZ / "data" / "oe2027" / "quiz_oe2027.json"

DOC = "https://app.parlamento.pt/webutils/docs/doc.pdf?path={}&fich=resultado.pdf&Inline=true"
FONTES = {
    "pl19": ("Plenário, 19-11-2026", "01f545e6-de3e-4926-ad26-702395d09c4a"),
    "pl20": ("Plenário, 20-11-2026", "3d3161c6-c801-4bd7-b8b8-4b185437f9b4"),
    "pl23": ("Plenário, 23-11-2026", "01e49d64-0eed-4051-9f31-37d55b489831"),
    "pl24": ("Plenário, 24-11-2026", "3750005b-f24f-4e0d-8a67-6981dd8471d8"),
    "c1": ("Comissão, 18-11-2026", "0299d236-69fb-4543-aa5e-56f2a8f86ff5"),
    "c2": ("Comissão, 19-11-2026", "01c83371-87b6-4788-aad8-b7785de842c9"),
    "c3": ("Comissão, 20-11-2026", "00e0d157-7965-485a-842a-ba5210fcabdb"),
    "c4": ("Comissão, 23-11-2026", "349b9c1e-fbcd-4a6f-8b0c-92a36f5f079e"),
    "c7": ("Comissão, 23-11-2026", "14e8f548-9809-4fa9-9056-3b530e912810"),
    "c53": ("Comissão, 23-11-2026", "38efde0c-d3b9-4717-8a69-6508dec982e8"),
}
SENTIDO = {"Favor": "A Favor", "Contra": "Contra", "Abstenção": "Abstenção"}

# (tema, proposta, pergunta, o que propõe, votar a favor significa, votar contra significa)
PERGUNTAS = [
    # --- Habitação ---
    ("Habitação", "34C", "Criar um Serviço Nacional de Habitação.",
     "Juntaria num só “serviço nacional”, coordenado pelo IHRU, os organismos do Estado e os municípios "
     "que tratam de habitação, à semelhança do SNS. Teria a missão de garantir o direito à habitação, "
     "gerir habitação pública e fiscalizar o mercado de arrendamento.",
     "O Estado deve ter um papel central e organizado na habitação, como tem na saúde.",
     "Não é preciso uma nova estrutura; a habitação resolve-se com mais oferta e com os organismos que já existem."),
    ("Habitação", "1847C", "Proibir o Estado de vender, em 2027, casas e imóveis públicos que possam servir para habitação.",
     "Em zonas com falta de casas, o Estado ficaria impedido de vender imóveis que tenham ou possam ter uso "
     "habitacional, para que sejam usados em programas de habitação acessível.",
     "O património público deve ser guardado para habitação acessível.",
     "O Estado deve poder vender imóveis que não usa, por exemplo para obter receita ou para que privados os recuperem."),
    ("Habitação", "1282C", "Limitar a 1% o aumento das rendas em 2027.",
     "Todas as rendas (habitação e outras) só poderiam subir no máximo 1% em 2027, mesmo que a fórmula "
     "legal (ligada à inflação) desse mais. Cláusulas em contrário seriam nulas.",
     "Os inquilinos precisam de proteção contra subidas de renda enquanto os preços estão altos.",
     "Travar as rendas desincentiva os senhorios a arrendar e reduz a oferta de casas."),
    ("Habitação", "1288C", "Limitar a caução no arrendamento ao valor de uma renda.",
     "Se o senhorio cobrar uma caução maior do que uma renda, o inquilino teria direito a receber de volta "
     "a diferença de imediato (ou a usá-la para pagar as rendas seguintes).",
     "As cauções altas são uma barreira para quem procura casa.",
     "O senhorio deve poder pedir garantias maiores; o limite atual da lei (duas rendas) chega."),
    ("Habitação", "1016C-1", "Descongelar as rendas antigas, com um apoio do Estado aos inquilinos mais frágeis.",
     "Acompanhava a proposta da IL de acabar com as rendas antigas “congeladas”. Os inquilinos que cumprissem "
     "pelo menos dois critérios (rendimentos baixos, 65 anos ou mais, deficiência…) teriam um apoio à renda do Estado.",
     "Os senhorios dessas casas devem poder cobrar rendas atuais; os inquilinos frágeis são apoiados pelo Estado.",
     "Mexer nas rendas antigas põe em risco inquilinos, muitos deles idosos, que vivem há décadas nessas casas."),
    ("Habitação", "1555C", "Juntar todos os apoios ao arrendamento num programa único.",
     "O Governo teria de fazer um levantamento de todos os apoios à renda que existem e, até junho de 2027, "
     "propor um programa único que os substitua.",
     "Há demasiados programas parecidos; um só seria mais simples e mais fácil de pedir.",
     "Os programas atuais servem públicos diferentes e juntá-los pode deixar pessoas de fora."),
    ("Habitação", "1551C", "Isentar de IRS, em 2027, o lucro da venda de casas a quem as compra para lá viver.",
     "Quem vendesse um imóvel em 2027 a alguém que o fosse usar como habitação própria e permanente não "
     "pagaria imposto sobre a mais-valia (o lucro da venda).",
     "Incentiva os proprietários a vender e a pôr mais casas no mercado.",
     "É um benefício fiscal para quem tem imóveis, que não garante preços mais baixos."),
    ("Habitação", "2363C", "Garantia do Estado e 3 anos de carência no crédito para jovens que construam a sua primeira casa.",
     "Alargaria a garantia pública do crédito à habitação para jovens até 35 anos aos casos em que constroem a "
     "própria casa (incluindo casas modulares), com 3 anos sem pagar capital nem juros.",
     "Ajuda os jovens a ter casa própria por uma via mais barata.",
     "O Estado assume riscos de crédito e o apoio beneficia sobretudo quem já tem terreno."),
    ("Habitação", "2752C", "Financiar casas modulares para arrendar a estudantes.",
     "O Governo poderia financiar a construção e instalação de casas modulares ou pré-fabricadas para estudantes, "
     "com universidades, câmaras e cooperativas, com rendas controladas.",
     "É uma forma rápida e barata de criar alojamento estudantil.",
     "Existem outros planos de residências; esta não é a prioridade nem a melhor solução."),

    # --- Impostos ---
    ("Impostos", "21C", "Criar um imposto mínimo sobre fortunas acima de 100 milhões de euros.",
     "As famílias com património líquido acima de 100 milhões de euros teriam de pagar, em impostos pessoais, "
     "pelo menos 2% do seu património por ano. Se pagassem menos, pagariam a diferença.",
     "Os mais ricos pagam proporcionalmente poucos impostos e devem contribuir mais.",
     "Afasta investidores e grandes fortunas do país e é difícil de aplicar."),
    ("Impostos", "1205C", "Criar um imposto de solidariedade sobre grandes fortunas (acima de 3500 salários mínimos).",
     "Novo imposto sobre o património total (ações, contas, imóveis, criptoativos…) de quem tenha mais do que "
     "3500 salários mínimos, cerca de 3 milhões de euros.",
     "Quem tem grandes patrimónios deve contribuir mais para o Estado.",
     "Penaliza a poupança e o investimento e leva capitais para fora do país."),
    ("Impostos", "1748C", "Taxar os lucros extraordinários da banca, das elétricas, das petrolíferas e da grande distribuição.",
     "Contribuição temporária, em 2026 e 2027, sobre os lucros considerados “extraordinários” dos grandes bancos, "
     "das empresas de energia e das grandes cadeias de supermercados.",
     "Estas empresas lucraram com a subida de preços e devem devolver parte à sociedade.",
     "É um imposto que muda as regras a meio do jogo e afasta investimento."),
    ("Impostos", "1336C", "Acabar com a taxa especial de IRS para quem vem viver para Portugal (o “novo RNH”).",
     "Fecharia o regime fiscal que dá uma taxa de IRS reduzida a novos residentes (por exemplo "
     "investigadores e profissionais qualificados de setores inovadores). Quem já está inscrito manteria o benefício.",
     "É injusto que quem chega pague menos IRS do que quem já cá trabalha; e pressiona a habitação.",
     "O regime ajuda a atrair profissionais qualificados e investimento em inovação."),
    ("Impostos", "667C", "Criar um imposto sobre serviços digitais (grandes plataformas online).",
     "Novo imposto sobre receitas de serviços digitais com utilizadores em Portugal, como publicidade online, "
     "plataformas e venda de dados.",
     "As grandes tecnológicas pagam poucos impostos nos países onde ganham dinheiro.",
     "O custo acaba por passar para os consumidores e deve ser tratado a nível europeu ou internacional."),
    ("Impostos", "992C-4", "Criar contas de poupança e investimento isentas de impostos.",
     "Contas em bancos ou corretoras onde os ganhos de investimentos (mais-valias, juros, dividendos) "
     "não pagariam imposto, para incentivar a poupança das famílias.",
     "Os portugueses poupam pouco; isto incentiva a investir para o futuro.",
     "Beneficia sobretudo quem já tem dinheiro para investir e faz o Estado perder receita."),
    ("Impostos", "305C", "IVA zero em 2027 para um cabaz de alimentos essenciais.",
     "Durante 2027, o pão, a batata, o arroz, as massas e outros bens de um cabaz essencial deixariam de pagar IVA, "
     "como aconteceu temporariamente em 2023.",
     "Os preços dos alimentos continuam altos e as famílias precisam de alívio.",
     "Custa muita receita ao Estado e a descida nem sempre chega aos preços das lojas."),
    ("Impostos", "2085C", "Limitar, em 2027, o valor máximo do imposto sobre os combustíveis (ISP).",
     "Hoje o Governo pode subir o ISP da gasolina e do gasóleo por portaria, dentro de um intervalo. A proposta "
     "baixaria o teto desse intervalo em 2027, impedindo subidas sem passar pelo Parlamento.",
     "O preço dos combustíveis pesa nas famílias e nas empresas; o Governo não deve poder subi-lo sozinho.",
     "O Governo precisa de margem para gerir a receita e os impostos sobre combustíveis também servem objetivos ambientais."),
    ("Impostos", "117C", "Fixar em 20 € o preço máximo da botija de gás butano (13 kg).",
     "O preço de venda da botija de butano de 13 kg ficaria tabelado em 20 €, com impostos, controlando as margens "
     "de quem produz e distribui.",
     "Mais de 2 milhões de famílias usam gás de botija e em Espanha é muito mais barato.",
     "Fixar preços por lei distorce o mercado e pode levar a falta de produto."),
    ("Impostos", "2142C", "Aumentar a taxa de carbono sobre os voos em jatos privados.",
     "Subiria bastante a taxa de carbono paga em voos de aviões pequenos (até 19 lugares), com a receita a ir "
     "para os transportes públicos.",
     "Quem polui mais e tem mais dinheiro deve pagar mais.",
     "É uma medida simbólica que afeta pouco o clima e prejudica a aviação executiva."),

    # --- Pensões e trabalho ---
    ("Pensões e trabalho", "120C", "Aumentar todas as pensões 5%, com um mínimo de 80 € por pensionista.",
     "Em 2027 todas as pensões subiriam 5%, e nenhum pensionista teria um aumento inferior a 80 € por mês.",
     "Os pensionistas perderam poder de compra e precisam de aumentos reais.",
     "É muito caro e põe em risco a sustentabilidade da Segurança Social."),
    ("Pensões e trabalho", "1340C", "Pagar um suplemento extraordinário às pensões, se as contas do Estado o permitirem.",
     "Em 2027 o Governo pagaria um bónus pontual aos pensionistas, cujo valor depende de como correrem as receitas "
     "e as despesas do Estado (proposta dos partidos do Governo).",
     "Dá apoio aos pensionistas sem criar uma despesa permanente.",
     "Um bónus pontual não conta para as pensões futuras; seria melhor um aumento permanente."),
    ("Pensões e trabalho", "1960C", "Transformar os bónus pontuais aos pensionistas em aumentos permanentes das pensões.",
     "Qualquer suplemento extraordinário pago em 2027 seria convertido num aumento definitivo da pensão, "
     "que passaria a contar nas atualizações seguintes.",
     "Os bónus todos os anos geram incerteza; um aumento permanente protege mais os pensionistas.",
     "Torna permanente uma despesa que só é possível quando sobra dinheiro."),
    ("Pensões e trabalho", "2461C", "Acabar com o “fator de sustentabilidade” e com os cortes nas reformas antecipadas.",
     "Eliminaria as penalizações aplicadas a quem se reforma antes da idade legal e recalcularia as pensões "
     "de quem já se reformou com esses cortes.",
     "Quem trabalhou muitos anos não deve ser penalizado por se reformar mais cedo.",
     "As penalizações protegem a Segurança Social do envelhecimento da população."),
    ("Pensões e trabalho", "2255C", "Mudar o cálculo das pensões da Caixa Geral de Aposentações para evitar perdas.",
     "Para quem desconta para a CGA (funcionários públicos mais antigos), passariam a contar todos os anos de "
     "descontos depois de 2005 no cálculo da parte da pensão calculada como no regime geral.",
     "Corrige uma interpretação da lei que reduz as pensões de alguns funcionários públicos.",
     "Aumenta a despesa com pensões da CGA, que já é deficitária."),
    ("Pensões e trabalho", "646C", "Subir o subsídio de refeição para 12 € por dia.",
     "O subsídio de refeição (na função pública e como referência para os contratos coletivos) passaria para "
     "12 € por dia a partir de janeiro de 2027.",
     "O valor atual não chega para uma refeição e não acompanha os preços.",
     "É um aumento grande de custos para o Estado e para as empresas."),
    ("Pensões e trabalho", "2274C", "Abrir concursos para dar vínculo permanente a quem foi contratado com dinheiro do PRR.",
     "Os trabalhadores contratados a prazo para projetos do PRR, quando ocupam funções permanentes, poderiam "
     "concorrer a lugares efetivos no Estado.",
     "Evita perder pessoas qualificadas e combate a precariedade no Estado.",
     "O PRR era temporário; não se deve aumentar de forma permanente o número de funcionários públicos."),
    ("Pensões e trabalho", "2318C-1", "Aumentar os suplementos dos militares da GNR (escalas, turnos, piquetes).",
     "Os suplementos de escala, turno, piquete e outros, parados desde 2009, subiriam em 2027 e passariam a ser "
     "atualizados todos os anos com a inflação.",
     "Os profissionais das forças de segurança estão mal pagos e estes valores não mudam desde 2009.",
     "As remunerações devem ser negociadas com o Governo e não decididas avulso no Orçamento."),
    ("Pensões e trabalho", "988C", "Impedir que a despesa corrente do Estado cresça mais do que a economia.",
     "Em 2027 a despesa corrente do Estado (salários, consumos, prestações, sem juros) não poderia crescer mais "
     "do que o PIB nominal previsto.",
     "O Estado deve conter a despesa para poder baixar impostos e reduzir a dívida.",
     "Limita a capacidade de reforçar serviços públicos como a saúde e a educação."),
    ("Pensões e trabalho", "2112C", "Obrigar o Governo a apresentar um calendário para o Estado pagar às empresas em 30 dias.",
     "O Governo teria de apresentar, até março de 2027, um calendário com metas para pagar as faturas aos "
     "fornecedores em 30 dias e criar uma conta-corrente entre empresas e Estado.",
     "Os atrasos do Estado prejudicam sobretudo as pequenas empresas.",
     "O Governo já tem este objetivo e não precisa de uma obrigação extra na lei do Orçamento."),

    # --- Saúde ---
    ("Saúde", "2662C", "Criar a dedicação exclusiva no SNS para médicos e enfermeiros, com mais 50% de salário.",
     "Médicos e enfermeiros poderiam optar por trabalhar só no SNS e, em troca, receberiam mais 50% do salário "
     "base e outras vantagens.",
     "Ajuda a manter os profissionais no SNS em vez de irem para o privado.",
     "É muito caro e o SNS precisa de outras soluções, incluindo a colaboração com o privado e o setor social."),
    ("Saúde", "1178C", "Reforçar os incentivos aos médicos de família e reduzir para metade os utentes sem médico.",
     "Mais incentivos (salário, casa, deslocações) para médicos de família em zonas carenciadas, com a meta de "
     "reduzir em 50% os utentes sem médico de família até ao fim de 2027.",
     "Ter médico de família é essencial e há mais de um milhão de pessoas sem ele.",
     "As metas não se cumprem por lei; faltam médicos formados e os incentivos já existem."),
    ("Saúde", "1657C", "Dar uma equipa de referência a cada utente sem médico de família.",
     "Os hospitais e centros de saúde (ULS) teriam de garantir a cada utente sem médico de família uma equipa "
     "responsável por consultas, receitas e exames.",
     "Ninguém deve ficar sem acompanhamento só porque não tem médico atribuído.",
     "Sem mais médicos, a medida só reorganiza o problema e sobrecarrega as equipas."),
    ("Saúde", "2615C", "Criar um subsídio de risco para os profissionais de saúde.",
     "Os profissionais de saúde receberiam um subsídio de risco conforme o posto de trabalho (riscos biológicos, "
     "químicos, violência, turnos), a regulamentar pelo Governo.",
     "Os profissionais de saúde enfrentam riscos acima da média e devem ser compensados.",
     "As carreiras da saúde devem ser revistas em conjunto, não com subsídios avulsos."),
    ("Saúde", "2759C", "Cobrar aos estrangeiros não residentes, sem cobertura, os cuidados de saúde no SNS.",
     "O Governo daria aos hospitais meios para identificar quem deve pagar e cobrar os tratamentos prestados a "
     "estrangeiros que não vivem em Portugal e não têm seguro nem acordo que os cubra.",
     "O SNS é pago pelos contribuintes e quem não tem direito a ele deve pagar.",
     "A lei já prevê esta cobrança; a medida estigmatiza imigrantes e pode afastar pessoas dos cuidados de saúde."),
    ("Saúde", "1835C", "Financiar o Plano de Ação para as Doenças Raras.",
     "O Governo nomearia a coordenação prevista no plano para as doenças raras até março de 2027 e daria verbas "
     "para as ações em atraso.",
     "Os doentes com doenças raras ficam muitas vezes esquecidos e o plano não está a ser cumprido.",
     "O plano já existe e o Governo é que decide como o executar."),
    ("Saúde", "1653C", "Financiar um estudo nacional sobre o acompanhamento clínico de jovens em processo de afirmação de género.",
     "A Direção-Geral da Saúde receberia dinheiro para estudar e avaliar os cuidados de saúde prestados a "
     "crianças e jovens em processos de transição de género.",
     "É preciso conhecimento científico para garantir cuidados de qualidade e seguros.",
     "Não deve ser uma prioridade do Orçamento, ou o tema deve ser tratado de outra forma."),

    # --- Educação e família ---
    ("Educação e mobilidade", "529C", "Rever a lei para acabar com as propinas no ensino superior.",
     "Em 2027 o Governo reveria a lei do financiamento do ensino superior para tornar gratuitos todos os graus "
     "(licenciatura, mestrado, doutoramento).",
     "O ensino superior deve ser gratuito, como o ensino obrigatório.",
     "As propinas ajudam a financiar as universidades; o apoio deve ir para quem precisa, através de bolsas."),
    ("Educação e mobilidade", "1757C", "Dar às famílias apoio do Estado para escolher entre escola pública e privada.",
     "O Estado apoiaria financeiramente as famílias para os alunos do básico e secundário poderem escolher "
     "entre escolas públicas, privadas ou cooperativas.",
     "As famílias devem poder escolher a escola, independentemente do rendimento.",
     "Desvia dinheiro da escola pública para os colégios privados."),
    ("Educação e mobilidade", "2097C", "Pagar a colégios privados turmas do 1.º ciclo onde faltam vagas na escola pública.",
     "Alargaria os “contratos de associação” (o Estado paga turmas em escolas privadas) ao 1.º ciclo, nas zonas "
     "onde a rede pública não tem vagas.",
     "Garante escola às crianças mais depressa, usando a capacidade que já existe.",
     "O Estado deve investir em escolas públicas e não financiar privados."),
    ("Educação e mobilidade", "8C", "Contratar os psicólogos que faltam nas escolas (1 por cada 500 alunos).",
     "O Governo contrataria os psicólogos necessários para cumprir a lei que fixa um psicólogo por cada 500 alunos.",
     "A saúde mental dos alunos é uma prioridade e a lei tem de ser cumprida.",
     "As escolas já têm psicólogos e a contratação deve ser gerida pelo Governo."),
    ("Educação e mobilidade", "204C", "Creche gratuita para todas as crianças, mesmo sem vaga no setor social.",
     "A creche passaria a ser gratuita para todas as crianças; onde não houvesse vaga no público ou no setor "
     "social, o Estado pagaria a creche privada.",
     "Ainda há famílias que pagam creche por falta de vagas gratuitas.",
     "A gratuitidade já existe para a maioria e alargá-la a todo o privado é muito caro."),
    ("Educação e mobilidade", "2394C", "Transportes públicos gratuitos para todos os jovens até aos 25 anos.",
     "O passe gratuito para estudantes até 23 anos passaria a abranger todos os jovens até aos 25 anos.",
     "Incentiva os jovens a usar transportes públicos e alivia o orçamento das famílias.",
     "É caro e beneficia também jovens que podiam pagar."),
    ("Educação e mobilidade", "45C", "Criar um passe nacional para todos os transportes públicos do país.",
     "Um passe único daria acesso a autocarros, comboios, metro, barcos e bicicletas partilhadas em todo o país, "
     "alargando o atual Passe Ferroviário Verde.",
     "Incentiva o transporte público e simplifica a vida a quem se desloca entre regiões.",
     "É caro e difícil de pôr em prática com tantos operadores diferentes."),

    # --- Estado e economia ---
    ("Estado e economia", "2254C", "Cancelar a privatização da TAP.",
     "Pararia o processo de venda da TAP e impediria que a área de manutenção fosse integrada na Lufthansa.",
     "A TAP é estratégica para o país e deve continuar a ser pública.",
     "O Estado não deve gerir uma companhia aérea e a privatização permite recuperar parte do dinheiro investido."),
    ("Estado e economia", "1755C", "O Estado voltar a ter pelo menos 10% da Galp.",
     "Através da Parpública, o Estado compraria ações da Galp até ter pelo menos 10% da empresa.",
     "A energia é um setor estratégico e o Estado deve ter voz nas decisões.",
     "Comprar ações de empresas não é função do Estado e custa dinheiro aos contribuintes."),
    ("Estado e economia", "427C", "Reverter para o Estado as parcerias público-privadas (PPP).",
     "O Governo começaria a reverter os contratos de PPP (estradas, hospitais…) para reduzir o que o Estado paga.",
     "As PPP ficaram muito caras ao Estado e beneficiaram sobretudo os privados.",
     "Reverter contratos tem custos e o privado pode gerir alguns serviços com eficiência."),
    ("Estado e economia", "2025C", "Garantir verbas do Orçamento para os investimentos que saem do PRR.",
     "Os investimentos do PRR que não fiquem prontos a tempo (e por isso percam os fundos europeus) seriam "
     "pagos pelo Orçamento do Estado.",
     "Não se podem deixar a meio obras e projetos já começados.",
     "Seria um cheque em branco; cada investimento deve ser reavaliado."),

    # --- Segurança, defesa e imigração ---
    ("Segurança, defesa e imigração", "1760C", "Criar um “Plano Nacional de Remigração” para deportar estrangeiros.",
     "Programa para identificar e deportar estrangeiros em situação irregular, com ordem de afastamento, "
     "dependentes de subsídios, com registo criminal ou que se tenham regularizado de forma irregular.",
     "É preciso fazer cumprir as regras da imigração e afastar quem não as respeita.",
     "Junta situações muito diferentes, como receber subsídios, e as expulsões já estão previstas na lei."),
    ("Segurança, defesa e imigração", "1612C", "Repor o atendimento telefónico da AIMA e criar marcações por videochamada.",
     "Daria verba à agência das migrações para voltar a atender por telefone e permitir marcar atendimentos "
     "por videoconferência.",
     "Os imigrantes não conseguem contactar a AIMA e os processos acumulam-se.",
     "A AIMA já está a ser reorganizada e esta não é a prioridade."),
    ("Segurança, defesa e imigração", "141C", "Contratar 1600 funcionários administrativos para a PSP e a GNR.",
     "Seriam contratadas 1600 pessoas para funções administrativas na PSP e GNR, libertando polícias para o "
     "policiamento.",
     "Há polícias a fazer trabalho de secretaria em vez de estarem na rua.",
     "As contratações devem ser planeadas pelo Governo, não fixadas no Orçamento."),
    ("Segurança, defesa e imigração", "1209C", "Só comprar armamento que Portugal possa manter e atualizar sozinho.",
     "Em 2027, o Estado não poderia comprar novos sistemas de armas que não lhe garantam autonomia para os operar, "
     "manter e atualizar.",
     "Evita ficar dependente de outros países, como os EUA, para usar o próprio armamento.",
     "Limitaria muito as compras de defesa e a cooperação com os aliados da NATO."),
    ("Segurança, defesa e imigração", "1506C", "Portugal entrar como observador no programa do caça de 6.ª geração GCAP.",
     "Portugal pediria para participar como observador no programa do Reino Unido, Itália e Japão para "
     "desenvolver um novo avião de combate.",
     "Prepara a defesa do futuro e dá oportunidades à indústria portuguesa.",
     "Não é prioridade, ou Portugal deve apostar noutros programas europeus."),
    ("Segurança, defesa e imigração", "1682C", "Baixar 15% as taxas da licença de uso e porte de arma para caçadores.",
     "As taxas da licença de uso e porte de arma desceriam 15% para quem tem carta de caçador.",
     "A caça é importante para o mundo rural e os caçadores pagam muitos custos.",
     "Não há razão para dar um benefício a esta atividade ou a quem tem armas."),

    # --- Território e transportes ---
    ("Território e transportes", "1013C", "Acabar com as portagens na A8, A19 e IC36 (região de Leiria).",
     "Deixaria de se pagar portagem nesses troços, com o Estado a compensar as concessionárias.",
     "As portagens prejudicam a região e as alternativas são más.",
     "Alguém tem de pagar as estradas: se não é quem as usa, são todos os contribuintes."),
    ("Território e transportes", "2172C", "Acabar com as portagens na A1 entre Lisboa e Vila Franca de Xira.",
     "Os utilizadores deste troço da A1 deixariam de pagar portagem, com o custo pago pelo Orçamento do Estado.",
     "É uma via usada diariamente para ir trabalhar, sem alternativa razoável.",
     "Abre caminho a pedidos iguais em todo o país e custa dinheiro a todos."),
    ("Território e transportes", "1131C", "Viagens de avião para as ilhas: pagar só a parte do bilhete que cabe ao passageiro.",
     "Os residentes nas ilhas pagariam logo apenas o seu valor, e o Estado pagaria o apoio diretamente à "
     "companhia aérea, em vez de reembolsar o passageiro depois.",
     "Os residentes não deveriam ter de adiantar centenas de euros por cada viagem.",
     "Pode aumentar os preços dos bilhetes e o sistema de reembolso está a ser revisto."),

    # --- Ambiente, animais e cultura ---
    ("Ambiente, animais e cultura", "2773C", "Suspender a concessão da mina de lítio do Barroso (Boticas).",
     "Suspenderia o contrato de exploração da mina de lítio e os licenciamentos relacionados, e apoiaria o Barroso "
     "como Património Agrícola Mundial.",
     "A mina põe em risco uma paisagem e agricultura únicas.",
     "O lítio é essencial para a transição energética e para a economia."),
    ("Ambiente, animais e cultura", "1929C", "Estudar a emissão de dívida pública “verde” e “azul”.",
     "O Governo estudaria emitir títulos de dívida pública destinados a financiar investimentos no clima "
     "(verde) e nos oceanos (azul).",
     "É uma forma de financiar a transição climática com investidores interessados nisso.",
     "Não muda o valor da dívida e é uma decisão técnica de gestão da dívida."),
    ("Ambiente, animais e cultura", "1086C", "Criar um “SNS Animal”: hospitais veterinários públicos.",
     "Plano para criar hospitais veterinários públicos, com as câmaras, para tratar animais de famílias com "
     "poucos recursos.",
     "Combate o abandono de animais e ajuda famílias pobres a tratá-los.",
     "Não é função do Estado e há prioridades mais urgentes, como a saúde das pessoas."),
    ("Ambiente, animais e cultura", "2721C", "Dar 2,5 milhões de euros para santuários de animais.",
     "Verba para criar e apoiar espaços de acolhimento de animais de quinta ou de trabalho abandonados ou "
     "apreendidos, geridos por associações.",
     "Esses animais não têm onde ficar quando são resgatados.",
     "Não é prioridade para o dinheiro público."),
    ("Ambiente, animais e cultura", "2770C", "Obrigar a RTP a transmitir touradas em 2027.",
     "A RTP teria de transmitir espetáculos tauromáquicos, como parte do serviço público, escolhendo quais.",
     "As touradas fazem parte da cultura popular portuguesa e devem ter espaço no serviço público.",
     "As touradas envolvem sofrimento animal, e a RTP deve decidir a programação sem imposições do Parlamento."),
    ("Ambiente, animais e cultura", "658C", "Criar um programa de apoio a comunidades cristãs perseguidas no estrangeiro.",
     "Através do Instituto Camões, o Estado apoiaria comunidades cristãs perseguidas em zonas de conflito "
     "(reconstrução, apoio a refugiados, etc.).",
     "Os cristãos são das comunidades mais perseguidas no mundo e Portugal deve ajudar.",
     "A ajuda humanitária não deve escolher beneficiários pela religião."),
    ("Ambiente, animais e cultura", "2726C", "Acabar com todos os apoios públicos à tauromaquia.",
     "Deixaria de haver apoios públicos (incluindo das câmaras) às touradas e à criação de touros de lide, "
     "que deixariam de ser apoiados como raça autóctone.",
     "O dinheiro público não deve financiar espetáculos com sofrimento animal.",
     "A tauromaquia é uma tradição cultural e económica de várias regiões."),
    ("Ambiente, animais e cultura", "279C", "Pagar a remoção do amianto nas casas de famílias com rendimentos baixos.",
     "Programa a fundo perdido para retirar materiais com amianto de habitações próprias de famílias até ao "
     "2.º escalão de IRS.",
     "O amianto é perigoso para a saúde e muitas famílias não têm dinheiro para o retirar.",
     "Há outras prioridades e a responsabilidade é dos proprietários."),
    ("Ambiente, animais e cultura", "54C", "Retomar o programa “Casa, Conforto e Clima” com 45 milhões de euros.",
     "Voltaria a apoiar obras de eficiência energética (janelas, isolamento, painéis solares…) em casas e "
     "bairros, com até 15 000 € por beneficiário.",
     "Casas mais eficientes poupam energia e dinheiro às famílias e ajudam o clima.",
     "Os programas anteriores tiveram problemas de execução e beneficiaram sobretudo quem já tinha recursos."),
    ("Ambiente, animais e cultura", "464C", "Criar um plano de emergência para um acidente na central nuclear de Almaraz.",
     "Portugal prepararia um plano de resposta a um incidente na central nuclear espanhola de Almaraz, junto ao Tejo.",
     "A central é antiga, fica perto da fronteira e Portugal não tem plano próprio.",
     "Já existem mecanismos de proteção civil e de cooperação com Espanha."),
    ("Ambiente, animais e cultura", "508C", "Oferecer assinaturas digitais de jornais a estudantes do ensino superior e profissional.",
     "Alargaria o programa que oferece assinaturas de jornais e revistas aos estudantes maiores de 18 anos "
     "do ensino profissional e superior.",
     "Cria hábitos de leitura de imprensa e combate a desinformação.",
     "Não é função do Estado pagar assinaturas de jornais."),

    # --- Mais habitação ---
    ("Habitação", "1850C", "Criar um programa para transformar em habitação imóveis do Estado abandonados.",
     "Os imóveis do Estado devolutos há mais de um ano, sem uso público previsto, seriam reabilitados para "
     "habitação pública.",
     "Há muitos edifícios públicos vazios enquanto falta casa.",
     "Reabilitar é caro e lento; pode ser melhor vender ou entregar a privados e cooperativas."),
    ("Habitação", "1314C", "Ter 5% de habitação pública até 2030.",
     "O Governo aprovaria um plano com as câmaras para que, até 2030, pelo menos 5% das casas do país sejam "
     "habitação pública (reabilitação, compra e construção).",
     "Portugal tem muito pouca habitação pública comparado com outros países europeus.",
     "O Estado não tem capacidade para isso; a solução é facilitar a construção privada."),
    ("Habitação", "1553C", "Disponibilizar terrenos e edifícios públicos a cooperativas para construir casas para arrendar.",
     "Criaria um mapa do património público disponível e permitiria que cooperativas e outras entidades o "
     "usassem para construir ou reabilitar casas para arrendamento.",
     "Usa o património público parado para aumentar a oferta de casas, sem ser o Estado a construir.",
     "O património público deve ser usado pelo próprio Estado para habitação pública."),
    ("Habitação", "564C", "Criar o “Chave Sénior”: apoio à renda para pensionistas com poucos rendimentos.",
     "Os pensionistas com rendimentos baixos receberiam um apoio mensal para pagar a renda da casa, através da "
     "Segurança Social.",
     "Muitos idosos gastam grande parte da pensão na renda.",
     "Já existem apoios à renda; mais um programa complica o sistema."),
    ("Habitação", "416C", "Criar uma bolsa de casas para famílias que vão trabalhar para o interior.",
     "O Governo, com as câmaras, criaria uma bolsa de habitações para quem se muda para o interior por "
     "motivos de trabalho.",
     "A falta de casa impede a fixação de pessoas no interior.",
     "Deve ser decidido pelas câmaras, não imposto no Orçamento."),
    ("Habitação", "1531C", "Alargar a isenção de IMT na compra da primeira casa a pessoas com mais de 35 anos.",
     "A isenção ou redução de IMT (e de imposto do selo) na compra da primeira habitação, hoje só para jovens "
     "até 35 anos, passaria a valer para todas as idades.",
     "Comprar a primeira casa é difícil em qualquer idade.",
     "Reduz receita das câmaras e pode fazer subir os preços das casas."),
    ("Habitação", "2031C", "Voltar a deixar deduzir no IRS os juros do crédito à habitação.",
     "Quem tem crédito para habitação própria contraído entre 2012 e 2026, com rendimentos até certo escalão, "
     "poderia deduzir parte dos juros no IRS.",
     "Ajuda as famílias com a subida das prestações da casa.",
     "Beneficia quem já tem casa própria e custa receita ao Estado."),
    ("Habitação", "298C", "Permitir entregar a casa ao banco para saldar a dívida do crédito à habitação.",
     "Os bancos teriam de aceitar a entrega da casa como pagamento total da dívida (dação em cumprimento) "
     "quando a família não consegue pagar.",
     "Evita que as famílias percam a casa e continuem a dever dinheiro ao banco.",
     "Os bancos passariam a emprestar menos e mais caro."),
    ("Habitação", "66C", "Alargar o Porta 65 Jovem: apoio à renda durante mais tempo.",
     "O apoio à renda para jovens seria dado por 36 meses de cada vez (em vez de 12), até um máximo de "
     "84 meses (em vez de 60).",
     "Os jovens precisam de apoio estável, não de um ano de cada vez.",
     "O apoio deve ser temporário e chegar a mais jovens, não durar mais tempo para os mesmos."),
    ("Habitação", "114C", "Impedir que os bancos aumentem comissões e encargos quando sobem as taxas de juro.",
     "Quando a Euribor sobe, os bancos teriam de baixar comissões e outros encargos para que o custo total "
     "do crédito (TAEG) não passe o valor inicial do contrato.",
     "Protege as famílias com crédito à habitação das subidas dos juros.",
     "Interfere em contratos privados e pode tornar o crédito mais caro para todos."),

    # --- Mais impostos ---
    ("Impostos", "432C", "Criar um imposto anual sobre o património financeiro (ações, depósitos, etc.).",
     "Novo imposto anual sobre o património mobiliário líquido (ações, obrigações, depósitos e outros ativos "
     "financeiros) acima de certos valores.",
     "Os grandes patrimónios financeiros pagam muito pouco imposto em comparação com o trabalho.",
     "Penaliza a poupança e o investimento e incentiva a fuga de capitais."),
    ("Impostos", "1538C", "Baixar o IVA da restauração para a taxa mínima (6%).",
     "As refeições em restaurantes e de take-away passariam para a taxa reduzida de IVA, exceto bebidas "
     "alcoólicas e refrigerantes.",
     "A restauração emprega muita gente e os preços estão altos para os clientes.",
     "Custa muita receita e a descida pode não chegar aos preços."),
    ("Impostos", "1541C", "IVA a 6% em toda a fatura da eletricidade das casas.",
     "Todo o fornecimento de eletricidade às habitações, incluindo a potência contratada, passaria para a "
     "taxa reduzida de IVA.",
     "A eletricidade é um bem essencial e não deve pagar IVA alto.",
     "Custa muita receita e beneficia mais quem consome mais energia."),
    ("Impostos", "206C", "Isentar de IRS as horas extraordinárias dos profissionais do SNS.",
     "Em 2027, o pagamento das horas extra feitas por profissionais de saúde no SNS não pagaria IRS.",
     "Incentiva os profissionais a fazer horas no SNS em vez de no privado.",
     "Cria uma diferença injusta face a outros trabalhadores e incentiva o excesso de horas."),

    # --- Mais trabalho, pensões e apoio social ---
    ("Pensões e trabalho", "2234C", "Aumentar os salários da função pública em 65 € (e o salário mínimo do Estado para 1010 €).",
     "Os níveis mais baixos da tabela salarial da função pública subiriam 65 € e os restantes 3,2%; o salário "
     "mínimo no Estado passaria a 1010 €.",
     "Os funcionários públicos perderam poder de compra nos últimos anos.",
     "Os aumentos são negociados com os sindicatos e este é mais alto do que as contas permitem."),
    ("Pensões e trabalho", "30C", "Testar a semana de 4 dias na função pública.",
     "Programa para experimentar a semana de quatro dias de trabalho em alguns serviços do Estado, avaliando "
     "os resultados.",
     "Pode melhorar a qualidade de vida e a produtividade, como mostram experiências noutros países.",
     "Os serviços públicos já têm falta de pessoal e não é altura para reduzir o tempo de trabalho."),
    ("Pensões e trabalho", "199C", "Aumentar mais 1,5% as pensões mais baixas (até 3 vezes o IAS).",
     "As pensões até cerca de 1600 € teriam um aumento extra de 1,5%, além da atualização normal.",
     "Os idosos têm uma das taxas de pobreza mais altas.",
     "Aumenta a despesa permanente da Segurança Social."),
    ("Pensões e trabalho", "2302C", "Antecipar a idade da reforma para quem trabalha por turnos ou à noite.",
     "Os trabalhadores por turnos e noturnos poderiam reformar-se mais cedo, financiado por uma contribuição "
     "adicional, e teriam vigilância especial de saúde.",
     "Trabalhar por turnos desgasta a saúde e encurta a vida.",
     "Aumenta custos para as empresas e para a Segurança Social."),
    ("Pensões e trabalho", "604C", "Avaliar as isenções e reduções de contribuições à Segurança Social de empresas e IPSS.",
     "O Governo faria um levantamento das taxas, isenções e reduções de contribuições das empresas e das IPSS "
     "e do seu impacto na Segurança Social.",
     "É preciso saber quanto custam estas exceções para garantir a sustentabilidade da Segurança Social.",
     "A informação já existe e o estudo serviria para pôr em causa apoios ao setor social."),

    ("Família e apoio social", "2481C", "Abono de família para todas as crianças, sem limite de rendimento.",
     "Voltaria a pagar abono de família a todas as crianças, incluindo dos escalões de rendimento mais altos, "
     "e aumentaria o apoio às famílias monoparentais.",
     "O abono é um direito de todas as crianças e incentiva a natalidade.",
     "O apoio deve concentrar-se nas famílias que mais precisam."),
    ("Família e apoio social", "2430C", "Criar uma “herança social”: um valor para cada criança, a receber aos 18 anos.",
     "Cada criança nascida a partir de 2027 teria uma conta com um montante atribuído pelo Estado, a que "
     "poderia aceder quando fizesse 18 anos.",
     "Dá a todos os jovens um ponto de partida, independentemente da família onde nasceram.",
     "É caro e não há garantia de que o dinheiro seja bem usado."),
    ("Família e apoio social", "201C", "Apoio aos avós que cuidam dos netos por falta de vaga na creche.",
     "Os avós que cuidam dos netos a tempo inteiro, porque não houve vaga na creche gratuita, teriam direito a "
     "um apoio e ao estatuto de cuidador informal.",
     "Reconhece um trabalho que os avós fazem e que poupa dinheiro ao Estado.",
     "A solução é criar mais vagas em creche, não pagar a familiares."),
    ("Família e apoio social", "794C", "Garantir aos cuidadores informais 60 dias de descanso por ano.",
     "Os cuidadores informais teriam direito a 60 dias de descanso por ano, com a pessoa cuidada acolhida "
     "em cuidados continuados sem custos para a família.",
     "Quem cuida de um familiar a tempo inteiro precisa de descanso para não adoecer.",
     "As respostas de cuidados continuados já são insuficientes para quem precisa delas."),
    ("Família e apoio social", "1392C", "Criar um “cheque sénior” para pagar o lar (ERPI).",
     "Os idosos receberiam um cheque para pagar um lar, de valor ajustado ao grau de dependência e aos "
     "rendimentos, podendo escolher a instituição.",
     "Dá liberdade de escolha às famílias e ajuda a pagar os lares, que são caros.",
     "Pode fazer subir os preços dos lares e desviar dinheiro da rede pública e social."),
    ("Família e apoio social", "2483C", "Alargar a rede pública e social de lares de idosos.",
     "O Governo começaria a aumentar e requalificar a rede pública e do setor social de lares e outros apoios "
     "a idosos, com mais trabalhadores.",
     "Há listas de espera enormes e o Estado deve garantir uma resposta.",
     "O setor social e privado já fazem isto e o Estado deve antes apoiá-los."),
    ("Família e apoio social", "98C", "Financiar o “Housing First” para pessoas sem-abrigo.",
     "Garantiria o dinheiro para continuar programas que dão primeiro uma casa às pessoas sem-abrigo e depois "
     "o apoio social e de saúde.",
     "Ter uma casa estável é o primeiro passo para sair da rua.",
     "Os recursos devem ir para centros de acolhimento e programas já existentes."),
    ("Família e apoio social", "598C", "Reforçar os apoios à contratação estável de pessoas com deficiência.",
     "Mais apoios do IEFP para contratar e formar pessoas com deficiência, com acompanhamento depois da "
     "contratação e garantia de progressão na carreira.",
     "As pessoas com deficiência têm muito mais dificuldade em encontrar emprego estável.",
     "Os apoios já existem; o problema é a sua aplicação, não a lei."),

    # --- Igualdade ---
    ("Igualdade", "888C", "Criar uma linha de financiamento para associações LGBTQIA+.",
     "Financiamento público anual para associações LGBTQIA+, incluindo acolhimento de jovens expulsos de casa "
     "ou vítimas de violência familiar.",
     "Estas pessoas são vítimas de discriminação e violência e precisam de respostas próprias.",
     "Os apoios devem ser para todas as vítimas, sem distinguir grupos."),
    ("Igualdade", "2100C", "Fazer um inquérito nacional sobre a violência contra as mulheres.",
     "Estudo nacional para medir a dimensão real da violência contra as mulheres e da violência doméstica, "
     "comparável com os de 1997 e 2009.",
     "Sem dados atuais não se consegue combater bem a violência doméstica.",
     "Já há dados das polícias e de outras entidades; o dinheiro deve ir para o apoio às vítimas."),
    ("Igualdade", "2067C", "Criar um gabinete para integrar as mulheres nas Forças Armadas.",
     "Gabinete no Ministério da Defesa para promover a integração e a igualdade das mulheres nos três ramos "
     "das Forças Armadas.",
     "As mulheres continuam sub-representadas e enfrentam obstáculos nas Forças Armadas.",
     "Não é preciso mais uma estrutura; a igualdade já está garantida na lei."),

    # --- Mais educação ---
    ("Educação e mobilidade", "2386C", "Refeições escolares gratuitas para todos os alunos das escolas públicas.",
     "Começaria a tornar gratuita, de forma faseada, uma refeição por dia para todos os alunos do pré-escolar "
     "ao secundário, independentemente do rendimento.",
     "Garante que todas as crianças comem bem e acaba com o estigma dos apoios.",
     "As refeições já são gratuitas para quem precisa; pagar a todos desvia recursos."),
    ("Educação e mobilidade", "1095C", "Manuais escolares gratuitos também para alunos de escolas privadas.",
     "Os manuais gratuitos passariam a abranger também os alunos das escolas particulares, cooperativas e "
     "profissionais, distribuídos pelas bibliotecas escolares.",
     "Todos os alunos da escolaridade obrigatória devem ter os mesmos apoios.",
     "Quem escolhe o ensino privado não precisa de apoio do Estado para os manuais."),
    ("Educação e mobilidade", "538C", "Permitir pagar as propinas só depois de acabar o curso.",
     "Os estudantes poderiam adiar o pagamento das propinas da licenciatura ou mestrado integrado para depois de "
     "acabarem o curso e começarem a trabalhar.",
     "Ninguém deixa de estudar por falta de dinheiro no momento.",
     "Cria dívida nos jovens; o melhor é baixar ou acabar com as propinas."),
    ("Educação e mobilidade", "2193C", "Congelar as propinas dos estudantes internacionais e igualar as dos lusófonos às dos portugueses.",
     "As propinas dos estudantes estrangeiros não poderiam subir em 2027-2028, e os estudantes dos países da "
     "CPLP pagariam o mesmo que os portugueses.",
     "Aproxima os países de língua portuguesa e torna o ensino mais acessível.",
     "As universidades dependem destas receitas e os portugueses não devem subsidiar estudantes estrangeiros."),
    ("Educação e mobilidade", "817C", "Contratar mediadores culturais e linguísticos para as escolas públicas.",
     "As escolas passariam a ter mediadores culturais e linguísticos, contratados por concurso, para apoiar "
     "alunos e famílias de outras origens.",
     "Há cada vez mais alunos imigrantes e é preciso ajudá-los a integrar-se.",
     "As escolas já têm outros recursos e esta não é a prioridade."),

    # --- Mais saúde ---
    ("Saúde", "2758C", "Criar um “cheque saúde mental” para consultas no privado quando o SNS demora.",
     "Quem esperasse mais do que o tempo máximo por consulta de psiquiatria ou psicologia no SNS receberia um "
     "cheque para ser atendido noutra entidade.",
     "As esperas na saúde mental são enormes e as pessoas não podem esperar.",
     "Desvia dinheiro do SNS para o privado em vez de contratar mais profissionais."),
    ("Saúde", "1695C", "Benefícios fiscais para médicos que vão trabalhar para zonas carenciadas.",
     "Os médicos que fossem trabalhar para o SNS em zonas com falta de médicos teriam descontos no IRS durante "
     "até seis anos.",
     "Ajuda a levar médicos para onde mais faltam.",
     "Benefícios fiscais para uma profissão criam desigualdades; é melhor pagar diretamente."),

    # --- Mais segurança e imigração ---
    ("Segurança, defesa e imigração", "2646C", "Aumentar em 3 anos a idade máxima para entrar nas Forças Armadas.",
     "Os limites de idade para ingressar nas Forças Armadas, em contrato ou voluntariado, subiriam três anos.",
     "As Forças Armadas têm falta de efetivos e precisam de alargar o recrutamento.",
     "O problema é a falta de atratividade da carreira, não a idade."),
    ("Território e transportes", "203C", "Deixar os emigrantes ter um carro com matrícula estrangeira em Portugal sem limite de tempo.",
     "Os portugueses a viver no estrangeiro poderiam manter permanentemente em Portugal um carro com matrícula do "
     "país onde vivem, sem pagar impostos para o legalizar.",
     "Facilita a vida aos emigrantes que vêm cá com frequência.",
     "Abre a porta a fugas aos impostos sobre veículos e cria desigualdades."),

    # --- Perguntas que separam bem PSD, IL e LIVRE ---
    ("Habitação", "41C", "Criar um Fundo para a Habitação Pública com 1000 milhões de euros.",
     "Fundo com 1000 milhões de euros iniciais e financiamento até 2037 para comprar, construir e reabilitar "
     "habitação pública.",
     "A crise da habitação exige investimento público grande e constante.",
     "O Estado já tem programas de habitação e o dinheiro do PRR; é demasiada despesa."),
    ("Habitação", "65C", "Impedir o despejo de famílias sem rendimentos nem alternativa de casa.",
     "O Governo tomaria medidas para impedir despejos de famílias que comprovem não ter rendimentos para viver "
     "nem alternativa habitacional, usando o Fundo de Emergência para a Habitação.",
     "Ninguém deve ficar na rua; o direito à habitação está na Constituição.",
     "Põe o custo da crise nos senhorios e torna mais arriscado arrendar."),
    ("Habitação", "2742C-2", "Passar imóveis do Estado para as câmaras, para habitação.",
     "Os imóveis do Estado poderiam ser transferidos para os municípios, desde que estes os usem para habitação "
     "no prazo de 5 anos e durante pelo menos 25 anos.",
     "As câmaras conhecem melhor as necessidades locais e são mais rápidas.",
     "O património deve ficar no Estado central, com garantias de que é usado para habitação pública."),
    ("Habitação", "1554C", "5 anos sem IRS sobre as rendas de casas vazias que passem a ser arrendadas.",
     "Os senhorios que arrendassem para habitação casas que estavam sem contrato ficariam 5 anos sem pagar IRS "
     "sobre essas rendas.",
     "Incentiva os proprietários a pôr casas vazias no mercado de arrendamento.",
     "É um benefício fiscal para proprietários sem garantia de rendas acessíveis."),
    ("Habitação", "1550C-1", "IVA a 6% na construção de casas para venda como habitação própria ou para arrendar.",
     "Alargaria e simplificaria a taxa reduzida de IVA na construção e reabilitação de casas destinadas a "
     "habitação própria e permanente ou a arrendamento habitacional.",
     "Construir fica mais barato e aumenta a oferta de casas.",
     "A descida pode ficar nas margens dos promotores sem baixar os preços."),
    ("Habitação", "228C", "Criar uma plataforma nacional com os inquilinos de habitação municipal.",
     "Plataforma partilhada por todas as câmaras com informação sobre a habitação pública e quem lá vive.",
     "Evita fraudes e duplicações e torna a atribuição de casas mais transparente.",
     "Levanta questões de proteção de dados e não resolve a falta de casas."),

    ("Impostos", "234C", "Baixar a derrama estadual (o IRC extra sobre os grandes lucros).",
     "As taxas extra de IRC sobre lucros acima de 1,5 milhões de euros desceriam de 3%, 5% e 9% para 1%, 3% e 7%.",
     "Torna as empresas mais competitivas e atrai investimento.",
     "Beneficia sobretudo as grandes empresas, que são quem tem lucros desse nível."),
    ("Impostos", "1026C-2", "Tornar opcionais os pagamentos por conta do IRC.",
     "As empresas deixariam de ser obrigadas a adiantar IRC ao longo do ano (pagamentos por conta); passaria a ser "
     "uma opção.",
     "Liberta dinheiro às empresas, que pagam imposto sobre lucros que ainda não tiveram.",
     "O Estado perde receita ao longo do ano e aumenta o risco de impostos não pagos."),
    ("Impostos", "1552C", "Isentar de imposto do selo as doações em vida de pais a filhos (pais com 60 ou mais anos).",
     "Doações de pais, avós ou cônjuges com 60 ou mais anos deixariam de pagar imposto do selo, assim como as "
     "trocas de bens entre herdeiros nos 3 anos seguintes a uma herança.",
     "Facilita a passagem de património entre gerações e a resolução de heranças.",
     "Beneficia sobretudo famílias com património elevado."),
    ("Impostos", "1673C-1", "Baixar o ISP para que o imposto sobre combustíveis não pese mais do que a média europeia.",
     "O Governo teria de fixar o ISP da gasolina e do gasóleo de forma a que o peso fiscal, face ao rendimento "
     "dos portugueses, não ultrapasse a média da UE.",
     "Os portugueses pagam dos impostos sobre combustíveis mais pesados da Europa face ao que ganham.",
     "Custa muita receita e vai contra os objetivos climáticos."),
    ("Impostos", "297C", "Acabar com a taxa das embalagens descartáveis no drive-thru e na entrega ao domicílio.",
     "A taxa de 0,10 € por embalagem descartável de comida para levar (cobrada ao cliente a pelo menos 0,20 €) "
     "deixaria de se aplicar no drive-thru e nas entregas ao domicílio.",
     "Nestes casos não há alternativa reutilizável prática e a taxa só encarece a comida.",
     "A taxa existe para reduzir o lixo e não deve ter exceções."),
    ("Impostos", "1537C", "Deixar de cobrar a taxa da RTP nas contas de luz de serviços públicos e partes comuns de prédios.",
     "A contribuição para o audiovisual deixaria de ser cobrada em contadores de eletricidade da iluminação "
     "pública, equipamentos técnicos e partes comuns dos prédios.",
     "Não faz sentido cobrar a taxa da televisão em contadores que nunca têm televisão.",
     "Reduz o financiamento da RTP e do serviço público de rádio e televisão."),
    ("Impostos", "806C", "Deixar advogados e solicitadores escolher entre a CPAS e a Segurança Social.",
     "Advogados, solicitadores e agentes de execução poderiam sair da sua caixa de previdência própria (CPAS) "
     "e descontar para a Segurança Social, como os outros trabalhadores independentes.",
     "Dá liberdade de escolha e uma proteção social melhor a quem a CPAS protege mal.",
     "Pode pôr em causa a sustentabilidade da CPAS e passar o custo para a Segurança Social."),
    ("Impostos", "2659C", "Dar benefícios fiscais a empresas de defesa que se instalem em Portugal.",
     "O Governo aprovaria incentivos fiscais para atrair empresas da indústria de defesa.",
     "A indústria de defesa gera inovação e empregos qualificados.",
     "Não se deve dar benefícios fiscais à indústria de armamento."),

    ("Estado e economia", "226C", "Cortar o financiamento público a observatórios e fundações que não divulguem o que recebem.",
     "Observatórios e fundações que recebem dinheiro do Estado teriam de publicar todos os anos quanto receberam; "
     "se não o fizerem, ficariam sem financiamento público.",
     "Quem recebe dinheiro público deve prestar contas.",
     "Já há regras de transparência e a medida visa sobretudo pôr em causa observatórios incómodos."),
    ("Estado e economia", "597C", "Prémios dos gestores públicos só com objetivos cumpridos e medidos.",
     "Os prémios e remunerações variáveis dos administradores de empresas públicas dependeriam totalmente de "
     "indicadores objetivos definidos à partida.",
     "Os prémios devem recompensar resultados, não ser automáticos.",
     "Já existem regras e a gestão pública não se mede só por indicadores numéricos."),
    ("Estado e economia", "693C", "Base de dados pública com os dirigentes do Estado nomeados “em substituição”.",
     "Lista pública dos dirigentes da Administração Pública nomeados em regime de substituição (sem concurso), "
     "com o cargo e a data.",
     "Combate as nomeações políticas que se eternizam sem concurso.",
     "A informação já é publicada em Diário da República."),
    ("Estado e economia", "1597C", "Acabar com o SIADAP, a avaliação de desempenho da função pública com quotas.",
     "Revogaria o sistema de avaliação da função pública e o Governo proporia um novo sistema, sem quotas para "
     "as notas mais altas.",
     "As quotas impedem que bons trabalhadores sejam reconhecidos e bloqueiam as carreiras.",
     "É preciso avaliar o desempenho; sem quotas todos acabam com nota máxima."),
    ("Estado e economia", "1599C", "35 horas semanais para todos os trabalhadores do Estado, incluindo empresas públicas.",
     "Todos os trabalhadores públicos, incluindo das empresas públicas e com contratos de direito privado, "
     "passariam a ter um horário de 35 horas por semana, sem perder salário.",
     "Acaba com a diferença entre trabalhadores que fazem o mesmo trabalho com horários diferentes.",
     "Aumenta custos e exige contratar mais pessoas para manter os serviços."),
    ("Estado e economia", "747C", "Avaliar o Orçamento com indicadores de bem-estar e sustentabilidade, e não só com o PIB.",
     "O Governo mediria o efeito do Orçamento em até 12 indicadores de bem-estar e sustentabilidade escolhidos "
     "pelo INE.",
     "O crescimento económico não chega para medir se as pessoas vivem melhor.",
     "Mais um relatório burocrático sem efeitos práticos."),
    ("Estado e economia", "2156C", "Publicar quanto o Orçamento gasta em política climática.",
     "O Governo teria de publicar a conta consolidada da despesa com o clima, como manda a Lei de Bases do Clima.",
     "Sem saber quanto se gasta não se consegue avaliar a política climática.",
     "É trabalho administrativo que não muda a política."),
    ("Estado e economia", "1639C", "Estudar se as instituições portuguesas resistiriam a uma deriva autoritária.",
     "Estudo, inspirado nos testes de stress aos bancos, para avaliar a resistência do sistema jurídico português "
     "a um ataque à democracia e ao Estado de Direito.",
     "Há ameaças à democracia em vários países e é preciso estar preparado.",
     "A Constituição já protege a democracia; é um estudo com motivação política."),
    ("Pensões e trabalho", "602C", "Permitir bloquear a alteração do IBAN na Segurança Social Direta, contra burlas.",
     "Aviso ao beneficiário sempre que alguém tente mudar o IBAN onde recebe as prestações, e opção de bloquear "
     "essa alteração.",
     "Protege os pensionistas e beneficiários de burlas que desviam as prestações.",
     "É uma questão técnica que a Segurança Social pode resolver sem lei."),
    ("Igualdade", "1094C", "Projeto-piloto de uma licença para quem tem dores menstruais incapacitantes.",
     "Estudaria a criação de uma licença para pessoas com dores graves e incapacitantes durante o período "
     "menstrual ou a menopausa, e o seu impacto no trabalho.",
     "Reconhece um problema de saúde que afeta muitas mulheres no trabalho.",
     "Pode prejudicar a contratação de mulheres; já existem as baixas médicas."),
    ("Educação e mobilidade", "2295C", "Deixar as câmaras pagar a clubes para darem desporto escolar.",
     "As câmaras poderiam usar parte do dinheiro da educação para protocolos com clubes locais, para os alunos "
     "praticarem modalidades que a escola não oferece.",
     "Aproveita os clubes que já existem e dá mais opções aos alunos.",
     "Desvia dinheiro da escola pública e o desporto escolar deve ser reforçado nas escolas."),
    # --- Lote 4: mais perguntas que separam PSD, IL e LIVRE ---
    ("Impostos", "1646C", "Baixar as taxas de IRS em quase todos os escalões, travando o crescimento da despesa.",
     "Reduziria as taxas de IRS de todos os escalões menos o último, compensando com mais controlo da despesa "
     "pública, que segundo os proponentes já cresce acima do que o Governo prometeu a Bruxelas.",
     "Os portugueses pagam demasiado IRS; o Estado deve gastar menos e deixar mais dinheiro às pessoas.",
     "Custa muitos milhões de receita e beneficia mais quem ganha mais; põe em risco os serviços públicos."),
    ("Pensões e trabalho", "2062C", "Taxa fixa de IRS de 15% sobre as horas extraordinárias.",
     "As horas extra e os trabalhos adicionais (por exemplo, um biscate por conta própria de quem também tem "
     "emprego) deixariam de somar ao rendimento e pagariam só 15% de IRS.",
     "Compensa quem trabalha mais para chegar ao fim do mês, sem saltar de escalão.",
     "Incentiva horas extra em vez de salários melhores e trata de forma diferente rendimentos iguais."),
    ("Habitação", "1019C-1", "IRS mais baixo e permanente sobre as rendas, com descontos maiores nos contratos longos.",
     "Tornaria permanente a taxa reduzida de IRS sobre as rendas de habitação e aumentaria o desconto para "
     "contratos de 5, 10 e 20 ou mais anos.",
     "Menos impostos sobre as rendas trazem mais casas para o mercado de arrendamento e rendas mais baixas.",
     "Beneficia os senhorios sem garantir que as rendas descem; perde-se receita."),
    ("Estado e economia", "1010C-1", "Cortar para metade o dinheiro público dado aos partidos e acabar com os seus benefícios fiscais.",
     "A subvenção paga a cada partido por voto obtido nas legislativas passaria para metade, e os partidos "
     "deixariam de estar isentos de vários impostos.",
     "Os partidos devem dar o exemplo e viver mais dos seus militantes e apoiantes.",
     "O financiamento público protege os partidos de dependerem de grandes doadores e interesses privados."),
    ("Habitação", "1556C-2", "Acabar com o direito do Estado e das câmaras a comprar primeiro quando se vende uma casa entre particulares.",
     "Hoje o Estado e os municípios podem exercer direito de preferência na venda de casas. A proposta "
     "retiraria esse direito nas vendas de habitações entre particulares.",
     "É uma intromissão do Estado na propriedade privada que atrasa e complica as vendas.",
     "É uma ferramenta para o Estado e as câmaras ganharem casas para habitação pública."),
    ("Habitação", "2312C", "Dar às juntas de freguesia direito de preferência na compra de imóveis.",
     "As freguesias poderiam comprar primeiro um imóvel posto à venda no seu território, quando for para "
     "habitação ou outras funções da freguesia.",
     "Dá às freguesias meios para responder à falta de casas onde estão mais perto das pessoas.",
     "Mais um entrave burocrático às vendas e mais intervenção pública no mercado."),
    ("Estado e economia", "983C", "Exigir autorização do Parlamento para o Estado comprar partes de empresas privadas.",
     "O Estado e as empresas públicas só poderiam comprar participações, mesmo pequenas, em empresas que "
     "concorrem no mercado com aprovação prévia da Assembleia da República.",
     "Evita que o Estado use dinheiro público para entrar em negócios privados sem controlo.",
     "Tira flexibilidade ao Estado para proteger empresas estratégicas."),
    ("Ambiente, animais e cultura", "213C", "Estudar a construção de centrais nucleares em Portugal.",
     "O Governo faria, com o Instituto Superior Técnico, um estudo técnico e económico sobre a instalação "
     "de centrais nucleares de nova geração.",
     "A energia nuclear é estável, sem emissões de CO2 e reduz a dependência energética do estrangeiro.",
     "É cara, demora décadas a construir, deixa resíduos perigosos e Portugal já tem muitas renováveis."),
    ("Estado e economia", "684C", "Avaliar e acabar com os programas públicos temporários que não dão resultados.",
     "No início de 2027, o Governo avaliaria os programas públicos temporários e acabaria ou reformularia "
     "os que não cumprem os objetivos.",
     "Há demasiados planos e programas que gastam dinheiro sem resultados.",
     "O Governo já avalia os programas; corre-se o risco de cortar apoios a quem precisa."),
    ("Ambiente, animais e cultura", "1731C", "Obrigar a RTP a publicar quanto custa cada canal e por hora vista.",
     "A RTP publicaria todos os anos o custo de cada canal de televisão e rádio, as audiências e o custo por "
     "hora de visionamento ou escuta.",
     "Os contribuintes têm o direito de saber quanto custa cada canal público.",
     "Mede o serviço público só pelas audiências e serve para atacar a RTP."),
    ("Ambiente, animais e cultura", "1157C", "Acabar com a taxa sobre os sacos de plástico leves.",
     "Revogaria a contribuição que se paga pelos sacos de plástico leves nas lojas, criada em 2015.",
     "É mais um imposto sobre as famílias, sobretudo sobre quem compra bens essenciais.",
     "A taxa reduziu muito o uso de sacos de plástico e a poluição."),
    ("Ambiente, animais e cultura", "1160C", "Cancelar o aumento das taxas ambientais previsto no Orçamento.",
     "Eliminaria o artigo do Orçamento que atualiza as taxas ambientais (as chamadas taxas da "
     "\u201cfiscalidade verde\u201d).",
     "Estas taxas aumentam o custo de vida e da energia sem reduzirem muito as emissões.",
     "Quem polui deve pagar; as taxas ambientais incentivam comportamentos mais sustentáveis."),
    ("Educação e mobilidade", "342C", "Manuais escolares gratuitos para todos os alunos, também nas escolas privadas.",
     "A distribuição gratuita de manuais passaria a incluir os alunos do ensino privado, cooperativo e "
     "profissional, a partir de 2027/2028.",
     "Todas as famílias pagam impostos; o apoio deve ser igual para todos os alunos.",
     "Quem escolhe uma escola privada pode pagar os livros; o dinheiro deve ir para a escola pública."),
    ("Saúde", "2075C-1", "Acabar com as taxas extraordinárias sobre a indústria farmacêutica e os dispositivos médicos.",
     "Eliminaria as contribuições extraordinárias que as farmacêuticas e os fornecedores de material médico "
     "pagam sobre as vendas ao SNS, criadas em 2014 e 2020.",
     "Eram para ser temporárias; acabam por encarecer os medicamentos e o próprio SNS.",
     "Estas empresas têm grandes lucros com o SNS e a contribuição ajuda a pagá-lo."),
    ("Impostos", "2335C-1", "Acabar com a contribuição extraordinária sobre as empresas de energia.",
     "Revogaria a CESE, criada em 2014 no tempo da troika, que as grandes empresas de energia pagam sobre os "
     "seus ativos.",
     "Era para ser temporária e continua passados mais de dez anos; afasta investimento.",
     "As energéticas têm lucros enormes e a contribuição ajuda a baixar a fatura da luz."),
    ("Habitação", "1316C", "Lotes municipais com licença já aprovada para as pessoas construírem casa a preço acessível.",
     "As câmaras preparariam terrenos públicos com o loteamento e o projeto já licenciados, para as pessoas "
     "construírem a sua própria casa sem a burocracia habitual.",
     "Acaba com a espera pelas licenças e põe solo público a servir quem quer casa.",
     "As câmaras não têm meios para isto e pode favorecer poucos com terrenos públicos."),
    ("Impostos", "1127C", "Desconto extra no imposto dos combustíveis sempre que o preço disparar.",
     "Em 2027, metade da subida do preço da gasolina e do gasóleo acima de um valor de referência seria "
     "descontada automaticamente no ISP.",
     "Protege as famílias e as empresas das subidas bruscas dos combustíveis.",
     "Perde-se receita, subsidiam-se combustíveis fósseis e quem mais gasta é quem mais ganha."),
    ("Família e apoio social", "1250C", "Apoio de 25 € por garrafa de gás às famílias pobres, durante todo o ano.",
     "O programa Botija de Gás Solidária manter-se-ia em 2027 com 25 € por garrafa, até duas por mês, para "
     "consumidores vulneráveis.",
     "Muitas casas do interior dependem do gás de botija para cozinhar e aquecer água.",
     "Já existem outros apoios sociais; subsidia um combustível fóssil."),
    ("Família e apoio social", "104C", "Aumentar o que o Estado paga por cada refeição das cantinas sociais.",
     "O Governo atualizaria o valor que paga às instituições por cada refeição das cantinas sociais, por causa "
     "da subida do preço dos alimentos.",
     "Os preços subiram e as instituições não conseguem servir refeições com o valor atual.",
     "O Governo deve decidir as atualizações na negociação com as instituições."),
    ("Saúde", "1202C", "Vacina contra o HPV gratuita no SNS até aos 45 anos.",
     "Mulheres e homens entre os 27 e os 45 anos que não foram vacinados em crianças poderiam ser vacinados "
     "gratuitamente contra o vírus do papiloma humano.",
     "Previne vários tipos de cancro e é mais barato do que tratá-los.",
     "A vacina é mais eficaz em idades jovens; as prioridades do plano de vacinação devem ser da DGS."),
    ("Segurança, defesa e imigração", "906C", "Financiar a fiscalização independente dos direitos dos migrantes na fronteira.",
     "A Provedoria de Justiça receberia dinheiro para fiscalizar o respeito dos direitos fundamentais na "
     "triagem de migrantes nas fronteiras, como exige o novo Pacto europeu.",
     "É uma obrigação europeia e garante que os migrantes são tratados com dignidade.",
     "Acrescenta burocracia e entraves ao controlo das fronteiras."),
    ("Estado e economia", "2103C", "Apoios extraordinários aos agricultores contra a subida dos combustíveis e adubos.",
     "Ao longo de 2027, o Governo tomaria medidas para travar a subida dos custos dos combustíveis e "
     "fertilizantes na agricultura, incluindo alívios fiscais.",
     "A agricultura é essencial e os agricultores estão a ser esmagados pelos custos.",
     "É um cheque em branco com medidas vagas; os subsídios distorcem o mercado."),
    ("Saúde", "1872C", "Concretizar o direito ao esquecimento para quem tem VIH, diabetes ou hepatite C controlados.",
     "A DGS definiria os critérios para que estas pessoas possam pedir créditos e seguros sem serem "
     "discriminadas por doenças que estão controladas.",
     "Acaba com a discriminação nos bancos e seguradoras de quem tem a doença controlada.",
     "Cabe à DGS decidir o seu trabalho; o assunto não precisa de estar no Orçamento."),
    ("Saúde", "1181C", "Garantir enfermeiro de família a todos, a começar por quem não tem médico de família.",
     "Até ao fim de 2027, todos os utentes sem médico de família teriam enfermeiro de família, a caminho de "
     "um enfermeiro para todos.",
     "Dá acompanhamento de proximidade a quem hoje não tem ninguém no centro de saúde.",
     "Não há enfermeiros suficientes para cumprir o prazo; é uma promessa sem meios."),
    ("Estado e economia", "1105C", "Vender certificados de aforro nos Espaços Cidadão das juntas de freguesia.",
     "As freguesias que quisessem poderiam vender certificados de aforro e do Tesouro e seriam pagas por isso.",
     "Facilita a poupança a quem vive longe dos CTT ou não usa a internet.",
     "Não é função das juntas; os certificados já se compram nos CTT e online."),
]


def main():
    votacoes = json.loads(VOTACOES.read_text(encoding="utf-8"))
    perguntas = []
    for tema, pa, pergunta, explicacao, favor, contra in PERGUNTAS:
        registos = [r for r in votacoes if r.get("pa") == pa]
        if not registos:
            raise SystemExit(f"Proposta {pa} não encontrada em {VOTACOES.name}")
        # Se houve votação em plenário, é essa que conta
        r = next((x for x in registos if x["fonte"].startswith("pl")), registos[0])
        nome_fonte, guid = FONTES[r["fonte"]]
        perguntas.append({
            "tema": tema, "pergunta": pergunta, "explicacao": explicacao,
            "favor": favor, "contra": contra,
            "proposta": pa, "proponente": r["proponente"], "titulo_oficial": r["desc"],
            "resultado": "Aprovada" if r["resultado"].startswith("Aprovad") else "Rejeitada",
            "votos": {p: SENTIDO[v] for p, v in r["votos"].items() if v in SENTIDO},
            "fonte": nome_fonte, "link": DOC.format(guid),
        })
    SAIDA.write_text(json.dumps({
        "titulo": "Orçamento do Estado para 2027 — votações das propostas de alteração",
        "pagina": "https://www.parlamento.pt/sites/COM/XVIILeg/5COFAP/Paginas/OE2027.aspx",
        "perguntas": perguntas}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(perguntas)} perguntas gravadas em {SAIDA}")


if __name__ == "__main__":
    main()
