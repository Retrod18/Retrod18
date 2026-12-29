"""Generates every SVG in ../assets. Edit the text below, then run: python scripts/build.py

GitHub strips JavaScript from READMEs, so all motion is CSS inside the SVGs. Each file is
complete without its animation: if motion is off, the final frame shows.
"""
import math
import random
from html import escape
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "assets"
OUT.mkdir(exist_ok=True)

BG, BAR, LINE = "#07080d", "#10131c", "#262c3d"
TEXT, MUTED = "#f1f3f9", "#9aa3b8"
ORANGE, TEAL, VIOLET, AMBER, BLUE = "#ff6a35", "#5ef0c8", "#a99cff", "#ffc56b", "#6cc4ff"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"
CW = 0.61  # widest advance (in em) among the fonts above

BASE_CSS = f"""
text{{font-family:{MONO}}}
.type{{animation:type var(--d) steps(var(--n)) var(--t) both}}
.in{{animation:in .6s ease-out var(--t) both}}
.blink{{animation:blink 1.1s steps(1) infinite}}
@keyframes type{{from{{clip-path:inset(-20% 100% -20% 0)}}to{{clip-path:inset(-20% 0 -20% 0)}}}}
@keyframes in{{from{{opacity:0}}}}
@keyframes blink{{50%{{fill-opacity:0}}}}
@keyframes spin{{to{{transform:rotate(-360deg)}}}}
"""
CALM = "@media (prefers-reduced-motion:reduce){%s{animation:none!important}}"

GLYPHS = {
    "D": "11110 10001 10001 10001 10001 10001 11110",
    "H": "10001 10001 10001 11111 10001 10001 10001",
    "R": "11110 10001 10001 11110 10100 10010 10001",
    "U": "10001 10001 10001 10001 10001 10001 01110",
    "V": "10001 10001 10001 10001 10001 01010 00100",
    "S": "01111 10000 10000 01110 00001 00001 11110",
    "A": "01110 10001 10001 11111 10001 10001 10001",
    "M": "10001 11011 10101 10101 10001 10001 10001",
}


def svg(name, w, h, title, desc, css, body):
    (OUT / name).write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
        f'role="img" aria-labelledby="t d"><title id="t">{escape(title)}</title>'
        f'<desc id="d">{escape(desc)}</desc><style>{BASE_CSS}{css}</style>{body}</svg>\n',
        encoding="utf-8", newline="\n")


def text(x, y, s, size, fill=TEXT, cls="", style="", weight=400, anchor="start"):
    c = f' class="{cls}"' if cls else ""
    st = f' style="{style}"' if style else ""
    return (f'<text x="{x:g}" y="{y:g}" font-size="{size}" fill="{fill}" font-weight="{weight}" '
            f'text-anchor="{anchor}"{c}{st}>{s}</text>')


def typed(x, y, cmd, size, start):
    """A `$ command` line that types itself once."""
    n = len(cmd)
    return (text(x, y, "$", size, ORANGE, weight=700)
            + text(x + size * CW * 2, y, escape(cmd), size, TEXT, "type",
                   f"--n:{n};--d:{n * .06:.2f}s;--t:{start}s"))


