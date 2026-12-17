"""Gera os SVGs fixos do perfil: banner, títulos, cards e rodapé.

Uso: python profile/gen_assets.py
Para mudar algum texto, edite só o bloco CONTEÚDO abaixo e rode de novo.
"""
from pathlib import Path

from theme import (ACCENT, ACCENT2, AMBER, BG, BORDER, CYAN, GREEN, LIME, MINT, MONO, MUTED, PANEL, PANEL2,
                   SANS, SOFT, TEXT, chuva, esc, fade_in, panel, svg, tags, text, wrap)

OUT = Path(__file__).parent
USER = "leonardoaz98"

# ================================================================ CONTEÚDO
NOME = "Leonardo Azevedo"
LOCAL = "Rio de Janeiro, RJ"
SUBTITULO = "ANALISTA DE DADOS  /  PÓS AI SCIENTIST · FIAP"
RODAPE_BANNER = "SQL · PYTHON · BI · ENGENHARIA DE DADOS · ML · MÍDIA PAGA"
FRASES = [
    "transformando dado de campanha em decisão",
    "montando pipelines na AWS e no GCP",
    "treinando modelos com scikit-learn e SHAP",
    "respondendo perguntas com RAG e evidência",
]
CODIGO = [  # (chave, valor) do "leo.py" no banner
    ("local", '"Rio de Janeiro, RJ"'),
    ("estudo", '"Pós AI Scientist · FIAP"'),
    ("origem", '"Tráfego pago · Google e Meta Ads"'),
    ("stack", '["SQL", "Python", "BI", "ML"]'),
    ("buscando", '"Analista de Dados"'),
]

SOBRE = (
    "Vim do tráfego pago. Anos otimizando campanhas no Google e no Meta Ads me "
    "ensinaram a olhar o número antes da opinião. Hoje faço pós como AI Scientist "
    "na FIAP e junto marketing, engenharia de dados e machine learning."
)
LINHAS_SOBRE = [
    ("AGORA", "Pós AI Scientist na FIAP · Tech Challenges de dados e IA", ACCENT),
    ("ORIGEM", "Tráfego Pago · Analytics e Data-driven", LIME),
    ("CONSTRUINDO", "Agente de inteligência de mercado (CRISP-DM, macro → micro)", GREEN),
    ("APRENDENDO", "Power BI, SQL avançado, Databricks e Cibersegurança", MINT),
    ("FORMAÇÃO", "Publicidade e Propaganda · IBMR", CYAN),
]

TRAJETORIA = [  # (ícone: alvo | rede | megafone, rótulo, título, onde, descrição, cor)
    ("alvo", "ORIGEM", "Tráfego pago", "", "Google e Meta Ads, GTM, CAPI e auditoria de contas", LIME),
    ("rede", "FORMAÇÃO", "Pós AI Scientist", "", "Engenharia de dados, machine learning e IA generativa", ACCENT),
    ("megafone", "BASE", "Publicidade", "", "Comunicação, negócio e storytelling com dados", CYAN),
]

# bloco SQL logo abaixo da trajetória
VISAO_FRASE = "A pergunta certa, com o dado certo, traz a decisão correta."

PROJETOS = [  # (arquivo, repo, rótulo, nome, descrição, stack, cor, status) — em ordem de fase
    ("nps", "TechChallenge1", "FASE 1 · ANÁLISE PREDITIVA", "NPS Preditivo",
     "Dados de pedidos, logística e atendimento de um e-commerce para entender o que derruba o NPS e prever a nota antes da pesquisa.",
     ["Python", "CRISP-DM", "EDA"], CYAN, "PÚBLICO"),
    ("pipeline", "aws-tech-challenge2-fiap", "FASE 2 · ENGENHARIA DE DADOS", "Pipeline AWS + GCP",
     "Dados de alfabetização municipal em batch + streaming, arquitetura Medalhão e modelo Kimball. Feito na AWS e refeito no GCP.",
     ["S3", "Athena", "Glue", "BigQuery"], LIME, "PÚBLICO"),
    ("alfabetizacao", "tech-challenge-fase3", "FASE 3 · MACHINE LEARNING", "Risco de Alfabetização",
     "Modelo que antecipa quais municípios não vão bater a meta de alfabetização no ano seguinte, com SHAP e ranking de risco para 2025.",
     ["scikit-learn", "SHAP", "Jupyter"], ACCENT, "PÚBLICO"),
    ("rag", "tech-challenge-fase4", "FASE 4 · RAG", "Voz do Cliente",
     "RAG sobre as avaliações de clientes da Olist: busca híbrida, reranking, respostas com evidência citada e recusa quando não há suporte.",
     ["Python", "RAG", "LLM"], MINT, "PÚBLICO"),
]

