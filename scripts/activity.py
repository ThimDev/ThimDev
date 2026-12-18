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
COLORS = ["#181C21", "#1C3A57", "#2A68A3", "#4C9BE0", "#9AD5FF"]
MONTHS = ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."]


def font(n, w, f):
    with open(os.path.join(HERE, "fonts", f), "rb") as fh:
        return "@font-face{font-family:'%s';font-weight:%s;src:url(data:font/woff2;base64,%s) format('woff2')}" % (n, w, base64.b64encode(fh.read()).decode())


W, H = 1000, 250
cell, gap = 13, 4
weeks = cal["weeks"][-53:]
x0 = (W - (len(weeks) * (cell + gap) - gap)) / 2
y0 = 96
cells, labels = [], []
last_month = None
for wi, wk in enumerate(weeks):
    x = x0 + wi * (cell + gap)
    for d in wk["contributionDays"]:
        dt = datetime.date.fromisoformat(d["date"])
        y = y0 + ((dt.weekday() + 1) % 7) * (cell + gap)
        lv = LEVEL.get(d["contributionLevel"], 0)
        st = f' style="animation:in .5s ease-out {0.15 + wi*0.018:.2f}s backwards"' if lv else ""
        cells.append(f'<rect x="{x:.1f}" y="{y}" width="{cell}" height="{cell}" rx="3" fill="{COLORS[lv]}"{st}><title>{d["date"]} : {d["contributionCount"]}</title></rect>')
    m = datetime.date.fromisoformat(wk["contributionDays"][0]["date"]).month
    if m != last_month and wi < len(weeks) - 2:
        if last_month is not None:
            labels.append(f'<text x="{x:.1f}" y="{y0 - 9}" class="m" font-size="10" fill="#6B737E">{MONTHS[m-1]}</text>')
        last_month = m

total = cal["totalContributions"]
today = datetime.date.today().strftime("%d.%m.%Y")
legend = "".join(f'<rect x="{W - 150 + i*17}" y="{H - 34}" width="{cell}" height="{cell}" rx="3" fill="{c}"/>' for i, c in enumerate(COLORS))

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" fill="none" role="img" aria-label="{total} contributions sur un an">
<title>{total} contributions sur un an</title><defs><style>{font("G", 400, "geist-sans-latin-400-normal.woff2")}{font("G", 600, "geist-sans-latin-600-normal.woff2")}{font("M", 500, "jetbrains-mono-latin-500-normal.woff2")}
.g4{{font-family:'G',Helvetica,Arial,sans-serif;font-weight:400}}.g6{{font-family:'G',Helvetica,Arial,sans-serif;font-weight:600;letter-spacing:-.03em}}.m{{font-family:'M',ui-monospace,monospace;font-weight:500;letter-spacing:.06em}}
@keyframes in{{from{{opacity:0}}}}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>
<clipPath id="c"><rect width="{W}" height="{H}" rx="20"/></clipPath></defs>
<g clip-path="url(#c)"><rect width="{W}" height="{H}" fill="#0E1013"/>
<text x="{x0:.1f}" y="52" class="g6" font-size="22" fill="#F2F4F7">{total} contributions</text>
<text x="{W - x0:.1f}" y="52" text-anchor="end" class="g4" font-size="14" fill="#8A929D">sur les 12 derniers mois</text>
{"".join(cells)}{"".join(labels)}
<text x="{x0:.1f}" y="{H - 23}" class="m" font-size="10" fill="#6B737E">MAJ {today}</text>
<text x="{W - 160}" y="{H - 23}" text-anchor="end" class="m" font-size="10" fill="#6B737E">moins</text>{legend}<text x="{W - 63}" y="{H - 23}" class="m" font-size="10" fill="#6B737E">plus</text>
</g><rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="20" stroke="#1F242B" fill="none"/></svg>
'''
with open(OUT, "w", encoding="utf-8", newline="\n") as f:
    f.write(svg)
print(total)
