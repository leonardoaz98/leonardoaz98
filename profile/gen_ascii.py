"""Versão ASCII do perfil: cada seção é uma janela de terminal desenhada em SVG.

Uso: python profile/gen_ascii.py            (seções fixas)
     python profile/gen_ascii.py --stats    (seção 06; o GitHub Actions roda isso todo dia com GH_TOKEN)

Precisa de: pip install pyfiglet
"""
import json
import sys
from pathlib import Path

import pyfiglet

from theme import (ACCENT, ACCENT2, AMBER, BORDER, CYAN, GREEN, LIME, MINT, MONO, MUTED, PANEL2, SOFT, TEXT,
                   chuva, esc, panel, svg, text)

OUT = Path(__file__).parent
USER = "leonardoaz98"
LINE = "#2f6b45"      # cor das bordas desenhadas com caracteres
DIM = "#1f3b29"       # parte vazia das barras
FS, LH, CW = 13, 19, 7.8


# ---------------------------------------------------------------- texto colorido
def S(t, c=TEXT, b=False):
    return (t, c, b)


def vlen(segs):
    return sum(len(t) for t, _, _ in segs)


def pad(segs, w):
    return segs + [S(" " * (w - vlen(segs)))] if vlen(segs) < w else segs


def linha(x, y, segs, size=FS, extra="", fill=None):
    """Cada trecho vai numa coluna fixa (x + col * largura) com textLength,
    para as bordas ficarem alinhadas mesmo se a fonte do visitante for outra."""
    if "text-anchor" in extra:
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c, b in segs if t)
        return f'<text x="{x}" y="{y}" font-family="{MONO}" font-size="{size}" xml:space="preserve" {extra}>{spans}</text>'
    import re
    cw = size * .6
    col, spans = 0, []
    for t, c, b in segs:
        if c.startswith("cell:"):
            for k, ch in enumerate(t):
                if ch != " ":
                    spans.append(f'<tspan x="{x + (col + k) * cw + cw * .08:.1f}" textLength="{cw * .84:.1f}" '
                                 f'lengthAdjust="spacingAndGlyphs" fill="{c[5:]}">{esc(ch)}</tspan>')
            col += len(t)
            continue
        for m in re.finditer(r"\S+(?: +\S+)*", t):
            ini = col + m.start()
            run = m.group(0)
            w = " font-weight=\"700\"" if b else ""
            spans.append(f'<tspan x="{x + ini * cw:.1f}" textLength="{len(run) * cw:.1f}" lengthAdjust="spacingAndGlyphs" '
                         f'fill="{fill or c}"{w}>{esc(run)}</tspan>')
        col += len(t)
    return f'<text y="{y}" font-family="{MONO}" font-size="{size}" xml:space="preserve" {extra}>{"".join(spans)}</text>'


def wrap(s, n):
    out, cur = [], ""
    for w in s.split():
        if cur and len(cur) + len(w) + 1 > n:
            out.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}".strip()
    return out + [cur]


def caixa(titulo, linhas, w, direita=None, cor=ACCENT):
    """Caixa com bordas ┌─┐ e título embutido na borda de cima."""
    topo = [S("┌─ ", LINE), S(titulo, cor, True), S(" ", LINE)]
    if direita:
        resto = w - vlen(topo) - len(direita) - 4
        topo += [S("─" * resto, LINE), S(" " + direita + " ", MUTED), S("─┐", LINE)]
    else:
        topo += [S("─" * (w - vlen(topo) - 1) + "┐", LINE)]
    corpo = [[S("│ ", LINE)] + pad(l, w - 4) + [S(" │", LINE)] for l in linhas]
    return [topo] + corpo + [[S("└" + "─" * (w - 2) + "┘", LINE)]]


def lado_a_lado(*blocos, sep=" "):
    h = max(len(b) for b in blocos)
    larg = [vlen(b[0]) for b in blocos]
    out = []
    for i in range(h):
        row = []
        for j, b in enumerate(blocos):
            if j:
                row.append(S(sep if isinstance(sep, str) else sep[i]))
            row += b[i] if i < len(b) else [S(" " * larg[j])]
        out.append(row)
    return out


