"""
Módulo de Catálogo de Habilidades e Regras Pedagógicas (SAEB / BNCC).

Responsável por armazenar as matrizes curriculares de referência
(Língua Portuguesa - 8º Ano | 1º ao 8º Simulado SAEB/2026 - SEMEC Teresina),
realizar o cruzamento automático entre colunas de arquivos CSV e códigos
de habilidades/questões, classificar os níveis de proficiência e Macro-Eixos
Cognitivos, e padronizar termos estatísticos em português.
"""

import re
import pandas as pd


# ==============================================================================
# MATRIZ DE HABILIDADES - LÍNGUA PORTUGUESA (8º ANO)
# Fonte: SEMEC Teresina / GEFOR - 1º ao 8º Simulado SAEB/2026
# ==============================================================================

SAEB_LP_SKILLS = [
    # --------------------------------------------------------------------------
    # 1º SIMULADO SAEB/2026 (Blocos 1 e 2 — Questões 1 a 26)
    # --------------------------------------------------------------------------
    {
        "simulado": "1º Simulado SAEB/2026",
        "codigo_saeb": "9L2.1.G",
        "codigo_bncc": "EF69LP14",
        "eixo_saeb": "Analisar elementos constitutivos de textos pertencentes ao domínio literário.",
        "descricao_bncc": (
            "Identificar, em textos narrativos, o enredo, os personagens e suas características "
            "físicas e psicológicas, a caracterização dos espaços, os tempos cronológico e psicológico, "
            "o foco narrativo e/ou opinião do narrador sobre os acontecimentos e personagens."
        ),
        "bloco_1": [{"questao": 12, "gabarito": "C"}],
        "bloco_2": [{"questao": 7, "gabarito": "C"}],
    },
    {
        "simulado": "1º Simulado SAEB/2026",
        "codigo_saeb": "9L2.1.K",
        "codigo_bncc": "EF69LP18",
        "eixo_saeb": "Analisar elementos constitutivos de textos pertencentes ao domínio literário.",
        "descricao_bncc": (
            "Reconhecer os mecanismos de representação das diferentes vozes no texto "
            "(do narrador, de personagens em discurso direto e indireto)."
        ),
        "bloco_1": [
            {"questao": 9, "gabarito": "C"},
            {"questao": 10, "gabarito": "C"},
        ],
        "bloco_2": [],
    },
    {
        "simulado": "1º Simulado SAEB/2026",
        "codigo_saeb": "9L2.1.H",
        "codigo_bncc": "EF69LP15",
        "eixo_saeb": "Analisar elementos constitutivos de textos pertencentes ao domínio literário.",
        "descricao_bncc": (
            "Identificar, em textos narrativos, a situação inicial, o conflito gerador, "
            "o clímax e o desfecho."
        ),
        "bloco_1": [{"questao": 11, "gabarito": "D"}],
        "bloco_2": [{"questao": 9, "gabarito": "D"}],
    },
    {
        "simulado": "1º Simulado SAEB/2026",
        "codigo_saeb": "9L2.1.F",
        "codigo_bncc": "EF69LP13",
        "eixo_saeb": "Analisar elementos constitutivos de textos pertencentes ao domínio literário.",
        "descricao_bncc": (
            "Analisar, em textos narrativos ficcionais, as diferentes formas de composição "
            "próprias de cada gênero."
        ),
        "bloco_1": [{"questao": 13, "gabarito": "B"}],
        "bloco_2": [{"questao": 8, "gabarito": "C"}],
    },
    {
        "simulado": "1º Simulado SAEB/2026",
        "codigo_saeb": "9L1.3.I",
        "codigo_bncc": "EF06LP05",
        "eixo_saeb": "Identificar formas de organização de textos normativos, legais e/ou reivindicatórios.",
        "descricao_bncc": (
            "Ler e compreender carta de reclamação, carta pessoal, diário, Código de Defesa do "
            "Consumidor, post e comentário, considerando a situação comunicativa e o tema do texto."
        ),
        "bloco_1": [
            {"questao": 4, "gabarito": "D"},
            {"questao": 5, "gabarito": "B"},
        ],
        "bloco_2": [],
    },
    {
        "simulado": "1º Simulado SAEB/2026",
        "codigo_saeb": "9L1.3.C",
        "codigo_bncc": "EF06LP03",
        "eixo_saeb": "Identificar formas de organização de textos normativos, legais e/ou reivindicatórios.",
        "descricao_bncc": (
            "Analisar, a partir do contexto de produção, a forma de organização da carta de reclamação "
            "(datação, forma de início, apresentação contextualizada do pedido ou da reclamação, "
            "em geral, acompanhada de explicações, argumentos e/ou relatos do problema)."
        ),
        "bloco_1": [
            {"questao": 2, "gabarito": "D"},
            {"questao": 3, "gabarito": "A"},
        ],
        "bloco_2": [],
    },
    {
        "simulado": "1º Simulado SAEB/2026",
        "codigo_saeb": "9L1.3.D",
        "codigo_bncc": "EF06LP04",
        "eixo_saeb": "Identificar formas de organização de textos normativos, legais e/ou reivindicatórios.",
        "descricao_bncc": (
            "Identificar o objeto da reclamação e/ou da solicitação e sua sustentação, explicação "
            "ou justificativa, de forma a poder analisar a pertinência da solicitação ou justificação."
        ),
        "bloco_1": [
            {"questao": 1, "gabarito": "B"},
            {"questao": 6, "gabarito": "A"},
        ],
        "bloco_2": [],
    },
    {
        "simulado": "1º Simulado SAEB/2026",
        "codigo_saeb": "9AL1.1.C",
        "codigo_bncc": "EF06LP31",
        "eixo_saeb": "Identificar os recursos de modalização em textos diversos.",
        "descricao_bncc": (
            "Identificar os efeitos de sentido provocados pelo uso do ponto de exclamação "
            "e ponto de interrogação."
        ),
        "bloco_1": [
            {"questao": 7, "gabarito": "A"},
            {"questao": 8, "gabarito": "B"},
        ],
        "bloco_2": [],
    },
    {
        "simulado": "1º Simulado SAEB/2026",
        "codigo_saeb": "9L2.1.J",
        "codigo_bncc": "EF69LP17",
        "eixo_saeb": "Analisar elementos constitutivos de textos pertencentes ao domínio literário.",
        "descricao_bncc": (
            "Reconhecer, em poemas visuais e concretos, efeitos de sentido decorrentes do uso de "
            "recursos gráfico-espacial, imagens e sua relação com o texto verbal."
        ),
        "bloco_1": [],
        "bloco_2": [{"questao": 1, "gabarito": "B"}],
    },
    {
        "simulado": "1º Simulado SAEB/2026",
        "codigo_saeb": "9L2.1.I",
        "codigo_bncc": "EF69LP16",
        "eixo_saeb": "Analisar elementos constitutivos de textos pertencentes ao domínio literário.",
        "descricao_bncc": (
            "Interpretar, em poemas, efeitos produzidos pelo uso de recursos expressivos sonoros "
            "(estrofação, rimas, aliterações etc.) e semânticos (figuras de linguagem, por exemplo)."
        ),
        "bloco_1": [],
        "bloco_2": [
            {"questao": 2, "gabarito": "A"},
            {"questao": 3, "gabarito": "D"},
            {"questao": 10, "gabarito": "A"},
        ],
    },
    {
        "simulado": "1º Simulado SAEB/2026",
        "codigo_saeb": "9L2.1.N",
        "codigo_bncc": "EF06LP01",
        "eixo_saeb": "Analisar elementos constitutivos de textos pertencentes ao domínio literário.",
        "descricao_bncc": (
            "Ler e compreender poemas, crônicas, cordéis, letras de música, HQs, mangás e tirinhas, "
            "considerando a situação comunicativa e o tema do texto."
        ),
        "bloco_1": [],
        "bloco_2": [
            {"questao": 6, "gabarito": "A"},
            {"questao": 13, "gabarito": "C"},
        ],
    },
    {
        "simulado": "1º Simulado SAEB/2026",
        "codigo_saeb": "9AL2.1.B",
        "codigo_bncc": "EF06LP20",
        "eixo_saeb": "Analisar o uso de figuras de linguagem como estratégia argumentativa.",
        "descricao_bncc": (
            "Analisar os efeitos de sentido do uso das figuras de linguagem comparação e metáfora."
        ),
        "bloco_1": [],
        "bloco_2": [
            {"questao": 4, "gabarito": "B"},
            {"questao": 5, "gabarito": "B"},
        ],
    },
    {
        "simulado": "1º Simulado SAEB/2026",
        "codigo_saeb": "9AL2.5.A",
        "codigo_bncc": "EF69LP40",
        "eixo_saeb": "Analisar as variedades linguísticas em textos.",
        "descricao_bncc": (
            "Analisar, em textos narrativos, os efeitos de sentido decorrentes dos tipos de discurso, "
            "dos verbos de enunciação e das variedades linguísticas empregados nos discursos."
        ),
        "bloco_1": [],
        "bloco_2": [
            {"questao": 11, "gabarito": "A"},
            {"questao": 12, "gabarito": "D"},
        ],
    },

    # --------------------------------------------------------------------------
    # 2º SIMULADO SAEB/2026 (Blocos 1 e 2 — Questões 1 a 26 | Matriz 5º Ano)
    # --------------------------------------------------------------------------
    {
        "simulado": "2º Simulado SAEB/2026",
        "codigo_saeb": "5L1.2",
        "codigo_bncc": "—",
        "eixo_saeb": "Localizar informação explícita.",
        "descricao_bncc": "Localizar informação explícita.",
        "bloco_1": [{"questao": 1, "gabarito": "B"}],
        "bloco_2": [{"questao": 1, "gabarito": "C"}],
    },
    {
        "simulado": "2º Simulado SAEB/2026",
        "codigo_saeb": "5L2.7",
        "codigo_bncc": "—",
        "eixo_saeb": "Inferir o sentido de palavras ou expressões em textos.",
        "descricao_bncc": "Inferir o sentido de palavras ou expressões em textos.",
        "bloco_1": [{"questao": 2, "gabarito": "C"}],
        "bloco_2": [{"questao": 11, "gabarito": "B"}],
    },
    {
        "simulado": "2º Simulado SAEB/2026",
        "codigo_saeb": "5L2.6",
        "codigo_bncc": "—",
        "eixo_saeb": "Inferir informações implícitas em textos.",
        "descricao_bncc": "Inferir informações implícitas em textos.",
        "bloco_1": [{"questao": 3, "gabarito": "D"}],
        "bloco_2": [{"questao": 3, "gabarito": "C"}],
    },
    {
        "simulado": "2º Simulado SAEB/2026",
        "codigo_saeb": "5L1.1",
        "codigo_bncc": "—",
        "eixo_saeb": "Identificar a ideia central do texto.",
        "descricao_bncc": "Identificar a ideia central do texto.",
        "bloco_1": [{"questao": 4, "gabarito": "D"}],
        "bloco_2": [{"questao": 8, "gabarito": "C"}],
    },
    {
        "simulado": "2º Simulado SAEB/2026",
        "codigo_saeb": "5L2.8",
        "codigo_bncc": "—",
        "eixo_saeb": "Analisar os efeitos de sentido de recursos multissemióticos em textos que circulam em diferentes suportes.",
        "descricao_bncc": "Analisar os efeitos de sentido de recursos multissemióticos em textos que circulam em diferentes suportes.",
        "bloco_1": [{"questao": 12, "gabarito": "A"}],
        "bloco_2": [{"questao": 4, "gabarito": "A"}],
    },
    {
        "simulado": "2º Simulado SAEB/2026",
        "codigo_saeb": "5L1.3",
        "codigo_bncc": "—",
        "eixo_saeb": "Reconhecer diferentes gêneros textuais.",
        "descricao_bncc": "Reconhecer diferentes gêneros textuais.",
        "bloco_1": [{"questao": 9, "gabarito": "D"}],
        "bloco_2": [{"questao": 9, "gabarito": "B"}],
    },
    {
        "simulado": "2º Simulado SAEB/2026",
        "codigo_saeb": "5L2.1.A",
        "codigo_bncc": "—",
        "eixo_saeb": "Analisar elementos constitutivos de gêneros textuais diversos (Conto / Anedota; Tirinha).",
        "descricao_bncc": "Analisar elementos constitutivos de gêneros textuais diversos (Conto / Anedota; Tirinha).",
        "bloco_1": [],
        "bloco_2": [
            {"questao": 5, "gabarito": "D"},
            {"questao": 13, "gabarito": "B"},
        ],
    },
    {
        "simulado": "2º Simulado SAEB/2026",
        "codigo_saeb": "5L2.1.B",
        "codigo_bncc": "—",
        "eixo_saeb": "Analisar elementos constitutivos de gêneros textuais diversos (Verbete).",
        "descricao_bncc": "Analisar elementos constitutivos de gêneros textuais diversos (Verbete).",
        "bloco_1": [
            {"questao": 8, "gabarito": "A"},
            {"questao": 10, "gabarito": "C"},
        ],
        "bloco_2": [],
    },
    {
        "simulado": "2º Simulado SAEB/2026",
        "codigo_saeb": "5L2.1.C",
        "codigo_bncc": "—",
        "eixo_saeb": "Analisar elementos constitutivos de gêneros textuais diversos (Tirinha).",
        "descricao_bncc": "Analisar elementos constitutivos de gêneros textuais diversos (Tirinha).",
        "bloco_1": [
            {"questao": 5, "gabarito": "B"},
            {"questao": 13, "gabarito": "B"},
        ],
        "bloco_2": [{"questao": 2, "gabarito": "A"}],
    },
    {
        "simulado": "2º Simulado SAEB/2026",
        "codigo_saeb": "5L2.1.D",
        "codigo_bncc": "—",
        "eixo_saeb": "Analisar elementos constitutivos de gêneros textuais diversos (Notícia / Reportagem).",
        "descricao_bncc": "Analisar elementos constitutivos de gêneros textuais diversos (Notícia / Reportagem).",
        "bloco_1": [],
        "bloco_2": [
            {"questao": 10, "gabarito": "D"},
            {"questao": 12, "gabarito": "A"},
        ],
    },
    {
        "simulado": "2º Simulado SAEB/2026",
        "codigo_saeb": "5L1.4",
        "codigo_bncc": "—",
        "eixo_saeb": "Identificar elementos constitutivos de textos narrativos.",
        "descricao_bncc": "Identificar elementos constitutivos de textos narrativos.",
        "bloco_1": [{"questao": 7, "gabarito": "A"}],
        "bloco_2": [],
    },
    {
        "simulado": "2º Simulado SAEB/2026",
        "codigo_saeb": "5AL1.5",
        "codigo_bncc": "—",
        "eixo_saeb": "Identificar os mecanismos de referenciação lexical e pronominal.",
        "descricao_bncc": "Identificar os mecanismos de referenciação lexical e pronominal.",
        "bloco_1": [
            {"questao": 6, "gabarito": "C"},
            {"questao": 11, "gabarito": "A"},
        ],
        "bloco_2": [],
    },
    {
        "simulado": "2º Simulado SAEB/2026",
        "codigo_saeb": "5L3.1",
        "codigo_bncc": "—",
        "eixo_saeb": "Avaliar a fidedignidade de informações sobre um mesmo fato veiculadas em diferentes mídias.",
        "descricao_bncc": "Avaliar a fidedignidade de informações sobre um mesmo fato veiculadas em diferentes mídias.",
        "bloco_1": [],
        "bloco_2": [
            {"questao": 6, "gabarito": "A"},
            {"questao": 7, "gabarito": "D"},
        ],
    },

    # --------------------------------------------------------------------------
    # 3º SIMULADO SAEB/2026 (Blocos 1 e 2 — Questões 1 a 26)
    # --------------------------------------------------------------------------
    {
        "simulado": "3º Simulado SAEB/2026",
        "codigo_saeb": "9L1.5.B",
        "codigo_bncc": "EF69LP29",
        "eixo_saeb": "Analisar elementos constitutivos de textos de divulgação científica.",
        "descricao_bncc": (
            "Refletir sobre a relação entre os contextos de produção dos textos de divulgação "
            "científica e os aspectos relativos à construção composicional e às marcas linguísticas "
            "características desses gêneros."
        ),
        "bloco_1": [
            {"questao": 1, "gabarito": "C"},
            {"questao": 3, "gabarito": "B"},
        ],
        "bloco_2": [],
    },
    {
        "simulado": "3º Simulado SAEB/2026",
        "codigo_saeb": "9L1.5.C",
        "codigo_bncc": "EF69LP32",
        "eixo_saeb": "Analisar elementos constitutivos de textos de divulgação científica.",
        "descricao_bncc": (
            "Selecionar informações e dados relevantes de fontes diversas, avaliando a qualidade "
            "e a utilidade dessas fontes e organizando esquematicamente as informações."
        ),
        "bloco_1": [
            {"questao": 2, "gabarito": "A"},
            {"questao": 4, "gabarito": "D"},
        ],
        "bloco_2": [],
    },
    {
        "simulado": "3º Simulado SAEB/2026",
        "codigo_saeb": "9L1.5.D",
        "codigo_bncc": "EF69LP33",
        "eixo_saeb": "Analisar elementos constitutivos de textos de divulgação científica.",
        "descricao_bncc": (
            "Articular o verbal com os esquemas, infográficos, imagens variadas etc. na construção "
            "dos sentidos dos textos de divulgação científica."
        ),
        "bloco_1": [{"questao": 5, "gabarito": "B"}],
        "bloco_2": [],
    },
    {
        "simulado": "3º Simulado SAEB/2026",
        "codigo_saeb": "9L2.1.J",
        "codigo_bncc": "EF69LP17",
        "eixo_saeb": "Analisar elementos constitutivos de textos pertencentes ao domínio literário.",
        "descricao_bncc": (
            "Reconhecer, em poemas visuais e concretos, efeitos de sentido decorrentes do uso de "
            "recursos gráfico-espacial, imagens e sua relação com o texto verbal."
        ),
        "bloco_1": [{"questao": 6, "gabarito": "A"}],
        "bloco_2": [],
    },
    {
        "simulado": "3º Simulado SAEB/2026",
        "codigo_saeb": "9L2.1.B",
        "codigo_bncc": "EF69LP05",
        "eixo_saeb": "Inferir o sentido de palavras ou expressões em textos.",
        "descricao_bncc": (
            "Inferir e justificar, em textos multissemióticos, o efeito de sentido produzido pelo "
            "uso de palavras e expressões em sentido conotativo e denotativo."
        ),
        "bloco_1": [
            {"questao": 7, "gabarito": "D"},
            {"questao": 8, "gabarito": "C"},
        ],
        "bloco_2": [],
    },
    {
        "simulado": "3º Simulado SAEB/2026",
        "codigo_saeb": "9AL2.3.A",
        "codigo_bncc": "EF07LP12",
        "eixo_saeb": "Analisar os mecanismos que contribuem para a progressão textual.",
        "descricao_bncc": (
            "Reconhecer recursos de coesão referencial: substituições lexicais (de substantivos "
            "por sinônimos) ou pronominais (uso de pronomes anafóricos)."
        ),
        "bloco_1": [
            {"questao": 9, "gabarito": "B"},
            {"questao": 10, "gabarito": "A"},
        ],
        "bloco_2": [],
    },
    {
        "simulado": "3º Simulado SAEB/2026",
        "codigo_saeb": "9L2.1.M",
        "codigo_bncc": "EF69LP52",
        "eixo_saeb": "Analisar elementos constitutivos de textos pertencentes ao domínio literário.",
        "descricao_bncc": (
            "Representar cenas ou textos dramáticos, considerando as marcações cênicas e a "
            "caracterização das personagens."
        ),
        "bloco_1": [
            {"questao": 11, "gabarito": "D"},
            {"questao": 12, "gabarito": "C"},
            {"questao": 13, "gabarito": "A"},
        ],
        "bloco_2": [],
    },
    {
        "simulado": "3º Simulado SAEB/2026",
        "codigo_saeb": "9L1.2.C",
        "codigo_bncc": "EF67LP03",
        "eixo_saeb": "Identificar elementos constitutivos de textos pertencentes ao domínio jornalístico/midiático.",
        "descricao_bncc": (
            "Interpretar, em textos multissemióticos, efeitos produzidos pelo uso de recursos "
            "expressivos gráfico-visuais, imagens e sua relação com o texto verbal."
        ),
        "bloco_1": [],
        "bloco_2": [
            {"questao": 1, "gabarito": "B"},
            {"questao": 2, "gabarito": "D"},
        ],
    },
    {
        "simulado": "3º Simulado SAEB/2026",
        "codigo_saeb": "9L2.6",
        "codigo_bncc": "EF69LP28",
        "eixo_saeb": "Distinguir fatos de opiniões em textos.",
        "descricao_bncc": (
            "Distinguir, em textos jornalísticos, um fato da opinião relativa a esse fato."
        ),
        "bloco_1": [],
        "bloco_2": [
            {"questao": 3, "gabarito": "A"},
            {"questao": 4, "gabarito": "C"},
            {"questao": 5, "gabarito": "B"},
        ],
    },
    {
        "simulado": "3º Simulado SAEB/2026",
        "codigo_saeb": "9L2.10.A",
        "codigo_bncc": "EF07LP43",
        "eixo_saeb": "Analisar os efeitos de sentido decorrentes dos mecanismos de construção de textos jornalísticos/midiáticos.",
        "descricao_bncc": (
            "Analisar e utilizar as formas de composição de diferentes gêneros jornalísticos, "
            "tais como reportagens, notícias, artigos de opinião e carta do leitor."
        ),
        "bloco_1": [],
        "bloco_2": [
            {"questao": 6, "gabarito": "D"},
            {"questao": 7, "gabarito": "A"},
            {"questao": 8, "gabarito": "C"},
        ],
    },
    {
        "simulado": "3º Simulado SAEB/2026",
        "codigo_saeb": "9L1.4.C",
        "codigo_bncc": "EF69LP31",
        "eixo_saeb": "Identificar teses/opiniões/posicionamentos explícitos e argumentos em textos.",
        "descricao_bncc": (
            "Utilizar pistas linguísticas para compreender a hierarquização das proposições, "
            "sintetizando o conteúdo dos textos."
        ),
        "bloco_1": [],
        "bloco_2": [
            {"questao": 9, "gabarito": "B"},
            {"questao": 10, "gabarito": "D"},
        ],
    },
    {
        "simulado": "3º Simulado SAEB/2026",
        "codigo_saeb": "9L2.3",
        "codigo_bncc": "EF69LP03",
        "eixo_saeb": "Inferir informações implícitas em textos.",
        "descricao_bncc": (
            "Identificar, em notícias, o fato central, suas principais circunstâncias e eventuais "
            "decorrências; em reportagens e fotorreportagens o fato ou a temática retratada."
        ),
        "bloco_1": [],
        "bloco_2": [
            {"questao": 11, "gabarito": "A"},
            {"questao": 12, "gabarito": "C"},
            {"questao": 13, "gabarito": "B"},
        ],
    },

    # --------------------------------------------------------------------------
    # 4º SIMULADO SAEB/2026 (Blocos 1 e 2 — Questões 1 a 26 | Retomada Pareada)
    # --------------------------------------------------------------------------
    {
        "simulado": "4º Simulado SAEB/2026",
        "codigo_saeb": "9L2.1.G",
        "codigo_bncc": "EF69LP14",
        "eixo_saeb": "Analisar elementos constitutivos de textos pertencentes ao domínio literário.",
        "descricao_bncc": (
            "Identificar, em textos narrativos, o enredo, os personagens e suas características "
            "físicas e psicológicas, a caracterização dos espaços, os tempos cronológico e psicológico, "
            "o foco narrativo e/ou opinião do narrador sobre os acontecimentos e personagens."
        ),
        "bloco_1": [{"questao": 12, "gabarito": "C"}],
        "bloco_2": [{"questao": 7, "gabarito": "C"}],
    },
    {
        "simulado": "4º Simulado SAEB/2026",
        "codigo_saeb": "9L2.1.K",
        "codigo_bncc": "EF69LP18",
        "eixo_saeb": "Analisar elementos constitutivos de textos pertencentes ao domínio literário.",
        "descricao_bncc": (
            "Reconhecer os mecanismos de representação das diferentes vozes no texto "
            "(do narrador, de personagens em discurso direto e indireto)."
        ),
        "bloco_1": [
            {"questao": 9, "gabarito": "C"},
            {"questao": 10, "gabarito": "C"},
        ],
        "bloco_2": [],
    },
    {
        "simulado": "4º Simulado SAEB/2026",
        "codigo_saeb": "9L2.1.H",
        "codigo_bncc": "EF69LP15",
        "eixo_saeb": "Analisar elementos constitutivos de textos pertencentes ao domínio literário.",
        "descricao_bncc": (
            "Identificar, em textos narrativos, a situação inicial, o conflito gerador, "
            "o clímax e o desfecho."
        ),
        "bloco_1": [{"questao": 11, "gabarito": "D"}],
        "bloco_2": [{"questao": 9, "gabarito": "D"}],
    },
    {
        "simulado": "4º Simulado SAEB/2026",
        "codigo_saeb": "9L2.1.F",
        "codigo_bncc": "EF69LP13",
        "eixo_saeb": "Analisar elementos constitutivos de textos pertencentes ao domínio literário.",
        "descricao_bncc": (
            "Analisar, em textos narrativos ficcionais, as diferentes formas de composição "
            "próprias de cada gênero."
        ),
        "bloco_1": [{"questao": 13, "gabarito": "B"}],
        "bloco_2": [{"questao": 8, "gabarito": "C"}],
    },
    {
        "simulado": "4º Simulado SAEB/2026",
        "codigo_saeb": "9L1.3.I",
        "codigo_bncc": "EF06LP05",
        "eixo_saeb": "Identificar formas de organização de textos normativos, legais e/ou reivindicatórios.",
        "descricao_bncc": (
            "Ler e compreender carta de reclamação, carta pessoal, diário, Código de Defesa do "
            "Consumidor, post e comentário, considerando a situação comunicativa e o tema do texto."
        ),
        "bloco_1": [
            {"questao": 4, "gabarito": "D"},
            {"questao": 5, "gabarito": "B"},
        ],
        "bloco_2": [],
    },
    {
        "simulado": "4º Simulado SAEB/2026",
        "codigo_saeb": "9L1.3.C",
        "codigo_bncc": "EF06LP03",
        "eixo_saeb": "Identificar formas de organização de textos normativos, legais e/ou reivindicatórios.",
        "descricao_bncc": (
            "Analisar, a partir do contexto de produção, a forma de organização da carta de reclamação "
            "(datação, forma de início, apresentação contextualizada do pedido ou da reclamação, "
            "em geral, acompanhada de explicações, argumentos e/ou relatos do problema)."
        ),
        "bloco_1": [
            {"questao": 2, "gabarito": "D"},
            {"questao": 3, "gabarito": "A"},
        ],
        "bloco_2": [],
    },
    {
        "simulado": "4º Simulado SAEB/2026",
        "codigo_saeb": "9L1.3.D",
        "codigo_bncc": "EF06LP04",
        "eixo_saeb": "Identificar formas de organização de textos normativos, legais e/ou reivindicatórios.",
        "descricao_bncc": (
            "Identificar o objeto da reclamação e/ou da solicitação e sua sustentação, explicação "
            "ou justificativa, de forma a poder analisar a pertinência da solicitação ou justificação."
        ),
        "bloco_1": [
            {"questao": 1, "gabarito": "B"},
            {"questao": 6, "gabarito": "A"},
        ],
        "bloco_2": [],
    },
    {
        "simulado": "4º Simulado SAEB/2026",
        "codigo_saeb": "9AL1.1.C",
        "codigo_bncc": "EF06LP31",
        "eixo_saeb": "Identificar os recursos de modalização em textos diversos.",
        "descricao_bncc": (
            "Identificar os efeitos de sentido provocados pelo uso do ponto de exclamação "
            "e ponto de interrogação."
        ),
        "bloco_1": [
            {"questao": 7, "gabarito": "A"},
            {"questao": 8, "gabarito": "B"},
        ],
        "bloco_2": [],
    },
    {
        "simulado": "4º Simulado SAEB/2026",
        "codigo_saeb": "9L2.1.J",
        "codigo_bncc": "EF69LP17",
        "eixo_saeb": "Analisar elementos constitutivos de textos pertencentes ao domínio literário.",
        "descricao_bncc": (
            "Reconhecer, em poemas visuais e concretos, efeitos de sentido decorrentes do uso de "
            "recursos gráfico-espacial, imagens e sua relação com o texto verbal."
        ),
        "bloco_1": [],
        "bloco_2": [{"questao": 1, "gabarito": "B"}],
    },
    {
        "simulado": "4º Simulado SAEB/2026",
        "codigo_saeb": "9L2.1.I",
        "codigo_bncc": "EF69LP16",
        "eixo_saeb": "Analisar elementos constitutivos de textos pertencentes ao domínio literário.",
        "descricao_bncc": (
            "Interpretar, em poemas, efeitos produzidos pelo uso de recursos expressivos sonoros "
            "(estrofação, rimas, aliterações etc.) e semânticos (figuras de linguagem, por exemplo)."
        ),
        "bloco_1": [],
        "bloco_2": [
            {"questao": 2, "gabarito": "A"},
            {"questao": 3, "gabarito": "D"},
        ],
    },
    {
        "simulado": "4º Simulado SAEB/2026",
        "codigo_saeb": "9L2.1.N",
        "codigo_bncc": "EF06LP01",
        "eixo_saeb": "Analisar elementos constitutivos de textos pertencentes ao domínio literário.",
        "descricao_bncc": (
            "Ler e compreender poemas, crônicas, cordéis, letras de música, HQs, mangás e tirinhas, "
            "considerando a situação comunicativa e o tema do texto."
        ),
        "bloco_1": [],
        "bloco_2": [
            {"questao": 6, "gabarito": "A"},
            {"questao": 10, "gabarito": "A"},
            {"questao": 13, "gabarito": "C"},
        ],
    },
    {
        "simulado": "4º Simulado SAEB/2026",
        "codigo_saeb": "9AL2.1.B",
        "codigo_bncc": "EF06LP20",
        "eixo_saeb": "Analisar o uso de figuras de linguagem como estratégia argumentativa.",
        "descricao_bncc": (
            "Analisar os efeitos de sentido do uso das figuras de linguagem comparação e metáfora."
        ),
        "bloco_1": [],
        "bloco_2": [
            {"questao": 4, "gabarito": "B"},
            {"questao": 5, "gabarito": "B"},
        ],
    },
    {
        "simulado": "4º Simulado SAEB/2026",
        "codigo_saeb": "9AL2.5.A",
        "codigo_bncc": "EF69LP40",
        "eixo_saeb": "Analisar as variedades linguísticas em textos.",
        "descricao_bncc": (
            "Analisar, em textos narrativos, os efeitos de sentido decorrentes dos tipos de discurso, "
            "dos verbos de enunciação e das variedades linguísticas empregados nos discursos."
        ),
        "bloco_1": [],
        "bloco_2": [
            {"questao": 11, "gabarito": "A"},
            {"questao": 12, "gabarito": "D"},
        ],
    },

    # --------------------------------------------------------------------------
    # 5º SIMULADO SAEB/2026 (Blocos 3 e 4 — Questões 27 a 52)
    # --------------------------------------------------------------------------
    {
        "simulado": "5º Simulado SAEB/2026",
        "codigo_saeb": "9L2.6",
        "codigo_bncc": "EF69LP28",
        "eixo_saeb": "Distinguir fatos de opiniões em textos.",
        "descricao_bncc": (
            "Distinguir, em textos jornalísticos, um fato da opinião relativa a esse fato."
        ),
        "bloco_1": [],
        "bloco_2": [],
        "bloco_3": [{"questao": 32, "gabarito": "A"}],
        "bloco_4": [{"questao": 51, "gabarito": "C"}],
    },
    {
        "simulado": "5º Simulado SAEB/2026",
        "codigo_saeb": "9L1.2.D",
        "codigo_bncc": "EF07LP07",
        "eixo_saeb": "Identificar elementos constitutivos de textos pertencentes ao domínio jornalístico/midiático.",
        "descricao_bncc": (
            "Identificar, em reportagens, notícias e artigos de opinião, o fato ou a temática "
            "retratada e a perspectiva de abordagem."
        ),
        "bloco_1": [],
        "bloco_2": [],
        "bloco_3": [{"questao": 31, "gabarito": "B"}],
        "bloco_4": [{"questao": 44, "gabarito": "D"}],
    },
    {
        "simulado": "5º Simulado SAEB/2026",
        "codigo_saeb": "9L1.2.C",
        "codigo_bncc": "EF67LP03",
        "eixo_saeb": "Identificar elementos constitutivos de textos pertencentes ao domínio jornalístico/midiático.",
        "descricao_bncc": (
            "Interpretar, em textos multissemióticos, efeitos produzidos pelo uso de recursos "
            "expressivos gráfico-visuais, imagens e sua relação com o texto verbal."
        ),
        "bloco_1": [],
        "bloco_2": [],
        "bloco_3": [{"questao": 36, "gabarito": "C"}],
        "bloco_4": [{"questao": 47, "gabarito": "D"}],
    },
    {
        "simulado": "5º Simulado SAEB/2026",
        "codigo_saeb": "9L2.10.A",
        "codigo_bncc": "EF07LP43",
        "eixo_saeb": "Analisar os efeitos de sentido decorrentes dos mecanismos de construção de textos jornalísticos/midiáticos.",
        "descricao_bncc": (
            "Analisar e utilizar as formas de composição de diferentes gêneros jornalísticos, "
            "tais como reportagens, notícias, artigos de opinião e carta do leitor."
        ),
        "bloco_1": [],
        "bloco_2": [],
        "bloco_3": [{"questao": 33, "gabarito": "A"}],
        "bloco_4": [{"questao": 49, "gabarito": "A"}],
    },
    {
        "simulado": "5º Simulado SAEB/2026",
        "codigo_saeb": "9L2.7.A",
        "codigo_bncc": "EF69LP08",
        "eixo_saeb": "Inferir, em textos multissemióticos, efeitos de humor, ironia e/ou crítica.",
        "descricao_bncc": (
            "Identificar efeitos de ironia ou humor em textos variados."
        ),
        "bloco_1": [],
        "bloco_2": [],
        "bloco_3": [
            {"questao": 37, "gabarito": "C"},
            {"questao": 39, "gabarito": "A"},
        ],
        "bloco_4": [],
    },
    {
        "simulado": "5º Simulado SAEB/2026",
        "codigo_saeb": "9L1.3.A",
        "codigo_bncc": "EF69LP23",
        "eixo_saeb": "Identificar formas de organização de textos normativos, legais e/ou reivindicatórios.",
        "descricao_bncc": (
            "Identificar a forma de organização dos textos normativos e legais, a lógica de "
            "hierarquização de seus itens e subitens e suas partes."
        ),
        "bloco_1": [],
        "bloco_2": [],
        "bloco_3": [
            {"questao": 27, "gabarito": "D"},
            {"questao": 28, "gabarito": "D"},
        ],
        "bloco_4": [],
    },
    {
        "simulado": "5º Simulado SAEB/2026",
        "codigo_saeb": "9AL1.1.A",
        "codigo_bncc": "EF69LP47",
        "eixo_saeb": "Identificar os recursos de modalização em textos diversos.",
        "descricao_bncc": (
            "Identificar os efeitos de sentido decorrentes dos mecanismos de modalização adequados "
            "aos textos jurídicos, as modalidades deônticas."
        ),
        "bloco_1": [],
        "bloco_2": [],
        "bloco_3": [
            {"questao": 29, "gabarito": "B"},
            {"questao": 30, "gabarito": "C"},
        ],
        "bloco_4": [],
    },
    {
        "simulado": "5º Simulado SAEB/2026",
        "codigo_saeb": "9AL2.3.D",
        "codigo_bncc": "EF08LP44",
        "eixo_saeb": "Analisar os mecanismos que contribuem para a progressão textual.",
        "descricao_bncc": (
            "Identificar, em textos, a função e os sentidos das conjunções subordinativas adverbiais."
        ),
        "bloco_1": [],
        "bloco_2": [],
        "bloco_3": [
            {"questao": 34, "gabarito": "B"},
            {"questao": 35, "gabarito": "A"},
        ],
        "bloco_4": [],
    },
    {
        "simulado": "5º Simulado SAEB/2026",
        "codigo_saeb": "9AL2.3.B",
        "codigo_bncc": "EF08LP45",
        "eixo_saeb": "Analisar os mecanismos que contribuem para a progressão textual.",
        "descricao_bncc": (
            "Identificar, em textos, a função e os sentidos das conjunções coordenativas."
        ),
        "bloco_1": [],
        "bloco_2": [],
        "bloco_3": [{"questao": 38, "gabarito": "D"}],
        "bloco_4": [{"questao": 46, "gabarito": "B"}],
    },
    {
        "simulado": "5º Simulado SAEB/2026",
        "codigo_saeb": "9L1.4.B",
        "codigo_bncc": "EF69LP30",
        "eixo_saeb": "Identificar teses/opiniões/posicionamentos explícitos e argumentos em textos.",
        "descricao_bncc": (
            "Estabelecer relação entre a tese e os argumentos oferecidos para sustentá-la."
        ),
        "bloco_1": [],
        "bloco_2": [],
        "bloco_3": [],
        "bloco_4": [
            {"questao": 48, "gabarito": "D"},
            {"questao": 50, "gabarito": "A"},
        ],
    },
    {
        "simulado": "5º Simulado SAEB/2026",
        "codigo_saeb": "9L1.2.I",
        "codigo_bncc": "EF09LP12",
        "eixo_saeb": "Identificar elementos constitutivos de textos pertencentes ao domínio jornalístico/midiático.",
        "descricao_bncc": (
            "Ler e compreender artigos de opinião, reportagens, notícias, cartas do leitor e editoriais, "
            "considerando a situação comunicativa e o tema do texto."
        ),
        "bloco_1": [],
        "bloco_2": [],
        "bloco_3": [],
        "bloco_4": [
            {"questao": 41, "gabarito": "B"},
            {"questao": 45, "gabarito": "C"},
        ],
    },
    {
        "simulado": "5º Simulado SAEB/2026",
        "codigo_saeb": "9L2.9.C",
        "codigo_bncc": "EF67LP06",
        "eixo_saeb": "Analisar a relação temática entre diferentes gêneros jornalísticos.",
        "descricao_bncc": (
            "Comparar informações sobre um mesmo fato divulgadas em diferentes veículos e mídias, "
            "analisando e avaliando a confiabilidade."
        ),
        "bloco_1": [],
        "bloco_2": [],
        "bloco_3": [],
        "bloco_4": [
            {"questao": 40, "gabarito": "A"},
            {"questao": 42, "gabarito": "C"},
        ],
    },
    {
        "simulado": "5º Simulado SAEB/2026",
        "codigo_saeb": "9AL2.4.D",
        "codigo_bncc": "EF07LP12",
        "eixo_saeb": "Analisar os processos de referenciação lexical e pronominal.",
        "descricao_bncc": (
            "Reconhecer recursos de coesão referencial: substituições lexicais ou pronominais."
        ),
        "bloco_1": [],
        "bloco_2": [],
        "bloco_3": [],
        "bloco_4": [
            {"questao": 43, "gabarito": "B"},
            {"questao": 52, "gabarito": "C"},
        ],
    },

    # --------------------------------------------------------------------------
    # 6º SIMULADO SAEB/2026 (Blocos 1 e 2 — Questões 1 a 26)
    # --------------------------------------------------------------------------
    {
        "simulado": "6º Simulado SAEB/2026",
        "codigo_saeb": "9L1.5.B",
        "codigo_bncc": "EF69LP29",
        "eixo_saeb": "Analisar elementos constitutivos de textos de divulgação científica.",
        "descricao_bncc": (
            "Refletir sobre a relação entre os contextos de produção dos textos de divulgação "
            "científica e os aspectos relativos à construção composicional."
        ),
        "bloco_1": [
            {"questao": 1, "gabarito": "C"},
            {"questao": 3, "gabarito": "B"},
        ],
        "bloco_2": [],
    },
    {
        "simulado": "6º Simulado SAEB/2026",
        "codigo_saeb": "9L1.5.C",
        "codigo_bncc": "EF69LP32",
        "eixo_saeb": "Analisar elementos constitutivos de textos de divulgação científica.",
        "descricao_bncc": (
            "Selecionar informações e dados relevantes de fontes diversas, avaliando a qualidade "
            "e a utilidade dessas fontes."
        ),
        "bloco_1": [
            {"questao": 2, "gabarito": "A"},
            {"questao": 4, "gabarito": "D"},
        ],
        "bloco_2": [],
    },
    {
        "simulado": "6º Simulado SAEB/2026",
        "codigo_saeb": "9L1.5.D",
        "codigo_bncc": "EF69LP33",
        "eixo_saeb": "Analisar elementos constitutivos de textos de divulgação científica.",
        "descricao_bncc": (
            "Articular o verbal com os esquemas, infográficos, imagens variadas etc. na construção "
            "dos sentidos dos textos de divulgação científica."
        ),
        "bloco_1": [{"questao": 5, "gabarito": "B"}],
        "bloco_2": [],
    },
    {
        "simulado": "6º Simulado SAEB/2026",
        "codigo_saeb": "9L2.1.J",
        "codigo_bncc": "EF69LP17",
        "eixo_saeb": "Analisar elementos constitutivos de textos pertencentes ao domínio literário.",
        "descricao_bncc": (
            "Reconhecer, em poemas visuais e concretos, efeitos de sentido decorrentes do uso de "
            "recursos gráfico-espacial, imagens e sua relação com o texto verbal."
        ),
        "bloco_1": [{"questao": 6, "gabarito": "A"}],
        "bloco_2": [],
    },
    {
        "simulado": "6º Simulado SAEB/2026",
        "codigo_saeb": "9L2.1.B",
        "codigo_bncc": "EF69LP05",
        "eixo_saeb": "Inferir o sentido de palavras ou expressões em textos.",
        "descricao_bncc": (
            "Inferir e justificar, em textos multissemióticos, o efeito de sentido produzido pelo "
            "uso de palavras e expressões em sentido conotativo e denotativo."
        ),
        "bloco_1": [
            {"questao": 7, "gabarito": "D"},
            {"questao": 8, "gabarito": "C"},
        ],
        "bloco_2": [],
    },
    {
        "simulado": "6º Simulado SAEB/2026",
        "codigo_saeb": "9AL2.3.A",
        "codigo_bncc": "EF07LP12",
        "eixo_saeb": "Analisar os mecanismos que contribuem para a progressão textual.",
        "descricao_bncc": (
            "Reconhecer recursos de coesão referencial: substituições lexicais ou pronominais."
        ),
        "bloco_1": [
            {"questao": 9, "gabarito": "B"},
            {"questao": 10, "gabarito": "A"},
        ],
        "bloco_2": [],
    },
    {
        "simulado": "6º Simulado SAEB/2026",
        "codigo_saeb": "9L2.1.M",
        "codigo_bncc": "EF69LP52",
        "eixo_saeb": "Analisar elementos constitutivos de textos pertencentes ao domínio literário.",
        "descricao_bncc": (
            "Representar cenas ou textos dramáticos, considerando as marcações cênicas e a "
            "caracterização das personagens."
        ),
        "bloco_1": [
            {"questao": 11, "gabarito": "D"},
            {"questao": 12, "gabarito": "C"},
            {"questao": 13, "gabarito": "A"},
        ],
        "bloco_2": [],
    },
    {
        "simulado": "6º Simulado SAEB/2026",
        "codigo_saeb": "9L1.1.C",
        "codigo_bncc": "EF69LP04",
        "eixo_saeb": "Identificar os efeitos de sentido dos recursos persuasivos em textos verbais e não verbais.",
        "descricao_bncc": (
            "Identificar e analisar os efeitos de sentido que fortalecem a persuasão nos textos "
            "publicitários e de propaganda."
        ),
        "bloco_1": [],
        "bloco_2": [
            {"questao": 1, "gabarito": "B"},
            {"questao": 2, "gabarito": "D"},
        ],
    },
    {
        "simulado": "6º Simulado SAEB/2026",
        "codigo_saeb": "9L2.6",
        "codigo_bncc": "EF69LP28",
        "eixo_saeb": "Distinguir fatos de opiniões em textos.",
        "descricao_bncc": (
            "Distinguir, em textos jornalísticos, um fato da opinião relativa a esse fato."
        ),
        "bloco_1": [],
        "bloco_2": [
            {"questao": 3, "gabarito": "A"},
            {"questao": 4, "gabarito": "C"},
            {"questao": 5, "gabarito": "B"},
        ],
    },
    {
        "simulado": "6º Simulado SAEB/2026",
        "codigo_saeb": "9L2.10.A",
        "codigo_bncc": "EF07LP43",
        "eixo_saeb": "Analisar os efeitos de sentido decorrentes dos mecanismos de construção de textos jornalísticos/midiáticos.",
        "descricao_bncc": (
            "Analisar e utilizar as formas de composição de diferentes gêneros jornalísticos."
        ),
        "bloco_1": [],
        "bloco_2": [
            {"questao": 6, "gabarito": "D"},
            {"questao": 7, "gabarito": "A"},
            {"questao": 8, "gabarito": "C"},
        ],
    },
    {
        "simulado": "6º Simulado SAEB/2026",
        "codigo_saeb": "9L1.4.C",
        "codigo_bncc": "EF69LP31",
        "eixo_saeb": "Identificar teses/opiniões/posicionamentos explícitos e argumentos em textos.",
        "descricao_bncc": (
            "Utilizar pistas linguísticas para compreender a hierarquização das proposições."
        ),
        "bloco_1": [],
        "bloco_2": [
            {"questao": 9, "gabarito": "B"},
            {"questao": 10, "gabarito": "D"},
        ],
    },
    {
        "simulado": "6º Simulado SAEB/2026",
        "codigo_saeb": "9L2.3",
        "codigo_bncc": "EF69LP03",
        "eixo_saeb": "Inferir informações implícitas em textos.",
        "descricao_bncc": (
            "Identificar, em notícias, o fato central, suas principais circunstâncias e eventuais decorrências."
        ),
        "bloco_1": [],
        "bloco_2": [
            {"questao": 11, "gabarito": "A"},
            {"questao": 12, "gabarito": "C"},
            {"questao": 13, "gabarito": "B"},
        ],
    },

    # --------------------------------------------------------------------------
    # 7º SIMULADO SAEB/2026 (Blocos 3 e 4 — Questões 27 a 52)
    # --------------------------------------------------------------------------
    {
        "simulado": "7º Simulado SAEB/2026",
        "codigo_saeb": "9L1.5.B",
        "codigo_bncc": "EF69LP29",
        "eixo_saeb": "Analisar elementos constitutivos de textos de divulgação científica.",
        "descricao_bncc": (
            "Refletir sobre a relação entre os contextos de produção dos textos de divulgação "
            "científica e os aspectos relativos à construção composicional."
        ),
        "bloco_1": [],
        "bloco_2": [],
        "bloco_3": [
            {"questao": 27, "gabarito": "C"},
            {"questao": 29, "gabarito": "B"},
        ],
        "bloco_4": [],
    },
    {
        "simulado": "7º Simulado SAEB/2026",
        "codigo_saeb": "9L1.5.C",
        "codigo_bncc": "EF69LP32",
        "eixo_saeb": "Analisar elementos constitutivos de textos de divulgação científica.",
        "descricao_bncc": (
            "Selecionar informações e dados relevantes de fontes diversas, avaliando a qualidade "
            "e a utilidade dessas fontes."
        ),
        "bloco_1": [],
        "bloco_2": [],
        "bloco_3": [
            {"questao": 28, "gabarito": "A"},
            {"questao": 30, "gabarito": "D"},
        ],
        "bloco_4": [],
    },
    {
        "simulado": "7º Simulado SAEB/2026",
        "codigo_saeb": "9L1.5.D",
        "codigo_bncc": "EF69LP33",
        "eixo_saeb": "Analisar elementos constitutivos de textos de divulgação científica.",
        "descricao_bncc": (
            "Articular o verbal com os esquemas, infográficos, imagens variadas etc. na construção "
            "dos sentidos dos textos de divulgação científica."
        ),
        "bloco_1": [],
        "bloco_2": [],
        "bloco_3": [{"questao": 31, "gabarito": "B"}],
        "bloco_4": [],
    },
    {
        "simulado": "7º Simulado SAEB/2026",
        "codigo_saeb": "9L1.1.C",
        "codigo_bncc": "EF69LP04",
        "eixo_saeb": "Identificar os efeitos de sentido dos recursos persuasivos em textos verbais e não verbais.",
        "descricao_bncc": (
            "Identificar e analisar os efeitos de sentido que fortalecem a persuasão nos textos "
            "publicitários e de propaganda."
        ),
        "bloco_1": [],
        "bloco_2": [],
        "bloco_3": [
            {"questao": 32, "gabarito": "A"},
            {"questao": 33, "gabarito": "D"},
        ],
        "bloco_4": [],
    },
    {
        "simulado": "7º Simulado SAEB/2026",
        "codigo_saeb": "9L1.2.H",
        "codigo_bncc": "EF08LP02",
        "eixo_saeb": "Identificar elementos constitutivos de textos pertencentes ao domínio jornalístico/midiático.",
        "descricao_bncc": (
            "Justificar diferenças ou semelhanças no tratamento dado a uma mesma informação "
            "veiculada em textos diferentes."
        ),
        "bloco_1": [],
        "bloco_2": [],
        "bloco_3": [
            {"questao": 34, "gabarito": "C"},
            {"questao": 35, "gabarito": "B"},
        ],
        "bloco_4": [],
    },
    {
        "simulado": "7º Simulado SAEB/2026",
        "codigo_saeb": "9L1.3.G",
        "codigo_bncc": "EF89LP20",
        "eixo_saeb": "Identificar formas de organização de textos normativos, legais e/ou reivindicatórios.",
        "descricao_bncc": (
            "Comparar propostas políticas e de solução de problemas, identificando o que se "
            "pretende fazer/implementar, por que e como."
        ),
        "bloco_1": [],
        "bloco_2": [],
        "bloco_3": [
            {"questao": 36, "gabarito": "A"},
            {"questao": 37, "gabarito": "D"},
            {"questao": 38, "gabarito": "C"},
            {"questao": 39, "gabarito": "A"},
        ],
        "bloco_4": [],
    },
    {
        "simulado": "7º Simulado SAEB/2026",
        "codigo_saeb": "9L2.6",
        "codigo_bncc": "EF69LP28",
        "eixo_saeb": "Distinguir fatos de opiniões em textos.",
        "descricao_bncc": (
            "Distinguir, em textos jornalísticos, um fato da opinião relativa a esse fato."
        ),
        "bloco_1": [],
        "bloco_2": [],
        "bloco_3": [],
        "bloco_4": [
            {"questao": 40, "gabarito": "A"},
            {"questao": 41, "gabarito": "B"},
        ],
    },
    {
        "simulado": "7º Simulado SAEB/2026",
        "codigo_saeb": "9L2.10.A",
        "codigo_bncc": "EF07LP43",
        "eixo_saeb": "Analisar os efeitos de sentido decorrentes dos mecanismos de construção de textos jornalísticos/midiáticos.",
        "descricao_bncc": (
            "Analisar e utilizar as formas de composição de diferentes gêneros jornalísticos."
        ),
        "bloco_1": [],
        "bloco_2": [],
        "bloco_3": [],
        "bloco_4": [
            {"questao": 42, "gabarito": "C"},
            {"questao": 43, "gabarito": "B"},
        ],
    },
    {
        "simulado": "7º Simulado SAEB/2026",
        "codigo_saeb": "9L1.4.E",
        "codigo_bncc": "EF89LP04",
        "eixo_saeb": "Identificar teses/opiniões/posicionamentos explícitos e argumentos em textos.",
        "descricao_bncc": (
            "Identificar e avaliar teses/opiniões/posicionamentos explícitos e implícitos, "
            "argumentos e contra-argumentos em textos argumentativos."
        ),
        "bloco_1": [],
        "bloco_2": [],
        "bloco_3": [],
        "bloco_4": [
            {"questao": 44, "gabarito": "D"},
            {"questao": 45, "gabarito": "C"},
        ],
    },
    {
        "simulado": "7º Simulado SAEB/2026",
        "codigo_saeb": "9L1.2.I",
        "codigo_bncc": "EF09LP12",
        "eixo_saeb": "Identificar elementos constitutivos de textos pertencentes ao domínio jornalístico/midiático.",
        "descricao_bncc": (
            "Ler e compreender artigos de opinião, reportagens, notícias, cartas do leitor e editoriais, "
            "considerando a situação comunicativa e o tema do texto."
        ),
        "bloco_1": [],
        "bloco_2": [],
        "bloco_3": [],
        "bloco_4": [
            {"questao": 46, "gabarito": "B"},
            {"questao": 47, "gabarito": "D"},
        ],
    },
    {
        "simulado": "7º Simulado SAEB/2026",
        "codigo_saeb": "9L2.9.C",
        "codigo_bncc": "EF67LP06",
        "eixo_saeb": "Analisar a relação temática entre diferentes gêneros jornalísticos.",
        "descricao_bncc": (
            "Comparar informações sobre um mesmo fato divulgadas em diferentes veículos e mídias, "
            "analisando e avaliando a confiabilidade."
        ),
        "bloco_1": [],
        "bloco_2": [],
        "bloco_3": [],
        "bloco_4": [
            {"questao": 48, "gabarito": "D"},
            {"questao": 49, "gabarito": "A"},
        ],
    },
    {
        "simulado": "7º Simulado SAEB/2026",
        "codigo_saeb": "9AL1.1.G",
        "codigo_bncc": "EF09LP08",
        "eixo_saeb": "Identificar os recursos de modalização em textos diversos.",
        "descricao_bncc": (
            "Identificar, em textos lidos e em produções próprias, a relação que conjunções "
            "(e locuções conjuntivas) coordenativas e subordinativas estabelecem entre as orações."
        ),
        "bloco_1": [],
        "bloco_2": [],
        "bloco_3": [],
        "bloco_4": [
            {"questao": 50, "gabarito": "A"},
            {"questao": 51, "gabarito": "C"},
            {"questao": 52, "gabarito": "C"},
        ],
    },

    # --------------------------------------------------------------------------
    # 8º SIMULADO SAEB/2026 (Blocos 1 e 2 — Questões 1 a 26)
    # --------------------------------------------------------------------------
    {
        "simulado": "8º Simulado SAEB/2026",
        "codigo_saeb": "9L1.3.A",
        "codigo_bncc": "EF69LP23",
        "eixo_saeb": "Identificar formas de organização de textos normativos, legais e/ou reivindicatórios.",
        "descricao_bncc": (
            "Identificar a forma de organização dos textos normativos e legais, a lógica de "
            "hierarquização de seus itens e subitens e suas partes: parte inicial, blocos de artigos "
            "e parte final, considerando o contexto de produção, circulação e recepção."
        ),
        "bloco_1": [
            {"questao": 1, "gabarito": "D"},
            {"questao": 2, "gabarito": "D"},
        ],
        "bloco_2": [],
    },
    {
        "simulado": "8º Simulado SAEB/2026",
        "codigo_saeb": "9AL1.1.A",
        "codigo_bncc": "EF69LP47",
        "eixo_saeb": "Identificar os recursos de modalização em textos diversos.",
        "descricao_bncc": (
            "Identificar os efeitos de sentido decorrentes dos mecanismos de modalização adequados "
            "aos textos jurídicos, as modalidades deônticas, que se referem ao eixo da conduta "
            "(obrigatoriedade/permissibilidade)."
        ),
        "bloco_1": [
            {"questao": 3, "gabarito": "B"},
            {"questao": 4, "gabarito": "C"},
        ],
        "bloco_2": [],
    },
    {
        "simulado": "8º Simulado SAEB/2026",
        "codigo_saeb": "9L1.2.D",
        "codigo_bncc": "EF07LP07",
        "eixo_saeb": "Identificar elementos constitutivos de textos pertencentes ao domínio jornalístico/midiático.",
        "descricao_bncc": (
            "Identificar, em reportagens, notícias e artigos de opinião, o fato ou a temática "
            "retratada e a perspectiva de abordagem."
        ),
        "bloco_1": [{"questao": 5, "gabarito": "B"}],
        "bloco_2": [{"questao": 18, "gabarito": "D"}],
    },
    {
        "simulado": "8º Simulado SAEB/2026",
        "codigo_saeb": "9L2.6",
        "codigo_bncc": "EF69LP28",
        "eixo_saeb": "Distinguir fatos de opiniões em textos.",
        "descricao_bncc": (
            "Distinguir, em textos jornalísticos, um fato da opinião relativa a esse fato."
        ),
        "bloco_1": [{"questao": 6, "gabarito": "A"}],
        "bloco_2": [{"questao": 25, "gabarito": "C"}],
    },
    {
        "simulado": "8º Simulado SAEB/2026",
        "codigo_saeb": "9L2.10.A",
        "codigo_bncc": "EF07LP43",
        "eixo_saeb": "Analisar os efeitos de sentido decorrentes dos mecanismos de construção de textos jornalísticos/midiáticos.",
        "descricao_bncc": (
            "Analisar e utilizar as formas de composição de diferentes gêneros jornalísticos, "
            "tais como reportagens, notícias, artigos de opinião e carta do leitor."
        ),
        "bloco_1": [{"questao": 7, "gabarito": "A"}],
        "bloco_2": [{"questao": 23, "gabarito": "A"}],
    },
    {
        "simulado": "8º Simulado SAEB/2026",
        "codigo_saeb": "9AL2.3.D",
        "codigo_bncc": "EF08LP44",
        "eixo_saeb": "Analisar os mecanismos que contribuem para a progressão textual.",
        "descricao_bncc": (
            "Identificar, em textos, a função e os sentidos das conjunções subordinativas adverbiais."
        ),
        "bloco_1": [
            {"questao": 8, "gabarito": "B"},
            {"questao": 9, "gabarito": "A"},
        ],
        "bloco_2": [],
    },
    {
        "simulado": "8º Simulado SAEB/2026",
        "codigo_saeb": "9L1.2.C",
        "codigo_bncc": "EF67LP03",
        "eixo_saeb": "Identificar elementos constitutivos de textos pertencentes ao domínio jornalístico/midiático.",
        "descricao_bncc": (
            "Interpretar, em textos multissemióticos, efeitos produzidos pelo uso de recursos "
            "expressivos gráfico-visuais, imagens e sua relação com o texto verbal."
        ),
        "bloco_1": [{"questao": 10, "gabarito": "C"}],
        "bloco_2": [{"questao": 21, "gabarito": "D"}],
    },
    {
        "simulado": "8º Simulado SAEB/2026",
        "codigo_saeb": "9L2.7.A",
        "codigo_bncc": "EF69LP08",
        "eixo_saeb": "Inferir, em textos multissemióticos, efeitos de humor, ironia e/ou crítica.",
        "descricao_bncc": (
            "Identificar efeitos de ironia ou humor em textos variados."
        ),
        "bloco_1": [
            {"questao": 11, "gabarito": "C"},
            {"questao": 13, "gabarito": "A"},
        ],
        "bloco_2": [],
    },
    {
        "simulado": "8º Simulado SAEB/2026",
        "codigo_saeb": "9AL2.3.B",
        "codigo_bncc": "EF08LP45",
        "eixo_saeb": "Analisar os mecanismos que contribuem para a progressão textual.",
        "descricao_bncc": (
            "Identificar, em textos, a função e os sentidos das conjunções coordenativas."
        ),
        "bloco_1": [{"questao": 12, "gabarito": "D"}],
        "bloco_2": [{"questao": 20, "gabarito": "B"}],
    },
    {
        "simulado": "8º Simulado SAEB/2026",
        "codigo_saeb": "9L2.9.C",
        "codigo_bncc": "EF67LP06",
        "eixo_saeb": "Analisar a relação temática entre diferentes gêneros jornalísticos.",
        "descricao_bncc": (
            "Comparar informações sobre um mesmo fato divulgadas em diferentes veículos e mídias, "
            "analisando e avaliando a confiabilidade."
        ),
        "bloco_1": [],
        "bloco_2": [
            {"questao": 14, "gabarito": "A"},
            {"questao": 16, "gabarito": "C"},
        ],
    },
    {
        "simulado": "8º Simulado SAEB/2026",
        "codigo_saeb": "9L1.2.I",
        "codigo_bncc": "EF09LP12",
        "eixo_saeb": "Identificar elementos constitutivos de textos pertencentes ao domínio jornalístico/midiático.",
        "descricao_bncc": (
            "Ler e compreender artigos de opinião, reportagens, notícias, cartas do leitor e editoriais, "
            "considerando a situação comunicativa e o tema do texto."
        ),
        "bloco_1": [],
        "bloco_2": [
            {"questao": 15, "gabarito": "B"},
            {"questao": 19, "gabarito": "C"},
        ],
    },
    {
        "simulado": "8º Simulado SAEB/2026",
        "codigo_saeb": "9AL2.4.F",
        "codigo_bncc": "EF09LP39",
        "eixo_saeb": "Analisar os processos de referenciação lexical e pronominal.",
        "descricao_bncc": (
            "Estabelecer relações entre partes do texto, identificando o antecedente de um pronome "
            "relativo ou o referente comum de uma cadeia de substituições lexicais."
        ),
        "bloco_1": [],
        "bloco_2": [
            {"questao": 17, "gabarito": "B"},
            {"questao": 26, "gabarito": "C"},
        ],
    },
    {
        "simulado": "8º Simulado SAEB/2026",
        "codigo_saeb": "9L1.4.B",
        "codigo_bncc": "EF69LP30",
        "eixo_saeb": "Identificar teses/opiniões/posicionamentos explícitos e argumentos em textos.",
        "descricao_bncc": (
            "Estabelecer relação entre a tese e os argumentos oferecidos para sustentá-la."
        ),
        "bloco_1": [],
        "bloco_2": [
            {"questao": 22, "gabarito": "D"},
            {"questao": 24, "gabarito": "A"},
        ],
    },
]


