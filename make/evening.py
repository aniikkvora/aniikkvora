"""Paints one evening in Paris twice, at sunset and at night, and types it: the sky stays smooth, everything under it is letters.
Only needed when the picture itself changes: python3 make/evening.py"""
import json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter as blur
import tower

HERE, K = Path(__file__).parent, 2.2  # K: picture pixels per card unit
W, H, QUAY, TX, SUN = 1000, 540, 414, 676, 590  # TX: the middle of the tower, SUN: where it goes down
CW, CH = 3.2, 5.0                    # one letter
MENLO = '/System/Library/Fonts/Menlo.ttc'
TAU = 2 * np.pi
hx = lambda c: np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], float)
def ramp(v, stops): xs, cs = zip(*stops); c = np.array([hx(k) for k in cs]); return np.stack([np.interp(v, xs, c[:, i]) for i in range(3)], -1)
def save(a, name, q=80): Image.fromarray(np.clip(a, 0, 255).astype('uint8'), 'RGBA' if a.shape[2] == 4 else 'RGB').save(HERE / name, quality=q, alpha_quality=80, method=6)
px, py = round(W * K), round(H * K); X, Y = np.meshgrid((np.arange(px) + .5) / K, (np.arange(py) + .5) / K)

# ---------- the sunset sky: gold low by the sun, rose above it, a dusty blue far from it, a few long clouds ----------
def clouds(seed, long, high):
    r = np.random.default_rng(seed); a = sum(blur(r.standard_normal((270, 500)), (high * s, long * s), mode='wrap') * s for s in (1, .5, .25) for _ in [0]); a = (a - a.mean()) / a.std(); return np.asarray(Image.fromarray(a.astype('float32')).resize((px, py), Image.BICUBIC))
def dusk():
    far = np.clip(np.hypot((X - SUN) / 1.6, (Y - QUAY) * 1.0) / 470, 0, 1.25)
    c = ramp(far, [(0, '#ffe6b0'), (.16, '#ffc98d'), (.36, '#f8a183'), (.58, '#d98a97'), (.80, '#9f86b0'), (1.0, '#6f7fb2'), (1.25, '#5a6ba3')])
    k = clouds(5, 34, 3.2) + .5 * clouds(8, 16, 1.8); band = np.exp(-((Y - 190) / 130) ** 2); lit = np.clip(k - .55, 0, 1.6) * band
    c += (hx('#ffd9b8') - c) * np.clip(lit * .42, 0, .55)[..., None]; shade = np.clip(-k - .75, 0, 1.4) * band; return c + (hx('#8f6a93') - c) * np.clip(shade * .26, 0, .34)[..., None]
SKY = dusk(); small = Image.fromarray(np.clip(SKY, 0, 255).astype('uint8')).resize((1000, 540), Image.LANCZOS); small.save(HERE / 'sky.webp', quality=88, method=6)

# ---------- the night sky: an aurora in folds; every picture is a moment of it, and the last one leads back to the first ----------
AW, AH, MOMENTS = 400, 166, 16
ax, ay = np.meshgrid((np.arange(AW) + .5) / AW * W, (np.arange(AH) + .5) / AH * QUAY)
NIGHT = ramp(ay / QUAY, [(0, '#0b0f26'), (.45, '#161538'), (.8, '#33244f'), (1, '#5b3557')])
def aurora(t):  # curtains: sharp below, long soft rays above, folded where the light is strongest
    T, x, out = t * TAU, ax[0] / W, np.zeros((AH, AW, 3))
    for foot, slope, wave, tall, amp, ph, inks in ((330, -120, 34, 215, 1.0, 0., ('#7df5b0', '#49dcc0', '#7f8cf5', '#e873b8')), (196, 60, 26, 150, .60, 2.3, ('#69e6c8', '#6fa8f2', '#a886f0', '#f083b4'))):
        u = x + .030 * np.sin(x * 9 + T + ph) + .018 * np.sin(x * 17 - T + ph * 2); y0 = foot + slope * u + wave * np.sin(u * 7.5 + T + ph) + wave * .45 * np.sin(u * 16 - T + ph)
        fold = .5 + .5 * np.sin(u * 13 + 1.3 * np.sin(T + ph) + ph); ray = .62 + .22 * np.sin(u * 95 + 3 * np.sin(T + u * 6)) + .16 * np.sin(u * 211 - 2 * np.sin(T + ph)); inten = amp * (.22 + .78 * fold ** 1.6) * ray; high = tall * (.62 + .38 * np.sin(u * 8 - T + ph * 3)) * (.9 + .2 * ray)
        d = (y0[None] - ay) / high[None]; v = inten[None] * np.clip((d + .035) / .07, 0, 1) ** 1.5 * np.exp(-np.clip(d, 0, 9) * 2.3) * np.clip(1.25 - d, 0, 1); out += v[..., None] * ramp(np.clip(d, 0, 1), list(zip((0, .22, .55, 1), inks))) / 255
    out = blur(out, (1.2, .9, 0)) * .9 + blur(out, (9, 9, 0)) * .45; k = 1 - np.exp(-out * 2.5); return np.clip(NIGHT * (1 - k.max(-1, keepdims=True) * .6) + k * 255, 0, 255)