CONSTRUINDO = [  # (arquivo, rótulo, nome, descrição, stack, cor, status)
    ("mercado", "AGENTE · INTELIGÊNCIA", "Pesquisa de Mercado",
     "Você informa o negócio e o CNPJ, o agente entrega a pesquisa em funil: global → Brasil → nicho, com dados do IBGE e de busca.",
     ["Python", "CRISP-DM", "APIs"], ACCENT, "EM CONSTRUÇÃO"),
    ("powerbi", "BI · DASHBOARD", "Dashboard em Power BI",
     "Refazer o dashboard Streamlit do Tech Challenge 2 em Power BI, a partir da mesma camada ouro.",
     ["Power BI", "DAX", "SQL"], LIME, "PLANEJADO"),
]

IDEIAS = [  # (nome, descrição, tags) — o quadro largo "ideias no forno"
    ("Investigar", "Ferramenta de OSINT no M5Stack Cardputer para estudar segurança de forma ética.", ["OSINT", "Cardputer"]),
    ("Arsenal de agentes", "Subagentes do Claude Code como arquivos .md, catalogados no Supabase e sincronizados pelo GitHub.", ["Claude Code", "Supabase"]),
    ("Dashboard no Databricks", "O mesmo dado da Fase 2 numa terceira ferramenta, para comparar com Streamlit e Power BI.", ["Databricks", "SQL"]),
]

CONTATO = "Aberto a vagas de Analista de Dados e a freelas de dados."
# ================================================================ fim do conteúdo


def save(name, content):
    (OUT / name).write_text(content, encoding="utf-8")


