"""Render the original conceptual retinal-circuit cover, using Pillow and NumPy.

Run with Python 3, Pillow and NumPy. No original lab figure or third-party image
is used. This is a schematic illustration, not a reconstruction of measurements.
"""

from pathlib import Path
from math import cos, exp, pi, sin
import random

import numpy as np
from PIL import Image, ImageDraw


WIDTH, HEIGHT = 1600, 840
SCALE = 1.5
ROOT = Path(__file__).resolve().parents[1]
SEED = 2517
GREEN = (113, 167, 139)
CELADON = (217, 240, 216)
AMBER = (248, 175, 92)
GOLD = (248, 214, 154)
DARK = (13, 34, 30)


def mix(left, right, ratio):
    return tuple(round(a + (b - a) * ratio) for a, b in zip(left, right))


def space(u, v, height=0):
    """Project a gently cupped patch. The nearer cut edge is at v = -1."""
    bowl = 63 * (u + 0.18) ** 2 + 17 * v * v - 17 * u * v
    x = 745 + 325 * u + 139 * v + 24 * (1 - v * v) + 14 * height
    y = 501 - 114 * u - 93 * v + bowl - 270 * height
    return x, y


class Plate:
    def __init__(self):
        self.random = random.Random(SEED)
        shape = (round(HEIGHT * SCALE), round(WIDTH * SCALE))
        rows, cols = np.ogrid[:shape[0], :shape[1]]
        x, y = cols / SCALE, rows / SCALE
        haze = np.exp(-(((x - 775) / 535) ** 2 + ((y - 410) / 330) ** 2))
        noise = np.random.default_rng(SEED).normal(0, 1.65, shape).astype('float32')
        rgb = np.stack([base + haze * lift + noise for base, lift in
                        [(9, 13), (27, 24), (24, 19)]], axis=-1)
        self.image = Image.fromarray(rgb.clip(0, 255).astype('uint8'))
        self.draw = ImageDraw.Draw(self.image)

    def line(self, points, color, width=0.8):
        self.draw.line([(round(x * SCALE), round(y * SCALE)) for x, y in points],
                       fill=color, width=max(1, round(width * SCALE)))

    def patch(self, points, color):
        self.draw.polygon([(round(x * SCALE), round(y * SCALE)) for x, y in points], fill=color)

    def dot(self, x, y, radius, color):
        bounds = [(x - radius) * SCALE, (y - radius) * SCALE,
                  (x + radius) * SCALE, (y + radius) * SCALE]
        self.draw.ellipse(bounds, fill=color)

    def guides(self):
        # Sparse engraving rules provide a quiet plane behind the tissue.
        tint = (30, 55, 45)
        for x, y in [(315, 179), (1230, 129), (1404, 612), (480, 731)]:
            self.line([(x - 4, y), (x + 4, y)], tint)
            self.line([(x, y - 4), (x, y + 4)], tint)
        for band in range(2):
            points = []
            for step in range(170):
                x = 258 + step * 7
                y = 605 + band * 16 - (x - 620) * .34 + 53 * sin(x / 205)
                points.append((x, y))
            for start in range(0, len(points) - 3, 5):
                self.line(points[start:start + 2], (26, 50, 43))

    def sheet(self, z, fill, stroke):
        project = lambda u, v: space(u, v, z)
        sweep = np.linspace(-1, 1, 74)
        boundary = ([project(u, 1) for u in sweep] + [project(1, v) for v in sweep[::-1]]
                    + [project(u, -1) for u in sweep[::-1]] + [project(-1, v) for v in sweep])
        self.patch(boundary, fill)
        if z > .7:
            # Oblique illumination across the receptor mosaic, away from the dark flanks.
            for u in np.linspace(-1, 1, 60, endpoint=False):
                for v in np.linspace(-1, 1, 30, endpoint=False):
                    key = exp(-((u - .13) / .58) ** 2 - ((v - .07) / .71) ** 2)
                    tint = mix(fill, (135, 186, 155), key * .72)
                    du, dv = 2 / 60, 2 / 30
                    self.patch([project(u,v), project(u + du,v), project(u + du,v + dv),
                                project(u,v + dv)], tint)
        for axis in np.linspace(-1, 1, 25):
            self.line([project(u, axis) for u in sweep], mix(fill, stroke, .26))
        for axis in np.linspace(-1, 1, 49):
            self.line([project(axis, v) for v in sweep], mix(fill, stroke, .17))
        self.line(boundary, stroke)

    def cell_field(self, z, amount, warm=False):
        rnd = self.random
        for _ in range(amount):
            u, v = rnd.uniform(-1, 1), rnd.uniform(-1, 1)
            x, y = space(u, v, z)
            tint = mix((37, 65, 53), AMBER if warm else GREEN, rnd.uniform(.1, .75))
            self.dot(x, y, rnd.uniform(.42, 1.25), tint)

    def axons(self):
        """Draw bundles leaving the near surface and resolve them into spike trains."""
        rnd = self.random
        for k in range(61):
            v = rnd.uniform(-.98, .97)
            x0, y0 = space(rnd.uniform(.35, .86), v, rnd.uniform(-.12, .06))
            lane = (k % 6) - 2.5
            end = rnd.uniform(1370, 1545)
            target_y = 343 + lane * 25
            xs = np.linspace(x0, end, 140)
            ys = []
            phase = rnd.uniform(0, pi * 2)
            for x in xs:
                t = (x - x0) / (end - x0)
                ease = t * t * (3 - 2 * t)
                fiber = sin(t * pi * 3 + phase) * sin(t * pi) * 13
                ys.append((1 - ease) * y0 + ease * target_y - 42 * sin(pi * t) + fiber)
            self.line(list(zip(xs, ys)), mix((25, 47, 38), (144, 151, 105), rnd.uniform(.08, .48)))
        # Distinct refractory events, with a short undershoot and separations.
        for i, events in enumerate([[1287, 1330, 1434], [1339, 1393, 1440],
                                    [1266, 1372, 1421, 1464], [1290, 1354, 1447]]):
            y0 = 290 + i * 34
            left = 1205 + i * 7
            right = 1481 + i * 5
            base = [(x, y0 + 3 * sin(x / 70 + i)) for x in np.linspace(left, right, 360)]
            self.line(base, (64, 81, 59))
            points = []
            for x, y in base:
                pulse = sum(-32 * exp(-((x - event) / 2.7) ** 2)
                            + 5 * exp(-((x - event - 4) / 2.8) ** 2) for event in events)
                points.append((x, y + pulse))
            self.line(points, mix((91, 99, 70), AMBER, .97 if i % 2 == 0 else .72), 2.0)
            for event in events:
                self.dot(event, y0 + 3 * sin(event / 70 + i) - 32, 2.65, GOLD)

    def branches(self, z, top):
        """Branching relay and ganglion cells visible between the curved layers."""
        rnd = self.random
        for v in np.linspace(.96, -1, 9):
            for u0 in np.linspace(-.95, .96, 21):
                u = u0 + rnd.uniform(-.024, .024)
                origin = space(u, v + rnd.uniform(-.02, .02), z)
                end = space(u + rnd.uniform(-.03, .03), v, top)
                ox, oy = origin
                ex, ey = end
                split = (ox + rnd.uniform(-6, 7), oy + (ey - oy) * .58)
                focus = (1.08 - v) / 2
                warm = rnd.random() < .15 + .22 * focus
                hue = AMBER if warm else (153, 197, 160)
                color = mix((24, 52, 44), hue, rnd.uniform(.13, .28) + .44 * focus)
                self.line([origin, (ox + (split[0]-ox)*.22, oy - 9), split], color, 1.05)
                for branch in range(rnd.randrange(3, 7)):
                    spread = rnd.uniform(-13, 13)
                    mid = (ex + .45 * spread, ey + rnd.uniform(7, 15))
                    tip = ex + spread, ey + rnd.uniform(-4, 4)
                    self.line([split, mid, tip], color)
                    self.line([mid, (tip[0] + rnd.uniform(-6, 6), tip[1] + 4)], color)
                radius = rnd.uniform(1.8, 3.7) + .9 * focus
                self.dot(ox, oy, radius, color)
                self.dot(ox - .35, oy - .7, radius * .43, mix(color, GOLD if warm else CELADON, .45))

    def focal_arbors(self, z, top):
        """A few larger, branching foreground cells establish the depth of each lamina."""
        rnd = self.random
        for idx, u in enumerate((-.73, -.48, -.23, .04, .26, .55, .78)):
            v = -.99 + rnd.uniform(-.012, .014)
            ox, oy = space(u, v, z)
            color = (224, 144, 65) if idx in (1, 2, 5) else (124, 185, 154)
            bright = GOLD if idx in (1, 2, 5) else CELADON
            ex, ey = space(u + .012, v, top)
            root = (ox + rnd.uniform(-3, 4), oy + (ey - oy) * .27)
            self.line([(ox, oy), root], color, 2.35)
            for j in range(5):
                spread = j - 2
                elbow = (root[0] + spread * 3, root[1] - 8)
                fork = (ex + spread * 8 + rnd.uniform(-2, 2), ey + rnd.uniform(18, 24))
                self.line([root, elbow, fork], color, 1.45)
                for delta in (-1, 1):
                    branch = (fork[0] + spread * 4 + 3 * delta, ey + rnd.uniform(5, 11))
                    self.line([fork, branch], color)
                    for twig in (-1, 1):
                        tx = branch[0] + delta * 3 + twig * rnd.uniform(2, 7)
                        ty = ey - rnd.uniform(0, 4)
                        self.line([branch, (tx, ty)], mix(color, bright, .35))
            outline = [(ox - 5.7, oy + 2), (ox - 4, oy - 3.1), (ox + .7, oy - 8),
                       (ox + 5.5, oy - .9), (ox + 4.1, oy + 3.7), (ox - .3, oy + 4.6)]
            self.patch(outline, color)
            self.dot(ox - .5, oy -.6, 2.1, bright)

    def receptors(self):
        """Tightly packed rods and occasional amber cones, sampled on the upper face."""
        rnd = self.random
        for row, v0 in enumerate(np.linspace(1, -1, 31)):
            for index, u0 in enumerate(np.linspace(-.99, .99, 62)):
                u = u0 + ((row % 2) - .5) * .011 + rnd.uniform(-.004, .004)
                v = v0 + rnd.uniform(-.008, .008)
                x, y = space(u, v, .80)
                key = exp(-((u - .12) / .68)**2 - ((v - .03) / 1.01)**2)
                lit = .40 + .75 * key
                bright = min(1, lit * rnd.uniform(.70, 1.39))
                is_cone = rnd.random() < .085
                length = rnd.uniform(11, 24) if is_cone else rnd.uniform(22, 38)
                dx = -3.5 * u - 3 + rnd.uniform(-1.5, 1.5)
                tip_x, tip_y = x + dx, y - length
                activated = exp(-((u + .34) / .19)**2 - ((v + .58) / .33)**2)
                hue = AMBER if is_cone else mix((127, 201, 168), AMBER, activated)
                base = mix((27, 52, 44), hue, bright * .82)
                crown = mix((90, 132, 113), GOLD if is_cone else mix(CELADON, GOLD, activated), bright)
                if is_cone:
                    self.patch([(x - 1.6, y), (x + 1.9, y), (tip_x + .4, tip_y)], base)
                    self.line([(x - .8, y - 2), (tip_x, tip_y + 1)], crown)
                else:
                    self.line([(x, y), (tip_x, tip_y)], base, 2.2)
                    self.line([(tip_x - .2, tip_y + 10), (tip_x, tip_y)], crown, 2.1)
                    self.dot(tip_x, tip_y, 1.1, crown)
                if not index % 4 and row > 18:
                    self.dot(x, y + 1, .70, crown)

    def render(self):
        self.guides()
        self.axons()
        self.sheet(-.09, (19, 42, 34), (73, 98, 71))
        self.cell_field(-.09, 1450)
        self.branches(-.085, .31)
        self.focal_arbors(-.085, .31)
        self.sheet(.34, (36, 58, 42), (149, 136, 87))
        self.cell_field(.34, 2200, warm=True)
        self.branches(.36, .76)
        self.focal_arbors(.36, .76)
        self.sheet(.80, (34, 61, 49), (137, 167, 127))
        self.receptors()
        return self.image.resize((WIDTH, HEIGHT), Image.Resampling.LANCZOS)


if __name__ == "__main__":
    output = ROOT / "public" / "imagery" / "retinal-spikes.webp"
    Plate().render().save(output, format="WEBP", quality=90, method=6)
