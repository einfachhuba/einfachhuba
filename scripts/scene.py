"""Draws the landscape at the top of the README. Everything in it is data.

Mountains: elevation profiles of real hikes (data/tours.json, new ones arrive from my home lab).
Jungle: one plant per week of GitHub contributions, one leaf per active day.
Needs only the standard library. With GITHUB_TOKEN set, contributions are refreshed first.
"""
import json
import math
import os
import pathlib
import random
import re
import urllib.request
from html import escape

ROOT = pathlib.Path(__file__).resolve().parent.parent
LOGIN = "einfachhuba"
THEMES = {
    "light": dict(sky=["#f3d9cf", "#f8e8d8", "#fbf3e8"], ink="#2b2926", muted="#574f49", kw="#7a2430", tb="#83540f",
                  ridges=["#d9b3ab", "#b9807d", "#8d4b52"], ground="#5d6b48", ground2="#46543a", road="#4b4543",
                  dash="#f3e6d2", greens=["#3f6b45", "#5a8a4e", "#2f5a48", "#7a9a4a"], panel="#f7f3ee", line="#dfd8d0",
                  sun="#e9a65a", star="#ffffff", cloud="#ffffff", wall="#6b2a33", roof="#3b2326", snow="#fff6ee"),
    "dark": dict(sky=["#0f1020", "#221a2c", "#4a2430"], ink="#f4ede7", muted="#c6bbb4", kw="#e0909a", tb="#d4b277",
                 ridges=["#3d2a3c", "#2e2030", "#211823"], ground="#16211a", ground2="#101812", road="#1b1a1d",
                 dash="#8f8068", greens=["#2f6b4a", "#4d8a55", "#24564a", "#74904a"], panel="#141211", line="#332e2b",
                 sun="#efe3c8", star="#f6e7c4", cloud="#5a4456", wall="#3a1f26", roof="#120d10", snow="#cbb9c4"),
}


