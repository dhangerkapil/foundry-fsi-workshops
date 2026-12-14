"""Generate the site's SVG artwork: a hero illustration and one card image per workshop.
Original abstract art (no Microsoft logos), consistent palette, safe for a public site."""
import math, os, random, sys

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)

PAL = {
    "immersion":  ("#0b3d91", "#00a2ad", "#7fe7ff"),
    "claude":     ("#5b2a86", "#d97757", "#ffd2b8"),
    "iq-fsi":     ("#0f4c5c", "#2a9d8f", "#b8f2e6"),
    "payments":   ("#1d3557", "#e63946", "#ffd6da"),
    "finetuning": ("#283593", "#8e24aa", "#e1bee7"),
    "doc-agents": ("#004d40", "#00897b", "#c8f7ef"),
    "operate":    ("#263238", "#1e88e5", "#bbdefb"),
    "labs":       ("#3e2723", "#ef6c00", "#ffe0b2"),
}


def bg(w, h, a, b, gid):
    return (f'<defs><linearGradient id="{gid}" x1="0" y1="0" x2="1" y2="1">'
            f'<stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient>'
            f'<radialGradient id="{gid}g" cx="0.8" cy="0.2" r="0.8"><stop offset="0" stop-color="#ffffff" stop-opacity="0.25"/>'
            f'<stop offset="1" stop-color="#ffffff" stop-opacity="0"/></radialGradient></defs>'
            f'<rect width="{w}" height="{h}" fill="url(#{gid})"/><rect width="{w}" height="{h}" fill="url(#{gid}g)"/>')


def grid(w, h, c, step=28, op=0.10):
    s = []
    for x in range(0, w + 1, step):
        s.append(f'<line x1="{x}" y1="0" x2="{x}" y2="{h}" stroke="{c}" stroke-opacity="{op}"/>')
    for y in range(0, h + 1, step):
        s.append(f'<line x1="0" y1="{y}" x2="{w}" y2="{y}" stroke="{c}" stroke-opacity="{op}"/>')
    return "".join(s)