def header():
    W, H = 1200, 360
    slot = 3.6
    total = slot * len(FRASES)
    clips, typed = [], []
    for i, frase in enumerate(FRASES):
        a, b = i * slot / total, (i * slot + 1.3) / total
        c, d = (i * slot + slot - .35) / total, (i + 1) * slot / total
        full = len(frase) * 11.4 + 4
        keys = sorted({0.0, a, b, c, d, 1.0})
        vals = [full if b <= k <= c else 0 for k in keys]
        clips.append(f'<clipPath id="ty{i}"><rect x="96" y="226" height="34" width="0">'
                     f'<animate attributeName="width" dur="{total}s" repeatCount="indefinite" '
                     f'keyTimes="{";".join(f"{k:.4f}" for k in keys)}" values="{";".join(f"{v:.0f}" for v in vals)}"/>'
                     f'</rect></clipPath>')
        typed.append(f'<g clip-path="url(#ty{i})">{text(96, 250, frase, 19, TEXT, MONO)}</g>')

    linhas = [f'<tspan fill="{MUTED}">leo</tspan><tspan fill="{LIME}"> = </tspan><tspan fill="{MUTED}">{{</tspan>']
    for k, v in CODIGO:
        linhas.append(f'<tspan fill="{CYAN}">  "{esc(k)}"</tspan><tspan fill="{MUTED}">: </tspan>'
                      f'<tspan fill="{GREEN}">{esc(v)}</tspan><tspan fill="{MUTED}">,</tspan>')
    linhas.append(f'<tspan fill="{MUTED}">}}</tspan>')
    code = []
    for i, spans in enumerate(linhas):
        y = 132 + i * 24
        code.append(f'<text x="722" y="{y}" font-family="{MONO}" font-size="12" fill="#3a4354" text-anchor="end">{i + 1}</text>'
                    f'<text x="740" y="{y}" font-family="{MONO}" font-size="13" opacity="0" xml:space="preserve">{spans}'
                    f'<animate attributeName="opacity" from="0" to="1" dur=".35s" begin="{.6 + i * .2:.2f}s" fill="freeze"/></text>')

    body = f"""
<defs>
  <pattern id="grid" width="28" height="28" patternUnits="userSpaceOnUse"><path d="M28 0H0V28" fill="none" stroke="{ACCENT}" stroke-opacity=".06"/></pattern>
  <radialGradient id="g1" cx=".15" cy=".15" r=".6"><stop offset="0" stop-color="{ACCENT2}" stop-opacity=".35"/><stop offset="1" stop-color="{ACCENT2}" stop-opacity="0"/></radialGradient>
  <radialGradient id="g2" cx=".88" cy=".95" r=".5"><stop offset="0" stop-color="{LIME}" stop-opacity=".10"/><stop offset="1" stop-color="{LIME}" stop-opacity="0"/></radialGradient>
  <pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="1.2" fill="#000" fill-opacity=".35"/></pattern>
  <filter id="glow" x="-10%" y="-30%" width="120%" height="160%"><feGaussianBlur stdDeviation="6" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  <clipPath id="box"><rect width="{W}" height="{H}" rx="14"/></clipPath>
  <linearGradient id="nome" x1="0" x2="1"><stop offset="0" stop-color="#ffffff"/><stop offset=".55" stop-color="{ACCENT}"/><stop offset="1" stop-color="{LIME}"/></linearGradient>
  <clipPath id="rv"><rect width="0" height="{H}"><animate attributeName="width" from="0" to="680" dur="1.3s" begin=".15s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines=".2 .7 .2 1"/></rect></clipPath>
  <style>@keyframes bl{{50%{{opacity:0}}}} .cur{{animation:bl 1s steps(1) infinite}}</style>
  {''.join(clips)}
</defs>
<rect width="{W}" height="{H}" rx="14" fill="{BG}"/>
<rect width="{W}" height="{H}" rx="14" fill="url(#grid)"/>
<rect width="{W}" height="{H}" rx="14" fill="url(#g1)"/>
<rect width="{W}" height="{H}" rx="14" fill="url(#g2)"/>
{chuva(0, 0, W, H, 14, passo=34, size=13, op=(.05, .14), seed=7)}
<rect width="{W}" height="{H}" rx="14" fill="url(#scan)"/>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="14" fill="none" stroke="{BORDER}"/>

<circle cx="66" cy="52" r="4.5" fill="{GREEN}"><animate attributeName="opacity" values="1;.25;1" dur="1.8s" repeatCount="indefinite"/></circle>
{text(80, 57, f"~/{USER}  ·  online  ·  {LOCAL}", 12.5, MUTED, MONO, 400, "start", 'letter-spacing="1.5"')}
<g clip-path="url(#rv)">{text(58, 144, NOME, 58, "url(#nome)", MONO, 800, "start", 'letter-spacing="-2" filter="url(#glow)"')}</g>
<rect x="62" y="168" width="0" height="4" rx="2" fill="{ACCENT}"><animate attributeName="width" from="0" to="120" dur=".9s" begin=".9s" fill="freeze"/></rect>
<rect x="188" y="168" width="0" height="4" rx="2" fill="{LIME}"><animate attributeName="width" from="0" to="36" dur=".6s" begin="1.3s" fill="freeze"/></rect>
{text(62, 204, SUBTITULO, 14, ACCENT, MONO, 600, "start", 'letter-spacing="2.2"')}
{text(64, 250, "›", 22, GREEN, MONO, 700)}
{''.join(typed)}
{text(64, 300, RODAPE_BANNER, 11.5, MUTED, MONO, 400, "start", 'letter-spacing="2.2"')}

<rect x="690" y="70" width="456" height="236" rx="12" fill="{PANEL}" stroke="{BORDER}"/>
<path d="M690 82a12 12 0 0 1 12-12h432a12 12 0 0 1 12 12v18h-456z" fill="{PANEL2}"/>
<circle cx="710" cy="86" r="5.5" fill="#ff5f57"/><circle cx="728" cy="86" r="5.5" fill="#febc2e"/><circle cx="746" cy="86" r="5.5" fill="#28c840"/>
{text(918, 90, "leo.py", 12, MUTED, MONO, 400, "middle")}
{''.join(code)}
<rect x="752" y="{132 + (len(linhas) - 1) * 24 - 12}" width="9" height="16" fill="{ACCENT}" class="cur" opacity="0"><animate attributeName="opacity" from="0" to="1" dur=".1s" begin="2s" fill="freeze"/></rect>
"""
    save("header.svg", svg(W, H, body, f"{NOME}: {SUBTITULO}"))