def prompt(cmd):
    return [S(USER, GREEN), S(":", MUTED), S("~", CYAN), S("$ ", MUTED), S(cmd, TEXT, True)]


def psql(segs):
    return [S("leonardo", ACCENT, True), S("=> ", MUTED)] + segs


def sql(q):
    """Realce simples de SQL."""
    kws = {"SELECT", "FROM", "ORDER", "BY", "AS", "WHERE", "SUM"}
    out = []
    for tok in q.replace("(", " ( ").replace(")", " ) ").replace(",", " , ").replace(";", " ; ").split():
        if tok in kws:
            out.append(S(tok, LIME if tok == "SUM" else ACCENT, True))
        elif tok in "(),;":
            out.append(S(tok, MUTED))
        else:
            out.append(S(tok))
        out.append(S(" "))
    # junta espaços feios antes de pontuação
    txt = []
    for t, c, b in out:
        if t in "(),;" and txt and txt[-1][0] == " " and not (t == "(" and len(txt) > 1 and txt[-2][0] not in kws):
            txt.pop()
        if txt and txt[-1][0] == "(" and t == " ":
            continue
        txt.append((t, c, b))
    return txt


# ---------------------------------------------------------------- janela de terminal
def janela(nome, titulo, cmd, linhas, W=880, alt="", size=FS, lh=LH):
    top, padv = 30, 18
    n = len(linhas) + (1 if cmd else 0)
    H = top + padv + n * lh + padv - 2
    out = [panel(W, H),
           f'<path d="M0 12a12 12 0 0 1 12-12h{W - 24}a12 12 0 0 1 12 12v18H0z" fill="{PANEL2}"/>',
           '<circle cx="20" cy="15" r="5" fill="#ff5f57"/><circle cx="37" cy="15" r="5" fill="#febc2e"/><circle cx="54" cy="15" r="5" fill="#28c840"/>',
           f'<text x="{W / 2}" y="19" font-family="{MONO}" font-size="11.5" fill="{MUTED}" text-anchor="middle">{esc(titulo)}</text>']
    y = top + padv + size
    atraso = .2
    if cmd:
        dur = max(.5, vlen(cmd) * .035)
        out.append(f'<defs><clipPath id="cmd"><rect x="20" y="{y - size}" height="{lh + 4}" width="0"><animate attributeName="width" '
                   f'from="0" to="{vlen(cmd) * 9 + 30}" dur="{dur:.2f}s" begin=".2s" fill="freeze"/></rect></clipPath></defs>')
        out.append(f'<g clip-path="url(#cmd)">{linha(24, y, cmd, size)}</g>')
        y += lh
        atraso = .35 + dur
    passo = min(.07, 1.4 / max(1, len(linhas)))
    for i, segs in enumerate(linhas):
        d = atraso + i * passo
        out.append(f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" dur=".25s" begin="{d:.2f}s" fill="freeze"/>'
                   f'{linha(24, y + i * lh, segs, size)}</g>')
    (OUT / nome).write_text(svg(W, H, "\n".join(out), alt or titulo), encoding="utf-8")


# ================================================================ CONTEÚDO
SOBRE = ("Vim do tráfego pago. Anos otimizando campanhas no Google e no Meta Ads me ensinaram a olhar o "
         "número antes da opinião. Hoje faço pós como AI Scientist na FIAP e junto marketing, engenharia de "
         "dados e machine learning.")
STATUS = [("AGORA", "Pós AI Scientist · FIAP · Tech Challenges", ACCENT),
          ("ORIGEM", "Tráfego Pago · Analytics e Data-driven", LIME),
          ("CONSTRUINDO", "Agente de inteligência de mercado", GREEN),
          ("APRENDENDO", "Power BI, SQL, Databricks, Cibersegurança", MINT),
          ("FORMAÇÃO", "Publicidade e Propaganda · IBMR", CYAN)]
# (skill, tamanho da barra de 0 a 16) — AJUSTE os números se quiser
SKILLS = [("Mídia paga", 16), ("Analytics", 15), ("SQL", 12), ("Python", 12), ("Eng. de dados", 10),
          ("ML / IA", 10), ("Power BI", 6), ("Cibersegurança", 6)]

