"""Paleta e helpers dos SVGs do perfil. Trocar as cores aqui muda o perfil inteiro."""
from html import escape

BG = "#030805"
PANEL = "#08110b"
PANEL2 = "#0c1a11"
BORDER = "#16301f"
TEXT = "#d8f5e1"
MUTED = "#5f8a6d"
SOFT = "#a6c9b1"

ACCENT = "#00ff9c"   # verde neon (cor principal)
ACCENT2 = "#047857"
LIME = "#a3e635"
MINT = "#5eead4"
CYAN = "#22d3ee"
GREEN = "#4ade80"
AMBER = "#facc15"    # só para alerta (status "em construção")

SANS = "'Segoe UI',Inter,Roboto,'Helvetica Neue',Arial,sans-serif"
MONO = "'JetBrains Mono','Cascadia Code',Consolas,'SF Mono',Menlo,monospace"


def esc(s):
    return escape(str(s), quote=True)


def svg(w, h, body, title=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">\n'
            f"<title>{esc(title)}</title>\n{body}\n</svg>\n")


def text(x, y, s, size=16, fill=TEXT, font=SANS, weight=400, anchor="start", extra=""):
    return (f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}" text-anchor="{anchor}" {extra}>{esc(s)}</text>')


_n = [0]


def chuva(x, y, w, h, rx=12, passo=26, size=12, op=(.03, .08), seed=None):
    """Colunas de caracteres caindo dentro de um retângulo (efeito do banner)."""
    import random
    _n[0] += 1
    uid = f"rain{_n[0]}"
    rnd = random.Random(seed if seed is not None else _n[0] * 31)
    chars = "01ABCDEF<>/{}$#"
    lh = size * 1.4
    cols = max(1, int((w - 16) / passo))
    out = []
    for i in range(cols):
        cx = x + 12 + i * (w - 24) / cols + rnd.uniform(-5, 5)
        n = rnd.randint(6, 14)
        col = "".join(f'<tspan x="{cx:.0f}" dy="{lh:.0f}">{escape(rnd.choice(chars))}</tspan>' for _ in range(n))
        dur = rnd.uniform(7, 15)
        out.append(f'<text y="0" font-family="{MONO}" font-size="{size}" fill="{ACCENT}" opacity="{rnd.uniform(*op):.2f}">{col}'
                   f'<animateTransform attributeName="transform" type="translate" values="0 {y - n * lh:.0f};0 {y + h + 10:.0f}" '
                   f'dur="{dur:.1f}s" begin="-{rnd.uniform(0, dur):.1f}s" repeatCount="indefinite"/></text>')
    return (f'<defs><clipPath id="{uid}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}"/></clipPath></defs>'
            f'<g clip-path="url(#{uid})">{"".join(out)}</g>')


def panel(w, h, x=0, y=0, rx=12, rain=True):
    box = f'<rect x="{x + .5}" y="{y + .5}" width="{w - 1}" height="{h - 1}" rx="{rx}" fill="{PANEL}" stroke="{BORDER}"/>'
    if not rain:
        return box
    small = h < 80   # títulos: chuva menor e mais apagada
    return box + chuva(x, y, w, h, rx, passo=20 if small else 26, size=9 if small else 12,
                       op=(.025, .06) if small else (.03, .08))


def fade_in(delay, body, rise=0):
    move = (f'<animateTransform attributeName="transform" type="translate" from="0 {rise}" to="0 0" '
            f'dur=".5s" begin="{delay:.2f}s" fill="freeze"/>') if rise else ""
    return (f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" dur=".45s" '
            f'begin="{delay:.2f}s" fill="freeze"/>{move}{body}</g>')


def tag(x, y, label, color=ACCENT, size=11):
    """Etiqueta arredondada. Devolve (svg, largura)."""
    w = int(len(label) * size * 0.62) + 20
    body = (f'<rect x="{x}" y="{y}" width="{w}" height="24" rx="12" fill="{color}" fill-opacity=".12" '
            f'stroke="{color}" stroke-opacity=".45"/>'
            + text(x + w / 2, y + 16.5, label, size, color, MONO, 600, "middle"))
    return body, w


def tags(x, y, labels, color=ACCENT, gap=7, size=11):
    out = []
    for lab in labels:
        b, w = tag(x, y, lab, color, size)
        out.append(b)
        x += w + gap
    return "".join(out)


def wrap(s, n):
    lines, cur = [], ""
    for word in s.split():
        if cur and len(cur) + len(word) + 1 > n:
            lines.append(cur)
            cur = word
        else:
            cur = f"{cur} {word}".strip()
    return lines + [cur]