def titulo(slug, num, cmd, tag_txt):
    W, H = 880, 50
    cx = 52 + (len(f"{USER}:~$ ") + len(cmd)) * 9.05 + 4
    body = f"""{panel(W, H, rx=10)}
<rect y="12" width="4" height="26" rx="2" fill="{ACCENT}"/>
{text(22, 31, num, 13, ACCENT, MONO, 700)}
<text x="52" y="31" font-family="{MONO}" font-size="15"><tspan fill="{GREEN}">{USER}</tspan><tspan fill="{MUTED}">:</tspan><tspan fill="{CYAN}">~</tspan><tspan fill="{MUTED}">$ </tspan><tspan fill="{TEXT}" font-weight="700">{esc(cmd)}</tspan></text>
<rect x="{cx:.0f}" y="18" width="9" height="17" fill="{ACCENT}"><animate attributeName="opacity" values="1;1;0;0" keyTimes="0;.5;.5;1" dur="1.1s" repeatCount="indefinite"/></rect>
{text(W - 22, 30, tag_txt, 11, MUTED, MONO, 400, "end", 'letter-spacing="2"')}"""
    save(f"title-{slug}.svg", svg(W, H, body, f"{num} / {tag_txt}"))


def sobre():
    W = 880
    para = wrap(SOBRE, 80)
    top = 52 + len(para) * 28
    H = top + 44 + len(LINHAS_SOBRE) * 32
    out = [panel(W, H), f"""<defs><clipPath id="c"><rect width="{W}" height="{H}" rx="12"/></clipPath>
<linearGradient id="sc" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{ACCENT}" stop-opacity="0"/><stop offset="1" stop-color="{ACCENT}" stop-opacity=".07"/></linearGradient></defs>
<g clip-path="url(#c)"><rect y="-70" width="{W}" height="70" fill="url(#sc)"><animateTransform attributeName="transform" type="translate" values="0 0;0 {H + 70}" dur="7s" repeatCount="indefinite"/></rect></g>"""]
    out += [text(40, 52 + i * 28, ln, 18) for i, ln in enumerate(para)]
    out.append(f'<line x1="40" y1="{top - 8}" x2="{W - 40}" y2="{top - 8}" stroke="{BORDER}"/>'
               f'<rect x="40" y="{top - 10}" width="0" height="4" rx="2" fill="{ACCENT}"><animate attributeName="width" from="0" to="56" dur="1s" begin=".3s" fill="freeze"/></rect>')
    for i, (k, v, c) in enumerate(LINHAS_SOBRE):
        y = top + 32 + i * 32
        out.append(fade_in(.4 + i * .15,
                           f'<rect x="42" y="{y - 10}" width="8" height="8" fill="{c}" transform="rotate(45 46 {y - 6})"/>'
                           + text(64, y - 1, k, 12, c, MONO, 700, "start", 'letter-spacing="2"')
                           + text(200, y, v, 16)))
    save("about-card.svg", svg(W, H, "\n".join(out), f"Sobre: {SOBRE}"))