for i in range(MOMENTS): save(aurora(i / MOMENTS), f'aurora{i}.webp', 90)

# ---------- letters ----------
SIGNS = ' ABCDEFGHKLMNOPQRSTUVXYZabcdefhiknorstuvxz0123456789/\\|-=_+:;.,\'"^~()[]<>*#%@&'; SX, SY = 4, 6; font = ImageFont.truetype(MENLO, round(CH * K * 4 * 1.08), index=1); shapes = []
for c in SIGNS: im = Image.new('L', (round(CW * K * 4), round(CH * K * 4))); d = ImageDraw.Draw(im); w = d.textlength(c, font=font); d.text(((im.width - w) / 2, -im.height * .11), c, font=font, fill=255); shapes.append(im)
pat = np.stack([np.asarray(k.resize((SX, SY), Image.BOX), float).ravel() / 255 for k in shapes]); full = pat.mean(1); full /= full.max(); flat = pat - pat.mean(1, keepdims=True); flat /= np.linalg.norm(flat, axis=1, keepdims=True) + 1e-6; inks = [k.resize((round(CW * K), round(CH * K)), Image.LANCZOS).point(lambda v: min(255, int(v * 1.35))) for k in shapes]
def typed(im, name, only=None, under=.46, gain=1.42, q=78, seed=1, w=W, h=H, lift=.04):
    rng = np.random.default_rng(seed); cols, rows = int(np.ceil(w / CW)), int(np.ceil(h / CH)); a = np.asarray(im, float) / 255; A = a[..., 3:]; pm = np.dstack([a[..., :3] * A, A])
    size = (cols * SX, rows * SY); box = (0, 0, cols * CW * K, rows * CH * K); page = np.zeros((int(np.ceil(box[3])), int(np.ceil(box[2])), 4)); page[:min(page.shape[0], pm.shape[0]), :min(page.shape[1], pm.shape[1])] = pm[:page.shape[0], :page.shape[1]]
    p = np.stack([np.asarray(Image.fromarray(page[..., i].astype('float32')).resize(size, Image.BOX), float) for i in range(4)], -1).reshape(rows, SY, cols, SX, 4).transpose(0, 2, 1, 3, 4).reshape(rows, cols, -1, 4)
    lum = p[..., :3].max(-1); wt = lum ** 2 + 1e-5; ink = (p[..., :3] * wt[..., None]).sum(2) / (wt * np.maximum(p[..., 3], .05)).sum(2)[..., None]; sheet = Image.new('RGB', (page.shape[1], page.shape[0])); mask = Image.new('L', sheet.size); wet = [i for i, c in enumerate(SIGNS) if c in ' ~-=_.:\'"^+']; dry = np.array([-9. if c == ' ' else 0. for c in SIGNS]); out = []
    for y, x in zip(*np.nonzero(p[..., 3].mean(2) > .3)):
        l = lum[y, x]; c = l - l.mean(); amp = np.linalg.norm(c) / (l.max() + 1e-6); tone = l.mean() ** .8; fit = -abs(full - tone) * 1.0 + 1.5 * min(1, amp * 1.2) * (flat @ (c / (np.linalg.norm(c) + 1e-6))) + rng.random(len(SIGNS)) * .22 + dry
        if only and only(y * CH): keep = np.full(len(SIGNS), -9.); keep[wet] = 0; fit = -abs(full - np.clip(tone * 1.5 - .42, 0, 1) * .55) + keep + rng.random(len(SIGNS)) * .20
        k = int(fit.argmax()); v = ink[y, x] * gain + lift; v = np.clip(v / max(1, v.max() * .94), 0, 1) * 255; at = (round(x * CW * K), round(y * CH * K)); sheet.paste(tuple(int(i) for i in v), at, inks[k]); mask.paste(255, at, inks[k]); out.append([round(x * CW, 1), round(y * CH, 1), float(l.mean())])
    n = (slice(0, pm.shape[0]), slice(0, pm.shape[1])); s, m = np.asarray(sheet, float)[n], np.asarray(mask, float)[n][..., None] / 255; base = blur(pm[..., :3], (K * .8, K * .8, 0)) * 255 * under; glow = blur(s * m, (K * 2.2, K * 2.2, 0)) * .30
    save(np.dstack([base * (1 - m) + s * m + glow, A * 255]), name, q); return out

