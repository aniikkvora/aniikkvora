"""Draws the little dot screens, one for each project, after what the real app shows: python3 make/screens.py
Every picture is painted 8 times too big, then each of the 64 x 34 dots takes the colour that fills most of its square. All sizes below are in dots."""
import json, math
from multiprocessing import get_context
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).parent; W, H, S = 64, 34, 8
G, L, M, B, V, O, R, E, K, F = '#f0b429', '#eef3ff', '#7d8db5', '#8db8ff', '#3a5796', '#e59a63', '#ff6b5e', '#57d39b', '#070a13', '#8fa3d6'
AMBER, MINT, CYAN, PINK, GLASS, JEANS = '#faa33d', '#5cdbbd', '#6bdbff', '#ff3d7f', '#1b2747', '#3f63b8'
TAU = math.tau; sin, cos = math.sin, math.cos
clamp = lambda x: min(1, max(0, x)); ease = lambda x: 1 - (1 - clamp(x)) ** 3; swing = lambda x: clamp(x) ** 2 * (3 - 2 * clamp(x)); noise = lambda a, b=0: (sin(a * 127.1 + b * 311.7) * 43758.5453) % 1
def mix(c, k, back='#000000'): f = lambda h: [int(h[i:i + 2], 16) for i in (1, 3, 5)]; return '#%02x%02x%02x' % tuple(int(b + (a - b) * clamp(k)) for a, b in zip(f(c), f(back)))
SMALL = {'0': '75557', '1': '26227', '2': '71747', '3': '71717', '4': '55711', '5': '74717', '6': '74757', '7': '71122', '8': '75757', '9': '75717', ':': '02020', '%': '51245', '.': '00002', 'O': '75557', 'F': '74644', 'A': '25755', 'N': '75555', 'I': '72227', 'K': '55655', 'S': '74717', 'R': '65655', 'E': '74647', 'C': '74447', 'H': '55755', 'M': '57755', 'U': '55557', 'G': '74557', 'P': '75744', 'L': '44447', 'Y': '55222'}  # 3 x 5, a row per digit
BIG = {'0': '3E4141413E', '1': '00427F4000', '2': '4261514946', '3': '2141454B31', '4': '1814127F10', '5': '2745454539', '6': '3C4A494930', '7': '0171090503', '8': '3649494936', '9': '064949291E', ':': '3600000000'}  # 5 x 7, a column per byte

class Pen:
    def __init__(s): s.im = Image.new('RGB', (W * S, H * S)); s.d = ImageDraw.Draw(s.im)
    def px(s, x, y, c, w=1, h=1): s.d.rectangle([x * S, y * S, (x + w) * S - 1, (y + h) * S - 1], fill=c) if w * S >= 1 else None
    def line(s, pts, c, w=1):
        s.d.line([(x * S, y * S) for x, y in pts], fill=c, width=round(w * S), joint='curve')
        for x, y in (pts[0], pts[-1]): s.ball(x, y, w / 2, c)
    def ball(s, x, y, r, c): s.d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], fill=c)
    def ring(s, x, y, r, c, w=1, ry=None): ry = ry or r; s.d.ellipse([(x - r) * S, (y - ry) * S, (x + r) * S, (y + ry) * S], outline=c, width=round(w * S))
    def arc(s, x, y, r, a, b, c, w=1): s.d.arc([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], math.degrees(a), math.degrees(b), fill=c, width=round(w * S))
    def box(s, x, y, w, h, c=None, r=1.2, edge=None, ew=1): s.d.rounded_rectangle([x * S, y * S, (x + w) * S - 1, (y + h) * S - 1], r * S, fill=c, outline=edge, width=round(ew * S) if edge else 0)
    def poly(s, pts, c): s.d.polygon([(x * S, y * S) for x, y in pts], fill=c)
    def art(s, x, y, rows, ink):
        for j, row in enumerate(rows):
            for i, k in enumerate(row):
                if k in ink: s.px(x + i, y + j, ink[k])
    def text(s, x, y, t, c):
        for k in t:
            [s.px(x + i, y + j, c) for j, q in enumerate(SMALL.get(k, '00000')) for i in range(3) if int(q) >> (2 - i) & 1]; x += 2 if k == '.' else 4
    def big(s, x, y, t, c):
        for k in t:
            [s.px(x + i, y + j, c) for i in range(5) for j in range(7) if int(BIG[k][i * 2:i * 2 + 2], 16) >> j & 1]; x += 3 if k == ':' else 6
def mac(p, x=35, y=5, w=28, h=20):
    p.box(x, y, w, h, '#17234a', 2, F); p.px(x + w / 2 - 4, y, K, 8, 2); p.px(x + w / 2 - 1, y, E, 1); p.px(x + 2, y + 2, '#2c3f78', 7); p.px(x + w - 7, y + 2, '#2c3f78', 5)
    [p.px(x + w / 2 - 6.5 + i * 3, y + h - 3, mix(c, .7), 2) for i, c in enumerate((B, E, R, G, '#b39cff'))]; p.px(x - 2, y + h, '#dbe4fa', w + 4); p.px(x + w / 2 - 3, y + h, M, 6); p.px(x - 1, y + h + 1, V, w + 2)
def photo(p, x, y, s=1.0, turn=0.0):  # a polaroid of a sunset, x and y are its middle
    at = lambda a, b: (x + (a * cos(turn) - b * sin(turn)) * s, y + (a * sin(turn) + b * cos(turn)) * s); quad = lambda a, b, c, d, col: p.poly([at(a, b), at(c, b), at(c, d), at(a, d)], col)
    quad(-4, -4, 4, 4.6, L); quad(-3, -3, 3, 3, '#ff8f5a'); quad(-3, -3, 3, -1.6, '#ff6a7a'); p.ball(*at(.6, .2), 1.5 * s, '#ffe08a'); quad(-3, 1.2, 3, 3, '#2f55b8')