TRAJ = [(["     |     ",
          " .---+---. ",
          "-|   @   |-",
          " '---+---' ",
          "     |     "], "ORIGEM", "Tráfego pago", "Google e Meta Ads, GTM, CAPI e auditoria de contas", LIME),
        ([" o       o ",
          r" |\     /| ",
          " | o---o | ",
          r" |/     \| ",
          " o       o "], "FORMAÇÃO", "Pós AI Scientist", "Engenharia de dados, machine learning e IA generativa", ACCENT),
        (["      /|   ",
          "  .--/ |  )",
          "  |  | | ))",
          r"  '--\ |  )",
          r"      \|   "], "BASE", "Publicidade", "Comunicação, negócio e storytelling com dados", CYAN)]
VISAO = "A pergunta certa, com o dado certo, traz a decisão correta."

PROJ = [("1", "NPS Preditivo", "prevê a nota do cliente antes da pesquisa", "Python · CRISP-DM", CYAN),
        ("2", "Pipeline AWS + GCP", "batch + streaming, Medalhão e Kimball", "S3 · Athena · BigQuery", LIME),
        ("3", "Risco Alfabetização", "ranking de municípios em risco p/ 2025", "scikit-learn · SHAP", ACCENT),
        ("4", "Voz do Cliente (RAG)", "responde sobre avaliações com evidência", "LLM · busca híbrida", MINT)]

BRANCHES = [("feat/pesquisa-de-mercado", "construindo", "negócio + CNPJ → pesquisa em funil, global → nicho"),
            ("feat/dashboard-power-bi", "planejado", "dashboard da Fase 2 em Power BI, mesma camada ouro"),
            ("ideia/investigar-osint", "no forno", "OSINT no Cardputer, segurança de forma ética"),
            ("ideia/arsenal-de-agentes", "no forno", "subagentes do Claude Code catalogados no Supabase"),
            ("ideia/dashboard-databricks", "no forno", "o mesmo dado da Fase 2 numa terceira ferramenta")]
COR_STATUS = {"construindo": AMBER, "planejado": MUTED, "no forno": ACCENT}

STACK = [("linguagens/", ["Python", "SQL"]),
         ("analise_e_bi/", ["Pandas", "Power BI", "Streamlit", "Google Planilhas", "Apps Script", "Estatística"]),
         ("engenharia_de_dados/", ["AWS S3", "Athena", "Glue", "BigQuery", "Medalhão", "Kimball", "ETL"]),
         ("ml_e_ia/", ["scikit-learn", "SHAP", "RAG", "Jupyter", "Claude Code"]),
         ("midia_paga/", ["Google Ads", "Meta Ads", "GTM", "Conversions API"]),
         ("ferramentas/", ["Git", "GitHub Actions", "Supabase", "Notion", "WSL"])]