def refresh_contributions(token: str) -> None:
    query = ("query($l:String!){user(login:$l){contributionsCollection{contributionCalendar"
             "{totalContributions weeks{contributionDays{contributionCount}}}}}}")
    request = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": {"l": LOGIN}}).encode(),
        headers={"Authorization": f"bearer {token}", "User-Agent": "profile-readme"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        calendar = json.load(response)["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    weeks = [[d["contributionCount"] for d in w["contributionDays"]] for w in calendar["weeks"]]
    data = {"total": calendar["totalContributions"], "weeks": [[sum(w), sum(c > 0 for c in w)] for w in weeks]}
    (ROOT / "data/contributions.json").write_text(json.dumps(data, separators=(",", ":")), encoding="utf-8")


def n(value: float) -> str:
    return f"{value:.1f}".rstrip("0").rstrip(".")


class Scene:
    def __init__(self, theme: str, narrow: bool, tours: dict, contributions: dict):
        self.theme, self.c, self.narrow = theme, THEMES[theme], narrow
        self.tours, self.contributions = tours, contributions
        self.w, self.h = (440, 400) if narrow else (880, 440)
        self.horizon, self.road = self.h - 118, self.h - 40
        self.out: list[str] = []
        self.rng = random.Random(7)

    def add(self, *parts: str) -> None:
        self.out.extend(parts)

    def text(self, x, y, s, size, color, cls="m", extra=""):
        self.add(f'<text x="{n(x)}" y="{n(y)}" class="{cls}" font-size="{size}" fill="{self.c[color]}" {extra}>{escape(s)}</text>')

    # --- sky -------------------------------------------------------------
    def sky(self):
        c, w = self.c, self.w
        stops = "".join(f'<stop offset="{o}" stop-color="{s}"/>' for o, s in zip((0, .55, 1), c["sky"]))
        self.add(f'<linearGradient id="sky" x2="0" y2="1">{stops}</linearGradient>'
                 f'<rect width="{w}" height="{self.h}" fill="url(#sky)"/>')
        if self.theme == "dark":
            for i in range(46 if self.narrow else 90):
                x, y = self.rng.uniform(4, w - 4), self.rng.uniform(4, self.horizon - 110)
                self.add(f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(self.rng.choice((.7, .9, 1.4)))}" fill="{c["star"]}" '
                         f'class="tw" style="animation-delay:-{n(self.rng.uniform(0, 5))}s"/>')
        sx, sy, r = (w - 70, 60, 24) if self.narrow else (w - 120, 82, 34)
        self.add(f'<circle cx="{sx}" cy="{sy}" r="{r*2.1}" fill="{c["sun"]}" opacity=".14" class="glow"/>'
                 f'<circle cx="{sx}" cy="{sy}" r="{r}" fill="{c["sun"]}"/>')
        if self.theme == "dark":
            self.add(f'<circle cx="{sx-r*.3}" cy="{sy-r*.25}" r="{r*.2}" fill="#d9c9a6"/>'
                     f'<circle cx="{sx+r*.35}" cy="{sy+r*.3}" r="{r*.27}" fill="#d9c9a6"/>')
        # Mars, for the master's thesis
        mx, my = (w - 132, 34) if self.narrow else (w - 232, 46)
        self.add(f'<g opacity="{.95 if self.theme == "dark" else .75}"><circle cx="{mx}" cy="{my}" r="9" fill="#c4603a"/>'
                 f'<path d="M{mx-8} {my-2}q8 4 16 -1M{mx-6} {my+4}q6 2 11 0" stroke="#8f3d22" stroke-width="1.6" fill="none"/>'
                 f'<ellipse cx="{mx+1}" cy="{my-7.4}" rx="3.4" ry="1.2" fill="#f3ddcd"/></g>')
        for i, (y, scale, seconds) in enumerate(((122, 1, 95), (112, .7, 130), (158, .8, 110))):
            x = w * (.62, .3, .12)[i]
            self.add(f'<g class="drift" style="--w:{w+260}px;--x:{n(-x-130)}px;animation-duration:{seconds}s;'
                     f'animation-delay:-{n(seconds*(x+130)/(w+260))}s"><path transform="translate({n(x)} {y}) scale({scale})" '
                     f'd="M-46 8a13 13 0 0 1 12-15a20 20 0 0 1 36-7a15 15 0 0 1 25 9a9 9 0 0 1 9 13z" '
                     f'fill="{c["cloud"]}" opacity="{.35 if self.theme == "dark" else .7}"/></g>')

    # --- hikes -----------------------------------------------------------
    def mountains(self):
        ranked = sorted(self.tours["tours"], key=lambda t: -max(t["p"]))
        rows = [ranked[:9], ranked[9:17], ranked[17:40]]  # the rest still counts, but would only be clutter
        shrink = min(1, 100 / max(ranked[0]["p"]))  # keeps a very high peak inside the picture
        base = self.horizon + 14
        focus = .62
        for row, (tours, scale) in enumerate(zip(rows, (1.72, 2.1, 3.1))):
            scale *= shrink
            slots = sorted(range(len(tours)), key=lambda i: abs((i + .5) / len(tours) - focus))
            step = self.w / len(tours)
            for tour, slot in sorted(zip(tours, slots), key=lambda z: -z[1]):
                width = step * 1.75 * (.8 + tour["w"] / 90)
                x0 = (slot + .5) * step - width / 2
                pts = [(x0 + width * k / (len(tour["p"]) - 1), base - p * scale) for k, p in enumerate(tour["p"])]
                left, right = (width * .15 + tour["p"][k] * scale * .75 for k in (0, -1))  # foothills
                line = " ".join(f"L{n(x)} {n(y)}" for x, y in pts)
                d = f"M{n(x0-left)} {base}{line}L{n(x0+width+right)} {base}V{base+40}H{n(x0-left)}Z"
                self.add(f'<path d="{d}" fill="{self.c["ridges"][row]}" stroke="{self.c["snow"]}" '
                         f'stroke-opacity="{(.6, .3, .16)[row]}" stroke-width="1" stroke-linejoin="round"/>')
                if tour is ranked[0]:
                    peak = min(pts, key=lambda p: p[1])
            if row == 0:
                x, y = peak
                self.add(f'<path d="M{n(x)} {n(y)}v-20" stroke="{self.c["ink"]}" stroke-width="1.4"/>'
                         f'<path class="flag" d="M{n(x)} {n(y-20)}l15 4.5l-15 4.5z" fill="{self.c["kw"]}"/>')
                self.text(x + 19, y - 11, f'{self.tours["highest_m"]:,} m', 12, "ink")

    # --- home lab --------------------------------------------------------
    def cabin(self):
        c, x, y = self.c, (34 if self.narrow else 196), self.horizon + 2
        lamps = ""
        for r in range(4):
            for k in range(4):
                color = ("#6fe08c", "#6fe08c", "#f0c060", "#7fc4ff")[(r * 3 + k) % 4]
                lamps += (f'<circle cx="{x+15+k*6}" cy="{y+12.5+r*7}" r="1.5" fill="{color}" class="led" '
                          f'style="animation-delay:-{n(self.rng.uniform(0, 2))}s;animation-duration:{n(self.rng.uniform(.7, 2.2))}s"/>')
        smoke = "".join(f'<circle cx="{x+53}" cy="{y-20}" r="4" fill="{c["cloud"]}" class="smoke" style="animation-delay:-{i*1.4}s"/>'
                        for i in range(3))
        glow = "#ffd98a" if self.theme == "dark" else "#fbe7bd"
        self.add(f'{smoke}<path d="M{x+49} {y-19}h8v20h-8z" fill="{c["roof"]}"/><path d="M{x} {y}h70v42h-70z" fill="{c["wall"]}"/>'
                 f'<path d="M{x-8} {y+2}l43 -27l43 27z" fill="{c["roof"]}"/><rect x="{x+9}" y="{y+7}" width="30" height="31" rx="2" fill="#15161a"/>'
                 + "".join(f'<path d="M{x+11} {y+16+r*7}h26" stroke="#34363d"/>' for r in range(3)) + lamps
                 + f'<rect x="{x+48}" y="{y+13}" width="14" height="14" rx="1" fill="{glow}"/>'
                   f'<path d="M{x+55} {y+13}v14M{x+48} {y+20}h14" stroke="{c["roof"]}"/>')

    # --- jungle ----------------------------------------------------------
    def leaf(self, x, y, angle, length, width, color):
        return (f'<path transform="translate({n(x)} {n(y)}) rotate({n(angle)})" fill="{color}" '
                f'd="M0 0C{n(length*.3)} {n(-width)} {n(length*.75)} {n(-width*.8)} {n(length)} 0C{n(length*.75)} {n(width*.8)} {n(length*.3)} {n(width)} 0 0Z"/>')

    def plant(self, i, x, y, height, leaves):
        rng, greens = self.rng, self.c["greens"]
        color, other = greens[i % 4], greens[(i + 1) % 4]
        if not leaves:  # quiet week: a seedling
            body = self.leaf(x, y, -140, 6, 1.8, color) + self.leaf(x, y, -40, 6, 1.8, color)
        elif i % 4 == 0:  # palm
            body = f'<path d="M{n(x)} {n(y)}q{n(rng.uniform(-6, 6))} {n(-height*.4)} 0 {n(-height*.72)}" stroke="#7b5a3c" stroke-width="{n(2+height/40)}" fill="none"/>'
            for k in range(leaves + 2 if leaves > 1 else 3):
                a = -90 + (k - (leaves + 1) / 2) * 200 / (leaves + 2)
                body += self.leaf(x, y - height * .72, a, height * .48 + 4, 2 + height * .05, (color, other)[k % 2])
        elif i % 4 == 1:  # sansevieria
            body = ""
            for k in range(leaves):
                a = -90 + (k - (leaves - 1) / 2) * 11
                body += self.leaf(x + (k - (leaves - 1) / 2) * 2.4, y, a, height * (1 - .09 * abs(k - (leaves - 1) / 2)), 2.5 + height * .035, (color, other)[k % 2])
        elif i % 4 == 2:  # monstera
            body = ""
            for k in range(leaves):
                a = math.radians(-90 + (k - (leaves - 1) / 2) * 130 / max(leaves, 2))
                r = height * (.72 + .2 * (k % 2))
                ex, ey, s = x + math.cos(a) * r, y + math.sin(a) * r, 4 + height * .15
                body += (f'<path d="M{n(x)} {n(y)}Q{n(x)} {n((y+ey)/2)} {n(ex)} {n(ey)}" stroke="{color}" stroke-width="1.6" fill="none"/>'
                         f'<g transform="translate({n(ex)} {n(ey)}) rotate({n(math.degrees(a)+90)}) scale({n(s/10)})">'
                         f'<path d="M0 5C-13 9 -13 -7 0 -14C13 -7 13 9 0 5Z" fill="{(color, other)[k % 2]}"/>'
                         f'<path d="M0 4V-10M-9 -1l5 -1M9 -1l-5 -1M-8 3.5l4 -2M8 3.5l-4 -2" stroke="{self.c["ground2"]}" stroke-width="1.3"/></g>')
        else:  # rubber plant
            body = f'<path d="M{n(x)} {n(y)}v{n(-height*.85)}" stroke="{color}" stroke-width="2"/>'
            for k in range(leaves):
                ly = y - height * (.22 + .66 * k / max(leaves - 1, 1))
                body += self.leaf(x, ly, -28 if k % 2 else -152, 7 + height * .24, 2 + height * .07, (color, other)[k % 2])
            body += self.leaf(x, y - height * .8, -90, 5 + height * .16, 1.5 + height * .04, color)
        self.add(f'<g class="sway" style="transform-origin:{n(x)}px {n(y)}px;animation-duration:{n(rng.uniform(3.4, 6))}s;'
                 f'animation-delay:-{n(rng.uniform(0, 6))}s">{body}</g>')

    def jungle(self):
        c, w, top = self.c, self.w, self.horizon
        self.add(f'<path d="M0 {top+22}Q{w*.25} {top-6} {w*.5} {top+18}T{w} {top+10}V{self.h}H0Z" fill="{c["ground"]}"/>')
        self.cabin()
        weeks = self.contributions["weeks"][-26 if self.narrow else -53:]
        peak = max(max(total for total, _ in weeks), 1)
        step = (w - 24) / len(weeks)
        plants = []
        for i, (total, days) in enumerate(weeks):
            y = self.road - 8 - (i * 7 % 5) * 5
            plants.append((y, i, 12 + step * (i + .5), 14 + 92 * math.sqrt(total / peak), days))
        for y, i, x, height, days in sorted(plants):
            self.plant(i, x, y, height, days)
        self.add(f'<path d="M0 {self.road-9}Q{w*.3} {self.road-15} {w*.55} {self.road-8}T{w} {self.road-10}V{self.h}H0Z" fill="{c["ground2"]}"/>')

    # --- MX-5 with a lion at the wheel ------------------------------------
    def car(self):
        c, y = self.c, self.road
        self.add(f'<rect y="{y}" width="{self.w}" height="40" fill="{c["road"]}"/>'
                 f'<path class="dash" d="M-60 {y+30}H{self.w+60}" stroke="{c["dash"]}" stroke-width="2.4" stroke-dasharray="26 20"/>')
        spokes = "".join(f'<path d="M0 0L{n(6*math.cos(a))} {n(6*math.sin(a))}" stroke="#8b8f96" stroke-width="1"/>'
                         for a in (k * math.tau / 7 for k in range(7)))
        wheel = f'<circle r="8.6" fill="#17171a"/><circle r="6" fill="#f3f1ec"/><g class="wheel">{spokes}</g><circle r="1.6" fill="#8b8f96"/>'
        mane = "".join(f'<circle cx="{n(47+8.4*math.cos(a))}" cy="{n(-3+8.4*math.sin(a))}" r="3.5" fill="#a8672c"/>'
                       for a in (k * math.tau / 10 for k in range(10)))
        beam = ""
        if self.theme == "dark":
            beam = ('<linearGradient id="beam"><stop stop-color="#ffe9a8" stop-opacity=".6"/><stop offset="1" stop-color="#ffe9a8" stop-opacity="0"/></linearGradient>'
                    '<path d="M100 14L190 4V34L100 19Z" fill="url(#beam)"/>')
        start = self.w * (.3 if self.narrow else .42)
        self.add(f'<g class="car" style="--a:{n(-start-150)}px;--b:{n(self.w-start+30)}px"><g transform="translate({n(start)} {y-6})"><g class="bump">{beam}'
                 f'<path d="M26 12Q15 -2 34 -4" stroke="#a8672c" stroke-width="0" fill="none"/>'
                 f'<g class="mane">{mane}</g><circle cx="47" cy="-3" r="7.6" fill="#e2a75c"/><circle cx="41.5" cy="-10" r="2.4" fill="#e2a75c"/><circle cx="52" cy="-10.4" r="2.4" fill="#e2a75c"/>'
                 '<path d="M45.5 -5.5h10.5v3.2q-2.6 1.6 -4.6 0.2l-.8 -1.6q-2.4 2.8 -5.1 .4z" fill="#17171a"/><path d="M51.5 .6q2 1.4 3.6 -.3" stroke="#5b3317" stroke-width="1" fill="none"/><circle cx="54.6" cy="-1" r="1.3" fill="#3a2114"/>'
                 '<path d="M66 7L58 -7" stroke="#26262a" stroke-width="2.2" stroke-linecap="round"/><path d="M64.6 7L57.4 -5.6L60.5 7Z" fill="#cfe4ee" opacity=".5"/>'
                 '<path d="M2 20C1 12 5 8.500 14 7.600L34 6.600Q36 9.500 40 9.500H56Q60 9.500 63 6.800C76 7 88 8.600 95 12C100 14.500 101 19 99.500 24Q99 26 96 26H6Q2.500 26 2 20Z" fill="#c3122f"/>'
                 '<path d="M5 13.500C30 11.500 70 11.500 97 14.500" stroke="#ff6b7d" stroke-opacity=".7" stroke-width="1.1" fill="none"/>'
                 '<path d="M42 10V24M62 9.500V24" stroke="#7f0a1d" stroke-width=".9"/><path d="M45.500 14.500h5" stroke="#7f0a1d" stroke-width="1.4" stroke-linecap="round"/>'
                 '<path d="M10 26.500H92" stroke="#26262a" stroke-width="2"/><rect x="93" y="14" width="6" height="3.600" rx="1.500" fill="#fff4cf"/><rect x="1.600" y="13.500" width="4" height="4" rx="1" fill="#ff8a7a"/>'
                 '<rect x="88.500" y="19" width="4" height="2" rx="1" fill="#f0913a"/>'
                 f'<path d="M10 26a10.500 10.500 0 0 1 21 0zM70 26a10.500 10.500 0 0 1 21 0z" fill="#26080e"/></g>'
                 f'<g transform="translate(20.500 27)">{wheel}</g><g transform="translate(80.500 27)">{wheel}</g></g></g>')

    # --- daily letter -----------------------------------------------------
    def letter(self):
        x, y = (self.w * .22, 112) if self.narrow else (self.w * .47, 126)
        wing = "M0 0C-6 -18 -24 -22 -34 -14C-28 -13 -27 -10 -29 -7C-23 -8 -21 -5 -22 -2C-15 -4 -8 -2 0 0Z"
        self.add(f'<g class="fly" style="--a:{n(-x-80)}px;--b:{n(self.w-x+80)}px"><g class="bob"><g transform="translate({n(x)} {y}) rotate(-6)">'
                 f'<path d="{wing}" transform="translate(-14 -4)" fill="#fffaf4" stroke="#d9b7b0" class="wing"/>'
                 '<rect x="-19" y="-12" width="38" height="25" rx="2.500" fill="#fbeaf0" stroke="#d79bb4"/><path d="M-19 -10L0 4L19 -10" fill="none" stroke="#d79bb4" stroke-width="1.2"/>'
                 '<path d="M0 7.500C-7 2.500 -5 -2.500 0 .5C5 -2.500 7 2.500 0 7.500Z" fill="#a3297f"/>'
                 f'<path d="{wing}" transform="translate(-4 -5) scale(.9)" fill="#fffdf9" stroke="#d9b7b0" class="wing"/></g></g></g>')

    def title(self):
        x, fs = (20, 15) if self.narrow else (36, 18)
        self.text(x, 46 if self.narrow else 62, "Huba Csicsics", 36 if self.narrow else 48, "ink", "f")
        y, q, cw = (74, "SELECT * FROM einfachhuba;", fs * .6) if self.narrow else (94, "SELECT * FROM einfachhuba;", fs * .6)
        self.add(f'<clipPath id="q"><rect class="type" x="{x}" y="{y-20}" width="{n(len(q)*cw+2)}" height="28"/></clipPath>'
                 f'<text x="{x}" y="{y}" font-size="{fs}" xml:space="preserve" clip-path="url(#q)" fill="{self.c["ink"]}" class="m">'
                 f'<tspan class="b" fill="{self.c["kw"]}">SELECT</tspan> * <tspan class="b" fill="{self.c["kw"]}">FROM</tspan> '
                 f'<tspan fill="{self.c["tb"]}">einfachhuba</tspan>;</text>'
                 f'<rect class="cur" x="{n(x+len(q)*cw+4)}" y="{n(y-fs*.82)}" width="{n(cw*.9)}" height="{n(fs*1.1)}" fill="{self.c["kw"]}"/>')

    # --- legend -----------------------------------------------------------
    def legend(self) -> int:
        t = self.tours
        tiles = [(str(len(t["tours"])), "mountains", f'my hikes since {t["since"]}, real profiles'),
                 (f'{self.contributions["total"]:,}', "contributions", "the jungle, one plant a week"),
                 ("40+", "house plants", "they text me when thirsty"),
                 (f'{t["climbed_m"]:,}', "metres climbed", "on those hikes"),
                 ("1", "server at home", "the cabin, runs my websites"),
                 ("#48", "in the world", "team rank, as R6 Siege analyst")]
        top, cols = self.h, 1 if self.narrow else 3
        row_h, rows = (50, 6) if self.narrow else (66, 2)
        height = 44 + rows * row_h + 12
        self.add(f'<rect y="{top}" width="{self.w}" height="{height}" fill="{self.c["panel"]}"/>')
        x0 = 20 if self.narrow else 36
        self.text(x0, top + 28, "-- everything up there is data. okay, except the lion.", 12 if self.narrow else 13, "muted")
        for i, (value, name, desc) in enumerate(tiles):
            x, y = x0 + (i % cols) * 277, top + 44 + (i // cols) * row_h
            self.add(f'<path d="M{x} {y}h{self.w - 2*x0 if self.narrow else 254}" stroke="{self.c["line"]}"/>')
            if self.narrow:
                self.text(x, y + 33, value, 24, "tb", "f")
                self.text(x + 92, y + 21, name, 14, "ink", "b")
                self.text(x + 92, y + 39, desc, 12.5, "muted")
            else:
                self.text(x, y + 34, value, 27, "tb", "f")
                self.text(x + 14 + len(value) * 15.5, y + 32, name, 14, "ink", "b")
                self.text(x, y + 54, desc, 12.5, "muted")
        return top + height

    def render(self) -> str:
        self.sky(), self.mountains(), self.letter(), self.jungle(), self.car(), self.title()
        height = self.legend()
        fonts = (ROOT / "assets/fonts.css").read_text(encoding="utf-8")
        css = """
.f{font-family:HcSerif,Georgia,serif;font-weight:600}.m{font-family:HcMono,Consolas,monospace}.b{font-family:HcMono,Consolas,monospace;font-weight:600}
.smoke{opacity:.35}
@media(prefers-reduced-motion:no-preference){
.type{animation:type 1.3s steps(26) .3s both}.cur{animation:blink 1.1s steps(1) infinite}
.tw{animation:tw 4s ease-in-out infinite}.glow{transform-box:fill-box;transform-origin:center;animation:glow 7s ease-in-out infinite}
.drift{animation:drift linear infinite}.led{animation:blink steps(1) infinite}
.smoke{transform-box:fill-box;transform-origin:center;animation:smoke 4.2s ease-out infinite}
.sway{animation:sway ease-in-out infinite}.flag{transform-box:fill-box;transform-origin:left;animation:flag 1.4s ease-in-out infinite}
.car{animation:go 15s linear infinite;animation-delay:-5.600s}.bump{animation:bump .5s ease-in-out infinite}
.wheel{animation:spin .6s linear infinite}.mane{transform-box:fill-box;transform-origin:center;animation:mane .35s ease-in-out infinite}
.fly{animation:go 34s linear infinite;animation-delay:-16s}.bob{animation:bob 3.2s ease-in-out infinite}
.wing{transform-box:fill-box;transform-origin:100% 100%;animation:wing .55s ease-in-out infinite}}
@keyframes type{from{width:0}}@keyframes blink{50%{opacity:.15}}@keyframes tw{50%{opacity:.25}}@keyframes glow{50%{transform:scale(1.15)}}
@keyframes drift{from{transform:translateX(var(--x))}to{transform:translateX(calc(var(--x) + var(--w)))}}
@keyframes go{from{transform:translateX(var(--a))}to{transform:translateX(var(--b))}}
@keyframes smoke{from{transform:none;opacity:.5}to{transform:translate(14px,-34px) scale(2.4);opacity:0}}
@keyframes sway{0%,100%{transform:rotate(-1.6deg)}50%{transform:rotate(2deg)}}@keyframes flag{50%{transform:scaleX(.72) skewY(6deg)}}
@keyframes bump{50%{transform:translateY(-.8px)}}@keyframes spin{to{transform:rotate(1turn)}}@keyframes mane{50%{transform:scale(1.05,.97)}}
@keyframes bob{50%{transform:translateY(-9px)}}@keyframes wing{50%{transform:rotate(34deg) scaleY(.6)}}"""
        label = (f"Animated landscape made of my data: {len(self.tours['tours'])} mountains from my hikes, a jungle grown from "
                 f"{self.contributions['total']} GitHub contributions, my home server as a cabin, a flying letter and a lion driving a red MX-5.")
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {height}" width="{self.w}" height="{height}" role="img" '
                f'aria-label="{escape(label)}"><style>{fonts}{css}</style><clipPath id="card"><rect width="{self.w}" height="{height}" rx="14"/></clipPath>'
                f'<clipPath id="view"><rect width="{self.w}" height="{self.h}"/></clipPath><g clip-path="url(#card)">'
                f'{"".join(self.out)}</g><rect x=".5" y=".5" width="{self.w-1}" height="{height-1}" rx="13.500" fill="none" stroke="{self.c["line"]}"/></svg>\n')


def main() -> None:
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        refresh_contributions(token)
    tours = json.loads((ROOT / "data/tours.json").read_text(encoding="utf-8"))
    contributions = json.loads((ROOT / "data/contributions.json").read_text(encoding="utf-8"))
    for theme in THEMES:
        for narrow in (False, True):
            name = f"scene-{theme}{'-narrow' if narrow else ''}.svg"
            (ROOT / "assets" / name).write_text(Scene(theme, narrow, tours, contributions).render(), encoding="utf-8")
    # The website card and its alt text mention the number of hikes too.
    for path in [ROOT / "README.md", *ROOT.glob("assets/website-*.svg")]:
        text = path.read_text(encoding="utf-8")
        path.write_text(re.sub(r"\b\d+ hikes\b", f"{len(tours['tours'])} hikes", text), encoding="utf-8")


if __name__ == "__main__":
    main()