def icone(nome, cx, cy, c):
    """Ícones desenhados à mão (traço), centrados em (cx, cy)."""
    st = f'fill="none" stroke="{c}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"'
    if nome == "alvo":  # tráfego pago: mira no público
        g = (f'<circle r="13" {st}/><circle r="7" {st}/><circle r="2.4" fill="{c}"/>'
             f'<path d="M0 -19V-15M0 15V19M-19 0H-15M15 0H19" {st}/>'
             f'<circle r="13" fill="none" stroke="{c}" stroke-opacity=".5"><animate attributeName="r" values="13;20;13" dur="2.4s" repeatCount="indefinite"/>'
             f'<animate attributeName="stroke-opacity" values=".5;0;.5" dur="2.4s" repeatCount="indefinite"/></circle>')
    elif nome == "rede":  # IA: rede neural
        a = [(-12, -8), (-12, 8)]
        b = [(0, -12), (0, 0), (0, 12)]
        d = [(12, -6), (12, 6)]
        linhas = "".join(f'M{x1} {y1}L{x2} {y2}' for l1, l2 in [(a, b), (b, d)] for x1, y1 in l1 for x2, y2 in l2)
        nos = "".join(f'<circle cx="{x}" cy="{y}" r="3.2" fill="{PANEL}" stroke="{c}" stroke-width="2"/>' for x, y in a + b + d)
        g = (f'<path d="{linhas}" stroke="{c}" stroke-opacity=".55" stroke-width="1.3"/>{nos}'
             f'<circle cx="0" cy="0" r="3.2" fill="{c}"><animate attributeName="opacity" values="1;.2;1" dur="1.6s" repeatCount="indefinite"/></circle>')
    else:  # publicidade: megafone
        g = (f'<path d="M-13 -5H-5L7 -12V12L-5 5H-13Z" {st}/><path d="M-9 5L-7 12H-3L-4.5 5" {st}/>'
             f'<path d="M11 -5Q14 0 11 5" {st}><animate attributeName="stroke-opacity" values="1;.2;1" dur="1.4s" repeatCount="indefinite"/></path>'
             f'<path d="M14.5 -9Q20 0 14.5 9" {st}><animate attributeName="stroke-opacity" values=".2;1;.2" dur="1.4s" repeatCount="indefinite"/></path>')
    return f'<g transform="translate({cx} {cy})">{g}</g>'


def trajetoria():
    tem_onde = any(t[3] for t in TRAJETORIA)
    W, H, cw, gap = 880, 190 if tem_onde else 164, 280, 20
    y_desc = 152 if tem_onde else 126
    out = []
    for i, (selo, rot, tit, onde, desc, c) in enumerate(TRAJETORIA):
        x = i * (cw + gap)
        card = f"""{panel(cw, H, x)}<rect x="{x}" width="{cw}" height="4" rx="2" fill="{c}"/>
<circle cx="{x + 52}" cy="62" r="30" fill="{c}" fill-opacity=".12" stroke="{c}" stroke-opacity=".6" stroke-width="2"/>
<circle cx="{x + 52}" cy="62" r="36" fill="none" stroke="{c}" stroke-opacity=".25" stroke-dasharray="3 5"><animateTransform attributeName="transform" type="rotate" from="0 {x + 52} 62" to="360 {x + 52} 62" dur="14s" repeatCount="indefinite"/></circle>
{icone(selo, x + 52, 62, c)}
{text(x + 100, 54, rot, 11, c, MONO, 700, "start", 'letter-spacing="2.5"')}
{text(x + 100, 78, tit, 17, TEXT, SANS, 700)}
{text(x + 24, 124, onde, 12.5, MUTED, MONO) if onde else ""}
{''.join(text(x + 24, y_desc + j * 19, ln, 13.5) for j, ln in enumerate(wrap(desc, 34)))}"""
        out.append(fade_in(.2 + i * .2, card, rise=12))
    save("trajetoria.svg", svg(W, H, "\n".join(out), "Trajetória: " + "; ".join(f"{t[2]} ({t[3]})" for t in TRAJETORIA)))