# ---------- the city ----------
SS = 2; big = lambda: Image.new('RGBA', (px * SS, py * SS), (0, 0, 0, 0)); U = K * SS; col = lambda c: tuple(int(v) for v in hx(c)) + (255,)
mixc = lambda a, b, k: '#%02x%02x%02x' % tuple(int(v) for v in hx(a) * (1 - k) + hx(b) * k)
def city(night):
    im = big(); d = ImageDraw.Draw(im); rng = np.random.default_rng(12)
    R = lambda x0, y0, x1, y1, c: d.rectangle([x0 * U, y0 * U, x1 * U, y1 * U], fill=col(c)); P = lambda pts, c: d.polygon([(x * U, y * U) for x, y in pts], fill=col(c))
    far, wall, side, roof, edge = ('#2c2750', '#2b2546', '#1d1938', '#3a3363', '#6f63a0') if night else ('#b8839a', '#8d5570', '#553659', '#6a4570', '#f3a184')
    P([(780, QUAY)] + [(x, QUAY - 24 - 34 * np.exp(-((x - 902) / 62) ** 2)) for x in range(780, W + 6, 5)] + [(W + 5, QUAY)], far)  # Montmartre, and Sacre-Coeur on it
    B, S1, S2 = QUAY - 55, *(('#8c86c4', '#5d5794') if night else ('#ffe2c4', '#c98f97')); M = 902
    dome = lambda x, y, r, h, c: P([(x + np.cos(t) * r * (1 - .1 * np.sin(t)), y - np.sin(t) * h) for t in np.linspace(0, np.pi, 24)], c)
    R(M - 24, B - 11, M + 24, B + 4, S2); R(M - 18, B - 15, M + 18, B + 4, S1); [dome(M + k, B + 4, 2.8, 9, S2) for k in (-10, 0, 10)]
    for k in (-17, 17): R(M + k - 5, B - 20, M + k + 5, B - 11, S1); dome(M + k, B - 20, 5, 13, S1); R(M + k - .6, B - 37, M + k + .6, B - 32, S1)
    R(M - 9, B - 26, M + 9, B - 12, S2); dome(M, B - 26, 9.2, 23, S1); P([(M, B - 49), (M + 9.2, B - 26), (M, B - 26)], S2 if not night else S1); R(M - 1.6, B - 53, M + 1.6, B - 46, S1); R(M - .6, B - 59, M + .6, B - 53, S1)
    def row(x, top, haze, deep):
        while x < W + 10:
            n = int(rng.integers(4, 8)); w = n * 2 * CW; fl = int(rng.integers(2, 5)); y = QUAY - fl * 2 * CH - CH * deep; hz = lambda c: mixc(c, '#c98a94' if not night else '#33294f', haze)
            P([(x, y), (x + 5, y - 9), (x + w - 5, y - 9), (x + w, y)], hz(roof)); R(x + 5, y - 10, x + w - 5, y - 8.4, hz(edge)); P([(x + w - 9, y), (x + w - 5, y - 9), (x + w, y)], hz(edge if not night else roof)); R(x, y, x + w, QUAY, hz(wall)); R(x, y, x + w * .30, QUAY, hz(side))
            for q in (x + 8, x + w - 13): R(q, y - 16, q + 4, y - 8, hz(side)) if rng.random() < .7 else None
            for f in range(fl): 
                for c in range(n): dice, warm = rng.random(2); lit = dice < (.30 if night else .10); R(x + (c * 2 + .55) * CW, y + f * 2 * CH + 2.0, x + (c * 2 + 1.5) * CW, y + f * 2 * CH + 7.4, (('#ffd58c', '#ffb35c')[int(warm < .4)] if lit else hz('#17132c' if night else '#4a2f50')) if lit or haze < .3 else hz(side))
            x += w + (.6 if rng.random() < .8 else 5)
    row(-6, 0, .5, 1.6); row(-18, 0, .0, 0)
    R(0, QUAY - 1.5, W, QUAY + 5, '#8a6a4c' if night else '#f0b088'); R(0, QUAY + 3, W, QUAY + 9, '#1c1734' if night else '#6b4360')  # the stone quay
    for x in range(20, W, 62): R(x, QUAY - 17, x + 1.1, QUAY, '#5a4f80' if night else '#4a2f50'); R(x - 1.4, QUAY - 21, x + 2.5, QUAY - 17, '#ffe6ae' if night else '#ffd9a0')
    return im.resize((px, py), Image.LANCZOS)
