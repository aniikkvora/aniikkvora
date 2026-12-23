// Draws the pictures in this README. Run: node make/make.mjs (a GitHub Action does it once a day, so the numbers stay true)
import { readFileSync, writeFileSync } from 'node:fs';
const USER = 'aniikkvora', here = new URL('.', import.meta.url), read = f => JSON.parse(readFileSync(new URL(f, here)));
const NIGHT = '#0a0e1a', GOLD = '#f0b429', PALE = '#dbe4f7', GREY = '#8492b4', LINE = '#3a4766', BEAM = '#8db8ff';
const n = v => +v.toFixed(2);

const get = async path => {
  const r = await fetch(`https://api.github.com/users/${USER}${path}`, { headers: process.env.GITHUB_TOKEN ? { authorization: `Bearer ${process.env.GITHUB_TOKEN}` } : {} });
  if (!r.ok) throw new Error(`GitHub said ${r.status} for ${path || 'the profile'}`); // the old pictures stay
  return r.json();
};
async function numbers() {
  const me = await get(''); let stars = 0;
  for (let page = 1, list; page === 1 || list.length === 100; page++) { list = await get(`/repos?per_page=100&page=${page}`); stars += list.reduce((a, r) => a + (r.fork ? 0 : r.stargazers_count), 0); }
  return { repos: me.public_repos, followers: me.followers, stars, since: new Date(me.created_at) };
}
export function age(from, to) {
  let y = to.getUTCFullYear() - from.getUTCFullYear(), m = to.getUTCMonth() - from.getUTCMonth(), d = to.getUTCDate() - from.getUTCDate();
  if (d < 0) { m--; d = to.getUTCDate() + Math.max(0, new Date(Date.UTC(to.getUTCFullYear(), to.getUTCMonth(), 0)).getUTCDate() - from.getUTCDate()); }
  if (m < 0) { y--; m += 12; }
  return [[y, 'year'], [m, 'month'], [d, 'day']].filter(([v]) => v).map(([v, w]) => `${v} ${w}${v > 1 ? 's' : ''}`).join(', ') || 'born today';
}