# ==============================================================================
# DICIONÁRIO DE TRADUÇÃO DE MÉTRICAS E TIPOS DE DADOS
# ==============================================================================

METRIC_LABELS_PT = {
    "count": "Registros",
    "mean": "Média",
    "median": "Mediana",
    "std": "Desvio padrão",
    "min": "Mínimo",
    "max": "Máximo",
    "25%": "1º Quartil (25%)",
    "50%": "Mediana (50%)",
    "75%": "3º Quartil (75%)",
    "q25": "1º Quartil (25%)",
    "q50": "Mediana (50%)",
    "q75": "3º Quartil (75%)",
    "missing": "Ausentes",
    "missing_values": "Valores ausentes",
    "unique": "Valores distintos",
    "sum": "Soma",
    "var": "Variância",
}

DTYPE_LABELS_PT = {
    "int64": "Número inteiro",
    "float64": "Número decimal",
    "object": "Texto",
    "string": "Texto",
    "bool": "Booleano (Sim/Não)",
    "category": "Categoria",
    "datetime64[ns]": "Data e hora",
}


# ==============================================================================
# NORMALIZAÇÃO E CLASSIFICAÇÃO POR MACRO-EIXO COGNITIVO
# ==============================================================================

def _normalize_saeb_code(text: str) -> str:
    """Corrige falhas comuns de OCR nas chaves oficiais (ex.: 9L1.2.1 -> 9L1.2.I)."""
    normalized = str(text).strip().upper()
    normalized = re.sub(r"\b9L1\.2\.1\b", "9L1.2.I", normalized)
    normalized = re.sub(r"\b9L1\.3\.1\b", "9L1.3.I", normalized)
    return normalized