bright, iron, _ = tower.paint(); TS = (QUAY - 30) / tower.FOOT * 1.0; ts = (round(tower.TW * TS * K), round(tower.TH * TS * K)); fit = lambda a: np.asarray(Image.fromarray(np.clip(a, 0, 1).astype('float32')).resize(ts, Image.BOX), float); tb, ta = fit(bright), fit(iron); tv = np.clip(tb / np.maximum(ta, .05), 0, 1)
def eiffel(night):
    if night: c = ramp(np.clip(tv * 1.5, 0, 1), [(0, '#3a1c10'), (.25, '#a8560f'), (.5, '#f0a02c'), (.78, '#ffd471'), (1, '#fff3cc')])
    else:  # the top still stands in the sun, the feet already in the shade
        h = np.linspace(1, 0, ts[1])[:, None]; v = np.clip(tv * 1.35 * (.62 + .55 * h), 0, 1); c = ramp(v, [(0, '#3b2140'), (.25, '#7d3f55'), (.5, '#c9674f'), (.75, '#ff9d62'), (1, '#ffe3ae')])
    return Image.fromarray(np.dstack([c, np.clip(ta * 1.25, 0, 1) * 255]).astype('uint8'), 'RGBA')
def land(night):
    im = city(night); t = eiffel(night); at = (round((TX - tower.TW * TS / 2) * K), round((QUAY + 2 - (tower.TH - 8) * TS) * K)); im.alpha_composite(t, at)
    sky = np.asarray(Image.fromarray(aurora(.12).astype('uint8')).resize((px, round(QUAY * K)), Image.BICUBIC), float) if night else SKY; q = round(QUAY * K); a = np.asarray(im, float); al = a[..., 3:] / 255; full_ = a[..., :3] * al; full_[:q] += sky[:q] * (1 - al[:q]); rng = np.random.default_rng(3); out = a.copy()
    y0 = round((QUAY + 8) * K); n = py - y0; w1 = blur(rng.random((n, px)), (K * .7, K * 13)); w1 = (w1 - w1.min()) / np.ptp(w1); w2 = blur(rng.random((n, px)), (K * .5, K * 5)); w2 = (w2 - w2.min()) / np.ptp(w2)
    for r in range(n):  # the Seine: the evening upside down, broken by the waves
        k = r / n; src = full_[max(0, q - 2 - int((k ** .9) * 330 * K))]; src = np.roll(src, int(K * 3 * (np.sin(r * .33) + .7 * np.sin(r * .13 + 1)) * (.4 + 2 * k)), 0); src = blur(src, (K * (1.2 + 5 * k), 0)); dark = hx('#120f2a') if night else hx('#4a3356')
        c = src * (.50 + .62 * w1[r])[:, None] * (.86 - .30 * k) + dark * (.40 + .35 * k); path = np.exp(-((X[0] - (TX if night else SUN)) / (16 + 52 * k)) ** 2) * np.clip(w2[r] - .42, 0, 1) * 3.2; c += (hx('#ffcf86') if night else hx('#ffb765')) * path[:, None] * (.55 if night else .62); out[y0 + r, :, :3] = c; out[y0 + r, :, 3] = 255
    return Image.fromarray(np.clip(out, 0, 255).astype('uint8'), 'RGBA')

