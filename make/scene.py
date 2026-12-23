"""Types the parts of the picture that stand still: me, the trees, the tower, the city, the river and the boats.
Only needed for a new photo: python3 make/scene.py photo.jpg mask.png
The mask is white where the person is. Nobody else from the photo ends up in the files."""
import json, sys
import numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps
from scipy.ndimage import gaussian_filter as blur
import tower

HERE, NIGHT, K = Path(__file__).parent, (10, 14, 26), 2.2  # K: picture pixels per card unit
W, H, QUAY, TOWER_X = 1050, 680, 606, 532
rng = np.random.default_rng(7)

class Dots:
    """a see-through sheet to put round dots on, drawn 3 times too big and shrunk"""
    def __init__(s, w, h, fill=(*NIGHT, 0)):
        s.size = (round(w * K), round(h * K)); s.im = Image.new('RGBA', (s.size[0] * 3, s.size[1] * 3), fill); s.d = ImageDraw.Draw(s.im)
    def dot(s, x, y, size, c, a=1.0):
        k, r = K * 3, size / 2; s.d.ellipse([(x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k], fill=(*(int(n + (v - n) * a) for v, n in zip(c, NIGHT)), 255))
    def save(s, name, quality): s.im.resize(s.size, Image.LANCZOS).save(HERE / name, quality=quality, method=6)

# ---------- letters ----------
SX, SY, LETTERS = 4, 6, 'ABCDEFGHJKLMNOPQRSTUVXYZabcdefhiklnorstuvxz0123456789'  # each letter is compared with 4 x 6 spots of the picture
def by_letter(a, cols, rows): return a.reshape(rows, SY, cols, SX).transpose(0, 2, 1, 3).reshape(rows, cols, -1)
def alphabet(w, h, km, boost):  # the shape of every letter, how full it is, and its picture
    fs = h * km * 4 * 1.06; font = ImageFont.truetype('/System/Library/Fonts/Menlo.ttc', round(fs), index=1); shapes = []
    for c in LETTERS:
        im = Image.new('L', (round(w * km * 4), round(h * km * 4))); d = ImageDraw.Draw(im); x0, _, x1, _ = d.textbbox((0, 0), c, font=font); d.text(((im.width - x1 + x0) / 2 - x0, (im.height - fs * .73) / 2 - fs * .205), c, font=font, fill=255); shapes.append(im)
    pat = np.stack([np.asarray(k.resize((SX, SY), Image.BOX), float).ravel() / 255 for k in shapes]); full = pat.mean(1); pat = pat - pat.mean(1, keepdims=True)
    return pat / np.linalg.norm(pat, axis=1, keepdims=True), (full - full.min()) / np.ptp(full), [k.resize((round(w * km), round(h * km)), Image.LANCZOS).point(lambda k: min(255, int(k * boost))) for k in shapes]

def typed(im, name, w, h, tw, th, km, oy=0., under=.45, need=.25, gain=1.25, quality=78, sky=None, floor=None, hide=None):  # types a picture; oy: where the first row starts; gives back every letter as [x, y, letter, brightness]
    global count
    cols, rows, s = int(np.ceil(w / tw)), int(np.ceil((h - oy) / th)), im.width / w; page = Image.new('RGBA', (round(cols * tw * s), round(rows * th * s))); page.paste(im, (0, round(-oy * s)))
    p = np.asarray(page, float) / 255; p[..., :3] *= p[..., 3:]; p = np.stack([by_letter(np.asarray(Image.fromarray(p[..., i].astype('float32')).resize((cols * SX, rows * SY), Image.BOX), float), cols, rows) for i in range(4)], -1)
    pat, dense, small = alphabet(tw, th, km, 1.35); lum = p[..., :3].max(-1); weight = lum ** 2 + 1e-5; ink = (p[..., :3] * weight[..., None]).sum(2) / (weight * np.maximum(p[..., 3], .05)).sum(2)[..., None]
    if floor: ink[int((QUAY + 6 - oy) / th):] = np.maximum(ink[int((QUAY + 6 - oy) / th):], np.array(floor) / 255)  # the water is never empty
    size = (round(w * km), round(h * km)); low = im.resize(size, Image.LANCZOS); a = np.asarray(low, float)[..., 3:] / 255; sheet = Image.fromarray(np.clip(np.array(NIGHT) * (1 - under) + np.asarray(low, float)[..., :3] * under, 0, 255).astype('uint8')); solid = Image.fromarray((a[..., 0] * 255).astype('uint8')); out = []
    for y, x in zip(*np.nonzero(p[..., 3].mean(2) >= need)):
        q = lum[y, x] / (lum[y, x].max() + 1e-6); c = q - q.mean(); amp = np.linalg.norm(c); k = int((-abs(dense - q.mean() * .8) * .9 + 1.25 * min(1, amp * .9) * (pat @ (c / (amp + 1e-6))) + rng.random(len(LETTERS)) * .3).argmax())
        at = (round(x * tw * km), round((oy + y * th) * km)); sheet.paste(tuple(int(min(255, v * 255 * gain)) for v in ink[y, x]), at, small[k]); solid.paste(255, at, small[k]); count += 1; out.append([round(x * tw, 1), round(oy + y * th, 1), LETTERS[k], float(ink[y, x].max())])
    if sky: sheet = Image.composite(sheet, Image.new('RGB', size, NIGHT), solid); sky(sheet, solid)
    else: sheet.putalpha(Image.fromarray(np.where(hide(size), 0, np.asarray(solid)).astype('uint8')) if hide else solid)
    sheet.save(HERE / name, quality=quality, alpha_quality=70, method=6); return out
def pick(out, many, bright, keep=lambda x, y: True):  # some of the bright letters, to twinkle
    out = [q[:3] for q in out if q[3] > bright and keep(q[0], q[1])]; return [out[i] for i in sorted(rng.permutation(len(out))[:many])]

# ---------- me, typed ----------
CW, CH, SCALE, FACE_X, TOP, CUT = 3.4, 5.1, .42, 218, .36, .768  # size of a letter, card units per photo pixel, where the face goes, photo rows to use
KM, UNDER = 2.8, .18  # picture pixels per card unit, how much shows between the letters
photo = ImageOps.exif_transpose(Image.open(sys.argv[1])).convert('RGB'); PW, PH = photo.size
mask = Image.open(sys.argv[2]).convert('L').resize(photo.size)
left = PW / 2 - FACE_X / SCALE; right = left + 540 / SCALE; tall = (CUT - TOP) * PH * SCALE; OY = H - tall
size = (round(540 * KM), round(tall * KM)); q = PW / 1456
cut = lambda im: np.asarray(im.crop((round(left), round(TOP * PH), round(right), round(CUT * PH))).resize(size, Image.LANCZOS), float) / 255
bare = Image.new('L', photo.size); pen = ImageDraw.Draw(bare)  # face, ears and neck: the part that gets the warm ink
for a in ([570, 1010, 900, 1440], [548, 1180, 610, 1340], [862, 1180, 925, 1345]): pen.ellipse([k * q for k in a], fill=255)
pen.polygon([(k * q, l * q) for k, l in ((618, 1340), (868, 1340), (884, 1545), (800, 1612), (690, 1618), (616, 1560))], fill=255)
L = cut(photo) @ [.3, .59, .11]; m = np.clip(cut(mask) * 1.15, 0, 1); skin = np.clip(blur(cut(bare), 1.5 * KM), 0, 1); py = np.linspace(TOP, CUT, size[1])[:, None] * PH / q
m[(blur(m, 2.2 * KM) < .93) & (blur(L, KM * .6) > .42) & (skin < .2) & (py < 1330)] = 0  # tree lights that shine through the edge of my hair
m = np.where(py < 1330, np.clip((blur(m, 1.5 * KM) - .42) / .16, 0, 1), m)
warm = skin * np.where(py < 1105, np.clip((blur(L, KM * .7) - .13) / .10, 0, 1), 1)  # my hair stays blue
soft = lambda k: blur(L * m, k * KM) / (blur(m, k * KM) + 1e-3)
at_ = lambda where, ps, to: np.interp(L, [0, *np.percentile(L[where], ps), 1], [0, *to, 1])
face_ = at_((skin > .8) & (L > .1), [2, 20, 50, 80, 98], [.12, .32, .50, .66, .86]); body = at_((m > .9) & (skin < .1), [3, 30, 60, 90, 99], [.05, .22, .38, .64, .90])
hair = (1 - warm) * np.clip((1385 - py) / 40, 0, 1); locks = at_((m > .95) & (hair > .9), [5, 40, 75, 95, 99.5], [.04, .13, .26, .46, .70])
v = np.clip((face_ * skin + body * (1 - skin)) * (1 - hair) + locks * hair + (soft(.6) - soft(3.4)) * ((1.45 - .75 * np.clip((py - 1255) / 40, 0, 1)) * warm + (2.6 + 3.4 * hair) * (1 - warm)), 0, 1)
rim = np.clip(np.abs(np.gradient(blur((m > .5).astype(float), 2 * KM), axis=1)) * KM * 3.4, 0, .85) * (m > .5)  # the lights behind me catch my edges
big = blur(v * m, 3 * KM) / (blur(m, 3 * KM) + 1e-3); cols, rows = round(540 / CW), int(tall / CH)
t = np.clip(v * (1 - hair) + np.clip(v * 1.35 + .06, 0, 1) * hair + (blur(v, .45 * KM) - big) * (1.4 * warm + .9 * (1 - warm)), 0, 1); t = np.maximum(t, rim) * (m > .5)  # crisp glasses, readable hair
shrink = lambda a: np.asarray(Image.fromarray(a.astype('float32')).resize((cols * SX, rows * SY), Image.BOX, box=(0, 0, min(size[0], cols * CW * KM), min(size[1], rows * CH * KM))), float)
cell = lambda a: by_letter(shrink(a), cols, rows)
pat, dense, small = alphabet(CW, CH, KM, 1.25)
WARM, COOL = [(48, 27, 13), (150, 88, 32), (238, 162, 64), (255, 208, 122), (255, 240, 208)], [(22, 30, 60), (54, 78, 152), (104, 144, 232), (172, 202, 255), (240, 246, 255)]
def ink(tone, gold): f = lambda stops: np.stack([np.interp(tone, np.linspace(0, 1, 5), [c[k] for c in stops]) for k in range(3)], -1); return f(COOL) * (1 - gold[..., None]) + f(WARM) * gold[..., None]
spots, on = cell(t), cell(m).mean(2) > .5; V = spots.mean(2); e = np.clip(cell(rim).mean(2) * 1.3, 0, 1)[..., None] * .7; col = ink(V, cell(warm).mean(2)) * (1 - e) + np.array((255, 206, 120)) * e
under = np.where((m > .5)[..., None], np.array(NIGHT) * (1 - UNDER) + ink(t, warm) * UNDER, np.array(NIGHT)); me = Image.fromarray(np.clip(under, 0, 255).astype('uint8')); count, restless = 0, []
paper = np.asarray(me.resize((cols, rows), Image.BOX)); tint = lambda c: '#%02x%02x%02x' % tuple(int(k) for k in c)
for y in range(rows):
    for x in range(cols):
        if not on[y, x] or V[y, x] < .03: continue
        c = spots[y, x] - V[y, x]; amp = np.linalg.norm(c); fit = -abs(dense - V[y, x] ** .8) * 1.5 + .9 * min(1, amp * 3) * (pat @ (c / (amp + 1e-6))) + rng.random(len(LETTERS)) * .13; best = np.argsort(-fit)
        me.paste(tuple(int(k) for k in col[y, x]), (round(x * CW * KM), round(y * CH * KM)), small[best[0]]); count += 1
        if rng.random() < .02 and .2 < V[y, x]: restless.append([round(x * CW, 1), round(y * CH + OY, 1), LETTERS[best[1]], tint(col[y, x]), tint(paper[y, x])])
edge = np.clip((blur((m > .5).astype(float), 1.1) - .35) / .4, 0, 1)
Image.fromarray(np.dstack([np.asarray(me), edge * 255]).astype('uint8'), 'RGBA').save(HERE / 'me.webp', quality=74, method=6)

# ---------- trees wrapped in little lamps, like the ones behind me that night ----------
trees = Dots(540, H)
def tree(x, foot, crown, thick, seed, near=1.0):  # near: a tree further away is dimmer
    r = np.random.default_rng(seed); cx, cy, rx, ry = crown; k = K * 3; inside = lambda x, y: ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 < 1; wood, bulbs = [], []
    def grow(x, y, a, long, thick, deep):
        pts = [(x, y)]
        for _ in range(max(2, round(long / 4))):
            a += r.normal() * (.03 if deep > 5 else .10) + (.06 * (np.pi / 2 - a) if deep > 5 else 0); x += np.cos(a) * 4; y -= np.sin(a) * 4
            if deep < 6 and not inside(x, y): break
            pts.append((x, y))
        wood.append((thick, pts))
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            for _ in range(5 if deep > 5 else 3): t, w = r.random(), r.normal() * (thick * .30 + (.4 if deep > 4 else 1.5)); bulbs.append((x0 + (x1 - x0) * t + w, y0 + (y1 - y0) * t + r.normal() * 1.1, r.choice([1.3, 1.6, 2.0, 2.6], p=[.34, .34, .22, .10])))
        if deep and inside(x, y - 1):
            for side in (-1, 0, 1) if deep > 2 else (-.8, .8): grow(x, y, a + side * r.uniform(.42, .74) + r.normal() * .10, long_(deep) * r.uniform(.75, 1.1), thick * .60, deep - 1)
    long_ = lambda deep: ry * (.17, .20, .24, .29, .35, .42, .50)[deep]
    grow(x, foot, np.pi / 2, foot - cy - ry * .72, thick, 6)
    for w, pts in sorted(wood, key=lambda q: q[0]):
        trees.d.line([(a * k, b * k) for a, b in pts], fill=(*(int(k * near) for k in (70, 48, 38)), 255), width=max(2, round(w * k)), joint='curve')
        if w > 2: trees.d.line([((a + w * .26) * k, b * k) for a, b in pts], fill=(*(int(k * near) for k in (146, 92, 42)), 255), width=max(1, round(w * k * .18)))
    for a, b, d in bulbs: trees.dot(a, b, d, [(255, 226, 164), (255, 200, 96), (255, 178, 66), (255, 244, 214)][int(r.integers(4))], r.uniform(.45, 1) * near)
def hedge(edge, near, seed):  # lit bushes behind my shoulders, so no dark hole opens next to my neck; edge: points of the top line
    r = np.random.default_rng(seed); xs = np.arange(0, 541, 2.); top = np.interp(xs, *zip(*edge)) + blur(r.normal(size=len(xs)), 3) * 16; k = K * 3
    trees.d.polygon([(0, H * k)] + [(a * k, b * k) for a, b in zip(xs, top)] + [(540 * k, H * k)], fill=(*(int(v * near) for v in (74, 58, 38)), 255))
    for _ in range(9000):
        x = r.uniform(0, 540); y = np.interp(x, xs, top) + r.exponential(60)
        trees.dot(x, y, r.choice([1.3, 1.7, 2.3]), [(255, 200, 96), (255, 178, 66), (196, 140, 70), (120, 132, 74)][int(r.integers(4))], r.uniform(.35, 1.1))
tree(232, 640, (226, 172, 96, 112), 7, 28, .72); tree(330, 640, (326, 306, 70, 118), 5, 27, .74); tree(118, 640, (122, 338, 62, 104), 5, 15, .74)
hedge([(0, 412), (70, 388), (130, 366), (200, 350), (270, 352), (330, 372), (380, 430), (420, 500), (450, 560), (470, 640), (540, 690)], .8, 5)
tree(60, 640, (56, 214, 122, 172), 12, 28); tree(402, 640, (402, 330, 68, 104), 6.5, 47)
def behind_me(size):  # the part of the trees that my body covers anyway
    a = Image.new('L', (540, H)); a.paste(Image.fromarray((edge * 255).astype('uint8')).resize((540, round(tall)), Image.BOX), (0, round(OY))); return np.asarray(a.resize(size)) > 250
seen = lambda x, y, hidden=behind_me((540, H)): not hidden[min(H - 1, max(0, int(y))), min(539, max(0, int(x)))]
lights = pick(typed(trees.im.resize(trees.size, Image.LANCZOS), 'trees.webp', 540, H, 2.6, 3.9, 2.4, under=.42, need=.16, quality=66, hide=behind_me), 560, .7, seen)

# ---------- the tower ----------
bright, iron, _ = tower.paint(); TK, tw, th = 3.2, 2.6, 3.9; size = (round(tower.TW * TK), round(tower.TH * TK)); cols, rows = round(tower.TW / tw), round(tower.TH / th); pat, dense, small = alphabet(tw, th, TK, 1.35)
fit_to = lambda a, to: np.asarray(Image.fromarray(np.clip(a, 0, 1).astype('float32')).resize(to, Image.BOX), float); a = fit_to(iron, size)
sheet = Image.fromarray(np.clip(np.array(NIGHT) * .45 + np.asarray(tower.tint(fit_to(bright, size) / np.maximum(a, .05) * 1.12), float) * .55, 0, 255).astype('uint8')); solid = Image.fromarray((np.clip(a * 1.1, 0, 1) * 255).astype('uint8'))  # the iron shows a little behind its letters
spots = by_letter(fit_to(bright, (cols * SX, rows * SY)), cols, rows); there = by_letter(fit_to(iron, (cols * SX, rows * SY)), cols, rows).mean(2)
iron_ = []
for y, x in zip(*np.nonzero(there >= .3)):
    q = spots[y, x]; c = q - q.mean(); amp = np.linalg.norm(c); fit = -abs(dense - min(1, q.mean() * 1.7) ** .7) * 1.1 + 1.25 * min(1, amp * 2.4) * (pat @ (c / (amp + 1e-6))) + rng.random(len(LETTERS)) * .12; k = int(fit.argmax())
    tone = min(1, np.percentile(q, 85) * 1.3); at = (round(x * tw * TK), round(y * th * TK)); letter = small[k]; count += 1; iron_ += [[round(x * tw - tower.TW / 2, 1), round(y * th - tower.TH + 8, 1), LETTERS[k], tone]]
    sheet.paste(tuple(int(np.interp(tone, (0, .3, .55, .8, 1), z)) for z in ((92, 206, 255, 255, 255), (44, 122, 186, 222, 246), (12, 30, 62, 132, 210))), at, letter); solid.paste(255, at, letter)
sheet.putalpha(solid); sheet.save(HERE / 'tower.webp', quality=80, method=6)

# ---------- the far side of the river ----------
back, blink = Dots(W, H), []; G, R = 2.6, 3.9  # one window is one letter
def block(x0, y0, x1, y1, c): back.d.rectangle([round(q * K * 3) for q in (x0, y0, x1, y1)], fill=(*c, 255))
def shape(pts, c): back.d.polygon([(x * K * 3, y * K * 3) for x, y in pts], fill=(*c, 255))
def dome(x, y, r, h, c): shape([(x + np.cos(t) * r * (1 - .10 * np.sin(t)), y - np.sin(t) * h) for t in np.linspace(0, np.pi, 24)], c)
FARC, STONE, SHADE = (20, 29, 54), (206, 212, 232), (138, 150, 188)
shape([(560, QUAY)] + [(x, QUAY - 26 - 30 * np.exp(-((x - 752) / 74) ** 2)) for x in range(560, W + 1, 6)] + [(W, QUAY)], FARC)  # Montmartre
for _ in range(120): x = rng.uniform(620, 900); y = QUAY - rng.uniform(22, 24 + 30 * np.exp(-((x - 752) / 74) ** 2)); block(x, y, x + 1.1, y + 1.1, (150, 112, 60))
B = QUAY - 53  # Sacre-Coeur
block(732, B - 9, 772, B + 3, SHADE); block(737, B - 12, 767, B + 3, STONE)
for x in (744, 752, 760): dome(x, B + 3, 2.4, 8, (44, 52, 84))
for x, r, h in ((738, 4.2, 11), (766, 4.2, 11)): block(x - r, B - 16, x + r, B - 9, STONE); dome(x, B - 16, r, h, STONE); block(x - .5, B - 30, x + .5, B - 26, STONE)
block(744.5, B - 21, 759.5, B - 10, SHADE); [block(x, B - 20, x + 1.1, B - 14, (44, 52, 84)) for x in np.arange(746, 759, 2.6)]
dome(752, B - 21, 7.6, 19, STONE); shape([(749, B - 20), (752, B - 40), (752, B - 20)], (232, 236, 248)); block(750.6, B - 44, 753.4, B - 39, STONE); block(751.6, B - 49, 752.4, B - 43, STONE)
block(914, QUAY - 44, 938, QUAY - 20, (58, 70, 110)); dome(926, QUAY - 44, 10.5, 19, (198, 146, 50)); shape([(923, QUAY - 45), (925.4, QUAY - 63), (926, QUAY - 45)], (246, 200, 96)); block(924, QUAY - 68, 928, QUAY - 62, (198, 146, 50)); shape([(925, QUAY - 68), (926, QUAY - 80), (927, QUAY - 68)], (246, 200, 96))  # the Invalides
x = 0.
while x < W:  # houses: shops, three or four floors, a grey roof with its own windows, chimneys
    n, floors = int(rng.integers(5, 10)), int(rng.integers(3, 5)); wall = tuple(int(q * k) for q, k in zip((50, 62, 104), [rng.uniform(.8, 1.15)] * 3)); top_ = QUAY - (floors + 1) * 2 * R; x1 = x + n * 2 * G
    for c in range(1, n, 2): block(x + c * 2 * G, top_ - 4 * R, x + (c * 2 + 1) * G, top_ - 3 * R, (120, 80, 62))
    shape([(x, top_), (x + G, top_ - 3 * R), (x1 - G, top_ - 3 * R), (x1, top_)], (64, 84, 136)); block(x + G, top_ - 3 * R, x1 - G, top_ - 3 * R + 1, (124, 146, 202)); block(x, top_, x1 - .4, QUAY, wall)
    for k in range(-1, floors):
        block(x, top_ + k * 2 * R + 1.6 * R, x1 - .4, top_ + k * 2 * R + 1.6 * R + .7, tuple(int(q * 1.4) for q in wall)) if k >= 0 else None
        for c in range(n):
            wx, wy, lit_ = x + (c * 2 + 1) * G, top_ + k * 2 * R, rng.random() < .36
            if k < 0 and c % 2: continue
            if lit_ and rng.random() < .3: blink.append((wx, wy)); lit_ = False
            block(wx, wy, wx + G, wy + R, ((255, 196, 104) if rng.random() < .7 else (255, 224, 164)) if lit_ else (24, 32, 58))
    shop = [(255, 190, 96), (240, 150, 70), (255, 214, 140), (150, 180, 240)][int(rng.integers(4))]; awning = (150, 54, 50) if rng.random() < .4 else (50, 80, 150)
    for c in range(n): block(x + (c * 2 + .3) * G, QUAY - R, x + (c * 2 + 1.8) * G, QUAY, shop); block(x + c * 2 * G, QUAY - 2 * R, x + (c * 2 + 1.9) * G, QUAY - R, awning)
    x = x1
block(0, QUAY, W, QUAY + 1.5 * R, (176, 146, 102)); block(0, QUAY + 1.5 * R - 2, W, QUAY + 1.5 * R, (62, 72, 108))  # the quay
lamps = [k * G for k in range(234, 404, 30)]
for c in lamps: block(c + .8, QUAY - 6 * R, c + 1.8, QUAY, (120, 134, 176)); block(c, QUAY - 7 * R, c + G, QUAY - 6 * R, (255, 240, 190))
for x, long, hull in ((700, 62, (30, 70, 66)), (948, 74, (112, 44, 44))):  # barges tied to the quay
    y = QUAY + 12; shape([(x - 5, y - 5.5), (x + long, y - 5.5), (x + long - 3, y), (x + 1, y)], hull); block(x - 5, y - 6.2, x + long, y - 5.2, (206, 212, 232)); block(x + 12, y - 11, x + long - 14, y - 6, (150, 112, 72)); block(x + 10, y - 12, x + long - 12, y - 10.8, (206, 212, 232))
    for c in np.arange(x + 14, x + long - 17, 5): block(c, y - 9.8, c + 3, y - 7.4, (255, 206, 118))
    block(x + long - 11, y - 14, x + long - 3, y - 6, (206, 212, 232)); block(x + long - 9.6, y - 12.6, x + long - 4.4, y - 9.6, (255, 226, 160))
still = back.im.resize(back.size, Image.LANCZOS).convert('RGB'); mirror = still.copy(); t = Image.open(HERE / 'tower.webp').convert('RGBA').resize((round(tower.TW * K), round(tower.TH * K)), Image.LANCZOS)
mirror.paste(t, (round((TOWER_X - tower.TW / 2) * K), round((tower.FOOT - tower.TH + 8) * K)), t); src, out = np.asarray(mirror, float), np.asarray(still, float).copy()
y0, y1 = round((QUAY + 6) * K), out.shape[0]; waves = blur(rng.random((y1 - y0, out.shape[1])), (.9, 26)); waves = (waves - waves.min()) / np.ptp(waves); fine = blur(rng.random(waves.shape), (.55, 9)); fine = (fine - fine.min()) / np.ptp(fine)
for r in range(y1 - y0):  # the Seine: the city upside down, pulled sideways by the waves
    d = r / (y1 - y0); row = src[round((QUAY - 1 - d * 172) * K)]; row = np.roll(row, int((np.sin(r * .83) + .8 * np.sin(r * .31 + 1)) * (1.2 + 6 * d)), 0); row = blur(row, (1 + 4 * d, 0))
    out[y0 + r] = np.array((11, 18, 40)) + np.maximum(0, row - 18) * ((.95 - .45 * d) * (.35 + .95 * waves[r]))[:, None] + np.array((60, 92, 168)) * (np.clip(fine[r] - .60, 0, 1) * 1.7)[:, None]
for x, long in ((700, 62), (948, 74)): a, b, c = round((x - 5) * K), round((x + long) * K), round((QUAY + 12) * K); out[y0:c, a:b] = np.asarray(still, float)[y0:c, a:b] * (np.asarray(still, float)[y0:c, a:b].max(2, keepdims=True) > 30) + out[y0:c, a:b] * (np.asarray(still, float)[y0:c, a:b].max(2, keepdims=True) <= 30); out[c:c + 5, a:b] *= .35
city = Image.fromarray(out.clip(0, 255).astype('uint8')).convert('RGBA'); hold = back.im.resize(back.size, Image.LANCZOS).getchannel('A'); hold.paste(255, (0, y0, *hold.size)); city.putalpha(hold)
def stars(sheet, solid):  # small numbers in the sky
    d = ImageDraw.Draw(sheet)
    for _ in range(210): x, y = rng.uniform(0, W), rng.uniform(4, 500); a = rng.uniform(.2, .62) * (1 - y / 640); d.text((x * 2.4, y * 2.4), '01'[int(rng.integers(2))], font=ImageFont.truetype('/System/Library/Fonts/Menlo.ttc', int(rng.integers(6, 10)), index=1), fill=tuple(int(n + (v - n) * a) for v, n in zip((190, 208, 250), NIGHT))) if solid.getpixel((int(x * 2.4), int(y * 2.4))) == 0 else None
bare_, oy = Image.new('RGBA', city.size, (*NIGHT, 255)), QUAY - 156 * R; bare_.paste(city, (0, 0), hold); bare_.putalpha(hold); cells = typed(bare_, 'back.webp', W, H, G, R, 2.4, oy, .45, .3, 1.3, 76, stars, (40, 62, 122))
windows = [[round(x, 1), round(y, 1), LETTERS[int(rng.integers(len(LETTERS)))]] for x, y in blink]; waves_ = pick([q for q in cells if q[1] > QUAY + 7], 420, .32)

# ---------- the river boats ----------
def ship():  # 176 long, bow to the left, water line at y = 40
    sea = Dots(212, 44, (*NIGHT, 0)); k = K * 3; q = np.random.default_rng(21); X, Y = 14, 40; WHITE, COATS, SKINS = (238, 242, 255), [(214, 92, 80), (84, 134, 236), (232, 184, 84), (92, 180, 144), (223, 229, 245), (154, 124, 220)], [(227, 164, 105), (240, 201, 160), (143, 90, 53), (201, 138, 88)]
    R_ = lambda x, y, w, h, c: sea.d.rectangle([round(v * k) for v in (x + X, y + Y, x + X + w, y + Y + h)], fill=(*c, 255)); P_ = lambda pts, c: sea.d.polygon([((x + X) * k, (y + Y) * k) for x, y in pts], fill=(*c, 255))
    def person(x, y, z=1.): R_(x - 1.7 * z, y - 4.6 * z, 3.4 * z, 4.6 * z, COATS[int(q.integers(6))]); sea.d.ellipse([(x - 1.4 * z + X) * k, (y - 7.4 * z + Y) * k, (x + 1.4 * z + X) * k, (y - 4.6 * z + Y) * k], fill=(*SKINS[int(q.integers(4))], 255))
    for x in np.arange(46, 158, 6.6): person(x + q.uniform(-1, 1), -20.5)
    for x in np.arange(42, 165, 12.2): R_(x - .4, -25, .8, 5, WHITE)
    R_(42, -23, 122, .7, WHITE); R_(118, -31.5, 48, 1.8, WHITE); R_(120, -30, .8, 10, (174, 187, 224)); R_(163, -30, .8, 10, (174, 187, 224)); R_(20, -19, 146, 12, (255, 214, 138))
    for x in np.arange(28, 162, 8.8): person(x + q.uniform(-1.4, 1.4), -8, 1.15)
    for x in np.arange(20, 167, 7.3): R_(x - .45, -19, .9, 12, (36, 54, 95))
    R_(17, -20.8, 151, 2.2, WHITE); P_([(20, -20.5), (24, -29), (37, -29), (37, -20.5)], WHITE); P_([(22.6, -22.5), (25, -27.6), (35.4, -27.6), (35.4, -22.5)], (52, 96, 190))
    P_([(-7, -8.5), (172, -8.5), (168, -1.5), (162, .6), (15, .6), (3, -2.6)], WHITE); P_([(-3.6, -5.6), (170.2, -5.6), (168, -1.5), (162, .6), (15, .6), (4, -2)], (58, 118, 240)); R_(172, -19, .9, 11, (174, 187, 224))
    for i, c in enumerate(((52, 96, 214), (255, 255, 255), (232, 74, 66))): R_(172.6 + i * 2.7, -19, 2.7, 5, c)
    return sea.im.resize(sea.size, Image.LANCZOS)
typed(ship(), 'boat.webp', 212, 44, 2.2, 3.3, 3.2, .4, .62, .3, 1.2, 82)
far = ImageOps.mirror(ship()); typed(far, 'boat-far.webp', 106, 22, 1.9, 2.75, 3.6, 0, .62, .3, 1.2, 82)

# ---------- the beam of the tower ----------
BL, BW, bk = 660, 92, 2; ray = np.zeros((BW * bk, BL * bk, 4)); gx, gy = np.meshgrid(np.arange(BL * bk) / bk, np.arange(BW * bk) / bk - BW / 2); fall = np.interp(gx / BL, [0, .2, 1], [.95, .5, 0]); half = 1.5 + gx * 74.5 / 1100
haze = fall * np.clip((half * .55 - abs(gy)) * 1.2, 0, 1) * .34 + fall * np.clip((half - abs(gy)) * 1.2, 0, 1) * .22; page = Image.new('L', (BL * bk, BW * bk)); d = ImageDraw.Draw(page); font = ImageFont.truetype('/System/Library/Fonts/Menlo.ttc', 13, index=1)
for y in range(-6, 7):
    for x in range(int(BL / 4.4)): d.text((x * 4.4 * bk, (y * 6.6 + BW / 2 - 3.6) * bk), LETTERS[int(rng.integers(len(LETTERS)))], font=font, fill=int(rng.integers(120, 256))); count += 1
glyph = np.asarray(page, float) / 255 * fall ** .8 * np.clip((half - abs(gy)) * 1.2, 0, 1); ray = np.dstack([np.full_like(glyph, 176), np.full_like(glyph, 208), np.full_like(glyph, 255), np.clip(haze + glyph * .85, 0, 1) * 255])
Image.fromarray(ray.astype('uint8'), 'RGBA').save(HERE / 'beam.webp', quality=70, method=6)

json.dump({'me': [540, round(tall, 1), round(OY, 1)], 'letters': count, 'restless': restless, 'cell': [CW, CH], 'lights': lights, 'windows': windows, 'lamps': lamps, 'quay': QUAY, 'tower': [tower.TW, tower.TH, tower.FOOT, round(tower.M * 289, 1)], 'sparks': pick(iron_, 480, .3), 'waves': waves_}, open(HERE / 'scene.json', 'w'), separators=(',', ':'))
print('me', count, 'letters | restless', len(restless), '| lights', len(lights), '| windows', len(windows))