# ================================================================ seções
def header():
    W, H = 1200, 410
    boot = ["Carregado: sql.service", "Carregado: python.service", "Carregado: analytics.service",
            "Montado:   /pos/fiap/ai-scientist"]
    frases = ["transformando dado de campanha em decisão", "montando pipelines na AWS e no GCP",
              "treinando modelos com scikit-learn e SHAP", "respondendo perguntas com RAG e evidência"]
    slot = 3.6
    total = slot * len(frases)
    clips, typed = [], []
    for i, f in enumerate(frases):
        a, b = i * slot / total, (i * slot + 1.3) / total
        c, d = (i * slot + slot - .35) / total, (i + 1) * slot / total
        keys = sorted({0.0, a, b, c, d, 1.0})
        vals = [len(f) * 11.4 + 4 if b <= k <= c else 0 for k in keys]
        clips.append(f'<clipPath id="ty{i}"><rect x="84" y="310" height="30" width="0"><animate attributeName="width" dur="{total}s" '
                     f'begin="2.4s" repeatCount="indefinite" keyTimes="{";".join(f"{k:.4f}" for k in keys)}" '
                     f'values="{";".join(f"{v:.0f}" for v in vals)}"/></rect></clipPath>')
        typed.append(f'<g clip-path="url(#ty{i})">{linha(84, 332, [S(f)], 19)}</g>')
    out = [f"""<defs>
<linearGradient id="nome" x1="0" x2="1"><stop offset="0" stop-color="#ffffff"/><stop offset=".55" stop-color="{ACCENT}"/><stop offset="1" stop-color="{LIME}"/></linearGradient>
<radialGradient id="g1" cx=".15" cy=".15" r=".6"><stop offset="0" stop-color="{ACCENT2}" stop-opacity=".35"/><stop offset="1" stop-color="{ACCENT2}" stop-opacity="0"/></radialGradient>
<pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="1.2" fill="#000" fill-opacity=".35"/></pattern>
<filter id="glow" x="-5%" y="-20%" width="110%" height="140%"><feGaussianBlur stdDeviation="5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<clipPath id="rv"><rect width="0" height="{H}"><animate attributeName="width" from="0" to="{W}" dur="1.2s" begin="1.1s" fill="freeze"/></rect></clipPath>
{''.join(clips)}
</defs>""", panel(W, H, rx=14, rain=False),
           f'<rect width="{W}" height="{H}" rx="14" fill="url(#g1)"/>',
           chuva(0, 0, W, H, 14, passo=34, size=13, op=(.05, .14), seed=7)]
    for i, b in enumerate(boot):
        seg = [S("[  ", MUTED), S("OK", GREEN, True), S("  ] ", MUTED), S(b, SOFT)]
        out.append(f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" dur=".15s" begin="{.15 + i * .22:.2f}s" fill="freeze"/>'
                   f'{linha(40, 40 + i * 17, seg, 12)}</g>')
    out.append(linha(W - 40, 40, [S(f"~/{USER} · online · Rio de Janeiro, RJ", MUTED)], 12, 'text-anchor="end"'))
    out.append(f'<g clip-path="url(#rv)">{text(40, 160, "Leonardo", 58, "url(#nome)", MONO, 800, "start", 'letter-spacing="-2" filter="url(#glow)"')}{text(40, 222, "Azevedo", 58, "url(#nome)", MONO, 800, "start", 'letter-spacing="-2" filter="url(#glow)"')}</g>')
    out.append(f'<rect x="44" y="240" width="0" height="4" rx="2" fill="{ACCENT}"><animate attributeName="width" from="0" to="120" dur=".9s" begin="1.8s" fill="freeze"/></rect>'
               f'<rect x="170" y="240" width="0" height="4" rx="2" fill="{LIME}"><animate attributeName="width" from="0" to="36" dur=".6s" begin="2.2s" fill="freeze"/></rect>')
    out.append(f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" dur=".4s" begin="2.1s" fill="freeze"/>'
               + linha(42, 280, [S("ANALISTA DE DADOS", ACCENT, True), S("  /  ", MUTED), S("PÓS AI SCIENTIST · FIAP", ACCENT, True)], 14,
                       'letter-spacing="2.2"')
               + "</g>")
    cod = [[S("leo", TEXT), S(" = ", LIME), S("{", MUTED)]]
    for k, v in [("local", '"Rio de Janeiro, RJ"'), ("estudo", '"Pós AI Scientist · FIAP"'),
                 ("origem", '"Tráfego pago · Google e Meta Ads"'), ("stack", '["SQL", "Python", "BI", "ML"]'),
                 ("buscando", '"Analista de Dados"')]:
        cod.append([S(f'  "{k}"', CYAN), S(": ", MUTED), S(v, GREEN), S(",", MUTED)])
    cod.append([S("}", MUTED)])
    out.append(f'<rect x="690" y="110" width="466" height="236" rx="12" fill="{PANEL2}" fill-opacity=".92" stroke="{BORDER}"/>'
               f'<path d="M690 122a12 12 0 0 1 12-12h442a12 12 0 0 1 12 12v18h-466z" fill="#0f2116"/>'
               '<circle cx="710" cy="126" r="5.5" fill="#ff5f57"/><circle cx="728" cy="126" r="5.5" fill="#febc2e"/><circle cx="746" cy="126" r="5.5" fill="#28c840"/>'
               + linha(923, 130, [S("leo.py", MUTED)], 12, 'text-anchor="middle"'))
    for i, l in enumerate(cod):
        y = 172 + i * 22
        out.append(linha(722, y, [S(str(i + 1), "#2f6b45")], 12, 'text-anchor="end"')
                   + f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" dur=".3s" begin="{1.3 + i * .18:.2f}s" fill="freeze"/>'
                   + linha(736, y, l, 12.5) + "</g>")
    out.append(f'<rect x="{736 + 1 * 7.5:.0f}" y="{172 + (len(cod) - 1) * 22 - 12}" width="8" height="15" fill="{ACCENT}">'
               '<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;.5;.5;1" dur="1.1s" repeatCount="indefinite"/></rect>')
    out.append(linha(56, 332, [S("❯", GREEN, True)], 20))
    out += typed
    out.append(linha(42, 378, [S("SQL · PYTHON · BI · ENGENHARIA DE DADOS · ML · MÍDIA PAGA", MUTED)], 11.5, 'letter-spacing="2.2"'))
    out.append(f'<rect width="{W}" height="{H}" rx="14" fill="url(#scan)"/>')
    (OUT / "ascii-header.svg").write_text(svg(W, H, "\n".join(out), "Leonardo Azevedo: Analista de Dados, pós AI Scientist na FIAP"),
                                          encoding="utf-8")