# ---------- the cruise ----------
BW, BH = 250, 62
def ship(night):  # bow to the left, water line at y = 50
    im = Image.new('RGBA', (round(BW * K) * 3, round(BH * K) * 3), (0, 0, 0, 0)); d = ImageDraw.Draw(im); k = K * 3; R = lambda x, y, w, h, c: d.rectangle([x * k, y * k, (x + w) * k, (y + h) * k], fill=col(c)); P = lambda pts, c: d.polygon([(x * k, y * k) for x, y in pts], fill=col(c)); rng = np.random.default_rng(8)
    hull, white, glass, trim, dark = ('#8f84c8', '#d6cdf0', '#ffd27e', '#e0607a', '#2a2347') if night else ('#fff1de', '#fff6e8', '#ffb978', '#d9576a', '#5b3a5c')
    P([(6, 34), (244, 34), (238, 46), (226, 51), (26, 51), (14, 43)], hull); P([(9.5, 40), (241, 40), (238, 46), (226, 51), (26, 51), (14, 43)], '#4a3f86' if night else '#8d5a86'); R(8, 38, 234, 1.8, trim)
    R(34, 21, 192, 13, glass); [R(x, 21, 1.2, 13, dark) for x in np.arange(34, 227, 12)]; R(30, 19, 200, 2.4, white); P([(38, 19), (45, 8), (66, 8), (66, 19)], white); P([(44, 17), (48, 10), (63, 10), (63, 17)], '#3d3470' if night else '#8a7bb8')
    for x in np.arange(76, 222, 7.4): c = ['#ff9a72', '#ffd48a', '#9ad8c4', '#c9a4e0', '#ffffff'][int(rng.integers(5))]; y = 13 + rng.random(); R(x, y, 3.8, 6, mixc(c, '#2a2347', .35 if night else 0)); d.ellipse([(x + .3) * k, (y - 3.4) * k, (x + 3.5) * k, y * k], fill=col('#c98a62'))
    R(72, 12.4, 154, .9, white); [R(x, 12.4, .8, 7, white) for x in np.arange(72, 227, 15.4)]; R(238, 20, .9, 14, white); [R(238.9 + i * 2.6, 20, 2.6, 5.4, c) for i, c in enumerate(('#4a63c8', '#ffffff', '#e8584f'))]
    return im.resize((round(BW * K), round(BH * K)), Image.LANCZOS)