def get_macro_eixo(codigo_saeb: str, eixo_saeb: str = "") -> str:
    """
    Agrupa códigos SAEB (5º e 9º ano) em 4 Macro-Eixos Pedagógicos contínuos,
    permitindo comparação estatística mensal mesmo quando os gêneros alternam.
    """
    code = _normalize_saeb_code(codigo_saeb)
    eixo = str(eixo_saeb).strip().lower()

    # 4. Análise Linguística, Coesão e Modalização (prefixos 5AL / 9AL)
    if code.startswith(("5AL", "9AL")):
        return "4. Análise Linguística e Coesão"

    # 1. Compreensão, Localização Explícita e Tema
    if any(
        code.startswith(prefix)
        for prefix in ("5L1.1", "5L1.2", "9L1.2.I", "9L1.2.D", "9L1.3.G", "9L1.3.I")
    ) or "localizar informação" in eixo or "ideia central" in eixo:
        return "1. Compreensão e Localização Textual"

    # 3. Inferência, Semântica, Fato vs. Opinião e Recursos Expressivos
    if any(
        code.startswith(prefix)
        for prefix in (
            "5L2.6", "5L2.7", "5L2.8", "5L3.1",
            "9L2.3", "9L2.6", "9L2.7", "9L2.9",
            "9L1.1.C", "9L1.4"
        )
    ) or "inferir" in eixo or "fatos de opiniões" in eixo or "persuasivos" in eixo:
        return "3. Inferência, Semântica e Senso Crítico"

    # 2. Análise de Gêneros e Estrutura Composicional (demais códigos 5L / 9L)
    if code.startswith(("5L", "9L")):
        return "2. Gêneros e Estrutura Composicional"

    return "Outros Indicadores"