// Letters of one colour and size become one <text>, each with its own place.
const type = (list, size, ink) => `<text style="font-size:${size}px" fill="${ink}" x="${list.map(q => n(q[0])).join(' ')}" y="${list.map(q => n(q[1])).join(' ')}">${list.map(q => q[2]).join('')}</text>`;
const ABC = 'ABCDEFGHJKLMNPRSTUVXYZabcdefhiknorstuvxz0123456789';
const rand = s => () => { s = (s + 0x6d2b79f5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };

const S = read('scene.json'), img = f => `data:image/webp;base64,${readFileSync(new URL(f, here)).toString('base64')}`, LOOP = 24, START = 5.5; // seconds: one round of beam, sparkle and fireworks
const [TW, TH, FOOT, LAMP] = S.tower; const DOWN = Math.ceil(S.me[1]) + 30; // how far the printing line travels

const CSS = `
.in{animation:in .7s cubic-bezier(.23,1,.32,1) both}@keyframes in{from{opacity:0}}
.print{animation:print 3.2s steps(${S.rows}) .3s backwards}@keyframes print{from{transform:translateY(-${DOWN}px)}}
.head{opacity:0;animation:head 3.2s steps(${S.rows}) .3s}@keyframes head{from{opacity:1;transform:translateY(-${DOWN}px)}99%{opacity:1}to{opacity:1;transform:none}}
.lit{animation:lit 1.9s cubic-bezier(.45,.05,.55,.95) 2.5s backwards}@keyframes lit{from{transform:translateY(600px)}}
.type{transform:translateX(520px);animation:type .55s steps(26) backwards}@keyframes type{from{transform:translateX(0)}}
.tw{animation:tw 2s ease-in-out infinite alternate}@keyframes tw{from{opacity:.3}to{opacity:1}}
.sp{opacity:0;animation:sp 2s linear infinite}@keyframes sp{0%,24%{opacity:0}5%,14%{opacity:1}}
.show{opacity:.3;animation:show ${LOOP}s linear ${START}s infinite}@keyframes show{0%,50%{opacity:.3}54%,88%{opacity:1}94%,100%{opacity:.3}}
.win{animation:win 19s steps(1) infinite}@keyframes win{0%{opacity:1}55%{opacity:.12}}
.pen{stroke-dashoffset:0;animation:pen .2s linear backwards}@keyframes pen{from{stroke-dashoffset:1}}
.beam{opacity:0;animation:beam ${LOOP}s linear ${START}s infinite}@keyframes beam{0%{opacity:0}4%,38%{opacity:1}44%,100%{opacity:0}}
.up{opacity:0;animation:up ${LOOP}s cubic-bezier(.2,.7,.4,1) infinite}@keyframes up{0%{opacity:1;transform:translateY(190px)}4%{opacity:1;transform:none}4.200%,100%{opacity:0;transform:none}}
.burst{opacity:0;animation:burst ${LOOP}s cubic-bezier(.12,.75,.3,1) infinite}@keyframes burst{0%{opacity:1;transform:scale(.06)}5%{opacity:1;transform:none}7%{opacity:.9;transform:translateY(3px)}10.500%,100%{opacity:0;transform:translateY(9px)}}
.cur{animation:cur 1.1s steps(1) infinite}@keyframes cur{50%{opacity:0}}
.hot text{fill:#fff}.hot path{stroke:#8db8ff}
text{font:500 13px ui-monospace,SFMono-Regular,"SF Mono",Menlo,Consolas,"Liberation Mono",monospace}
.typed text{font-weight:700;text-anchor:middle}.me text{font-size:${n(S.cell[1] * 1.06)}px}.swap{opacity:0;animation:swap 2s steps(1) infinite}@keyframes swap{0%{opacity:0}50%{opacity:1}}
#still:target *{animation:none!important}`;

function firework(x, y, r, c, at, seed) { // letters shoot out, slow down, and fall a little
  const q = rand(seed), when = n(START + LOOP * at), z = Math.min(1, .5 + r / 125), many = Math.round(r / 2.5), rings = [[1, 6.6, '#ffffff'], [.9, 6, c], [.8, 5.6, c], [.7, 5.2, c], [.6, 4.8, c], [.5, 4.4, c], [.4, 4, '#ffe2a0'], [.3, 3.6, '#ffe2a0'], [.2, 3.2, '#ffe2a0']], long = Array.from({ length: many }, (_, i) => (i % 2 ? .8 : .98) + q() * .06);
  const one = rings.map(([f, size, ink], k) => `<g opacity="${[1, 1, .95, .85, .75, .65, .7, .55, .4][k]}">${type(long.flatMap((l, i) => k > 5 && i % 2 ? [] : [[Math.cos(i / many * 2 * Math.PI) * r * f * l, Math.sin(i / many * 2 * Math.PI) * r * f * l + f * f * r * .1 + size * z * .36, ABC[q() * ABC.length | 0]]]), n(size * z), ink)}</g>`).join('');
  return `<g class="typed" transform="translate(${x} ${y})"><g class="up" style="animation-delay:${n(when - LOOP * .04)}s">${type([[0, 0, '1'], [0, 6, 'i'], [0, 11, ':']], 6, '#ffe9a8')}</g><g class="burst" style="animation-delay:${when}s">${one}</g></g>`;
}
const LUNAR = 29.530588853, moon = d => (((d - Date.UTC(2000, 0, 6, 18, 14)) / 864e5 / LUNAR) % 1 + 1) % 1; // 0 new, .5 full
function moonlight(x, y, r, p) { // tonight's moon as Paris sees it, typed
  const k = Math.cos(p * 2 * Math.PI), young = p < .5, spots = [[-.34, -.36, .30], [.1, -.42, .2], [.36, -.16, .17], [-.5, .06, .24], [-.1, .02, .13], [-.22, .44, .16], [.52, .14, .1]], q = rand(5), w = 2.6, h = 3.9, by = { '#fffaea': [], '#b5ab8a': [], '#34426c': [] };
  for (let b = -Math.ceil(r / h) * h; b < r; b += h) for (let a = -Math.ceil(r / w) * w; a < r; a += w) {
    const cx = a + w / 2, cy = b + h / 2; if (Math.hypot(cx, cy) > r - .7) continue;
    const u = (cx * .951 - cy * .309) / r, v = (cx * .309 + cy * .951) / r, edge = k * Math.sqrt(Math.max(0, 1 - v * v)), lit = young ? u > edge : u < -edge;
    by[lit ? spots.some(([c, d, e]) => Math.hypot(u - c, v - d) < e) ? '#b5ab8a' : '#fffaea' : '#34426c'].push([cx, b + h * .86, ABC[q() * ABC.length | 0]]);
  }
  const shade = `M0 ${-r}A${r} ${r} 0 0 ${young ? 0 : 1} 0 ${r}A${n(Math.abs(k) * r)} ${r} 0 0 ${young === k > 0 ? 0 : 1} 0 ${-r}z`;
  return `<g class="typed" transform="translate(${x} ${y})"><circle r="${r}" fill="#6b6653"/><path transform="rotate(-18)" d="${shade}" fill="#10172b"/>${Object.entries(by).filter(([, l]) => l.length).map(([c, l]) => type(l, 4.3, c)).join('')}</g>`;
}

// The boats: their picture, small lamps on a rope, and letters of light in the water.
const ROPE = [[2, -8.5, 30, -36, 8], [30, -36, 118, -34, 17], [118, -34, 172, -19, 11]].flatMap(([a, b, c, d, k]) => Array.from({ length: k }, (_, i) => [a + (c - a) * i / k, b + (d - b) * i / k + Math.sin(i / k * Math.PI) * 2.4 + 1.2, 'o']));
function boat(name, y, size, flip) {
  const q = rand(size * 100 | 0), [w, h] = flip ? [106, 22] : [212, 44], glow = ['', '', '']; for (let k = 0; k < 3; k++) glow[k] = type(Array.from({ length: flip ? 8 : 22 }, () => [6 + q() * 156, 5 + q() * 14, ABC[q() * ABC.length | 0]]), flip ? 6 : 4, ['#ffd68a', '#eebb5c', '#7ea2ee'][k]);
  const pic = `<image x="${flip ? -w + 7 : -14}" y="${flip ? -20 : -40}" width="${w}" height="${h}" href="${img(flip ? 'boat-far.webp' : 'boat.webp')}"/>`;
  return `<g class="${name}"><g transform="translate(0 ${y})">${flip ? '' : `<path d="M-6 1H172L160 9H12z" fill="#0b1530" opacity=".6"/>`}${pic}<g class="typed" transform="scale(${flip ? -size : size} ${size})">${glow.map((d, i) => `<g class="tw" style="animation-duration:${[.8, 1.1, 1.4][i]}s;animation-delay:${-i * .4}s">${d}</g>`).join('')}${[0, 1].map(k => `<g class="tw" style="animation-duration:${.7 + k * .5}s">${type(ROPE.filter((_, i) => i % 2 === k), 3.8, k ? '#fff3cf' : GOLD)}</g>`).join('')}</g></g></g>`;
}

function night({ W, H, at, text, tower, luna, sky, skyline = 0 }, s, now) {
  const r = rand(11), CH = 7.83, right = text.w, rows = [];
  const line = (label, value) => rows.push({ label, value }), head = t => rows.push({ head: t }), gap = () => rows.push({});
  head('anik@paris'); line('OS', 'macOS'); line('Uptime', age(s.since, now)); line('Host', 'aivancity, Paris'); line('Kernel', 'AI + data science student'); gap();
  line('Languages.Code', 'Swift, JavaScript, Python'); line('Languages.Page', 'HTML, CSS, GLSL'); line('Input.Devices', 'hands, face, iPhone'); line('Apps.Made', '8 for the Mac, 1 for the iPhone'); gap();
  head('Contact'); line('Website', 'aniikkvora.github.io'); line('LinkedIn', 'in/anikvora'); gap();
  head('GitHub'); line('Repos', `${s.repos}`); line('Stars', s.stars ? s.stars.toLocaleString('en') : '0, yours would be the first'); line('Followers', s.followers.toLocaleString('en'));
  let y = 0, words = '', covers = '';
  rows.forEach((q, i) => {
    if (q.head) words += `<text y="${y}" fill="${PALE}">${q.head}</text><path d="M${n(q.head.length * CH + 10)} ${y - 4.5}H${right}" stroke="${LINE}"/>`;
    else if (q.label) words += `<text y="${y}" fill="${GOLD}">${q.label}</text><path d="M${n(q.label.length * CH + 12)} ${y - 1}H${n(right - q.value.length * CH - 9)}" stroke="${LINE}" stroke-width="1.8" stroke-dasharray="0 7.8" stroke-linecap="round"/><text x="${right}" y="${y}" text-anchor="end" fill="${PALE}">${q.value}</text>`;
    if (q.head || q.label) covers += `<rect class="type" style="animation-delay:${n(1.2 + i * .13)}s" x="-6" y="${y - 14}" width="${right + 14}" height="20" fill="${NIGHT}"/>`;
    y += q.head || q.label ? 22.5 : 12;
  });
  covers += `<rect class="type" style="animation-delay:4.100s" x="-6" y="${y + 20}" width="110" height="22" fill="${NIGHT}"/>`;
  let t = 4.5; // signed by Tired Pen
  const sign = read('sign.json').map(q => { const d = q.n / 420, o = `<path class="pen" pathLength="1" stroke-dasharray="1" style="animation-duration:${n(Math.max(d, .04))}s;animation-delay:${n(t)}s" d="${q.d}"/>`; t += d + .05; return o; }).join('');

  const mid = l => l.map(([x, q, c]) => [x + 1.3, q + 3.3, c]), parts = (l, k) => Array.from({ length: k }, (_, i) => mid(l.filter((_, z) => z % k === i))); // letters that twinkle sit exactly on the painted ones
  const lit = parts(S.lights, 12), flash = parts(S.sparks, 12), panes = parts(S.windows, 6), water = parts(S.waves, 7);
  const [LW, LH] = S.cell, typed = Array.from({ length: 8 }, () => ''); S.restless.forEach(([x, q, c, ink, under], i) => { typed[i % 8] += `<path fill="${under}" d="M${x} ${q}h${LW}v${LH}h-${LW}z"/><text x="${n(x + LW / 2)}" y="${n(q + LH * .84)}" fill="${ink}">${c}</text>`; }); // letters that keep changing
  const LX = tower + at, LY = FOOT - LAMP, o = `${n(LX)}px,${n(LY)}px`, turn = `<clipPath id="w"><path class="turn" d="M0-1.500L1100-76V76L0 1.500z"/></clipPath>`;
  const [mw, mh, my] = S.me, iron = `<g transform="translate(${LX} ${FOOT})"><g clip-path="url(#l)"><image x="${-TW / 2}" y="${-TH + 8}" width="${TW}" height="${TH}" href="${img('tower.webp')}"/></g><g class="show typed">${flash.map(g => `<g class="sp" style="animation-duration:${n(.7 + r() * 1.1)}s;animation-delay:${n(4.6 + r())}s">${type(g, 4.3, '#ffffff')}</g>`).join('')}</g></g>`; // on a phone there is less room, so the tower stands in front of the trees
  return `<svg xmlns="http://www.w3.org/2000/svg" id="still" viewBox="0 0 ${W} ${H}" role="img" aria-labelledby="t"><title id="t">Anik Vora at night in Paris, with trees, the Eiffel Tower and boats on the Seine, all typed in letters and numbers. AI and data science student at aivancity. Writes Swift, JavaScript and Python. Website aniikkvora.github.io, LinkedIn in/anikvora. ${s.repos} public repos, ${s.stars} stars, ${s.followers} followers.</title>
<style>${CSS}.turn{transform:translate(${o}) rotate(-90deg);animation:turn ${LOOP}s cubic-bezier(.45,.05,.55,.95) ${START}s infinite}@keyframes turn{0%{transform:translate(${o}) rotate(-84deg)}44%,100%{transform:translate(${o}) rotate(72deg)}}.near{transform:translateX(${W - 330}px);animation:near 52s linear -4s infinite}@keyframes near{from{transform:translateX(${W + 24}px)}to{transform:translateX(-220px)}}.far{transform:translateX(${W - 60}px);animation:far 70s linear -44s infinite}@keyframes far{from{transform:translateX(-10px)}to{transform:translateX(${W + 110}px)}}</style>
<defs><clipPath id="card"><rect width="${W}" height="${H}" rx="14"/></clipPath>${turn}<clipPath id="p"><rect class="print" y="${my - 20}" width="${mw}" height="${DOWN}"/></clipPath><clipPath id="l"><rect class="lit" x="${-TW / 2}" y="${-TH}" width="${TW}" height="600"/></clipPath><linearGradient id="end" x2="0" y2="1"><stop stop-color="${NIGHT}" stop-opacity="0"/><stop offset=".85" stop-color="${NIGHT}"/></linearGradient></defs>
<g clip-path="url(#card)"><rect width="${W}" height="${H}" fill="${NIGHT}"/><image x="${-skyline}" width="1050" height="680" href="${img('back.webp')}"/>
<g class="typed" transform="translate(${-skyline})">${panes.map(g => `<g class="win" style="animation-duration:${n(13 + r() * 14)}s;animation-delay:${n(-r() * 20)}s">${type(g, 4.3, '#ffcf73')}</g>`).join('')}</g>
${moonlight(...luna, moon(now))}
<g class="beam"><image class="turn" y="-46" width="660" height="92" href="${img('beam.webp')}"/></g>
${sky.map((q, i) => firework(...q, i + 1)).join('')}
<g class="typed" transform="translate(${-skyline})">${water.map(g => `<g class="tw" style="animation-duration:${n(.9 + r() * 1.5)}s;animation-delay:${n(-r() * 3)}s">${type(g.slice(0, g.length / 2), 4.3, '#ffd27a')}${type(g.slice(g.length / 2), 4.3, '#a9c4ff')}</g>`).join('')}</g>
${H > 680 ? '' : boat('far', 631, .46, true)}
${H > 680 ? '' : iron}
${H > 680 ? '' : boat('near', 662, 1, false)}
<g class="typed" transform="translate(${at})"><image width="540" height="680" href="${img('trees.webp')}"/>${lit.map((g, i) => `<g class="in" style="animation-delay:${n(1.5 + i * .1)}s"><g class="tw" style="animation-duration:${n(1.1 + r() * 2.4)}s;animation-delay:${n(-r() * 4)}s">${type(g, 4.3, i % 3 ? '#ffe3a0' : '#ffffff')}</g></g>`).join('')}</g>
${H > 680 ? iron : ''}<g transform="translate(${at})"><g clip-path="url(#p)"><image y="${my}" width="${mw}" height="${mh}" href="${img('me.webp')}"/></g><path class="head" d="M6 ${my + mh}H500" stroke="#ffe9a8" stroke-width="2.300" stroke-dasharray="0 ${LW}" stroke-linecap="round"/><g class="me typed">${typed.map(g => `<g class="swap" style="animation-duration:${n(1.6 + r() * 2.6)}s;animation-delay:${n(4.2 + r() * 2)}s">${g}</g>`).join('')}</g></g>
${H > 680 ? `<rect y="600" width="${W}" height="81" fill="url(#end)"/>` : ''}<g transform="translate(${text.x} ${text.y})">${words}<g transform="translate(${right - 206} ${y - 4})" fill="none" stroke="${PALE}" stroke-width="2.300" stroke-linecap="round" stroke-linejoin="round">${sign}</g><text y="${y + 35}" fill="${GREY}">$ sign<tspan class="cur" dx="6" fill="${GOLD}">▍</tspan></text>${covers}</g>
<g class="beam" clip-path="url(#w)"><g class="hot" transform="translate(${text.x} ${text.y})">${words}</g></g>
<rect x=".5" y=".5" width="${W - 1}" height="${H - 1}" rx="13.500" fill="none" stroke="#ffffff" stroke-opacity=".12"/></g></svg>\n`;
}

export { moon };
if (process.argv[1] === new URL(import.meta.url).pathname) {
  const s = await numbers(), now = new Date(), out = (f, t) => { writeFileSync(new URL(`../${f}`, here), t); console.log(f, Math.round(t.length / 1024), 'KB'); };
  out('night.svg', night({ W: 1000, H: 680, at: -44, skyline: 44, tower: 532, luna: [554, 46, 22], sky: [[372, 98, 62, '#ffc34d', .52], [394, 120, 54, '#8db8ff', .64], [366, 88, 58, '#ff8f6b', .76], [388, 106, 64, '#7fe0b0', .88]], text: { x: 600, y: 70, w: 372 } }, s, now));
  out('night-phone.svg', night({ W: 440, H: 1190, at: -14, tower: 366, luna: [405, 40, 18], sky: [[404, 112, 34, '#ffc34d', .52], [402, 128, 34, '#8db8ff', .64], [406, 106, 32, '#ff8f6b', .76], [402, 122, 34, '#7fe0b0', .88]], skyline: 420, text: { x: 22, y: 726, w: 396 } }, s, now));
}