def aim(p, x, y, t, r=4.4):
    x, y = round(x), round(y); [p.px(x + round(cos(a / 16 * TAU) * r), y + round(sin(a / 16 * TAU) * r), G if (a - t // 2) % 4 else mix(G, .4)) for a in range(16)]; p.px(x, y, L)
def pointer(p, x, y): p.art(x, y, ['L......', 'LL.....', 'LLL....', 'LLLL...', 'LLLLL..', 'LLLLLL.', 'LLLLLLL', 'LLLL...', 'L.LL...', '...LL..', '...LL..'], {'L': '#ffffff'})
def hand(p, x, y):  # pointing to the right, the finger tip is at x + 30, y + 5
    D = '#8a4a26'; p.box(x - 3, y + 4, 9, 12, JEANS, 1); p.px(x + 6, y + 3, '#a9c0f2', 2, 14); p.px(x - 3, y + 14, '#2b4688', 9, 2); p.box(x + 8, y + 3, 11, 14, O, 2.5)
    p.box(x + 12, y + 3, 19, 4, O, 2); p.px(x + 14, y + 3, '#ffc48c', 15); p.px(x + 28, y + 4, '#ffe6d2', 2, 1)
    for i, n in enumerate((10, 9, 7)): p.px(x + 12, y + 7 + i * 3, D, n); p.box(x + 13, y + 8 + i * 3, n, 2, O, .5)
    p.line([(x + 11, y + 7), (x + 17, y - .5)], O, 3.8); p.line([(x + 10.4, y + 5), (x + 15.8, y - 1.4)], '#ffc48c', 1)

def notch(p, t):  # the panel grows out of the notch: the song on the left, the record and its arm, the clock on the right
    k = ease((t - 2) / 5) if t < 31 else 1 - swing((t - 31) / 4); w, h = 16 + 47 * k, 3 + 30 * k
    for x in range(64): p.px(x, 0, '#243d78' if x % 3 else '#33549e')
    p.box(32 - w / 2, -4, w, h + 4, '#111a33', 2 + 2.5 * k, '#4f649c' if k > .3 else '#33549e')
    if k < .75: return
    cx, cy, r, a = 28.5, 16.5 - 18 * (1 - ease((t - 4) / 5)) * (t < 31), 12, t / 36 * TAU * 3; fan = lambda q, w, n, c: p.poly([(cx, cy)] + [(cx + cos(q + e) * n, cy + sin(q + e) * n) for e in np.linspace(-w, w, 7)], c)
    p.ball(cx, cy, r, '#a9b9e6'); p.ball(cx, cy, r - 1, '#33406b'); [p.ring(cx, cy, q, '#4d5f98', 1) for q in (9.9, 7.8)]
    for q in (a, a + math.pi): fan(q, .2, r - 1.2, '#93a6dc')
    p.ball(cx, cy, 5.4, R); fan(a, .75, 5.2, G); p.ball(cx, cy, 2, '#ffe9c4'); p.ball(cx, cy, 1, K)
    d = swing((t - 9) / 5) if t < 31 else 1; tip = (cx + 13.6 - 6 * d, cy + 9.6 - 4.4 * d); p.line([(42.6, 5), (42.6, 13), tip], L, 1.2); p.box(41, 3, 4, 4, '#b9c6e8', 1); p.px(42, 4, K, 2, 2); p.ball(*tip, 1.4, G)
    p.px(4, 7, L, 11); p.px(4, 10, M, 7); [p.px(4 + i * 2, 21 - b, (MINT, B)[i % 2], 1, b) for i in range(6) for b in [round(1 + 6 * abs(sin(a * (.5 + i % 3 * .5) + i * 1.3)))]]
    p.px(4, 25, '#2c3d70', 12); p.px(4, 25, R, 2 + 10 * t / 36); p.text(48, 6, '9', '#ffffff'); p.px(52, 7, L); p.px(52, 9, L); p.text(54, 6, '41', '#ffffff'); p.px(48, 14, M, 9); p.px(48, 19, E, 1, 6); p.px(50, 20, L, 10); p.px(50, 23, M, 7)
def point(p, t):  # the ring on the Mac goes where the finger points, with the photo waiting next to it
    a = t / 30 * TAU; u, v = sin(a), sin(2 * a); mac(p); x, y = round(46.5 + u * 5), round(15 + v * 2); hx, hy = round(1.5 + u), round(10 + v * 2)
    hand(p, hx, hy); [p.px(hx + 32 + (x - 5 - hx - 32) * q, hy + 5 + (y - hy - 5) * q, L if (i - t) % 3 == 0 else V) for i, q in enumerate(np.linspace(.1, 1, 4))]
    aim(p, x, y, t); p.px(x + 5, y - 5, L, 6, 6); p.px(x + 6, y - 4, '#ff8f5a', 4, 2); p.px(x + 7, y - 4, '#ffe08a', 2, 1); p.px(x + 6, y - 2, '#2f55b8', 4, 2)
def flick(p, t):  # a thumb pushes the photo off the iPhone and it lands on the Mac as a polaroid
    mac(p); k = swing((t - 8) / 9); push = swing((t - 4) / 4) * (1 - swing((t - 9) / 5)); X, Y = 49, 14
    if t < 17: aim(p, X, Y, t)
    p.box(4, 1, 19, 32, '#17234a', 3.5, L); p.px(10, 3, K, 7, 2); [p.px(7 + i * 5, 27, c, 3, 3) for i, c in enumerate((E, B, G))]
    if t < 8: photo(p, 13.5, 16 - 5 * push, 1.4)
    ty = 24 - 8 * push; p.line([(37, 38), (25, ty + 7.4), (18, ty + .6)], '#a9643a', 6); p.line([(37, 37), (25, ty + 6.4), (18, ty)], O, 4.8); p.line([(17, ty - .6), (18.4, ty + .4)], '#ffe6d2', 1.7)
    if 8 <= t < 17:
        for j in (3, 2, 1): q = swing((t - 8 - j * .9) / 9); p.ball(13.5 + (X - 13.5) * q, 11 + (Y - 11) * q - sin(q * math.pi) * 6, 1.8 - j * .35, mix(G, .95 - j * .2))
        photo(p, 13.5 + (X - 13.5) * k, 11 + (Y - 11) * k - sin(k * math.pi) * 6, 1.4, k * TAU)
    if t >= 17: f = (t - 17) / 6; (p.box(X - 8 - f * 3, Y - 7 - f * 1.4, 16 + f * 6, 14 + f * 2.8, None, 3, mix(G, 1 - f)) if f < .8 else None); photo(p, X, Y, 1.4 + .3 * max(0, 1 - f * 2))
GLYPH = {'play': ['xx.....', 'xxxx...', 'xxxxxx.', 'xxxxxxx', 'xxxxxx.', 'xxxx...', 'xx.....'], 'next': ['x.....x', 'xxx...x', 'xxxxx.x', 'xxxxxxx', 'xxxxx.x', 'xxx...x', 'x.....x'], 'video': ['.......', 'xxxx..x', 'xxxx.xx', 'xxxx.xx', 'xxxx.xx', 'xxxx..x', '.......'], 'note': ['..xxxxx', '..xxxxx', '..x...x', '..x...x', '.xx..xx', 'xxx.xxx', '.x...x.'],
    'mic': ['..xxx..', '..xxx..', '..xxx..', 'x.xxx.x', '.x...x.', '..xxx..', '...x...'], 'cam': ['..xxx..', 'xxxxxxx', 'xxx.xxx', 'xx...xx', 'xx...xx', 'xxx.xxx', 'xxxxxxx'], 'folder': ['xxx....', 'xxxxxxx', '.......', 'xxxxxxx', 'xxxxxxx', 'xxxxxxx', 'xxxxxxx'],
    'web': ['..xxx..', '.x.x.x.', 'x..x..x', 'xxxxxxx', 'x..x..x', '.x.x.x.', '..xxx..'], 'bolt': ['...xx..', '..xx...', '.xx....', 'xxxxxx.', '...xx..', '..xx...', '.xx....'], 'moon': ['..xxx..', '.xxx...', 'xxx....', 'xxx....', 'xxxx..x', '.xxxxx.', '..xxx..'], 'lock': ['..xxx..', '.x...x.', '.x...x.', 'xxxxxxx', 'xxx.xxx', 'xxx.xxx', 'xxxxxxx']}
def deck(p, t):  # the iPhone on its side: glowing keys, and the volume as a row of lights
    p.box(0, 0, 64, 34, '#0c1224', 5, F)
    for i, (name, c) in enumerate((('play', E), ('next', B), ('note', R), ('mic', PINK), ('cam', '#b39cff'), ('folder', '#4c8dff'), ('web', CYAN), ('bolt', G), ('moon', '#c3cfee'), ('lock', O))):
        x, y = 4 + i % 5 * 11.75, 3 + i // 5 * 12; x = round(x); at = (t - (i % 5 + i // 5 * 1.5) * 1.2) % 30; press = (t % 10 < 3) and i == (0, 6, 3)[t // 10]
        p.box(x, y, 9, 10, c if press else mix(c, .13 + .2 * max(0, 1 - at / 5), '#141d38'), 2); p.art(x + 1, y + 1, GLYPH[name], {'x': K if press else c}); p.px(x + 3, y + 9, K if press else mix(c, .55), 3)
    lit = 15 + 7 * sin(t / 30 * TAU) + 2 * sin(t / 30 * TAU * 5)
    for i in range(27): p.px(5 + i * 2, 28, (mix(CYAN, 1 - i / 13, '#a06bff') if i < 13 else mix('#a06bff', 2 - i / 13, '#ff5a8c')) if i < lit else '#22305a', 1, 3)
ROUND = ['.xx.', 'xxxx', 'xxxx', '.xx.']
def pad(p, t):  # sticks, shoulder buttons, the touchpad with its light bars; it shakes and turns red when you crash
    bump = 14 <= t < 21; a = t / 30 * TAU; x = 3 + (t % 2 * 2 - 1 if bump else 0); glow = R if bump else '#4c8dff'; at = t // 4 % 4
    p.box(x, 1, 58, 32, '#101830', 6, F)
    for dx in (6, 41): on = (dx == 41) == (t % 12 < 7); p.box(x + dx, 4, 11, 2, '#dfe7fb' if on else '#46588a', 0)
    p.box(x + 20, 4, 18, 9, '#2c3f78', 1.5, '#6f86c2'); [p.px(x + q, 4, glow, 1, 9) for q in (18, 39)]; p.px(x + 26, 16, '#46588a', 6, 1)
    p.px(x + 10, 9, '#a9b9e2', 3, 9); p.px(x + 7, 12, '#a9b9e2', 9, 3); dx, dy = ((0, -3), (3, 0), (0, 3), (-3, 0))[at]; p.px(x + 10 + dx, 12 + dy, '#ffffff', 3, 3); p.px(x + 11, 13, '#46588a')
    for i, (dx, dy, c) in enumerate(((0, -4, '#3ddbb4'), (4, 0, '#ff5a6e'), (0, 4, '#7fa9ff'), (-4, 0, '#ff7ad1'))): p.art(x + 45 + dx, 12 + dy, ROUND, {'x': '#ffffff' if at == i else c})
    for dx, u, v in ((21, cos(a), sin(a)), (37, sin(a * 2), cos(a))): p.ball(x + dx, 25, 6, '#46588a'); p.ball(x + dx, 25, 5, '#1b2747'); p.ball(x + dx + u * 1.8, 25 + v * 1.8, 3.6, '#c3cfee'); p.ball(x + dx + u * 1.8 - .8, 24.2 + v * 1.8, 1.6, '#ffffff')
def space(p, t):  # three spiral arms round a bright core, the apps strung along them; a third of a turn each loop
    spin = -t / 30 * TAU / 3; at = lambda r, a: (32 + cos(a) * r, 17 + sin(a) * r * .52)
    for i in range(210):
        f = noise(i, 1) ** .75; r = 4 + 28 * f; a = f * 3.6 + spin + (noise(i, 2) + noise(i, 7) - 1) * (.62 - .3 * f); c = mix((L, CYAN, B, '#b39cff', G)[int(noise(i, 4) * 5)], .3 + .7 * noise(i, 5))
        for arm in range(3): x, y = at(r, a + arm * TAU / 3); p.px(int(x), int(y), c)
    for r, c in ((6, '#6b4a1c'), (4.6, '#e09a3a'), (3.4, '#ffdc8c'), (2.2, '#ffffff')): p.d.ellipse([(32.5 - r) * S, (17.5 - r * .8) * S, (32.5 + r) * S, (17.5 + r * .8) * S], fill=c)
    for i, (c, g) in enumerate(((E, '#ffffff'), (R, '#ffffff'), (G, '#ffffff'))):
        for arm in range(3): f = (.34, .62, .9)[i]; x, y = at(4 + 28 * f, f * 3.6 + spin + arm * TAU / 3); x, y = round(x) - 2, round(y) - 2; p.px(x, y + 1, c, 5, 3); p.px(x + 1, y, c, 3, 5); p.px(x + 2, y + 1, g, 1, 3); p.px(x + 1, y + 2, g, 3)
    for x, y, u, v in ((0, 0, 1, 1), (63, 0, -1, 1), (0, 33, 1, -1), (63, 33, -1, -1)): [p.px(x + u * i, y, '#4aa6cc') for i in range(5)]; [p.px(x, y + v * i, '#4aa6cc') for i in range(4)]
def teleport(p, t):  # two fingers on the forehead, a flash, and only the empty room is left
    gone = 15 <= t < 32; up = swing((t - 4) / 4) if t < 15 else 1 - swing((t - 34) / 4) if t >= 32 else 0; p.box(1, 0, 62, 34, '#15203f', 3, F)
    p.box(4, 4, 13, 14, '#0b1430', .5, '#4a63a6'); p.poly([(7.6, 5), (8.4, 5), (10.6, 17), (5.4, 17)], G); p.px(7, 15, '#0b1430', 2, 2); p.px(6, 12, '#a86f1e', 4); p.ball(13.6, 8, 1.6, '#fff1c4')  # the window
    for i, (c, h) in enumerate(((R, 6), (E, 7), (B, 5), (G, 6), ('#b39cff', 7))): p.px(50 + i * 2, 12 - h, c, 2, h); p.px(50 + i * 2, 13 - h, mix(c, .5), 2)
    p.px(49, 12, M, 12); [p.ball(x, y, 2.6, c) for x, y, c in ((54, 21, '#3fae7e'), (58.6, 21, '#3fae7e'), (56.3, 18.8, E))]; p.box(53, 23, 7, 5, O, .8); p.px(50, 28, M, 12)
    if not gone:
        HAIR, SKIN_, EYE = '#5a4b8c', '#eda56d', '#2b1b2e'; p.box(14, 26, 34, 20, JEANS, 8); p.ball(31, 26.5, 6, '#86a6ee'); p.box(28, 20, 6, 9, '#c67c48', 2.8)  # hoodie and neck
        for x in (22.6, 39.4): p.ball(x, 14.5, 1.9, '#d98d56')
        p.d.ellipse([21.6 * S, 1 * S, 40.4 * S, 20 * S], fill=HAIR); p.box(23, 7, 16, 16, SKIN_, 7); p.poly([(22, 13), (22, 6), (35, 5), (33, 8.4), (27, 9.6), (24.4, 13)], HAIR); p.poly([(33, 5), (39, 6), (40, 13), (38, 11), (36.6, 8.4)], HAIR); p.line([(26.5, 4.6), (31, 3.2)], '#8a7ac6', 1)
        shut = 9 <= t < 15 or t in (2, 38); [p.px(x, 14 if shut else 13, EYE, 2, 1 if shut else 3) for x in (27, 33)]; [p.px(x, 17, '#f58b6c', 2) for x in (25, 35)]; p.px(28, 18, '#a8483c'); p.px(33, 18, '#a8483c'); p.px(29, 19, '#a8483c', 4)
        if up > 0:  # my hand comes up from the side
            d = 26 * (1 - up); e = 9 * (1 - up); p.line([(57 + e, 40 + d), (47.4 + e, 19 + d)], '#3f63b8', 6.4); p.line([(54 + e, 36 + d), (46.4 + e, 19 + d)], '#5f86e0', 2); p.line([(44.4 + e, 18.6 + d), (49.6 + e, 16.6 + d)], '#cfdcff', 1.6)
            p.ball(45 + e, 13.6 + d, 3.5, O); p.ball(46.6 + e, 14.6 + d, 2.2, '#b87344'); p.line([(44.6 + e, 12.8 + d), (38.4 + e, 10.4 + d)], '#c67c48', 1.7); p.line([(44 + e, 11 + d), (37.6 + e, 8 + d)], '#ffc48c', 2)
    f = next((1 - abs(t - c) / 2.5 for c in (15, 32) if abs(t - c) < 2.5), 0)
    if f > 0:
        for i in range(14): a = i * TAU / 14 + t; r = 33 * (1.1 - f * .4); p.line([(32, 17), (32 + cos(a) * r, 17 + sin(a) * r * .6)], mix(CYAN, .5 + f * .5), 1.3)
        p.ball(32, 17, 15.5 * f, mix(CYAN, .9)); p.ball(32, 17, 12.5 * f, '#ffffff')
    for x, c in ((4, '#6f83bd'), (8, '#ff4646'), (12, '#6f83bd')): p.box(x, 28, 3, 3, c, 1)
def pod(p, t):  # the menu moves when the wheel turns; the two music services it plays
    a = t / 32 * TAU * 2; hop = int(sin(a / 2) > .3), int(sin(a / 2) < -.3); p.box(18, -1, 28, 38, '#101628', 4, F); p.px(21, 1, '#f4f7ff', 22, 14); p.px(21, 1, '#a7b4d6', 22, 2); p.px(27, 1, K, 9, 1); p.px(39, 1, E, 3, 1)
    row = t // 4 % 8; row = row if row < 4 else 7 - row
    for i, n in enumerate((10, 13, 8, 12)): on = i == row; y = 3 + i * 3; (p.px(21, y, '#2f7be6', 22, 3) if on else None); p.px(23, y + 1, '#ffffff' if on else '#33426e', n); p.px(40, y + 1, '#ffffff' if on else '#7f8db5')
    p.ball(32, 25, 7.9, '#e9effc'); p.ball(32, 25, 2.9, '#101628'); p.px(30, 18, '#5a6b96', 4); p.px(25, 25, '#5a6b96', 2); p.px(37, 25, '#5a6b96', 2); p.px(31, 31, '#5a6b96', 2); p.ball(32 + cos(a) * 5.3, 25 + sin(a) * 5.3, 1.8, O)
    y = 10 - hop[0]; p.box(1, y, 14, 14, '#fa3c58', 3.4); p.px(4, y, '#ff7d8f', 8); p.art(4, y + 2, ['..xxxxxx', '..xxxxxx', '..x....x', '..x....x', '..x....x', '.xx...xx', 'xxx..xxx', 'xxx..xxx', '.x....x.'], {'x': '#ffffff'})  # Apple Music
    y = 17 - hop[1]; p.ball(56, y, 7.2, '#ff2b3a'); p.ring(56, y, 5, '#ffffff', 1.1); p.poly([(54.4, y - 2.9), (54.4, y + 2.9), (59.2, y)], '#ffffff')  # YouTube Music
HELLO = json.loads((HERE / 'hello.json').read_text())
def tired(p, t):  # blue ink on lined paper: writes helo, crosses it out, turns the page and writes hello
    p.box(0, 0, 64, 34, '#d6cfbb', 2); [p.px(0, y, '#93a9da', 64) for y in (6, 16, 26)]; p.px(5, 0, '#e58a86', 1, 34); INK = '#1c3fb0'
    def word(k, part):
        st = [[(10.5 + a * 22, 4.6 + b * 21.4) for a, b in s] for s in HELLO[k]]; n = max(2, int(sum(map(len, st)) * part)); tip = None
        for s in st:
            q = s[:n]; n -= len(s)
            if len(q) > 1: p.line(q, INK, 1.7); tip = q[-1]
            if n <= 0: break
        return tip
    if t < 20:
        tip = word('wrong', min(1, (t + 1) / 12))
        if t > 12: k = min(1, (t - 12) / 4); tip = (9 + 41 * k, 21 - 5 * k); p.line([(9, 21), tip], '#e2453a', 2)
    else: tip = word('right', min(1, (t - 19) / 16))
    x, y = tip; p.line([(x + 4, y - 5), (x + 13, y - 19)], '#1a2750', 3.8); p.line([(x + 3.6, y - 6.4), (x + 11.6, y - 19)], '#5a74ba', 1); p.poly([(x, y), (x + 1.4, y - 4.6), (x + 4.6, y - 2.4)], '#d9a032')
CAR = ['.PPPPPPPPPPPPPPPP.', '...k..........k...', '....bbbbbbbbbb....', '...bbGbbbbbbbbb...', '..wwwwwwwwwwwwww..', '.wwwwwwwwwwwwwwww.', 'wrrrrwwwwwwwwrrrrw', 'wrrrrwwwwwwwwrrrrw', 'wwwwwwkkkkkkwwwwww', '.PPPPPPPPPPPPPPPP.', '.KKK..........KKK.']
def desk(p, t):  # four of its wallpapers under the menu bar and the dock: the night race, rain, a pond, a black hole
    if t < 22:
        k, sway = t / 22 * 4 % 1, sin(t / 22 * TAU) * 4
        for y in range(14): p.px(0, y, mix('#ff5fa0', (y / 14) ** 1.5, '#1c1a56'), 64)
        p.d.pieslice([22 * S, 4 * S, 42 * S, 24 * S], 180, 360, fill='#ffb35c'); [p.px(22, y, '#b84a86', 20) for y in (9, 11)]
        for i in range(16): h = 3 + round(6 * noise(i, 9)); (p.px(i * 4, 14 - h, '#17153f', 4, h), p.px(i * 4 + 1, 15 - h, CYAN if i % 2 else G), p.px(i * 4 + 2, 17 - h, G if i % 2 else PINK)) if not 5 <= i <= 10 else None
        p.px(0, 14, '#241a4a', 64, 20); p.poly([(29, 14), (35, 14), (60, 34), (4, 34)], '#3a3a5c')
        for i in range(7): z = ((i + k) / 7) ** 2; y = 14 + 20 * z; h = .6 + 3 * z; c = PINK if i % 2 else L; [p.poly([(32 + s * (3 + 25 * z), y), (32 + s * (3.6 + 28 * z), y), (32 + s * (3.6 + 28 * min(1, z + h / 20)), y + h), (32 + s * (3 + 25 * min(1, z + h / 20)), y + h)], c) for s in (-1, 1)]
        p.art(23 + round(sway), 17, CAR, {'P': PINK, 'k': '#3a4068', 'w': '#f3f3f6', 'b': '#3558b8', 'G': '#bcd2ff', 'r': '#ff2244', 'K': '#30344f'})
    elif t < 32:  # drops on the glass, city lights behind it
        p.px(0, 0, '#23335f', 64, 34); [p.ball(4 + i * 8, 20 + 6 * noise(i, 3), 3.6, mix((G, B, R, E)[i % 4], .55, '#23335f')) for i in range(8)]
        for i in range(20): v = .4 + noise(i, 1) * 1.7; y = round((noise(i, 2) * 34 + (t - 22) * v) % 36); x = int(1 + i * 3.2); p.px(x, y - 7, '#42568f', 1, 7); p.px(x, y, '#ffffff', 1, 2)
    elif t < 42:  # rings on the water
        p.px(0, 0, '#0d2f45', 64, 34)
        for i, (x, y) in enumerate(((20, 12), (46, 22), (36, 7))): [p.ring(x, y, q, mix('#a5f0f2', 1 - q / 25, '#0d2f45'), 1.1, q * .5) for n in range(3) if 0 < (q := (t - 32 - i * 1.5) * 2.3 - n * 5) < 25]
        [(p.ball(x, y, 2.6, '#3fae7e'), p.poly([(x, y), (x + 3, y - 2), (x + 3, y + .4)], '#0d2f45')) for x, y in ((9, 25), (55, 11))]; p.px(54, 9, PINK, 2, 2)
    else:  # gas bent around a dark star
        a = (t - 42) * .5; [p.px(int(noise(i, 1) * 64), int(noise(i, 2) * 34), mix(L, .3 + .6 * noise(i, 3))) for i in range(46)]
        for r, c in ((13.4, '#8a3d10'), (12.2, '#ff8a2c'), (10.8, '#ffe2a8')): p.ball(32, 16.5, r, c)
        p.ball(32, 16.5, 9.4, K)
        for r, h, c in ((30, 3, '#7a3510'), (26, 2.2, '#ff8a2c'), (20, 1.3, '#ffe9bd')): p.d.ellipse([(32 - r) * S, (18 - h) * S, (32 + r) * S, (18 + h) * S], fill=c)
        [p.ball(32 + cos(a + i) * 25, 18 + sin(a + i) * 2, .8, '#fff6dd') for i in range(7)]; p.d.pieslice([22.6 * S, 7.1 * S, 41.4 * S, 25.9 * S], 180, 360, fill=K)
    p.px(0, 0, '#101a36', 64, 2); [p.px(x, 0, c, w) for x, w, c in ((1, 2, '#ffffff'), (5, 4, M), (10, 3, M), (49, 2, M), (53, 2, M), (57, 6, L))]; p.box(26, -2, 12, 5, K, 1)
    p.box(16, 29, 32, 6, '#31447c', 1.5); [p.px(18 + i * 4, 30, c, 3, 3) for i, c in enumerate((B, L, E, R, G, '#b39cff', CYAN))]
def pulse(p, t):  # a drop of black liquid grows spikes with the load and swells on every heartbeat; the numbers of the real panel
    load = .5 - .5 * cos(t / 30 * TAU); b = max(0, 1 - (t % 10) / 4); cx, cy = 45, 17; q = np.linspace(0, TAU, 160, endpoint=False)
    long = lambda i: 8 * (.12 + .88 * load) * (.62 + .38 * sin(i // 16 * 2.4 + t * .42)) * max(0, cos((i % 16 - 8) / 16 * TAU / 1.15)) ** 2.6
    edge = lambda extra: [(cx + cos(e + t / 30 * TAU / 10) * (7.6 + b + extra + long(i)), cy + sin(e + t / 30 * TAU / 10) * (7.6 + b + extra + long(i))) for i, e in enumerate(q)]
    p.poly(edge(.6), '#b4c4f0'); p.poly(edge(-.7), '#1d2849'); p.ball(cx, cy + .8, 5.4 + b, mix('#ff4a3c', .35 + .4 * load + .25 * b, '#1d2849')); p.ball(cx, cy + 1.2, 3 + b, mix('#ffb08a', .3 + .7 * b, '#ff4a3c')); p.arc(cx, cy, 7, 3.5, 4.6, '#ffffff', 1.3); p.arc(cx, cy, 7, .7, 1.2, '#7f93cf', 1.1)
    n = 18 + int(load * 6.9) * 9; p.big(2, 2, str(n), '#ffffff' if n < 75 else R); p.text(15, 4, '%', M)
    p.art(2, 14 - (b > .6), ['.xx.xx.', 'xxxxxxx', 'xxxxxxx', '.xxxxx.', '..xxx..', '...x...'], {'x': mix(R, .7 + .3 * b)}); p.text(11, 14, str(64 + int(load * 6.9) * 5)[:3], L)
    for y, k, c in ((24, .62, '#66d9ff'), (28, .2 + .5 * load, '#ffd159'), (32, .34, '#b39cff')): p.px(2, y, '#2a3a66', 24); p.px(2, y, c, round(24 * k))
def awake(p, t):  # tap the cup: it turns amber and steams, the time runs down and the line gets shorter
    on = t >= 6; left = 120 - max(0, t - 6) // 10; p.big(2, 3, f'{left // 60}:{left % 60:02d}', '#ffffff') if on else p.text(3, 5, 'OFF', '#8492b4'); p.px(2, 13, AMBER if on else '#6f7ea3', 2, 2); p.px(6, 13, '#6f7ea3', 17, 1)
    s = 1 + .1 * max(0, 1 - abs(t - 7) / 2); p.ball(51, 10.5, 10 * s, AMBER if on else '#2a3a66'); (p.arc(51, 10.5, 9.4, 3.3, 4.2, '#ffd9a0', 1.1) if on else None); p.art(45, 9, ['ccccccccc...', 'ccccccccccc.', 'ccccccccc.cc', 'ccccccccc.cc', 'ccccccccccc.', '.ccccccc....', '............', 'ccccccccc...'], {'c': '#fff6e4' if on else '#c3cfee'})
    if on: [p.px(46 + i * 3 + (t // 3 + y // 2 + i) % 2, y, '#ffffff') for i in range(3) for y in (3, 4, 5, 6) if (t + i * 2 + y) % 9 < 6]
    p.px(2, 22, '#2a3a66', 60); (p.px(2, 22, AMBER, 60 * (1 - (t - 6) / 60)) if on else None)
    for i, n in enumerate(('15', '30', '1H', '2H', '4H')): x = 2 + i * 12 + (i > 2); lit = on and i == 3; p.box(x, 26, 11, 7, AMBER if lit else '#223058', 2.4); p.text(x + 2, 27, n, '#241405' if lit else '#dfe7fb')
def mixer(p, t):  # the apps that play sound: white is the volume, mint is the sound itself, one gets turned down
    a = t / 30 * TAU
    for i, (c, name, g) in enumerate((('#fa3c58', 13, 'note'), ('#4c8dff', 9, 'web'), ('#2fae78', 15, 'video'))):
        y = i * 12 + 1; v = (.8, .56 + .36 * cos(a), 1)[i]; x1 = round(14 + 33 * v); level = abs(sin(a * (3 + i) + i)) * .5 + abs(sin(a * 7 + i * 2)) * .4
        p.box(0, y, 9, 9, c, 2); p.art(1, y + 1, GLYPH[g], {'x': '#ffffff'}); p.px(13, y + 1, L, name); p.px(13, y + 6, '#2a3a66', 34, 2); p.px(13, y + 6, L, x1 - 13, 2); p.px(13, y + 6, MINT, (x1 - 13) * level, 2); p.art(x1 - 2, y + 5, ROUND, {'x': '#ffffff'}); n = f'{round(v * 20) * 5}'; p.text(65 - len(n) * 4, y + 2, n, '#ffffff' if i == 1 else M)
def tuck(p, t):  # one click on the little arrow and the icons slide right, into it; pointing at it brings them back out
    away = swing((t - 10) / 8) if t < 29 else 1 - swing((t - 29) / 6)
    p.px(0, 0, '#22356b', 64, 14); p.px(0, 14, '#4a66b4', 64)
    for i, (g, c) in enumerate((('cam', '#b39cff'), ('bolt', G), ('note', R), ('web', CYAN))): x = round(15 + i * 9 + away * 37); (p.art(x, 4, GLYPH[g], {'x': c}) if x < 51 else None)
    p.px(50, 0, '#22356b', 14, 14)  # they vanish at the arrow
    p.box(-6, -6, 18, 17, K, 3); p.px(7, 5, '#2a3a66', 2, 2)  # the notch
    p.art(51, 4, ['..x', '.xx', 'xx.', 'x..', 'xx.', '.xx', '..x'] if 10 <= t < 29 else ['x..', 'xx.', '.xx', '..x', '.xx', 'xx.', 'x..'], {'x': '#ffffff'}); p.box(56, 5, 7, 5, None, .1, '#c3cfee'); p.px(57, 6, E, 3, 3); p.px(63, 6, '#c3cfee', 1, 3)
    p.box(5, 19, 34, 18, '#17234a', 2, '#4a63a6'); [p.px(8 + i * 3, 21, c, 2, 2) for i, c in enumerate((R, G, E))]; p.px(8, 25, '#6f83bd', 24); p.px(8, 28, '#4a63a6', 17); p.px(8, 31, '#4a63a6', 21)
    if 9 <= t < 12: p.box(48, 2, 9, 11, None, 2, mix(L, 1 - (t - 9) / 4), 1)  # the click
    go = swing(t / 7) if t < 16 else 1 - swing((t - 17) / 5) if t < 25 else swing((t - 25) / 4) if t < 33 else 1 - swing((t - 33) / 3); pointer(p, round(56 - 4 * go), round(22 - 11 * go) + (9 <= t < 11))
TITLE = ['.xxx..x...x.xxx.x...x....xxx...xxxx', 'x...x.xx..x..x..x..x....x...x.x....', 'x...x.x.x.x..x..x.x.....x...x.x....', 'xxxxx.x..xx..x..xx......x...x..xxx.', 'x...x.x...x..x..x.x.....x...x.....x', 'x...x.x...x..x..x..x....x...x.....x', 'x...x.x...x.xxx.x...x.o..xxx..xxxx.']
CORAL, GLOVE = '#ff5f4d', '#7d8a5c'
def glove(p, x, y, s):  # one of my work gloves, s: 1 is the left one, -1 the right one
    p.line([(x - 5 * s, y + 13), (x, y + 4)], '#4c5638', 8); p.line([(x - 3.6 * s, y + 9), (x - 1 * s, y + 5)], '#6a7550', 7); p.ball(x, y + 2, 4, GLOVE); [p.line([(x + (i * 1.9 - 2) * s, y), (x + (i * 1.9 - .6) * s, y - 3.4 + abs(i - 1))], '#94a270' if i % 2 else GLOVE, 1.9) for i in range(4)]; p.px(x - 2, y + 2, '#c9d3a4', 4)
def camera(p, x, y, s, w=1.):  # the old film camera from the bench, w: how far it is turned
    p.box(x - 4.2 * s * w, y - 1.7 * s, 8.4 * s * w, 4.8 * s, '#39404f', .5 * s); p.box(x - 4.2 * s * w, y - 2.4 * s, 8.4 * s * w, 1.5 * s, '#dfe5f2', .3 * s); p.box(x - 1.5 * s * w, y - 3.4 * s, 3 * s * w, 1.8 * s, '#dfe5f2', .3 * s); p.px(x + 2.2 * s * w, y - 3 * s, CORAL, s * w, .7 * s)
    for r, c in ((2.1, '#aeb9d2'), (1.6, '#1a2036'), (1.05, '#3f7bd8'), (.4, '#e8f2ff')): p.d.ellipse([(x - r * s * w) * S, (y + .6 * s - r * s) * S, (x + r * s * w) * S, (y + .6 * s + r * s) * S], fill=c)
def anikos(p, t):  # my site: a tablet in two gloves, PLAY, then the armory, where a project is picked up off the bench
    play = t < 16; sway = round(sin(t / 48 * TAU * 2))
    for y in range(0, 15):  # wooden wall, red light from the left, a warm lamp on the right
        for x in range(0, 64, 2): p.px(x, y, mix(mix('#d8352a', 1 - x / 40, '#c08a55'), (.16 if y % 5 == 4 else .42 + .1 * noise(y // 5, x // 14)) * (.6 if play else 1)), 2)
    if play:
        p.px(0, 15, '#2a1512', 64, 19); down = 34 * swing((t - 13) / 3); y = round(down) + (t % 12 > 5) * 0
        p.box(7, 2 + y, 50, 29, '#3a404c', 3.4, '#5d6675', 1.4); [p.box(a, b + y, 6, 6, '#7a8496', 2) for a, b in ((6, 1), (52, 1), (6, 26), (52, 26))]; p.box(10, 5 + y, 44, 23, '#0b0c10', 1); p.px(12, 6 + y, CORAL, 5); p.px(20, 6 + y, '#6f7890', 6); p.px(28, 6 + y, '#6f7890', 6); p.px(47, 6 + y, '#6f7890', 5)
        p.art(15, 9 + y, TITLE, {'x': '#ffffff', 'o': CORAL}); hit = 9 <= t < 12; p.box(22, 19 + y, 20, 7, '#ffffff' if hit else CORAL, 1); p.text(25, 20 + y, 'PLAY', CORAL if hit else '#ffffff')
        glove(p, 6, 19 + y, 1); glove(p, 58, 19 + y, -1)
    else:
        grab = swing((t - 21) / 4) * (1 - swing((t - 43) / 4)); lift = swing((t - 25) / 5) * (1 - swing((t - 38) / 5)); X, Y = 36, 17
        p.box(16, 1, 15, 9, '#4b2c26', .5); [p.ring(19.5 + i * 4, 4.5, 1.6, c) for i, c in enumerate((CORAL, G))]; p.px(26, 3, M, 4); p.px(27, 4, M, 1, 4); [(p.ball(3 + i * 4, 8, 1.4, G), p.px(2 + i * 4, 9, '#b9822a', 2, 2)) for i in range(3)]; p.px(0, 11, '#6e4a35', 13)
        p.px(0, 15, '#2a1512', 64, 19); p.poly([(9, 13), (55, 13), (64, 25), (0, 25)], '#a9805c'); [p.line([(9 + i * 11.5, 13), (i * 16, 25)], '#7d5b40', .9) for i in (1, 2, 3)]; p.px(0, 24, '#5d412e', 64, 2); [p.px(x, 26, '#5d412e', 3, 8) for x in (4, 57)]
        p.poly([(13, 17), (24, 16), (25, 21), (12, 22)], '#8cc4ee'); p.line([(14, 20), (18, 18), (23, 19)], '#ffffff', .8); p.box(27, 13, 3.6, 4, '#ffffff', .5); p.px(30, 14, '#ffffff', 1.4, 2)  # blueprint and coffee
        p.poly([(45, 7), (57, 7), (58, 17), (46, 17)], '#d5dbe8'); p.poly([(46, 8), (56, 8), (57, 16), (47, 16)], '#0f1e3c'); p.arc(51.5, 12, 3, t * .3, t * .3 + 4, '#ff8a4c', 1.3); p.arc(51.5, 12, 1.4, t * .3 + 2, t * .3 + 6, '#5ab0ff', 1.2); p.poly([(46, 17), (58, 17), (61, 20), (47, 20)], '#aab3c6')  # laptop
        p.box(15, 28, 15, 7, '#d8342c', 1); p.px(15, 30, '#8f1d18', 15); p.px(20, 27, '#ff8a7a', 5); p.px(22, 30, G)  # the locked toolbox
        cx, cy, s = X + (31 - X) * lift, Y + (16 - Y) * lift, 1 + 1.9 * lift; camera(p, cx, cy, s, 1 if lift < 1 else .55 + .45 * abs(cos((t - 30) / 8 * math.pi)))
        glove(p, 5, 28 - sway, 1); hx, hy = 59 + (40 - 59) * grab, 28 + (22 - 28) * grab + sway * (1 - grab); glove(p, hx + (cx + 5 * s - hx) * lift * .9, hy + (cy + 5 - hy) * lift, -1)
        if lift > .9: [(p.px(x if u > 0 else x - 2, y, CORAL, 3), p.px(x, y if v > 0 else y - 2, CORAL, 1, 3)) for x, y, u, v in ((15, 4, 1, 1), (47, 4, -1, 1), (15, 27, 1, -1), (47, 27, -1, -1))]
    (p.ball(2.5, 2.5, 1.3, '#ff4646') if t % 12 < 7 else None); p.px(5, 2, '#ffffff', 5) if not play else None

SHOWS = [  # file, name, what it is, made with, drawing, how many pictures, the one to show when nothing may move
    ('halo-notch', 'Halo Notch', 'Hover over the notch and a record slides out, playing your song.', 'Swift', notch, 36, 18),
    ('halo-point', 'Halo Point', 'Aim at the Mac with just your finger, or with the iPhone.', 'Swift', point, 30, 4),
    ('halo-flick', 'Halo Flick', 'Flick a photo off the iPhone and it lands where you aimed.', 'Swift', flick, 30, 13),
    ('halo-deck', 'Halo Deck', 'The iPhone becomes a deck of buttons for the Mac.', 'Swift', deck, 30, 11),
    ('halo-pad', 'Halo Pad', 'The iPhone becomes a game controller, rumble included.', 'Swift', pad, 30, 5),
    ('halo-space', 'Halo Space', 'All your apps as a galaxy that you turn with your hand.', 'Swift', space, 30, 0),
    ('teleport', 'Teleport', 'Touch your forehead and vanish from the video call.', 'Swift', teleport, 40, 11),
    ('pod', 'Pod', 'An iPod click wheel for Apple Music and YouTube Music.', 'Swift', pod, 32, 5),
    ('tired-pen', 'Tired Pen', 'Types in your own handwriting, mistakes and all.', 'JavaScript', tired, 44, 38),
    ('desk', 'Desk', 'A living wallpaper: a night race, rain, a pond, a black hole.', 'Swift + Metal', desk, 54, 3),
    ('pulse', 'Pulse', 'The Mac as a drop of black liquid that spikes when it works hard.', 'Swift', pulse, 30, 14),
    ('awake', 'Awake', 'Stops the Mac from falling asleep, for as long as you say.', 'Swift', awake, 36, 20),
    ('mix', 'Mix', 'A volume slider for every app that plays sound.', 'Swift', mixer, 30, 3),
    ('tuck', 'Tuck', 'Hides the menu bar icons you never look at.', 'Swift', tuck, 36, 8),
    ('portfolio', 'ANIK.OS', 'My portfolio: a 3D room where you pick my projects up off a bench.', 'JavaScript', anikos, 48, 4),
]
P, OX, OY = 3.94, 16, 17  # distance between dots, and where the first one sits

def paths(dots):  # [(x, y, colour, size)]
    by = {}
    for x, y, c, v in dots: by.setdefault((c, v), []).append((x, y))
    out = ''
    for (c, v), pts in by.items():
        runs, d, px, py = [], '', 0, 0
        for x, y in pts:
            if runs and runs[-1][1] == y and runs[-1][0] + runs[-1][2] == x: runs[-1][2] += 1
            else: runs.append([x, y, 1])
        for x, y, n in runs: d += f"{'m' if d else 'M'}{x - px:.4g} {y - py}h{n - 1 or ''}.1"; px, py = x + n - .9, y  # neighbours share one line of dots
        out += f'<path stroke="{c}" stroke-width="{v}" d="{d}"/>'
    return out
def svg(name, what, made, draw, N, still, turn=0):  # turn: the screens change one after another, never all in the same moment
    frames = []
    for t in range(N):  # the colour that fills most of the square, so edges stay clean
        p = Pen(); draw(p, t); c = np.asarray(p.im).astype(int) @ [65536, 256, 1]; c = np.sort(c.reshape(H, S, W, S).transpose(0, 2, 1, 3).reshape(H, W, -1), -1); full = c > 0
        many = (c[..., None, :] == c[..., :, None]).sum(-1) * full; best = np.take_along_axis(c, many.argmax(-1)[..., None], -1)[..., 0] * (full.mean(-1) > .4); frames.append(np.stack([best >> 16, best >> 8 & 255, best & 255], -1).astype(float))
    a = np.stack(frames); v = (a.max(-1) / 255) ** .8; full = np.clip(a / np.maximum(v, .01)[..., None] * np.clip(v * 1.08, .5, 1)[..., None], 0, 255).astype('uint8')
    q = Image.fromarray(full.reshape(N * H, W, 3)).quantize(36, method=Image.Quantize.MEDIANCUT, kmeans=3, dither=Image.Dither.NONE); pal = q.getpalette(); ids = np.asarray(q).reshape(N, H, W); lev = np.digitize(v, (.15, .34, .56))
    code = np.where(lev > 0, lev * 100 + ids, 0); base = np.array([[np.bincount(code[:, y, x]).argmax() for x in range(W)] for y in range(H)])  # each dot is painted once the way it is most of the time
    ink = lambda c: ('#%02x%02x%02x' % tuple(pal[c % 100 * 3:c % 100 * 3 + 3]), (.5, .74, .9)[c // 100 - 1]) if c else ('#1b2542', .32)
    cells = lambda where, keep: [(x, y, *ink(int(where[y, x]))) for y in range(H) for x in range(W) if keep[y, x]]
    def frame(t): diff = cells(code[t], code[t] != base); return paths([(x, y, '#0a0e1a', 1.06) for x, y, *_ in diff]) + paths(diff)  # and a picture only repaints the dots that differ
    rows = ['']
    for w in what.split():
        if len(rows[-1]) + len(w) + 1 > 37: rows.append(w)
        else: rows[-1] += (' ' if rows[-1] else '') + w
    assert len(rows) <= 2, name
    text = ''.join(f'<text x="16" y="{195 + i * 17}" fill="#a9b6d4" font-size="11">{r}</text>' for i, r in enumerate(rows))
    moving = ''.join(f'<g class="f{" s" if t == still else ""}" style="animation-delay:{(t - N) * .1 - turn / 60:.3f}s">{frame(t)}</g>' for t in range(N))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" id="still" viewBox="0 0 280 230" role="img" aria-label="{name}: {what} Made with {made}."><style>.f{{opacity:0;animation:f {N * .1:.1f}s steps(1) infinite}}.s{{opacity:1}}@keyframes f{{0%{{opacity:1}}{100 / N:.3f}%,100%{{opacity:0}}}}text{{font-family:ui-monospace,SFMono-Regular,"SF Mono",Menlo,Consolas,"Liberation Mono",monospace;font-weight:500}}#still:target .f{{animation:none}}</style>
<defs><pattern id="o" width="{P}" height="{P}" patternUnits="userSpaceOnUse" x="{OX - P / 2:.2f}" y="{OY - P / 2:.2f}"><circle cx="{P / 2}" cy="{P / 2}" r=".62" fill="#1b2542"/></pattern></defs>
<rect x=".5" y=".5" width="279" height="229" rx="12" fill="#0a0e1a" stroke="#fff" stroke-opacity=".12"/><rect x="{OX - P / 2:.2f}" y="{OY - P / 2:.2f}" width="{W * P:.1f}" height="{H * P:.1f}" fill="url(#o)"/>
<g transform="translate({OX} {OY}) scale({P})" fill="none" stroke-linecap="round" stroke-dasharray="0 1">{paths(cells(base, base > 0))}{moving}</g>
<text x="16" y="175" fill="#e6edfb" style="font-size:14px;font-weight:700">{name}</text><text x="264" y="175" text-anchor="end" fill="{G}" font-size="11.500">{made}</text>{text}</svg>\n'''

def make(show): text = svg(*show[1:], SHOWS.index(show) % 6); (HERE.parent / f'{show[0]}.svg').write_text(text); return f'{show[0]} {len(text) // 1024} KB'
if __name__ == '__main__':
    with get_context('fork').Pool() as pool: print(' | '.join(pool.map(make, SHOWS, 1)))
