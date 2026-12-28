"""Draws the pictures of the README, each for light and dark pages.

    pip install fonttools
    python docs/images/draw.py [folder of IBM Plex Sans, .ttf]

Texts become outlines, so they look the same on every computer.
"""

from pathlib import Path
import sys

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

HERE = Path(__file__).parent
FONTS = Path(sys.argv[1] if len(sys.argv) > 1 else "/usr/share/fonts/truetype/ibm-plex")
FACES = {w: TTFont(FONTS / f"IBMPlexSans-{n}.ttf") for w, n in (("r", "Regular"), ("b", "SemiBold"))}
THEMES = {
    "light": {"red": "#E60012", "blue": "#1F78B4", "ink": "#231F20", "mute": "#5C6670", "line": "#8C969F", "fill": "#EEF2F4", "face": "#FFFFFF", "room": "#FFF5F4"},
    "dark": {"red": "#FF4B55", "blue": "#5CB3EA", "ink": "#F0F3F5", "mute": "#A3AEB8", "line": "#76828D", "fill": "#222A31", "face": "#161C22", "room": "#241A1D"},
}


class Picture:
    def __init__(self, width, height, theme, title):
        self.size, self.c, self.title, self.body, self.glyphs = (width, height), THEMES[theme], title, [], {}

    def add(self, tag, **a):
        for k, v in list(a.items()):
            if k in ("fill", "stroke"):
                a[k] = self.c.get(v, v)
        self.body.append(f"<{tag} " + " ".join(f'{k.replace("_", "-")}="{v}"' for k, v in a.items()) + "/>")

    def box(self, x, y, w, h, r=0, fill="face", stroke="ink", sw=3):
        self.add("rect", x=x, y=y, width=w, height=h, rx=r, fill=fill, stroke=stroke, stroke_width=sw)

    def path(self, d, stroke="ink", sw=3, fill="none", **more):
        self.add("path", d=d, stroke=stroke, stroke_width=sw, fill=fill, stroke_linecap="round", stroke_linejoin="round", **more)

    def dot(self, x, y, r, fill="red", stroke="none", sw=0):
        self.add("circle", cx=x, cy=y, r=r, fill=fill, stroke=stroke, stroke_width=sw)

    def text(self, x, y, text, size=24, face="r", fill="ink", anchor="start"):
        font = FACES[face]
        cmap, glyphs, scale = font.getBestCmap(), font.getGlyphSet(), size / font["head"].unitsPerEm
        names = [cmap[ord(ch)] for ch in text]
        width = sum(glyphs[n].width for n in names) * scale
        x -= {"start": 0, "middle": width / 2, "end": width}[anchor]
        out, at = [], 0
        for n in names:
            ref = f"{face}{list(FACES[face].getGlyphOrder()).index(n)}"
            if ref not in self.glyphs:
                pen = SVGPathPen(glyphs, lambda v: f"{v:g}")
                glyphs[n].draw(pen)
                self.glyphs[ref] = pen.getCommands()
            if self.glyphs[ref]:
                out.append(f'<use href="#{ref}" x="{at:g}"/>')
            at += glyphs[n].width
        self.body.append(f'<g fill="{self.c.get(fill, fill)}" transform="translate({x:.1f} {y}) scale({scale:.5f} {-scale:.5f})">{"".join(out)}</g>')
        return width

    def reading(self, x, y, name, value, note="", anchor="start"):
        self.text(x, y, name, 22, "r", "mute", anchor)
        self.text(x, y + 34, value, 32, "b", "ink", anchor)
        if note:
            self.text(x, y + 62, note, 20, "r", "mute", anchor)

    def wifi(self, x, y, s=1.0, fill="red"):
        self.dot(x, y, 5 * s, fill)
        for r in (14, 24):
            r *= s
            self.path(f"M{x - r * .75:.1f} {y - r * .72:.1f}A{r * 1.05:.1f} {r * 1.05:.1f} 0 0 1 {x + r * .75:.1f} {y - r * .72:.1f}", fill if fill in self.c else "red", 5 * s)

    def outdoor(self, x, y, w=170, h=150):
        self.box(x, y, w, h, 8)
        cx, cy, r = x + h * .5, y + h * .5, h * .36
        self.dot(cx, cy, r, "fill", "ink", 3)
        for a, b in ((0, -1), (.87, .5), (-.87, .5)):
            self.path(f"M{cx} {cy}Q{cx + r * (a * .6 - b * .35):.1f} {cy + r * (b * .6 + a * .35):.1f} {cx + r * a * .85:.1f} {cy + r * b * .85:.1f}", "ink", 6)
        self.dot(cx, cy, 6, "ink")
        for i in range(4):
            self.path(f"M{x + w - 34} {y + 30 + i * 14}h20", "line", 3)
        self.path(f"M{x + 18} {y + h}v10M{x + w - 18} {y + h}v10", "ink", 6)

    def conditioner(self, x, y, w, h):
        self.box(x, y, w, h, h * .16)
        self.path(f"M{x + h * .16} {y + h * .7}H{x + w - h * .16}", "line", 3)
        self.path(f"M{x + w * .08} {y + h * .86}H{x + w * .92}", "ink", 5)

    def radiator(self, x, y, w, h, n):
        step = w / n
        for i in range(n):
            self.box(round(x + i * step + 2, 1), y, round(step - 4, 1), h, 5, "face", "ink", 3)

    def tank(self, x, y, w, h):
        self.box(x, y, w, h, w * .28)

    def save(self, name):
        w, h = self.size
        defs = "".join(f'<path id="{k}" d="{v}"/>' for k, v in self.glyphs.items() if v)
        (HERE / name).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img"><title>{self.title}</title><defs>{defs}</defs>{"".join(self.body)}</svg>\n')