def network(cx, cy, r, n, c, seed, node_r=7):
    rnd = random.Random(seed)
    pts = [(cx + r * math.cos(2 * math.pi * i / n) * rnd.uniform(0.7, 1.05),
            cy + r * math.sin(2 * math.pi * i / n) * rnd.uniform(0.7, 1.05)) for i in range(n)]
    s = []
    for i, (x, y) in enumerate(pts):
        s.append(f'<line x1="{cx:.0f}" y1="{cy:.0f}" x2="{x:.0f}" y2="{y:.0f}" stroke="{c}" stroke-opacity="0.55" stroke-width="2"/>')
        x2, y2 = pts[(i + 1) % n]
        s.append(f'<line x1="{x:.0f}" y1="{y:.0f}" x2="{x2:.0f}" y2="{y2:.0f}" stroke="{c}" stroke-opacity="0.25" stroke-width="1.5"/>')
    for x, y in pts:
        s.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{node_r}" fill="{c}"/>')
    s.append(f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="{node_r*2.2:.0f}" fill="#ffffff" fill-opacity="0.95"/>'
             f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="{node_r*1.2:.0f}" fill="{c}"/>')
    return "".join(s)


def motif(name, w, h, light):
    cx, cy = int(w * 0.68), int(h * 0.5)
    W = "#ffffff"
    if name == "immersion":
        return network(cx, cy, 72, 7, light, 3)
    if name == "claude":
        return (f'<rect x="{cx-90}" y="{cy-60}" width="130" height="56" rx="16" fill="{W}" fill-opacity="0.92"/>'
                f'<path d="M{cx-70} {cy-4} l-8 18 l22 -18z" fill="{W}" fill-opacity="0.92"/>'
                f'<rect x="{cx-30}" y="{cy+8}" width="130" height="56" rx="16" fill="{light}" fill-opacity="0.9"/>'
                + "".join(f'<rect x="{cx-76}" y="{cy-46+i*14}" width="{100-i*22}" height="6" rx="3" fill="#5b2a86" fill-opacity="0.6"/>' for i in range(3))
                + "".join(f'<rect x="{cx-16}" y="{cy+22+i*14}" width="{100-i*30}" height="6" rx="3" fill="#ffffff" fill-opacity="0.8"/>' for i in range(3))
                + f'<path d="M{cx+70} {cy-62} l6 16 l16 6 l-16 6 l-6 16 l-6 -16 l-16 -6 l16 -6z" fill="{W}"/>')
    if name == "iq-fsi":
        s = network(cx, cy, 80, 9, light, 11, 6)
        return s + f'<text x="{cx}" y="{cy+5}" text-anchor="middle" font-family="Segoe UI, sans-serif" font-size="13" font-weight="700" fill="#0f4c5c">IQ</text>'
    if name == "payments":
        return (f'<rect x="{cx-95}" y="{cy-55}" width="150" height="95" rx="12" fill="{W}" fill-opacity="0.95"/>'
                f'<rect x="{cx-95}" y="{cy-32}" width="150" height="16" fill="#1d3557" fill-opacity="0.85"/>'
                f'<rect x="{cx-80}" y="{cy+5}" width="28" height="20" rx="4" fill="#e9c46a"/>'
                f'<rect x="{cx-40}" y="{cy+12}" width="80" height="6" rx="3" fill="#1d3557" fill-opacity="0.4"/>'
                f'<path d="M{cx+55} {cy-10} h30 M{cx+85} {cy-10} l20 -30 M{cx+85} {cy-10} l20 30" stroke="{light}" stroke-width="4" fill="none" stroke-linecap="round"/>'
                f'<circle cx="{cx+108}" cy="{cy-42}" r="9" fill="#2a9d8f"/><circle cx="{cx+108}" cy="{cy+22}" r="9" fill="{light}"/>')
    if name == "finetuning":
        s = []
        for i, val in enumerate([0.3, 0.7, 0.5, 0.85, 0.4]):
            x = cx - 90 + i * 42
            s.append(f'<line x1="{x}" y1="{cy-60}" x2="{x}" y2="{cy+60}" stroke="{W}" stroke-opacity="0.5" stroke-width="4" stroke-linecap="round"/>')
            y = cy + 60 - val * 120
            s.append(f'<circle cx="{x}" cy="{y:.0f}" r="11" fill="{W}"/><circle cx="{x}" cy="{y:.0f}" r="5" fill="#8e24aa"/>')
        return "".join(s)
    if name == "doc-agents":
        s = []
        for i in range(3):
            s.append(f'<rect x="{cx-80+i*18}" y="{cy-70+i*12}" width="110" height="140" rx="8" fill="{W}" fill-opacity="{0.55+i*0.2:.2f}"/>')
        for j in range(5):
            s.append(f'<rect x="{cx-36}" y="{cy-30+j*16}" width="{70-j*8}" height="6" rx="3" fill="#004d40" fill-opacity="0.5"/>')
        s.append(f'<circle cx="{cx+62}" cy="{cy+38}" r="24" fill="none" stroke="{light}" stroke-width="7"/>'
                 f'<line x1="{cx+80}" y1="{cy+56}" x2="{cx+100}" y2="{cy+76}" stroke="{light}" stroke-width="8" stroke-linecap="round"/>')
        return "".join(s)
    if name == "operate":
        return (f'<path d="M{cx-40} {cy-70} l60 20 v40 c0 40 -30 62 -60 72 c-30 -10 -60 -32 -60 -72 v-40z" fill="{W}" fill-opacity="0.95"/>'
                f'<path d="M{cx-62} {cy-4} l16 16 l30 -34" stroke="#1e88e5" stroke-width="8" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
                f'<path d="M{cx+40} {cy+40} a50 50 0 0 1 100 0" stroke="{light}" stroke-width="10" fill="none" stroke-linecap="round"/>'
                f'<line x1="{cx+90}" y1="{cy+40}" x2="{cx+115}" y2="{cy+12}" stroke="{W}" stroke-width="5" stroke-linecap="round"/>')
    if name == "labs":
        return (f'<rect x="{cx-110}" y="{cy-65}" width="210" height="130" rx="10" fill="#1b1b1b" fill-opacity="0.85"/>'
                f'<circle cx="{cx-95}" cy="{cy-52}" r="4" fill="#ff5f56"/><circle cx="{cx-83}" cy="{cy-52}" r="4" fill="#ffbd2e"/><circle cx="{cx-71}" cy="{cy-52}" r="4" fill="#27c93f"/>'
                f'<text x="{cx-96}" y="{cy-20}" font-family="Consolas, monospace" font-size="13" fill="{light}">&gt; azd up</text>'
                f'<text x="{cx-96}" y="{cy+2}" font-family="Consolas, monospace" font-size="13" fill="#ffffff" fill-opacity="0.8">  provisioning...</text>'
                f'<text x="{cx-96}" y="{cy+24}" font-family="Consolas, monospace" font-size="13" fill="#27c93f">  &#10003; agent deployed</text>')
    return ""


def card(name):
    a, b, light = PAL[name]
    w, h = 640, 320
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{name} illustration">'
           + bg(w, h, a, b, "g" + name.replace("-", "")) + grid(w, h, "#ffffff", 32, 0.07) + motif(name, w, h, light) + "</svg>")
    open(os.path.join(OUT, f"ws-{name}.svg"), "w", encoding="utf-8").write(svg)


def hero():
    w, h = 1200, 560
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Agents connected through Microsoft Foundry">',
         bg(w, h, "#071d49", "#0a6e8a", "hero"), grid(w, h, "#7fe7ff", 40, 0.06)]
    rnd = random.Random(7)
    hubs = [(330, 290, "#7fe7ff"), (600, 150, "#d97757"), (870, 290, "#2a9d8f"), (600, 440, "#e1bee7")]
    for i in range(4):
        for j in range(i + 1, 4):
            (x1, y1, _), (x2, y2, _) = hubs[i], hubs[j]
            s.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#ffffff" stroke-opacity="0.18" stroke-width="2"/>')
    for i, (x, y, c) in enumerate(hubs):
        s.append(network(x, y, 95, 8, c, 20 + i, 6))
    s.append('<rect x="455" y="248" width="290" height="88" rx="18" fill="#ffffff" fill-opacity="0.96"/>'
             '<text x="600" y="287" text-anchor="middle" font-family="Segoe UI, sans-serif" font-size="26" font-weight="700" fill="#071d49">Microsoft Foundry</text>'
             '<text x="600" y="316" text-anchor="middle" font-family="Segoe UI, sans-serif" font-size="16" fill="#0a6e8a">agents · models · knowledge · governance</text>')
    for _ in range(40):
        x, y = rnd.randint(0, w), rnd.randint(0, h)
        s.append(f'<circle cx="{x}" cy="{y}" r="{rnd.choice([1, 1.5, 2])}" fill="#ffffff" fill-opacity="{rnd.uniform(0.2, 0.6):.2f}"/>')
    s.append("</svg>")
    open(os.path.join(OUT, "hero-foundry.svg"), "w", encoding="utf-8").write("".join(s))


for n in PAL:
    card(n)
hero()
print("ok", sorted(os.listdir(OUT)))