def sobre():
    W = 100
    a = caixa("whoami", [[S(l)] for l in wrap(SOBRE, W - 6)], W, direita="online · RJ")
    st = [[S(f"{k:<12}", c, True), S(v, SOFT)] for k, v, c in STATUS]
    sk = []
    for nome, n in SKILLS:
        sk.append([S(f"{nome:<15}", TEXT), S("█" * n, ACCENT), S("░" * (16 - n), DIM)])
    h = max(len(st), len(sk))
    st += [[]] * (h - len(st))
    b = caixa("status", st, 57)
    c = caixa("skills", sk, 42)
    linhas = a + lado_a_lado(b, c)
    janela("ascii-sobre.svg", "htop — leonardo", prompt("whoami --verbose"), linhas,
           alt=f"Sobre: {SOBRE} Skills: " + ", ".join(n for n, _ in SKILLS))


def trajetoria():
    blocos = []
    for icone, rot, tit, desc, cor in TRAJ:
        corpo = [[S(" " * 7), S(l, cor, True)] for l in icone]
        corpo += [[], [S(rot, cor, True)], [S(tit, TEXT, True)], []] + [[S(l, SOFT)] for l in wrap(desc, 26)]
        corpo += [[]] * (12 - len(corpo))
        blocos.append(caixa(rot.lower(), corpo, 30, cor=cor))
    altura = len(blocos[0])
    meio = 3
    mais = ["   " if i != meio else " + " for i in range(altura)]
    linhas = lado_a_lado(blocos[0], blocos[1], blocos[2], sep=mais)
    linhas[meio] = [s if s[0] != " + " else S(" + ", ACCENT, True) for s in linhas[meio]]
    janela("ascii-trajetoria.svg", "trajetoria.log", prompt("cat trajetoria.log"), linhas,
           alt="Trajetória: tráfego pago + pós AI Scientist + publicidade")