# ==============================================================================
# FUNÇÕES DE CONSULTA E CLASSIFICAÇÃO PEDAGÓGICA
# ==============================================================================

def get_skills_catalog_df() -> pd.DataFrame:
    """
    Constrói e retorna um DataFrame estruturado contendo todas as habilidades
    do catálogo oficial (1º ao 8º Simulado SAEB/2026), blocos, questões e gabaritos.
    """
    rows = []
    for item in SAEB_LP_SKILLS:
        b1_list = item.get("bloco_1", [])
        b2_list = item.get("bloco_2", [])
        b3_list = item.get("bloco_3", [])
        b4_list = item.get("bloco_4", [])

        q_b1 = ", ".join(f"Q{q['questao']} ({q['gabarito']})" for q in b1_list) or "—"
        q_b2 = ", ".join(f"Q{q['questao']} ({q['gabarito']})" for q in b2_list) or "—"
        q_b3 = ", ".join(f"Q{q['questao']} ({q['gabarito']})" for q in b3_list) or "—"
        q_b4 = ", ".join(f"Q{q['questao']} ({q['gabarito']})" for q in b4_list) or "—"

        blocos = []
        if b1_list:
            blocos.append("Bloco 1")
        if b2_list:
            blocos.append("Bloco 2")
        if b3_list:
            blocos.append("Bloco 3")
        if b4_list:
            blocos.append("Bloco 4")

        rows.append({
            "Simulado": item["simulado"],
            "Código SAEB": item["codigo_saeb"],
            "Código BNCC": item.get("codigo_bncc", "—"),
            "Macro-Eixo": get_macro_eixo(item["codigo_saeb"], item["eixo_saeb"]),
            "Bloco": " e ".join(blocos),
            "Questões Bloco 1 (Gab.)": q_b1,
            "Questões Bloco 2 (Gab.)": q_b2,
            "Questões Bloco 3 (Gab.)": q_b3,
            "Questões Bloco 4 (Gab.)": q_b4,
            "Habilidade SAEB": item["eixo_saeb"],
            "Descrição BNCC": item["descricao_bncc"],
        })
    return pd.DataFrame(rows)


