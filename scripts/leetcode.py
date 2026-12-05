"""Builds assets/leetcode.svg from public LeetCode stats. No login or password needed."""
import json, math, random, sys, datetime, urllib.request
from xml.sax.saxutils import escape

USER = "K_2007"
OUT = "assets/leetcode.svg"
IST = datetime.timezone(datetime.timedelta(hours=5, minutes=30))

def gql(query, variables):
    req = urllib.request.Request("https://leetcode.com/graphql",
        data=json.dumps({"query": query, "variables": variables}).encode(),
        headers={"Content-Type": "application/json", "Referer": "https://leetcode.com", "User-Agent": "Mozilla/5.0"})
    body = json.load(urllib.request.urlopen(req, timeout=30))
    if body.get("errors"):
        raise SystemExit(body["errors"])
    return body["data"]

def longest_streak(days):
    best = run = 0
    prev = None
    for d in sorted(days):
        run = run + 1 if prev is not None and d - prev == 1 else 1
        best, prev = max(best, run), d
    return best

def fetch():
    d = gql("""query($u:String!){allQuestionsCount{difficulty count}
      matchedUser(username:$u){profile{ranking}
        submitStats{acSubmissionNum{difficulty count submissions} totalSubmissionNum{difficulty submissions}}
        userCalendar{totalActiveDays activeYears}
        tagProblemCounts{fundamental{tagName problemsSolved} intermediate{tagName problemsSolved} advanced{tagName problemsSolved}}}
      recentAcSubmissionList(username:$u,limit:5){title timestamp}}""", {"u": USER})
    m = d["matchedUser"]
    days = set()
    for y in m["userCalendar"]["activeYears"]:
        c = gql("query($u:String!,$y:Int){matchedUser(username:$u){userCalendar(year:$y){submissionCalendar}}}", {"u": USER, "y": y})
        days |= {int(t) // 86400 for t in json.loads(c["matchedUser"]["userCalendar"]["submissionCalendar"])}
    ac = {x["difficulty"]: x for x in m["submitStats"]["acSubmissionNum"]}
    total = {x["difficulty"]: x["submissions"] for x in m["submitStats"]["totalSubmissionNum"]}
    tags = sum(m["tagProblemCounts"].values(), [])
    return {
        "all": {x["difficulty"]: x["count"] for x in d["allQuestionsCount"]},
        "solved": {k: v["count"] for k, v in ac.items()},
        "accepted": ac["All"]["submissions"], "submitted": total["All"],
        "rank": m["profile"]["ranking"],
        "active": m["userCalendar"]["totalActiveDays"], "streak": longest_streak(days),
        "topics": [[t["tagName"], t["problemsSolved"]] for t in sorted(tags, key=lambda t: -t["problemsSolved"])[:5]],
        "recent": [[r["title"], int(r["timestamp"])] for r in d["recentAcSubmissionList"]],
    }

def build(s):
    random.seed(11)
    W, H = 880, 800
    o = []
    a = o.append
    def text(x, y, t, size, fill="#f4f9ff", anchor="start", weight=400, extra=""):
        a(f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" font-weight="{weight}" {extra}>{escape(str(t))}</text>')
    a(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="LeetCode stats for {USER}: {s["solved"]["All"]} problems solved">')
    a('<style>text{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}.tw{animation:tw 3s ease-in-out infinite}@keyframes tw{50%{opacity:.1}}.spin{animation:sp linear infinite}@keyframes sp{to{stroke-dashoffset:-1000}}.fl{animation:fl 6s ease-in-out infinite}@keyframes fl{50%{transform:translateY(-6px)}}.pu{transform-origin:440px 235px;animation:pu 4s ease-in-out infinite}@keyframes pu{50%{transform:scale(1.12);opacity:.7}}</style>')
    a('<defs><radialGradient id="halo"><stop offset=".4" stop-color="#bfe0ff"/><stop offset=".62" stop-color="#4d8fe0" stop-opacity=".45"/><stop offset="1" stop-color="#4d8fe0" stop-opacity="0"/></radialGradient>'
      '<radialGradient id="hole"><stop offset=".75" stop-color="#000"/><stop offset="1" stop-color="#0b1a33"/></radialGradient>'
      '<linearGradient id="disk"><stop offset="0" stop-color="#c9895f" stop-opacity="0"/><stop offset=".25" stop-color="#c9895f"/><stop offset=".5" stop-color="#fff"/><stop offset=".75" stop-color="#bfe0ff"/><stop offset="1" stop-color="#4d8fe0" stop-opacity="0"/></linearGradient>'
      '<linearGradient id="glass" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#1b2a4a"/><stop offset="1" stop-color="#090f1f"/></linearGradient>')
    for n, c1, c2 in (("e", "#8dffd0", "#0c7a55"), ("m", "#ffe08a", "#a86400"), ("h", "#ff9c9c", "#8e1230")):
        a(f'<radialGradient id="{n}" cx=".32" cy=".28" r=".8"><stop offset="0" stop-color="#fff"/><stop offset=".25" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/></radialGradient>')
    a(f'</defs><rect width="{W}" height="{H}" rx="16" fill="#04060d"/>')
    for _ in range(130):
        a(f'<circle class="tw" cx="{random.randint(8,872)}" cy="{random.randint(8,792)}" r="{random.choice([.6,.8,1,1.4])}" fill="#bfe0ff" style="animation-delay:-{random.random()*3:.2f}s"/>')
    text(32, 42, "LEETCODE // ORBIT", 20, weight=800, extra='letter-spacing="3"')
    text(848, 42, f'@{USER} · updated {datetime.datetime.now(IST):%d %b %Y}', 12, "#7f9cc4", "end")

    cx, cy = 440, 235
    def planet(key, label, grad, color, phase):
        n = 48
        pos, sc, back, front = [], [], [], []
        for i in range(n + 1):
            t = math.radians(phase + 360 * i / n)
            x, y, r = 300 * math.cos(t), 110 * math.sin(t), math.radians(-8)
            pos.append(f'{cx + x*math.cos(r) - y*math.sin(r):.1f} {cy + 8 + x*math.sin(r) + y*math.cos(r):.1f}')
            sc.append(f'{.95 + .25*math.sin(t):.3f}')
            isfront = math.sin(t) >= 0
            front.append("1" if isfront else "0"); back.append("0" if isfront else ".75")
        def layer(op):
            a(f'<g opacity="{op[0]}"><animate attributeName="opacity" values="{";".join(op)}" calcMode="discrete" keyTimes="{";".join(f"{i/(n+1):.4f}" for i in range(n+1))}" dur="18s" repeatCount="indefinite"/>'
              f'<g transform="translate({pos[0]})"><animateTransform attributeName="transform" type="translate" values="{";".join(pos)}" dur="18s" repeatCount="indefinite"/>'
              f'<g transform="scale({sc[0]})"><animateTransform attributeName="transform" type="scale" values="{";".join(sc)}" dur="18s" repeatCount="indefinite"/>')
            a(f'<circle r="25" fill="url(#{grad})"/><ellipse rx="40" ry="9" fill="none" stroke="{color}" stroke-opacity=".7" stroke-width="1.5" transform="rotate(-18)" stroke-dasharray="70 12"/>')
            a(f'<rect x="-52" y="31" width="104" height="36" rx="8" fill="#060b17" fill-opacity=".9" stroke="{color}" stroke-opacity=".6"/>')
            text(0, 45, label, 10, color, "middle", 700, 'letter-spacing="2"')
            text(0, 61, f'{s["solved"][key]} / {s["all"][key]}', 12, anchor="middle", weight=700)
            a('</g></g></g>')
        return lambda which: layer(back if which == "back" else front)
    planets = [planet("Easy", "EASY", "e", "#4be3a4", 160), planet("Medium", "MEDIUM", "m", "#ffc233", 40), planet("Hard", "HARD", "h", "#ff5d6c", 280)]
    a(f'<ellipse cx="{cx}" cy="{cy+8}" rx="300" ry="110" transform="rotate(-8 {cx} {cy+8})" fill="none" stroke="#4d8fe0" stroke-opacity=".35" stroke-dasharray="3 8"/>')
    for p in planets: p("back")
    a(f'<circle class="pu" cx="{cx}" cy="{cy}" r="150" fill="url(#halo)"/>')
    for k, (rx, w) in enumerate(((112, 10), (124, 4), (136, 2))):
        a(f'<path d="M{cx-rx},{cy+46} C{cx-rx+20},{cy-rx-30} {cx+rx-20},{cy-rx-30} {cx+rx},{cy+46}" fill="none" stroke="url(#disk)" stroke-width="{w}" opacity="{.8-.2*k}" class="spin" stroke-dasharray="180 14 90 8" style="animation-duration:{9+k*4}s"/>')
    a(f'<circle cx="{cx}" cy="{cy}" r="88" fill="url(#hole)" stroke="#dff0ff" stroke-width="2.5"/>')
    text(cx, cy + 8, s["solved"]["All"], 58, anchor="middle", weight=800)
    text(cx, cy + 30, f'of {s["all"]["All"]} solved', 12, "#9fc3ee", "middle")
    for k in range(7):
        rx, ry = 120 + k*13, 9 + k*3.4
        a(f'<path d="M{cx-rx},{cy+48} A{rx},{ry} 0 0 0 {cx+rx},{cy+48}" fill="none" stroke="url(#disk)" stroke-width="{7-k*.8:.1f}" opacity="{1-k*.12:.2f}" class="spin" stroke-dasharray="{120+k*20} 12 60 6" style="animation-duration:{5+k*1.5}s"/>')
    for p in planets: p("front")

    def card(x, y, w, h, delay):
        a(f'<g class="fl" style="animation-delay:-{delay}s">')
        for k in range(6, 0, -1):
            a(f'<rect x="{x+k}" y="{y+k}" width="{w}" height="{h}" rx="12" fill="#12305c" opacity="{.5-k*.05:.2f}"/>')
        a(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="url(#glass)" stroke="#4d8fe0" stroke-opacity=".55"/>')
    y = 448
    acc = 100 * s["accepted"] / max(1, s["submitted"])
    card(32, y, 190, 122, 0); text(48, y+24, "ACCEPTANCE", 11, "#7f9cc4")
    a(f'<circle cx="127" cy="{y+68}" r="34" fill="none" stroke="#1e2c4a" stroke-width="7"/><circle cx="127" cy="{y+68}" r="34" fill="none" stroke="#4be3a4" stroke-width="7" stroke-linecap="round" pathLength="100" stroke-dasharray="{acc:.1f} 100" transform="rotate(-90 127 {y+68})"><animate attributeName="stroke-dasharray" values="0 100;{acc:.1f} 100;{acc:.1f} 100" keyTimes="0;.25;1" dur="9s" repeatCount="indefinite"/></circle>')
    text(127, y+73, f"{acc:.1f}%", 14, anchor="middle", weight=800)
    text(127, y+115, f'{s["accepted"]} / {s["submitted"]} submissions', 10, "#7f9cc4", "middle"); a('</g>')
    for i, (title, value, sub, color) in enumerate((("GLOBAL RANK", f'{s["rank"]:,}', "on LeetCode", "#bfe0ff"), ("ACTIVE DAYS", s["active"], "past year", "#5ab4ff"), ("MAX STREAK", s["streak"], "days in a row", "#c9895f"))):
        x = 242 + i*206
        card(x, y, 188, 122, 1.5*(i+1)); text(x+16, y+24, title, 11, "#7f9cc4")
        text(x+94, y+78, value, 34, color, "middle", 800); text(x+94, y+104, sub, 11, "#7f9cc4", "middle"); a('</g>')

    y = 592
    card(32, y, 400, 184, 2); text(50, y+26, "TOP TOPICS", 11, "#7f9cc4")
    top = max([v for _, v in s["topics"]] or [1])
    for i, (name, v) in enumerate(s["topics"]):
        yy, w = y+44+i*27, max(6, 180*v/top)
        text(50, yy+12, name, 12)
        a(f'<g><path d="M185,{yy+2} l7,-6 h{w:.0f} l-7,6z" fill="#9fd0ff"/><path d="M{185+w:.0f},{yy+2} l7,-6 v13 l-7,6z" fill="#244f8c"/><rect x="185" y="{yy+2}" width="{w:.0f}" height="13" fill="#4d8fe0"><animate attributeName="width" values="0;{w:.0f};{w:.0f}" keyTimes="0;.2;1" dur="9s" repeatCount="indefinite"/></rect></g>')
        text(414, yy+13, v, 12, anchor="end", weight=700)
    a('</g>')
    card(452, y, 390, 184, 4); text(470, y+26, "RECENTLY SOLVED", 11, "#7f9cc4")
    for i, (title, ts) in enumerate(s["recent"][:5]):
        yy = y+55+i*27
        t = title if len(title) <= 32 else title[:31] + "…"
        a(f'<circle class="tw" cx="474" cy="{yy-4}" r="4" fill="#4be3a4" style="animation-delay:-{i*.5}s"/>')
        text(488, yy, t, 12); text(826, yy, datetime.datetime.fromtimestamp(ts, IST).strftime("%d %b"), 11, "#7f9cc4", "end")
    a('</g></svg>')
    return "".join(o)

if __name__ == "__main__":
    stats = json.load(open(sys.argv[1])) if len(sys.argv) > 1 else fetch()
    svg = build(stats)
    open(OUT, "w", encoding="utf-8").write(svg)
    print("wrote", OUT, stats["solved"]["All"])