def visao():
    larg = len(VISAO) + 2
    linhas = [[S(" " * ((larg - 5) // 2) + "visao", MUTED, True)],
              [S("─" * larg, LINE)],
              [S(" " + VISAO, ACCENT, True)],
              [S("(1 linha)  ·  ads + analytics + dados = decisão", MUTED)]]
    janela("ascii-visao.svg", "trajetoria.sql", psql(sql("SELECT SUM(ads + analytics + dados) AS visao FROM trajetoria;")),
           linhas, alt="SELECT SUM(ads + analytics + dados) AS visao: " + VISAO)


def projetos():
    w = [4, 20, 41, 22]
    head = ["fase", "projeto", "o_que_faz", "stack"]
    sepc = lambda: S(" │ ", LINE)
    linhas = [[S(" ")] + sum(([S(h.ljust(w[i]), MUTED, True)] + ([sepc()] if i < 3 else []) for i, h in enumerate(head)), []),
              [S("─" + "─┼─".join("─" * x for x in w) + "─", LINE)]]
    for f, p, o, st, cor in PROJ:
        linhas.append([S(" "), S(f.rjust(w[0]), cor, True), sepc(), S(p.ljust(w[1]), TEXT, True), sepc(),
                       S(o.ljust(w[2]), SOFT), sepc(), S(st, cor)])
    linhas.append([S(f"({len(PROJ)} linhas)", MUTED)])
    janela("ascii-projetos.svg", "psql — pos_fiap", psql(sql("SELECT fase, projeto, o_que_faz, stack FROM pos_fiap ORDER BY fase;")),
           linhas, alt="Projetos: " + "; ".join(f"Fase {f}: {p} ({o})" for f, p, o, _, _ in PROJ))


def construcao():
    linhas = []
    for i, (br, st, d) in enumerate(BRANCHES):
        linhas.append([S("* " if i == 0 else "  ", ACCENT, True), S(br.ljust(28), GREEN if i == 0 else TEXT, i == 0),
                       S(f"[{st}]".ljust(15), COR_STATUS[st], True), S(d, SOFT)])
    linhas += [[], [S(f"{len(BRANCHES)} branches · ", MUTED), S("1 construindo", AMBER), S(" · ", MUTED),
                    S("1 planejado", SOFT), S(" · ", MUTED), S("3 no forno", ACCENT)]]
    janela("ascii-construcao.svg", "git — em-construcao", prompt("git branch -a --sort=status"), linhas,
           alt="Em construção: " + "; ".join(f"{b} ({s}): {d}" for b, s, d in BRANCHES))


def stack():
    total = sum(len(t) for _, t in STACK)
    linhas = [[S("stack/", ACCENT, True)]]
    for i, (d, tools) in enumerate(STACK):
        ramo = "└── " if i == len(STACK) - 1 else "├── "
        linhas.append([S(ramo, LINE), S(d.ljust(22), CYAN, True), S(" · ".join(tools), SOFT)])
    linhas += [[], [S(f"{len(STACK)} diretórios, {total} ferramentas", MUTED)]]
    janela("ascii-stack.svg", "tree — stack", prompt("tree stack/"), linhas,
           alt="Tecnologias: " + "; ".join(f"{d.strip('/')}: {', '.join(t)}" for d, t in STACK))


def contato():
    linhas = [[S("[ ", MUTED), S("OK", GREEN, True), S(" ] ", MUTED), S(f"conectando a {USER}@rio-de-janeiro ...", SOFT)],
              [S("[ ", MUTED), S("OK", GREEN, True), S(" ] ", MUTED), S("status: ", SOFT),
               S("aberto a vagas de Analista de Dados e a freelas de dados", ACCENT, True)],
              [],
              [S("  linkedin   ", CYAN, True), S("→  ", LINE), S("linkedin.com/in/leonardo-az")],
              [S("  e-mail     ", CYAN, True), S("→  ", LINE), S("gomes.azevedo98@gmail.com")],
              [S("  currículo  ", CYAN, True), S("→  ", LINE), S("PT · EN  (links logo abaixo)")]]
    janela("ascii-contato.svg", "contato.sh", prompt("./contato.sh"), linhas,
           alt="Contato: aberto a vagas de Analista de Dados e a freelas de dados. LinkedIn: in/leonardo-az. E-mail: gomes.azevedo98@gmail.com")


def rodape():
    linhas = [[S("─" * 44 + " EOF " + "─" * 44, LINE)],
              [S("✓ ", GREEN, True), S("scan concluído · 0 vulnerabilidades · 3 monsters consumidos · ", MUTED),
               S("Que a Força Esteja com Você", TEXT, True)],
              prompt("exit") + [S(" ▌", ACCENT)]]
    janela("ascii-footer.svg", "logout", None, linhas, alt="Que a Força Esteja com Você")


# ---------------------------------------------------------------- 06 atividade (dados reais)
def pequeno(n):
    return [l for l in pyfiglet.figlet_format(n, font="small").splitlines() if l.strip()]


def atividade(d):
    tiles = [(f"{d['total']:,}".replace(",", "."), "CONTRIBUIÇÕES", f"desde {d['since']}", ACCENT),
             (f"{d['commits']:,}".replace(",", "."), "COMMITS", "inclui privados", CYAN),
             (f"{d['last_year']:,}".replace(",", "."), "ÚLTIMO ANO", "contribuições", AMBER),
             (str(d["repos"]), "REPOSITÓRIOS", "públicos e privados", LIME)]
    blocos = []
    for num, lab, sub, cor in tiles:
        big = pequeno(num)
        corpo = [[S(l, TEXT, True)] for l in big] + [[S(lab, cor, True)], [S(sub, MUTED)]]
        blocos.append(caixa(lab.lower(), corpo, 24, cor=cor))
    for b in blocos:
        while len(b) < max(len(x) for x in blocos):
            b.insert(-1, [S("│ ", LINE), S(" " * 20), S(" │", LINE)])
    linhas = lado_a_lado(*blocos)

    # linguagens
    barra, larg = [], 74
    for nome, cor, pct in d["langs"]:
        barra.append(S("█" * round(larg * pct / 100), cor))
    legenda = []
    for nome, cor, pct in d["langs"]:
        legenda += [S("● ", cor), S(nome + " ", TEXT, True), S(f"{pct:.1f}%   ", MUTED)]
    linhas += [[], [S("LINGUAGENS  ", ACCENT, True)] + barra, [S(" " * 12)] + legenda]

    # heatmap
    niveis = ["#0f1d14", "#0b4d2c", "#0f7a43", "#19c06a", "#00ff9c"]
    cal = d["calendar"][-53:]
    mx = max([n for w in cal for _, n in w] + [1])
    lv = lambda n: 0 if not n else 1 if n / mx <= .15 else 2 if n / mx <= .35 else 3 if n / mx <= .65 else 4
    meses = "jan fev mar abr mai jun jul ago set out nov dez".split()
    cab = [" "] * (len(cal) + 2)
    ult = None
    for i, w in enumerate(cal):
        m = int(w[0][0][5:7])
        if m != ult and i < len(cal) - 3 and all(c == " " for c in cab[max(0, i - 1):i + 4]):
            for k, ch in enumerate(meses[m - 1]):
                if i + k < len(cab):
                    cab[i + k] = ch
        ult = m
    linhas += [[], [S("CONTRIBUIÇÕES NO ÚLTIMO ANO", ACCENT, True), S(" " * 45), S(str(d["last_year"]), TEXT, True),
                    S(" contribuições", MUTED)],
               [S("     "), S("".join(cab), MUTED)]]
    from datetime import date
    for wd in range(7):
        rot = {1: "seg", 3: "qua", 5: "sex"}.get(wd, "")
        row = [S(f"{rot:<4} ", MUTED)]
        for w in cal:
            dia = next(((x, n) for x, n in w if (date.fromisoformat(x).weekday() + 1) % 7 == wd), None)
            row.append(S("█", "cell:" + niveis[lv(dia[1])]) if dia else S(" "))
        linhas.append(row)
    linhas.append([S(" " * 40 + "menos ", MUTED)] + [S("█", "cell:" + c) for c in niveis] + [S(" mais", MUTED)])
    janela("ascii-atividade.svg", "git — estatísticas", prompt("git log --stat --all"), linhas,
           alt=f"Atividade: {d['total']} contribuições desde {d['since']}, {d['commits']} commits, {d['last_year']} no último ano, "
               f"{d['repos']} repositórios. Linguagens: " + ", ".join(f"{n} {p:.1f}%" for n, _, p in d["langs"]))


if __name__ == "__main__":
    if "--stats" in sys.argv:
        import os
        if os.environ.get("GH_TOKEN"):
            from gen_stats import collect
            atividade(collect(os.environ["GH_TOKEN"]))
        else:
            atividade(json.loads((OUT / "_dados.json").read_text()))
    else:
        header(); sobre(); trajetoria(); visao(); projetos(); construcao(); stack(); contato(); rodape()
    print("ok")