# ---------- me: the doodle from me.svg, lit by the evening and typed like everything else ----------
def lit_me(night, eyes):  # me-body.png is the doodle, me-eyes.png and me-shut.png are its eyes and glasses
    from scipy.ndimage import shift
    load = lambda f: np.asarray(Image.open(HERE / f'me-{f}.png').convert('RGBA'), float) / 255; im, top = load('body'), load(eyes); a = im[..., 3]; h, w = a.shape; x, y = np.meshgrid(np.arange(w) / w, np.arange(h) / h); c = im[..., :3].copy()
    rim = lambda dx, dy, s: np.clip(a - shift(blur(a, s * 1.2), (dy * 1.2, dx * 1.2), order=1), 0, 1); right = lambda k: np.clip(x * 2 - k, 0, 1); ink = 1 - np.clip((c.max(-1) - .16) / .1, 0, 1)
    warm = [('#5a3f86', .18 * np.clip(1 - x * 1.5, 0, 1)), ('#ff9a5c', rim(-16, 3, 8) * .6 * right(.3) * (1 - .4 * ink)), ('#ffd9a0', rim(-6, 1, 2.5) * .8 * right(.5) * (1 - .3 * ink))]
    cool = [('#1a1546', .24 + .16 * (1 - x)), ('#5fe8bd', rim(-14, 8, 7) * .5 * right(.3) * (1 - .4 * ink)), ('#ffc873', rim(-5, 1, 2.5) * .8 * right(.6) * np.clip(y * 2 - .4, 0, 1) * (1 - .4 * ink)), ('#a884ff', rim(12, 5, 6) * .4 * np.clip(1.2 - x * 2, 0, 1))]
    for k, v in cool if night else warm: c += (hx(k) / 255 - c) * np.clip(v, 0, 1)[..., None]
    t = top[..., 3:]; A = t + a[..., None] * (1 - t); c = (top[..., :3] * t + c * a[..., None] * (1 - t)) / np.maximum(A, 1e-6); return Image.fromarray((np.dstack([c, A]) * 255).clip(0, 255).astype('uint8'), 'RGBA')
def type_me(size, name):
    n = round(size * K)
    for night, when in ((0, 'dusk'), (1, 'night')):
        for eyes in ('eyes', 'shut'):
            f = f'{name}-{when}{"-shut" if eyes == "shut" else ""}.webp'; typed(lit_me(night, eyes).resize((n, n), Image.LANCZOS), f, None, .62, 1.34, 84, 4, size, size, .07)
            if eyes == 'shut': Image.open(HERE / f).crop([round(n * k) for k in (.36, .33, .66, .47)]).save(HERE / f, quality=84, method=6)  # only the part that blinks

if __name__ == '__main__':
    type_me(442, 'me'); type_me(340, 'me-phone')
    lit = []
    for night, name in ((0, 'dusk'), (1, 'night')):
        cells = typed(land(night), f'land-{name}.webp', lambda y: y > QUAY + 8,   .60, 1.42, 76, 1); typed(ship(night), f'boat-{name}.webp', None, .55, 1.28, 82, 2, BW, BH)
        if not night: glints = [c[:2] for c in cells if c[1] > QUAY + 10 and c[2] > .50]
    rng = np.random.default_rng(5); glints = [glints[i] for i in rng.permutation(len(glints))[:170]]
    cells = by = []; ys, xs = np.nonzero(np.asarray(Image.fromarray((ta * tv > .34).astype('uint8') * 255).resize((round(tower.TW * TS / CW), round(tower.TH * TS / CH)), Image.BOX)) > 60); top = (TX - tower.TW * TS / 2, QUAY + 2 - (tower.TH - 8) * TS); sparks = [[round(top[0] + x * CW, 1), round(top[1] + y * CH, 1)] for y, x in zip(ys, xs)]; sparks = [sparks[i] for i in rng.permutation(len(sparks))[:260]]
    tile = Image.new('LA', (round(40 * CW * K), round(20 * CH * K)), (0, 255)); hole = Image.new('L', tile.size)  # the letters the aurora is seen through
    for y in range(20):
        for x in range(40): hole.paste(255, (round(x * CW * K), round(y * CH * K)), inks[int(rng.integers(0, 23)) if rng.random() < .6 else int(rng.integers(40, 50))])
    m = np.asarray(hole, float) / 255; Image.fromarray(np.dstack([np.zeros((*m.shape, 3)), (1 - m) * 92]).astype('uint8'), 'RGBA').save(HERE / 'screen.webp', lossless=True, method=6)
    json.dump({'glints': glints, 'sparks': sparks, 'tile': [40 * CW, 20 * CH], 'moments': MOMENTS, 'sun': SUN, 'boat': [BW, BH]}, open(HERE / 'evening.json', 'w'), separators=(',', ':'))
    print({f.name: f.stat().st_size // 1024 for f in sorted(HERE.glob('*.webp'))})
