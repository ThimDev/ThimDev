import os, json, base64, datetime, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "assets", "activity.svg")
LOGIN = os.environ.get("GH_LOGIN", "ThimDev")
TOKEN = os.environ["GH_TOKEN"]

QUERY = """query($l:String!){user(login:$l){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount contributionLevel}}}}}}"""

req = urllib.request.Request("https://api.github.com/graphql", data=json.dumps({"query": QUERY, "variables": {"l": LOGIN}}).encode(),
                             headers={"Authorization": f"bearer {TOKEN}", "Content-Type": "application/json", "User-Agent": "profile-activity"})
cal = json.load(urllib.request.urlopen(req))["data"]["user"]["contributionsCollection"]["contributionCalendar"]

LEVEL = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}
COLORS = ["#171B20", "#1C3A57", "#2A68A3", "#4C9BE0", "#9AD5FF"]
MONTHS = ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."]
TXT, SUB, DIM, SKY = "#F2F4F7", "#8A929D", "#5F6670", "#7CC8FF"


def font(n, w, f):
    with open(os.path.join(HERE, "fonts", f), "rb") as fh:
        return "@font-face{font-family:'%s';font-weight:%s;src:url(data:font/woff2;base64,%s) format('woff2')}" % (n, w, base64.b64encode(fh.read()).decode())


days = [d for wk in cal["weeks"] for d in wk["contributionDays"]]
active = sum(1 for d in days if d["contributionCount"] > 0)
best = run = 0
for d in days:
    run = run + 1 if d["contributionCount"] > 0 else 0
    best = max(best, run)
total = cal["totalContributions"]

W, H = 1000, 306
cell, gap = 13, 4
weeks = cal["weeks"][-53:]
x0 = (W - (len(weeks) * (cell + gap) - gap)) / 2
y0 = 136
cells, labels = [], []
last = None
for wi, wk in enumerate(weeks):
    x = x0 + wi * (cell + gap)
    for d in wk["contributionDays"]:
        dt = datetime.date.fromisoformat(d["date"])
        y = y0 + ((dt.weekday() + 1) % 7) * (cell + gap)
        lv = LEVEL.get(d["contributionLevel"], 0)
        st = f' style="animation:in .5s ease-out {0.2 + wi*0.018:.2f}s backwards"' if lv else ""
        cells.append(f'<rect x="{x:.1f}" y="{y}" width="{cell}" height="{cell}" rx="3.5" fill="{COLORS[lv]}"{st}><title>{d["date"]} : {d["contributionCount"]}</title></rect>')
    m = datetime.date.fromisoformat(wk["contributionDays"][0]["date"]).month
    if m != last:
        if last is not None and wi < len(weeks) - 2:
            labels.append(f'<text x="{x:.1f}" y="{y0 - 10}" class="m" font-size="10" fill="{DIM}">{MONTHS[m-1]}</text>')
        last = m

stats = [(str(total), "contributions"), (str(active), "jours actifs"), (str(best), "meilleure série")]
sx = W - x0
st_svg = ""
for i, (v, l) in enumerate(reversed(stats)):
    x = sx - i * 150
    st_svg += f'<text x="{x:.1f}" y="62" text-anchor="end" class="d6" font-size="26" fill="{SKY}" style="animation:up .7s {0.1 + i*0.08:.2f}s backwards">{v}</text>'
    st_svg += f'<text x="{x:.1f}" y="84" text-anchor="end" class="b4" font-size="13" fill="{SUB}">{l}</text>'

today = datetime.date.today().strftime("%d.%m.%Y")
legend = "".join(f'<rect x="{W - x0 - 118 + i*17:.1f}" y="{H - 38}" width="{cell}" height="{cell}" rx="3.5" fill="{c}"/>' for i, c in enumerate(COLORS))

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" fill="none" role="img" aria-label="{total} contributions sur un an">
<title>{total} contributions sur un an</title><defs><style>{font("D", 600, "unbounded-latin-600-normal.woff2")}{font("B", 400, "onest-latin-400-normal.woff2")}{font("M", 500, "jetbrains-mono-latin-500-normal.woff2")}
.d6{{font-family:'D',Helvetica,Arial,sans-serif;font-weight:600;letter-spacing:-.03em}}.b4{{font-family:'B',Helvetica,Arial,sans-serif;font-weight:400}}.m{{font-family:'M',ui-monospace,monospace;font-weight:500;letter-spacing:.06em}}
@keyframes in{{from{{opacity:0}}}}@keyframes up{{from{{opacity:0;transform:translateY(10px)}}}}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>
<radialGradient id="gl" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" gradientTransform="translate({W} 0) scale(520 260)"><stop offset="0" stop-color="{SKY}" stop-opacity=".09"/><stop offset="1" stop-color="{SKY}" stop-opacity="0"/></radialGradient>
<clipPath id="c"><rect width="{W}" height="{H}" rx="20"/></clipPath></defs>
<g clip-path="url(#c)"><rect width="{W}" height="{H}" fill="#0E1013"/><rect width="{W}" height="{H}" fill="url(#gl)"/>
<text x="{x0:.1f}" y="66" class="d6" font-size="20" fill="{TXT}">Activité</text>
<text x="{x0 + 1:.1f}" y="88" class="b4" font-size="13" fill="{SUB}">12 derniers mois sur GitHub</text>
{st_svg}{"".join(labels)}{"".join(cells)}
<text x="{x0:.1f}" y="{H - 27}" class="m" font-size="10" fill="{DIM}">MAJ {today}</text>
<text x="{W - x0 - 126:.1f}" y="{H - 28}" text-anchor="end" class="m" font-size="10" fill="{DIM}">moins</text>{legend}<text x="{W - x0 - 28:.1f}" y="{H - 28}" class="m" font-size="10" fill="{DIM}">plus</text>
</g><rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="20" stroke="#1F242B" fill="none"/></svg>
'''
with open(OUT, "w", encoding="utf-8", newline="\n") as f:
    f.write(svg)
print(total, active, best)