def house(theme):
    """The house of the logo, cut open: its walls are the home network, the cloud stays out."""
    p = Picture(1200, 560, theme, "Inside the house Home Assistant talks to the air conditioner and to the Ecodan. The cloud is outside and is not needed.")
    p.add("path", d="M92 214L460 52L828 214V500H92Z", fill="room")
    p.path("M20 500H1180", "line", 3)
    p.path("M92 214V500M828 214V396M828 470V500", "red", 16)
    p.path("M44 235L460 52L876 235", "red", 20)
    # The Ecodan: outdoor unit, pipes through the wall, tank.
    p.outdoor(930, 340)
    p.path("M930 420H760", "red", 7)
    p.path("M930 446H760", "blue", 7)
    p.tank(668, 300, 92, 192)
    p.box(684, 336, 60, 44, 6, "fill", "ink", 3)
    p.wifi(714, 370, .85)
    p.conditioner(140, 262, 176, 62)
    p.wifi(290, 296, .75)
    for i in range(3):
        p.path(f"M{180 + i * 40} 338q-9 14 0 26t0 26", "blue", 5)
    # The two links, all indoors.
    p.path("M326 292H384M588 358H658", "red", 6, stroke_dasharray="1 13")
    p.box(396, 246, 180, 178, 16, "face", "ink", 4)
    p.text(486, 288, "Living room", 20, "r", "mute", "middle")
    p.text(486, 332, "21.5 °C", 38, "b", "ink", "middle")
    p.path("M416 352H556", "line", 2)
    p.text(486, 382, "Hot water", 20, "r", "mute", "middle")
    p.text(486, 410, "48.5 °C", 25, "b", "ink", "middle")
    p.text(486, 462, "Home Assistant", 24, "b", "ink", "middle")
    p.text(228, 432, "Air conditioner", 24, "b", "ink", "middle")
    p.text(1015, 536, "Ecodan heat pump", 24, "b", "ink", "middle")
    p.text(460, 178, "Your home network", 26, "b", "red", "middle")
    # The cloud.
    p.path("M968 172a34 34 0 0 1 4-68a48 48 0 0 1 92-12a40 40 0 0 1 48 80Z", "line", 4, "fill", stroke_dasharray="10 9")
    p.text(1040, 146, "MELCloud", 24, "b", "mute", "middle")
    p.text(1040, 214, "not needed", 22, "r", "mute", "middle")
    p.save(f"house-{theme}.svg")


def ecodan(theme):
    """The water circuit, with every reading at the point it comes from."""
    p = Picture(1200, 600, theme, "The water circuit of an Ecodan with its readings: outside, flow, return and tank temperatures, flow rate, thermal and electrical power, zone 1.")
    p.outdoor(30, 230, 210, 180)
    p.reading(30, 120, "Outside", "4.0 °C")
    p.reading(30, 462, "Compressor", "52 Hz")
    p.reading(30, 548, "Electrical power, estimated", "1.2 kW")
    # Out hot, back cooler.
    p.path("M240 280H560M560 280V130H852M560 280V400H830", "red", 9)
    p.path("M852 212H730V382M730 418V530M830 470H730M730 530H376V360H240", "blue", 9)
    p.dot(560, 280, 17, "face", "ink", 4)
    p.path("M553 272L567 280L553 288Z", "ink", 2, "ink")
    p.tank(836, 40, 130, 240)
    p.path("M852 130H930q14 0 14 13t-14 14H872q-14 0-14 14t14 14H930q14 0 14 13t-14 14H852", "red", 7)
    p.radiator(830, 376, 150, 122, 6)
    p.reading(290, 208, "Flow", "35.0 °C")
    p.reading(400, 436, "Return", "30.0 °C")
    p.reading(400, 336, "Flow rate", "14 L/min")
    p.text(376, 580, "Thermal power, calculated", 22, "r", "mute")
    p.text(652, 582, "4.9 kW", 32, "b")
    p.text(590, 287, "3-way valve", 20, "r", "mute")
    p.reading(1000, 120, "Hot water tank", "48.5 °C", "target 50.0 °C")
    p.reading(1000, 412, "Zone 1", "21.0 °C", "target 21.0 °C")
    p.save(f"ecodan-{theme}.svg")


def conditioner(theme):
    p = Picture(1200, 330, theme, "An air conditioner with its readings: room and target temperature, instantaneous power, compressor frequency, mode and fan speed.")
    p.conditioner(30, 50, 480, 150)
    p.wifi(462, 122, 1.1)
    for i in range(6):
        p.path(f"M{100 + i * 68} 226q-14 20 0 38t0 38", "blue", 6)
    for i, (name, value) in enumerate((("Room", "23.5 °C"), ("Target", "23.0 °C"), ("Mode", "Cool"), ("Power, instantaneous", "410 W"), ("Compressor", "34 Hz"), ("Fan speed", "Auto"))):
        p.reading((580, 850, 1040)[i % 3], 100 + i // 3 * 120, name, value)
    p.save(f"air-conditioner-{theme}.svg")


for shade in THEMES:
    house(shade)
    ecodan(shade)
    conditioner(shade)
