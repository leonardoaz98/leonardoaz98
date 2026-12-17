"""Gera os cards de atividade com dados reais da conta (inclui repositórios privados).

Roda pelo GitHub Actions todo dia. Precisa do segredo METRICS_TOKEN:
token clássico com os escopos `repo` e `read:user`.
Sem token, gera cards de espera (útil só na primeira vez).
"""
import json
import os
import sys
import urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from theme import ACCENT, AMBER, BORDER, MONO, MUTED, PANEL, LIME, SANS, CYAN, TEXT, fade_in, panel, svg, text

OUT = Path(__file__).parent
USER = os.environ.get("GH_USER", "leonardoaz98")

INCLUDE_FORKS = {"TechChallenge1"}              # forks em que você programou de verdade
IGNORED_LANGS = {"HTML", "CSS", "Shell", "Dockerfile", "Makefile", "Batchfile", "PowerShell", "TeX"}


# ------------------------------------------------------------------ coleta
def gql(query, variables, token):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": variables}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        res = json.load(r)
    if "errors" in res:
        raise RuntimeError(res["errors"])
    return res["data"]


Q_YEAR = """query($login:String!,$from:DateTime!,$to:DateTime!){ user(login:$login){ createdAt
  contributionsCollection(from:$from,to:$to){ totalCommitContributions
    contributionCalendar{ totalContributions weeks{ contributionDays{ date contributionCount } } } } } }"""

Q_REPOS = """query($login:String!,$cursor:String){ user(login:$login){
  repositories(first:100, after:$cursor, ownerAffiliations:[OWNER]){ pageInfo{ hasNextPage endCursor }
    nodes{ name isFork languages(first:15, orderBy:{field:SIZE,direction:DESC}){ edges{ size node{ name color } } } } } } }"""


def collect(token):
    now = datetime.now(timezone.utc)
    first = gql(Q_YEAR, {"login": USER, "from": (now - timedelta(days=365)).isoformat(), "to": now.isoformat()}, token)["user"]
    created = datetime.fromisoformat(first["createdAt"].replace("Z", "+00:00"))
    cal = first["contributionsCollection"]["contributionCalendar"]
    calendar = [[(d["date"], d["contributionCount"]) for d in w["contributionDays"]] for w in cal["weeks"]]

    total = commits = 0
    for year in range(created.year, now.year + 1):
        c = gql(Q_YEAR, {"login": USER, "from": f"{year}-01-01T00:00:00Z", "to": f"{year}-12-31T23:59:59Z"},
                token)["user"]["contributionsCollection"]
        total += c["contributionCalendar"]["totalContributions"]
        commits += c["totalCommitContributions"]

    # cada repositório pesa igual nas linguagens (um repo gigante não domina o gráfico)
    shares, colors, repos, cursor = {}, {}, 0, None
    while True:
        r = gql(Q_REPOS, {"login": USER, "cursor": cursor}, token)["user"]["repositories"]
        for n in r["nodes"]:
            repos += 1
            if n["isFork"] and n["name"] not in INCLUDE_FORKS:
                continue
            edges = [e for e in n["languages"]["edges"] if e["node"]["name"] not in IGNORED_LANGS]
            size = sum(e["size"] for e in edges)
            if not size:
                continue
            for e in edges:
                name = {"Jupyter Notebook": "Jupyter"}.get(e["node"]["name"], e["node"]["name"])
                shares[name] = shares.get(name, 0) + e["size"] / size
                colors[name] = e["node"]["color"] or "#8b949e"
        if not r["pageInfo"]["hasNextPage"]:
            break
        cursor = r["pageInfo"]["endCursor"]
    tot = sum(shares.values()) or 1
    langs = sorted(([k, colors[k], v * 100 / tot] for k, v in shares.items()), key=lambda x: -x[2])
    return {"total": total, "since": created.year, "commits": commits, "repos": repos,
            "last_year": cal["totalContributions"], "langs": langs, "calendar": calendar}


# ------------------------------------------------------------------ desenho
def fmt(n):
    return f"{n:,}".replace(",", ".")


def stats_card(d):
    W, H, tw, gap = 880, 170, 205, 20
    tiles = [(fmt(d["total"]), "CONTRIBUIÇÕES", f"desde {d['since']}", ACCENT),
             (fmt(d["commits"]), "COMMITS", "inclui privados", CYAN),
             (fmt(d["last_year"]), "NO ÚLTIMO ANO", "contribuições", AMBER),
             (fmt(d["repos"]), "REPOSITÓRIOS", "públicos e privados", LIME)]
    out = []
    for i, (num, lab, sub, c) in enumerate(tiles):
        x = i * (tw + gap)
        out.append(fade_in(.15 + i * .15, f"""{panel(tw, H, x)}<rect x="{x + 20}" y="22" width="26" height="4" rx="2" fill="{c}"/>
{text(x + 20, 92, num, 46, TEXT, SANS, 800, "start", 'letter-spacing="-1"')}
{text(x + 20, 124, lab, 11.5, c, MONO, 700, "start", 'letter-spacing="2"')}
{text(x + 20, 145, sub, 12.5, MUTED, MONO)}""", rise=10))
    return svg(W, H, "\n".join(out), "Estatísticas: " + ", ".join(f"{t[0]} {t[1].lower()}" for t in tiles))


