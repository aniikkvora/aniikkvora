"""The Eiffel Tower at night: its real iron in 3D (metres), lit from the inside, seen from a little to the side."""
import numpy as np
from PIL import Image, ImageDraw
from scipy.interpolate import PchipInterpolator

FOOT, TOPY, TW, SS, TURN, FAR, EYE = 597, 34, 300, 7, np.radians(24), 560, 30  # SS: drawing pixels per card unit
M, TH = (FOOT - TOPY) / 330, FOOT - TOPY + 12
wide = PchipInterpolator([0, 20, 57, 85, 115, 150, 190, 230, 276], [62.5, 51.5, 35, 26.5, 19.5, 14, 9.8, 7, 5])
gap = PchipInterpolator([0, 57, 115, 172, 180, 276], [37.5, 19, 8.5, .6, 0, 0])  # from the middle to the inside of a leg
STEPS = [(3, [3, 14, 25, 36, 47, 56]), (64, [64, 74, 84, 94, 104, 114])]
COLOURS = np.array([(18, 11, 10), (92, 46, 8), (188, 104, 14), (246, 168, 40), (255, 212, 104), (255, 244, 208)], float)

def spot(x, y, z):
    a, b = x * np.cos(TURN) - y * np.sin(TURN), x * np.sin(TURN) + y * np.cos(TURN); k = FAR / (FAR + b)
    return (TW / 2 + a * k * M, 4 + (330 - EYE - (z - EYE) * k) * M)
def light(z):  # projectors stand on the ground and on each deck, and shine up
    return .70 + .42 * np.exp(-max(0, z - 2) / 20 if z < 57 else -(z - 57) / 20 if z < 115 else -(z - 115) / 42)