def visao():
    W, H = 880, 206
    kw = lambda t: f'<tspan fill="{ACCENT}" font-weight="700">{t}</tspan>'
    fn = lambda t: f'<tspan fill="{LIME}">{t}</tspan>'
    op = lambda t: f'<tspan fill="{MUTED}">{esc(t)}</tspan>'
    idt = lambda t: f'<tspan fill="{TEXT}">{t}</tspan>'
    q = [kw("SELECT ") + fn("SUM") + op("(") + idt("ads") + op(" + ") + idt("analytics") + op(" + ") + idt("dados")
         + op(") ") + kw("AS ") + idt("visao"),
         kw("FROM ") + idt("trajetoria") + op(";")]
    largura = len(VISAO_FRASE) * 8.4 + 10
    out = [panel(W, H),
           f'<path d="M0 12a12 12 0 0 1 12-12h{W - 24}a12 12 0 0 1 12 12v18H0z" fill="{PANEL2}"/>',
           f'<circle cx="20" cy="15" r="5" fill="#ff5f57"/><circle cx="37" cy="15" r="5" fill="#febc2e"/><circle cx="54" cy="15" r="5" fill="#28c840"/>',
           text(W / 2, 19, "trajetoria.sql", 11.5, MUTED, MONO, 400, "middle"),
           f'<defs><clipPath id="ty"><rect x="40" y="132" height="28" width="0"><animate attributeName="width" from="0" '
           f'to="{largura:.0f}" dur="2.2s" begin="1.4s" fill="freeze"/></rect></clipPath></defs>']
    for i, linha in enumerate(q):
        y = 62 + i * 24
        out.append(fade_in(.3 + i * .35, text(28, y, str(i + 1), 12, "#2b4434", MONO, 400, "end")
                           + f'<text x="40" y="{y}" font-family="{MONO}" font-size="14" xml:space="preserve">{linha}</text>'))
    out.append(fade_in(1.1, f'<line x1="24" y1="100" x2="{W - 24}" y2="100" stroke="{BORDER}" stroke-dasharray="3 4"/>'
                       + text(40, 124, "visao", 12, MUTED, MONO, 700, "start", 'letter-spacing="1.5"')
                       + text(24, 151, "→", 14, ACCENT, MONO, 700)))
    out.append(f'<g clip-path="url(#ty)">{text(40, 151, VISAO_FRASE, 14, ACCENT, MONO, 600)}</g>')
    out.append(fade_in(3.7, text(40, 182, "(1 linha)  ·  ads + analytics + dados = decisão", 11.5, MUTED, MONO)))
    save("visao-sql.svg", svg(W, H, "\n".join(out), f"SELECT SUM(ads + analytics + dados) AS visao: {VISAO_FRASE}"))


def card(slug, rot, nome, desc, stack, cor, status):
    W, H = 430, 230
    st = {"PÚBLICO": GREEN, "EM CONSTRUÇÃO": AMBER, "PLANEJADO": MUTED}.get(status, MUTED)
    stw = len(status) * 7.2 + 26
    out = [f"""<defs><linearGradient id="t" x1="0" x2="1"><stop offset="0" stop-color="{cor}" stop-opacity="0"/><stop offset=".5" stop-color="{cor}"/><stop offset="1" stop-color="{cor}" stop-opacity="0"/></linearGradient>
<clipPath id="c"><rect width="{W}" height="{H}" rx="12"/></clipPath>
<radialGradient id="gl" cx="1" cy="0" r=".9"><stop offset="0" stop-color="{cor}" stop-opacity=".16"/><stop offset="1" stop-color="{cor}" stop-opacity="0"/></radialGradient></defs>
{panel(W, H)}<rect width="{W}" height="{H}" rx="12" fill="url(#gl)"/>
<g clip-path="url(#c)"><rect x="-160" width="160" height="3" fill="url(#t)"><animate attributeName="x" values="-160;{W};{W}" keyTimes="0;.6;1" dur="4s" repeatCount="indefinite"/></rect></g>
{text(24, 36, rot, 11, cor, MONO, 700, "start", 'letter-spacing="2"')}
{text(24, 70, nome, 22, TEXT, MONO, 800, "start", 'letter-spacing="-.5"')}
<rect x="{W - 24 - stw}" y="20" width="{stw}" height="22" rx="11" fill="{st}" fill-opacity=".12" stroke="{st}" stroke-opacity=".5"/>
<circle cx="{W - 24 - stw + 12}" cy="31" r="3.5" fill="{st}"><animate attributeName="opacity" values="1;.3;1" dur="1.6s" repeatCount="indefinite"/></circle>
{text(W - 24 - stw / 2 + 6, 35, status, 10.5, st, MONO, 700, "middle", 'letter-spacing="1"')}"""]
    out += [text(24, 102 + i * 21, ln, 13, SOFT, MONO) for i, ln in enumerate(wrap(desc, 46)[:4])]
    out.append(tags(24, H - 42, stack, cor))
    save(f"project-{slug}.svg", svg(W, H, "\n".join(out), f"{nome}: {desc}"))