def match_column_to_skill(
    col_name: str,
    preferred_simulado: str | int | None = None,
    preferred_simulado_num: int | str | None = None,
    **kwargs,
) -> dict | None:
    """
    Verifica se o nome de uma coluna do arquivo CSV corresponde a:
      1. Um código SAEB (ex.: '9L2.1.G', '5L1.2', '9AL2.4.F')
      2. Um código BNCC (ex.: 'EF69LP14', 'EF09LP39')
      3. Simulado + Bloco + Questão (ex.: 'S8_B1_Q5', 'S5_B3_Q27')
      4. Bloco + Questão (ex.: 'B1_Q12', 'BLOCO4_Q45') usando o simulado preferencial
    """
    clean = _normalize_saeb_code(col_name)

    raw_pref = (
        preferred_simulado
        if preferred_simulado is not None
        else preferred_simulado_num
    )

    norm_pref = None
    if raw_pref is not None:
        pref_str = str(raw_pref).strip()
        if pref_str.isdigit():
            norm_pref = f"{pref_str}º Simulado SAEB/2026"
        else:
            norm_pref = pref_str

    # 1. Busca direta por código SAEB ou BNCC (priorizando o simulado preferencial)
    ordered_skills = SAEB_LP_SKILLS
    if norm_pref:
        ordered_skills = (
            [s for s in SAEB_LP_SKILLS if s["simulado"] == norm_pref]
            + [s for s in SAEB_LP_SKILLS if s["simulado"] != norm_pref]
        )

    for item in ordered_skills:
        saeb = item["codigo_saeb"].upper()
        bncc = item.get("codigo_bncc", "—").upper()
        if saeb in clean or (bncc != "—" and bncc in clean):
            return item

    # 2. Detecta se o nome da coluna especifica o simulado (S1..S8 ou SIM1..SIM8)
    detected_simulado = norm_pref
    match_sim = re.search(r"(?:S|SIM|SIMULADO)[\s_-]*([1-8])\b", clean)
    if match_sim:
        detected_simulado = f"{match_sim.group(1)}º Simulado SAEB/2026"

    # 3. Busca por padrão de Bloco (1 a 4) e Questão (1 a 52)
    match_bq = re.search(
        r"(?:B|BLOCO)[\s_-]*([1-4])[\s_-]*(?:Q|QUESTAO|QUESTÃO)?[\s_-]*(\d{1,2})\b",
        clean,
    )
    if match_bq:
        bloco = int(match_bq.group(1))
        questao = int(match_bq.group(2))
        chave_bloco = f"bloco_{bloco}"

        candidates = (
            [s for s in SAEB_LP_SKILLS if s["simulado"] == detected_simulado]
            if detected_simulado
            else list(reversed(SAEB_LP_SKILLS))
        )

        for item in candidates:
            for q in item.get(chave_bloco, []):
                if q["questao"] == questao:
                    return item

    return None