def paint():
    rng = np.random.default_rng(4); im = Image.new('L', (TW * SS, TH * SS)); d = ImageDraw.Draw(im); solid = Image.new('L', im.size); sd = ImageDraw.Draw(solid); sparks = []
    px = lambda p: tuple(q * SS for q in spot(*p))
    def bar(p, q, w, v, live=False):
        n = max(1, int(abs(p[2] - q[2]) / 6)); P = [tuple(a + (b - a) * i / n for a, b in zip(p, q)) for i in range(n + 1)]
        for a, b in zip(P, P[1:]):
            t = max(1, round(w * M * SS)); c = int(np.clip(v * light((a[2] + b[2]) / 2) * 200, 0, 255)); d.line([px(a), px(b)], fill=c, width=t); sd.line([px(a), px(b)], fill=255, width=t)
        if live:
            for i in range(int(np.hypot(p[0] - q[0], p[2] - q[2]) / 2.2)): t = rng.random(); s = spot(*(a + (b - a) * t for a, b in zip(p, q))); sparks.append([round(s[0] - TW / 2, 1), round(s[1] - TH + 8, 1)])
    def skin(pts, v): d.polygon([px(p) for p in pts], fill=int(v * 200)); sd.polygon([px(p) for p in pts], fill=255)
    def panel(at, z0, z1, v, near):  # one framed X of a leg; at(side 0..1, z) is a point on that face
        a0, b0, a1, b1 = at(0, z0), at(1, z0), at(0, z1), at(1, z1); mid = (z0 + z1) / 2
        if near: skin([a0, b0, b1, a1], .20 * v * light(mid))
        s = np.hypot(b0[0] - a0[0], b0[1] - a0[1]); w = min(1, s / 11)
        for i in (.25, .5, .75): bar(at(i, z0), at(i, z1), .22 * w, .50 * v)
        for i in range(1, 4): z = z0 + (z1 - z0) * i / 4; bar(at(0, z), at(1, z), .22 * w, .50 * v)
        for i, j in ((0, .5), (.5, 1)): bar(at(i, z0), at(j, mid), .24 * w, .6 * v); bar(at(j, z0), at(i, mid), .24 * w, .6 * v); bar(at(i, mid), at(j, z1), .24 * w, .6 * v); bar(at(j, mid), at(i, z1), .24 * w, .6 * v)
        bar(a0, b1, .95 * w, .98 * v, near); bar(b0, a1, .95 * w, .98 * v, near); bar(a1, b1, .9 * w, 1.05 * v, near)
        for p, q in ((a0, a1), (b0, b1)): bar(p, q, 1.5 * w ** .6, 1.18 * v, near)
    def face(n, k):  # k: how the four sides sit around the middle
        def f(x, off, z): y = off(z); return [(x, -y, z), (y, x, z), (x, y, z), (-y, x, z)][n]
        return f
    W_, G_ = lambda z: float(wide(z)), lambda z: float(gap(z))
    sides = [(2, .34), (3, .34), (1, .80), (0, 1.0)]  # back to front, and how much light each side gets
    def legs(z0, zs):
        for n, v in sides:
            f = face(n, v); near = n in (0, 1)
            for s in (-1, 1):
                if near:
                    for a, b in zip(zs, zs[1:]): panel(lambda i, z: f(s * (G_(z) + (W_(z) - G_(z)) * i), G_, z), a, b, v * .42, False)  # the inside of the far leg
                for a, b in zip(zs, zs[1:]): panel(lambda i, z: f(s * (G_(z) + (W_(z) - G_(z)) * i), W_, z), a, b, v, near)
    def arch(n, v):
        f = face(n, v); T = np.linspace(0, np.pi, 61); P = [[f(-np.cos(t) * r, W_, 13 + np.sin(t) * h) for t in T] for r, h in ((32.3, 38.5), (28.8, 35))]
        ok = [abs(np.cos(t)) * 28.8 < G_(13 + np.sin(t) * 35) + .8 for t in T]  # it ends where it meets the legs
        for i in range(60):
            if ok[i] and ok[i + 1]: [bar(p[i], p[i + 1], .95, 1.12 * v, v > .5) for p in P]; bar(P[0][i], P[1][i + 1], .3, .8 * v); bar(P[1][i], P[0][i + 1], .3, .8 * v)
        for x in np.linspace(-26, 26, 21):  # ironwork between the arch and the first deck
            z = 13 + np.sqrt(1 - (x / 32.3) ** 2) * 38.5
            if z < 54: bar(f(x, W_, z), f(x, W_, 55), .26, .62 * v)
        for z in (50.5, 53.5): bar(f(-19, W_, z), f(19, W_, z), .5, .8 * v)
    def deck(z, h, out, rows, posts):
        for n, v in sides:
            r = W_(z) + out; y = lambda _: r; f = face(n, v)
            if n == 1: skin([(-r, -r, z), (r, -r, z), (r, r, z), (-r, r, z)], .16)  # its floor, seen from below
            u = v * (.62 if n > 1 else 1)
            skin([f(-r, y, z), f(r, y, z), f(r, y, z + h), f(-r, y, z + h)], .34 * u)
            for i in range(rows + 1): q = z + h * i / rows; bar(f(-r, y, q), f(r, y, q), .75 if i in (0, rows) else .4, (1.28 if i in (0, rows) else .8) * u, n < 2)
            for x in np.linspace(-r, r, posts): bar(f(x, y, z), f(x, y, z + h * .72), .34, .98 * u)
    for x, y in ((1, 1), (-1, 1), (1, -1), (-1, -1)):  # stone feet
        a, b = 35, 65; q = [(x * i, y * j) for i, j in ((a, a), (b, a), (b, b), (a, b))]
        for i in range(4): (x0, y0), (x1, y1) = q[i], q[(i + 1) % 4]; skin([(x0, y0, 0), (x1, y1, 0), (x1, y1, 3.6), (x0, y0, 3.6)], .15); bar((x0, y0, 3.6), (x1, y1, 3.6), .5, .45)
    for n, v in sides[:-2]: arch(n, v)
    legs(*STEPS[0])
    for n, v in sides[-2:]: arch(n, v)
    legs(*STEPS[1])
    zs = [120]
    while zs[-1] < 268: zs.append(zs[-1] + max(4.6, (W_(zs[-1]) - G_(zs[-1])) * .98))
    zs[-1] = 274
    for n, v in sides:
        f = face(n, v)
        for a, b in zip(zs, zs[1:]):
            if G_(a) > .7:  # girders that tie the four legs together
                g = lambda i, z: f(-G_(z) + 2 * G_(z) * i, W_, z); bar(g(0, a), g(1, b), .4, .55 * v); bar(g(1, a), g(0, b), .4, .55 * v); bar(g(0, b), g(1, b), .6, .8 * v)
            for s in (-1, 1): panel(lambda i, z: f(s * (G_(z) + (W_(z) - G_(z)) * i), W_, z), a, b, v * 1.04, n < 2)
    deck(114, 6, 2.2, 3, 27); deck(56, 7.5, 2.6, 3, 41)
    for z in np.arange(282, 298, .5): r = 3.7 * np.sqrt(max(0, 1 - ((z - 282) / 16) ** 1.6)) + .9; bar((-r, 0, z), (r, 0, z), .6, .42 if int(z * 2) % 4 else .8)
    deck(278.5, 3.6, 1.2, 2, 9); deck(274, 3.2, 3.2, 2, 13)
    for z0, z1, w in ((297, 311, 1.9), (311, 321, 1.2), (321, 330, .65)): bar((0, 0, z0), (0, 0, z1), w, .62)
    small = lambda i: np.asarray(i.resize((TW * SS, TH * SS)), float) / 255
    return small(im), small(solid), [sparks[i] for i in rng.permutation(len(sparks))]
def tint(v):  # brightness 0..1 to the colour of the lamps
    t = np.clip(v, 0, .999) * (len(COLOURS) - 1); k = t.astype(int); f = (t - k)[..., None]; return COLOURS[k] * (1 - f) + COLOURS[k + 1] * f