def rodape():
    W, H = 1200, 150
    w1 = ["M0 70 C200 30 400 110 600 70 S1000 30 1200 70 V150 H0Z", "M0 80 C200 110 400 30 600 80 S1000 110 1200 60 V150 H0Z"]
    w2 = ["M0 100 C250 80 450 130 650 100 S1000 80 1200 105 V150 H0Z", "M0 105 C250 125 450 85 650 108 S1000 125 1200 95 V150 H0Z"]
    body = f"""<defs><linearGradient id="w" x1="0" x2="1"><stop offset="0" stop-color="{ACCENT2}"/><stop offset="1" stop-color="{LIME}"/></linearGradient></defs>
<path fill="url(#w)" fill-opacity=".18" d="{w1[0]}"><animate attributeName="d" dur="9s" repeatCount="indefinite" values="{w1[0]};{w1[1]};{w1[0]}"/></path>
<path fill="url(#w)" fill-opacity=".35" d="{w2[0]}"><animate attributeName="d" dur="7s" repeatCount="indefinite" values="{w2[0]};{w2[1]};{w2[0]}"/></path>
<text x="600" y="34" text-anchor="middle" font-family="{MONO}" font-size="14"><tspan fill="{GREEN}">✓</tspan><tspan fill="{MUTED}">  scan concluído · 0 vulnerabilidades · 3 monsters consumidos · </tspan><tspan fill="{TEXT}">Que a Força Esteja com Você</tspan><tspan fill="{ACCENT}"> ▌</tspan></text>"""
    save("footer.svg", svg(W, H, body, "Que a Força Esteja com Você"))


def ideias():
    W, H = 880, 236
    colw = (W - 48) / 3
    out = [panel(W, H),
           f'<rect width="{W}" height="3" rx="2" fill="{ACCENT}" fill-opacity=".7"/>',
           text(24, 36, "IDEIAS NO FORNO · 3 EXPERIMENTOS", 11, ACCENT, MONO, 700, "start", 'letter-spacing="2"')]
    stw = len("EM CONSTRUÇÃO") * 7.2 + 26
    out.append(f'<rect x="{W - 24 - stw}" y="20" width="{stw}" height="22" rx="11" fill="{AMBER}" fill-opacity=".12" stroke="{AMBER}" stroke-opacity=".5"/>'
               f'<circle cx="{W - 24 - stw + 12}" cy="31" r="3.5" fill="{AMBER}"><animate attributeName="opacity" values="1;.3;1" dur="1.6s" repeatCount="indefinite"/></circle>'
               + text(W - 24 - stw / 2 + 6, 35, "EM CONSTRUÇÃO", 10.5, AMBER, MONO, 700, "middle", 'letter-spacing="1"'))
    for i, (nome, desc, tg) in enumerate(IDEIAS):
        x = 24 + i * colw
        if i:
            out.append(f'<line x1="{x - 12:.0f}" y1="62" x2="{x - 12:.0f}" y2="{H - 22}" stroke="{BORDER}" stroke-dasharray="3 4"/>')
        bloco = (text(x, 82, f"0{i + 1}", 13, ACCENT, MONO, 700)
                 + text(x + 30, 82, nome, 17, TEXT, SANS, 800)
                 + "".join(text(x, 112 + j * 20, ln, 13.5, SOFT) for j, ln in enumerate(wrap(desc, 36)[:4]))
                 + tags(x, H - 46, tg, ACCENT, 6, 10.5))
        out.append(fade_in(.2 + i * .2, bloco, rise=8))
    save("project-ideias.svg", svg(W, H, "\n".join(out), "Ideias no forno: " + "; ".join(f"{n}: {d}" for n, d, _ in IDEIAS)))


TITULOS = [
    ("about", "01", "whoami", "SOBRE"),
    ("path", "02", "cat trajetoria.log", "TRAJETÓRIA"),
    ("projects", "03", "ls projetos/ --destaque", "PROJETOS"),
    ("building", "04", "git checkout em-construcao", "EM CONSTRUÇÃO"),
    ("stack", "05", "SELECT * FROM stack;", "TECNOLOGIAS"),
    ("stats", "06", "git log --stat --all", "ATIVIDADE"),
    ("contact", "07", "./contato.sh", "CONTATO"),
]

if __name__ == "__main__":
    header()
    for t in TITULOS:
        titulo(*t)
    sobre()
    trajetoria()
    visao()
    for slug, _repo, *rest in PROJETOS:
        card(slug, *rest)
    for c in CONSTRUINDO:
        card(*c)
    ideias()
    rodape()
    print("ok")