def frame(w, h, label, bar=46, size=19):
    r = 16
    return (f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="{r}" fill="{BG}"/>',
            f'<path d="M1 {bar}V{r+1}a{r} {r} 0 0 1 {r}-{r}H{w-1-r}a{r} {r} 0 0 1 {r} {r}V{bar}Z" fill="{BAR}"/>'
            f'<path d="M1 {bar}H{w-1}" stroke="{LINE}"/>'
            + text(24, bar / 2 + size * .35, escape(label), size, MUTED)
            + f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="{r}" fill="none" stroke="{LINE}" stroke-width="2"/>')


def star(cx, cy, r, fill=ORANGE):
    k = r * .22
    return (f'<path d="M{cx} {cy-r}L{cx+k} {cy-k}L{cx+r} {cy}L{cx+k} {cy+k}L{cx} {cy+r}'
            f'L{cx-k} {cy+k}L{cx-r} {cy}L{cx-k} {cy-k}Z" fill="{fill}"/>')


# ---------------------------------------------------------------- banner
def banner(name, w, h, px, py, x0, cell, y_cmd, y_name, y_role, role_lines, fs, y_status, reach, fade):
    rnd = random.Random(29)
    trails = []
    for i in range(95):
        r = 26 + (reach - 26) * (i / 95) ** .85
        a, sweep = rnd.uniform(0, 2 * math.pi), rnd.uniform(.12, .75)
        x1, y1 = px + r * math.cos(a), py + r * math.sin(a)
        x2, y2 = px + r * math.cos(a + sweep), py + r * math.sin(a + sweep)
        col = rnd.choice([TEXT, TEXT, TEXT, BLUE, AMBER, VIOLET])
        trails.append(f'<path d="M{x1:.1f} {y1:.1f}A{r:.1f} {r:.1f} 0 0 1 {x2:.1f} {y2:.1f}" stroke="{col}" '
                      f'stroke-opacity="{rnd.uniform(.25, .8):.2f}" stroke-width="{rnd.choice([1.2, 1.6, 2.2])}"/>'
                      f'<circle cx="{x2:.1f}" cy="{y2:.1f}" r="{rnd.uniform(1.4, 2.8):.1f}" fill="{col}"/>')
    cells = []
    for row, (word, col) in enumerate((("DHRUV", TEXT), ("SHARMA", ORANGE))):
        for li, ch in enumerate(word):
            cells.append(f'<g class="w" style="--w:{4 + li*.22 + row*.3:.2f}s">')  # one sweep per letter, not per cell
            for gy, bits in enumerate(GLYPHS[ch].split()):
                for gx, b in enumerate(bits):
                    if b == "0":
                        continue
                    x = x0 + (li * 6 + gx) * cell
                    y = y_name + row * cell * 8.5 + gy * cell
                    a, r = rnd.uniform(0, 2 * math.pi), rnd.uniform(40, reach * .75)
                    dx, dy = px + r * math.cos(a) - x, py + r * math.sin(a) - y
                    cells.append(f'<rect class="c" x="{x:g}" y="{y:g}" width="{cell-2}" height="{cell-2}" rx="2" '
                                 f'fill="{col}" style="--x:{dx:.0f}px;--y:{dy:.0f}px;--t:{rnd.uniform(.5, 1.5):.2f}s"/>')
            cells.append("</g>")
    back, front = frame(w, h, "dhruv@delhi: ~")
    css = f"""
.sky{{transform-origin:{px}px {py}px;animation:spin 260s steps(3900) infinite}}
.c{{animation:fly 1.5s cubic-bezier(.16,.8,.2,1) var(--t) both}}
.w{{animation:wave 7s ease-in-out var(--w) 2}}
@keyframes fly{{from{{transform:translate(var(--x),var(--y));opacity:0}}25%{{opacity:1}}}}
@keyframes wave{{0%,14%,100%{{fill-opacity:1}}7%{{fill-opacity:.45}}}}
{CALM % '.sky,.blink,.w'}
@media (prefers-reduced-motion:reduce){{.c{{animation:in .8s ease-out var(--t) both}}}}
"""
    body = (f'<defs><clipPath id="p"><rect x="2" y="47" width="{w-4}" height="{h-49}" rx="14"/></clipPath>'
            f'<radialGradient id="g"><stop stop-color="{ORANGE}" stop-opacity=".55"/><stop offset="1" stop-color="{ORANGE}" stop-opacity="0"/></radialGradient>'
            f'{fade}</defs>{back}<g clip-path="url(#p)"><g class="sky" fill="none" stroke-linecap="round">{"".join(trails)}</g>'
            f'<rect x="2" y="47" width="{w-4}" height="{h-49}" fill="url(#f)"/>'
            f'<circle cx="{px}" cy="{py}" r="64" fill="url(#g)"/>{star(px, py, 26)}</g>{front}'
            + typed(x0, y_cmd, "whoami", fs, .1) + "".join(cells))
    for i, line in enumerate(role_lines):
        body += text(x0, y_role + i * fs * 1.45, escape(line), fs, TEXT, "in", f"--t:{2.3 + i * .15:.2f}s")
    status = "open to remote AI and developer work"
    body += (f'<circle cx="{x0+8}" cy="{y_status - fs*.33:.1f}" r="7" fill="{TEAL}"/>'
             + text(x0 + 28, y_status, f'{status} <tspan class="blink" fill="{ORANGE}">&#9608;</tspan>', fs, TEAL, "in", "--t:2.7s"))
    svg(name, w, h, "Dhruv Sharma, AI/ML engineer",
        "A terminal runs whoami. Stars circling the pole star fly together to spell Dhruv Sharma. "
        + " ".join(role_lines) + ". Open to remote AI and developer work.", css, body)


banner("banner.svg", 1200, 560, 915, 300, 52, 16, 106, 138, 448,
       ["AI/ML engineer: LLM evaluation, RAG and agents"], 26, 505, 560,
       f'<linearGradient id="f"><stop offset=".3" stop-color="{BG}" stop-opacity=".94"/><stop offset=".68" stop-color="{BG}" stop-opacity="0"/></linearGradient>')
banner("banner-mobile.svg", 640, 860, 320, 225, 32, 16, 450, 482, 800 - 18,
       ["AI/ML engineer: LLM evals, RAG, agents"], 25, 828, 430,
       f'<linearGradient id="f" x2="0" y2="1"><stop offset=".3" stop-color="{BG}" stop-opacity="0"/><stop offset=".5" stop-color="{BG}" stop-opacity=".94"/></linearGradient>')


# ---------------------------------------------------------------- career
CAREER = [  # newest first: period, role, organisation, colour
    ("2026 - 2028", "Master of Operational Research", "University of Delhi, pursuing", VIOLET),
    ("Jul - Aug 2026", "AI Trainer, Project Dynamo", "Handshake AI", ORANGE),
    ("Jan - Mar 2026", "AI/ML Engineer Intern", "DRDO", TEAL),
    ("Aug - Oct 2025", "Lead Data Science Intern", "Renu Sharma Foundation", AMBER),
]


def career(name, w, mobile):
    fs, x = (26, 32) if mobile else (24, 52)
    step = 128 if mobile else 78
    top = 150
    h = top + step * len(CAREER) - (10 if mobile else 6)
    back, front = frame(w, h, "dhruv@delhi: ~/career")
    main, side = x + 12, x + 46
    y = [top + i * step for i in range(len(CAREER))]
    body = back + front + typed(x, 98, "git log --graph", fs, .1)
    body += (f'<path class="draw" pathLength="1" d="M{main} {y[-1]}V{y[0]}" stroke="{LINE}" stroke-width="4" fill="none"/>'
             f'<path class="draw" pathLength="1" d="M{main} {y[1]}C{main} {y[1]-40} {side} {y[0]+44} {side} {y[0]}" stroke="{VIOLET}" stroke-width="4" fill="none"/>'
             f'<circle class="pulse" cx="{main}" r="6" cy="{y[0]}" fill="{TEXT}" style="--h:{y[-1]-y[0]}px"/>')
    for i, (when, role, org, col) in enumerate(CAREER):
        cx, t = (side if i == 0 else main), f"--t:{.9 + (len(CAREER)-1-i) * .3:.1f}s"
        body += f'<g class="in" style="{t}"><circle cx="{cx}" cy="{y[i]}" r="11" fill="{BG}" stroke="{col}" stroke-width="5"/>'
        if mobile:
            tx = x + 82
            body += (text(tx, y[i] + 2, when, 23, col) + text(tx, y[i] + 36, role, 26, TEXT, weight=700)
                     + text(tx, y[i] + 68, org, 23, MUTED))
        else:
            body += (text(x + 88, y[i] + 8, when, fs, col) + text(x + 330, y[i] + 8, role, fs, TEXT, weight=700)
                     + text(w - 40, y[i] + 8, org, 21, MUTED, anchor="end"))
        body += "</g>"
    css = f"""
.draw{{stroke-dasharray:1;animation:draw 1.6s ease-out .7s both}}
.pulse{{animation:climb 6s ease-in-out 2.5s infinite both}}
@keyframes draw{{from{{stroke-dashoffset:1}}}}
@keyframes climb{{0%{{transform:translateY(var(--h));opacity:0}}10%,80%{{opacity:1}}100%{{transform:none;opacity:0}}}}
{CALM % '.pulse,.draw'}
@media (prefers-reduced-motion:reduce){{.pulse{{opacity:0}}}}
"""
    svg(name, w, h, "Career log", "; ".join(f"{a}: {b}, {c}" for a, b, c, _ in CAREER), css, body)


career("career.svg", 1200, False)
career("career-mobile.svg", 640, True)


# ---------------------------------------------------------------- project cards (600 x 380)
def art_docusense():
    rnd = random.Random(4)
    out = ""
    for r in range(6):
        x = 36
        while x < 540:
            wd = rnd.randint(28, 92)
            wd = min(wd, 564 - x)
            hit = (r, len(out)) and rnd.random() < .2
            out += f'<rect x="{x}" y="{74 + r*19}" width="{wd}" height="8" rx="4" fill="{ORANGE if hit else LINE}"/>'
            x += wd + 10
    return (out + f'<rect class="scan" x="28" y="64" width="544" height="22" rx="4" fill="{ORANGE}" fill-opacity=".16" stroke="{ORANGE}" stroke-opacity=".7"/>',
            ".scan{animation:scan 7s ease-in-out infinite}@keyframes scan{50%{transform:translateY(98px)}}" + CALM % ".scan")


def art_automl():
    names, out = ["load", "clean", "explore", "train", "rank"], ""
    out += f'<path d="M72 112H528" stroke="{LINE}" stroke-width="4"/><path class="flow" d="M72 112H528" stroke="{TEAL}" stroke-width="4" stroke-dasharray="26 430"/>'
    for i, n in enumerate(names):
        x = 72 + i * 114
        out += (f'<circle cx="{x}" cy="112" r="20" fill="{BG}" stroke="{TEAL}" stroke-width="4"/>'
                f'<circle class="node" cx="{x}" cy="112" r="9" fill="{TEAL}" style="--t:{i*1.0:.1f}s"/>'
                + text(x, 164, n, 20, MUTED, anchor="middle"))
    return out, (".flow{animation:flow 5s linear infinite}.node{animation:node 5s ease-out var(--t) infinite}"
                 "@keyframes flow{from{stroke-dashoffset:26}to{stroke-dashoffset:-430}}"
                 "@keyframes node{0%{transform:none;fill-opacity:1}30%,100%{fill-opacity:.35}}" + CALM % ".flow,.node")


def art_airforce():
    cx, cy = 300, 178
    out = "".join(f'<path d="M{cx-r} {cy}A{r} {r} 0 0 1 {cx+r} {cy}" fill="none" stroke="{LINE}" stroke-width="2"/>' for r in (45, 85, 125))
    out += "".join(f'<path d="M{cx} {cy}L{cx+250*math.cos(a):.0f} {cy-125*math.sin(a):.0f}" stroke="{LINE}"/>' for a in (math.pi/4, math.pi/2, 3*math.pi/4))
    out += f'<g class="sweep"><path d="M{cx} {cy}L{cx-124} {cy}A124 124 0 0 1 {cx-107} {cy-62}Z" fill="{BLUE}" fill-opacity=".28"/><path d="M{cx} {cy}L{cx-107} {cy-62}" stroke="{BLUE}" stroke-width="3"/></g>'
    for x, y, t in ((236, 122, .9), (318, 92, 2.2), (372, 138, 3.2)):
        out += f'<circle class="blip" cx="{x}" cy="{y}" r="6" fill="{BLUE}" style="--t:{t}s"/>'
    return out, (f".sweep{{transform-origin:{cx}px {cy}px;animation:sweep 5s linear infinite}}"
                 ".blip{animation:blip 5s ease-out var(--t) infinite}"
                 "@keyframes sweep{to{transform:rotate(150deg)}}@keyframes blip{0%{opacity:1}70%,100%{opacity:.25}}" + CALM % ".sweep,.blip")


def art_portfolio():
    rnd, out = random.Random(8), ""
    for i in range(70):
        a, r = rnd.uniform(0, 2 * math.pi), 18 + 215 * math.sqrt(rnd.random())
        out += f'<circle cx="{300 + r*math.cos(a):.1f}" cy="{118 + r*.24*math.sin(a):.1f}" r="{rnd.uniform(1.2, 3.2):.1f}" fill="{rnd.choice([VIOLET, VIOLET, TEXT, ORANGE])}" class="p" style="--t:-{rnd.uniform(0, 8):.1f}s;--x:{rnd.uniform(-34, 34):.0f}px;--y:{rnd.uniform(-22, 22):.0f}px"/>'
    return out + star(300, 118, 20), (".p{animation:drift 8s ease-in-out var(--t) infinite}"
                                      "@keyframes drift{50%{transform:translate(var(--x),var(--y))}}" + CALM % ".p")


def art_bookwise():
    rnd, out, x, i = random.Random(12), f'<path d="M36 176H564" stroke="{LINE}" stroke-width="4"/>', 44, 0
    picks = {3: 0, 7: 1, 10: 2, 14: 3, 17: 4}  # five books slide up: the app returns five matches
    while x < 536:
        wd, ht = rnd.randint(18, 28), rnd.randint(62, 90)
        hit = i in picks
        body = (f'<rect x="{x}" y="{174-ht}" width="{wd}" height="{ht}" rx="3" fill="{AMBER if hit else LINE}"/>'
                f'<path d="M{x+5} {186-ht}H{x+wd-5}" stroke="{BG}" stroke-width="3"/>')
        out += f'<g class="pick" style="--t:{picks[i]*.35:.2f}s">{body}</g>' if hit else body
        x, i = x + wd + 4, i + 1
    return out, (".pick{animation:pick 6s ease-in-out var(--t) infinite}"
                 "@keyframes pick{0%,12%,75%,100%{transform:none}25%,60%{transform:translateY(-16px)}}" + CALM % ".pick")


CARDS = [
    ("docusense", "DocuSense AI", ORANGE, art_docusense,
     ["Upload a PDF or TXT and get a summary,", "key phrases, sentiment, spoken audio", "and answers matched from the text."],
     "FastAPI / React / Firebase"),
    ("automl", "AutoML Pipeline", TEAL, art_automl,
     ["Give it a CSV and a target column. It", "cleans the data, trains several models", "and ranks them in an HTML report."],
     "Streamlit / scikit-learn / XGBoost"),
    ("airforce", "Airforce API", BLUE, art_airforce,
     ["REST API over trained models: classify", "an air system, or estimate how an air", "conflict between two countries ends."],
     "FastAPI / scikit-learn / pandas"),
    ("bookwise", "Bookwise", AMBER, art_bookwise,
     ["Name a book or pick genres and get the", "five best-rated matches, each with its", "authors, genre and summary."],
     "Python / pandas / Streamlit"),
    ("portfolio", "3D portfolio", VIOLET, art_portfolio,
     ["A particle world that follows your", "cursor, plus a resume search engine", "that runs entirely in the browser."],
     "Three.js / GSAP / Matter.js"),
]
for slug, title, col, art, lines, stack in CARDS:
    back, front = frame(600, 390, f"~/projects/{slug}")
    pic, css = art()
    body = back + pic + front + text(32, 232, title, 32, TEXT, weight=700)
    body += "".join(text(32, 268 + i * 29, escape(l), 22, "#c3cadb") for i, l in enumerate(lines))
    body += text(32, 366, stack, 21, col)
    svg(f"card-{slug}.svg", 600, 390, title, " ".join(lines) + " Built with " + stack.replace(" / ", ", ") + ".", css, body)


# ---------------------------------------------------------------- stack
STACK = [
    ("llm", ORANGE, ["RAG", "AI agents", "MCP", "LLM evaluation", "Prompt engineering", "LoRA", "BERT fine-tuning"]),
    ("tools", VIOLET, ["LangChain", "LangGraph", "LlamaIndex", "LangSmith", "Hugging Face", "OpenAI API", "Claude API", "Ollama", "vLLM"]),
    ("search", AMBER, ["FAISS", "Chroma", "Pinecone", "TF-IDF"]),
    ("ml", TEAL, ["PyTorch", "TensorFlow", "Keras", "scikit-learn", "XGBoost", "NLP", "Time series"]),
    ("data", BLUE, ["Statistics", "A/B testing", "Optimization", "pandas", "NumPy", "Spark", "Airflow", "Power BI"]),
    ("apps", ORANGE, ["FastAPI", "Flask", "Streamlit", "React", "Next.js", "Three.js", "Firebase"]),
    ("ops", TEAL, ["Docker", "CI/CD", "MLflow", "AWS", "Vercel", "Linux", "Git"]),
    ("code", AMBER, ["Python", "SQL", "NoSQL", "JavaScript", "Bash"]),
]


def stack_svg(name, w, mobile):
    fs, x0 = (25, 32) if mobile else (22, 52)
    y, body, k = 132, "", 0
    for label, col, items in STACK:
        body += text(x0, y + 30, label, fs, col, weight=700)
        left = x0 + (0 if mobile else 112)
        if mobile:
            y += 46
        x = left
        for it in items:
            cw = len(it) * fs * CW + 32
            if x + cw > w - x0 + 8:
                x, y = left, y + 58
            body += (f'<g class="in" style="--t:{.6 + k*.03:.2f}s"><rect class="chip" x="{x:.0f}" y="{y}" width="{cw:.0f}" height="46" rx="8" '
                     f'fill="{BAR}" stroke="{col}" stroke-opacity=".45" stroke-width="2" style="--t:{3 + k*.1:.2f}s"/>'
                     + text(x + cw / 2, y + 31, escape(it), fs, TEXT, anchor="middle") + "</g>")
            x += cw + 12
            k += 1
        y += 70
    h = y + 4
    back, front = frame(w, h, "dhruv@delhi: ~/stack")
    css = (f".chip{{animation:lit {k*.1+2:.1f}s ease-in-out var(--t) 2}}"
           "@keyframes lit{0%,12%,100%{stroke-opacity:.45}5%{stroke-opacity:1}}" + CALM % ".chip")
    svg(name, w, h, "Tech stack", ". ".join(", ".join(i) for _, _, i in STACK) + ".", css,
        back + front + typed(x0, 98, "ls skills/", 26 if mobile else 24, .1) + body)


stack_svg("stack.svg", 1200, False)
stack_svg("stack-mobile.svg", 640, True)

for f in sorted(OUT.glob("*.svg")):
    print(f"{f.name:24}{f.stat().st_size/1024:7.1f} KB")