def classify_proficiency(score_pct: float) -> str:
    """
    Classifica o percentual médio de aproveitamento em faixas pedagógicas:
      - >= 70%: Adequado
      - 50% a 69.9%: Intermediário
      - < 50%: Crítico / Recomposição
    """
    if pd.isna(score_pct):
        return "Sem dados"
    if score_pct >= 70:
        return "Adequado (≥ 70%)"
    if score_pct >= 50:
        return "Intermediário (50% - 69%)"
    return "Crítico / Recomposição (< 50%)"


def compute_skill_summary_df(
    df: pd.DataFrame,
    simulado_num: int | None = None,
) -> pd.DataFrame:
    """
    Calcula o aproveitamento percentual, Macro-Eixo e nível pedagógico de todas
    as colunas numéricas de um DataFrame de simulado.
    """
    numeric_columns = [
        c for c in df.select_dtypes(include="number").columns
        if c not in {"Ordem_Simulado", "Ano_Letivo"}
    ]
    preferred_sim = f"{simulado_num}º Simulado SAEB/2026" if simulado_num else None
    rows = []

    for col in numeric_columns:
        matched = match_column_to_skill(col, preferred_simulado=preferred_sim)
        mean_val = float(df[col].mean())

        max_val = float(df[col].max()) if df[col].notna().any() else 100.0
        if max_val <= 1.0:
            pct_val = round(mean_val * 100, 2)
        elif max_val <= 10.0:
            pct_val = round(mean_val * 10, 2)
        else:
            pct_val = round(mean_val, 2)

        codigo_saeb = matched["codigo_saeb"] if matched else "Não mapeado"
        eixo_saeb = matched["eixo_saeb"] if matched else "—"

        rows.append({
            "Coluna no Arquivo": col,
            "Código SAEB": codigo_saeb,
            "Código BNCC": matched.get("codigo_bncc", "—") if matched else "—",
            "Macro-Eixo": get_macro_eixo(codigo_saeb, eixo_saeb),
            "Descrição da Habilidade": (
                matched["descricao_bncc"]
                if matched
                else "Coluna numérica sem vínculo automático com código SAEB/BNCC."
            ),
            "Eixo SAEB": eixo_saeb,
            "Média Bruta": round(mean_val, 2),
            "Aproveitamento (%)": pct_val,
            "Mediana": round(float(df[col].median()), 2),
            "Desvio Padrão": round(float(df[col].std()), 2) if len(df) > 1 else 0.0,
            "Registros Válidos": int(df[col].count()),
            "Nível Pedagógico": classify_proficiency(pct_val),
        })

    return pd.DataFrame(rows)


def translate_metrics_dict(metrics: dict) -> dict:
    """
    Traduz recursivamente as chaves estatísticas de inglês para português
    antes da exportação em JSON.
    """
    translated_metrics = {}
    for section, content in metrics.items():
        if isinstance(content, dict):
            translated_section = {}
            for key, value in content.items():
                if isinstance(value, dict):
                    translated_section[key] = {
                        METRIC_LABELS_PT.get(str(k).lower(), k): v
                        for k, v in value.items()
                    }
                else:
                    translated_section[METRIC_LABELS_PT.get(str(key).lower(), key)] = value
            translated_metrics[section] = translated_section
        else:
            translated_metrics[section] = content
    return translated_metrics