def langs_card(d, limit=7):
    W, H = 880, 150
    langs = d["langs"][:limit]
    rest = 100 - sum(l[2] for l in langs)
    if rest > .5:
        langs.append(["Outras", "#2b4434", rest])
    out = [panel(W, H),
           text(24, 38, "LINGUAGENS MAIS USADAS", 11.5, ACCENT, MONO, 700, "start", 'letter-spacing="2"'),
           text(W - 24, 38, "média entre os projetos · inclui privados", 11.5, MUTED, MONO, 400, "end"),
           f'<clipPath id="bar"><rect x="24" y="54" width="{W - 48}" height="12" rx="6"/></clipPath>',
           f'<rect x="24" y="54" width="{W - 48}" height="12" rx="6" fill="#0f1d14"/>']
    x, segs = 24.0, []
    for i, (_n, color, pct) in enumerate(langs):
        w = (W - 48) * pct / 100
        segs.append(f'<rect x="{x:.1f}" y="54" width="0" height="12" fill="{color}"><animate attributeName="width" '
                    f'from="0" to="{w:.1f}" dur=".7s" begin="{.2 + i * .12:.2f}s" fill="freeze"/></rect>')
        x += w
    out.append(f'<g clip-path="url(#bar)">{"".join(segs)}</g>')
    col = (W - 48) / 4
    for i, (name, color, pct) in enumerate(langs):
        cx, cy = 24 + (i % 4) * col, 98 + (i // 4) * 26
        out.append(f'<circle cx="{cx + 5:.1f}" cy="{cy - 4}" r="5" fill="{color}"/>' + text(cx + 18, cy, name, 14, TEXT, SANS, 600)
                   + text(cx + col - 28, cy, f"{pct:.1f}%", 12.5, MUTED, MONO, 400, "end"))
    return svg(W, H, "\n".join(out), "Linguagens: " + ", ".join(f"{l[0]} {l[2]:.1f}%" for l in langs))


def heatmap(d):
    W, H, cell, gap, x0, y0 = 880, 200, 12, 3, 52, 66
    cal = d["calendar"][-53:]
    levels = ["#0f1d14", "#0b4d2c", "#0f7a43", "#19c06a", "#00ff9c"]
    mx = max([c for w in cal for _, c in w] + [1])

    def lvl(c):
        if not c:
            return 0
        r = c / mx
        return 1 if r <= .15 else 2 if r <= .35 else 3 if r <= .65 else 4

    out = [panel(W, H), text(24, 38, "CONTRIBUIÇÕES NO ÚLTIMO ANO", 11.5, ACCENT, MONO, 700, "start", 'letter-spacing="2"'),
           f'<text x="{W - 24}" y="38" text-anchor="end" font-family="{MONO}" font-size="12.5"><tspan fill="{TEXT}" font-weight="700">'
           f'{fmt(d["last_year"])}</tspan><tspan fill="{MUTED}"> contribuições</tspan></text>']
    meses = "jan fev mar abr mai jun jul ago set out nov dez".split()
    last_m = None
    for wi, week in enumerate(cal):
        x = x0 + wi * (cell + gap)
        m = int(week[0][0][5:7])
        if m != last_m and wi < len(cal) - 2:
            out.append(text(x, y0 - 10, meses[m - 1], 11, MUTED, MONO))
            last_m = m
        cells = "".join(f'<rect x="{x}" y="{y0 + ((date.fromisoformat(dia).weekday() + 1) % 7) * (cell + gap)}" width="{cell}" '
                        f'height="{cell}" rx="3" fill="{levels[lvl(n)]}"><title>{dia}: {n}</title></rect>' for dia, n in week)
        out.append(fade_in(.1 + wi * .025, cells))
    for i, lab in [(1, "seg"), (3, "qua"), (5, "sex")]:
        out.append(text(x0 - 10, y0 + i * (cell + gap) + 10, lab, 10.5, MUTED, MONO, 400, "end"))
    lx = W - 24 - 5 * 15 - 40
    out.append(text(lx - 8, H - 14, "menos", 10.5, MUTED, MONO, 400, "end"))
    out += [f'<rect x="{lx + i * 15}" y="{H - 24}" width="11" height="11" rx="3" fill="{c}"/>' for i, c in enumerate(levels)]
    out.append(text(lx + 79, H - 14, "mais", 10.5, MUTED, MONO))
    return svg(W, H, "\n".join(out), f"{d['last_year']} contribuições no último ano")


def placeholder(name, h):
    W = 880
    body = (panel(W, h) + text(W / 2, h / 2 - 4, "aguardando a primeira atualização", 15, TEXT, MONO, 600, "middle")
            + text(W / 2, h / 2 + 20, "o GitHub Actions gera este card com seus dados reais", 12, MUTED, MONO, 400, "middle"))
    (OUT / name).write_text(svg(W, h, body, "Card em atualização"), encoding="utf-8")


if __name__ == "__main__":
    token = os.environ.get("GH_TOKEN")
    if not token:
        if "--placeholder" in sys.argv:
            for n, h in [("stats.svg", 170), ("langs.svg", 150), ("heatmap.svg", 200)]:
                placeholder(n, h)
            sys.exit(0)
        sys.exit("GH_TOKEN não definido; nada foi alterado.")
    d = collect(token)
    for name, fn in [("stats.svg", stats_card), ("langs.svg", langs_card), ("heatmap.svg", heatmap)]:
        (OUT / name).write_text(fn(d), encoding="utf-8")
    print(f"ok · {d['last_year']} contribuições no último ano")
