// Draws the pictures in this README. Run: node make/make.mjs (a GitHub Action does it once a day, so the numbers and the moon stay true)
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

const S = read('scene.json'), img = f => `data:image/webp;base64,${readFileSync(new URL(f, here)).toString('base64')}`, LOOP = 24, START = 4.2; // seconds: one round of beam, sparkle and fireworks, and when the opening is over
const [TW, TH, FOOT, LAMP] = S.tower;

// Fireworks. Every spark obeys the same rule (quick at first, braked by the air, pulled down), so a whole ball of them is one
// animation, and its trail is that same animation again, a moment later. brake, fall, life in seconds, tail in letters, gap between them.
const KINDS = { peony: { brake: 2.3, fall: 9, life: 2.9, tail: 11, gap: .062 }, saturn: { brake: 2.6, fall: 8, life: 2.8, tail: 8, gap: .06 }, willow: { brake: 1.9, fall: 17, life: 3.7, tail: 15, gap: .085 } };
const CLIMB = 1.2, SKY = 400, pc = t => `${n(t / LOOP * 100)}%`, spark = (k, t) => [1 - Math.exp(-k.brake * t), k.fall * t ** 1.7];
const FLIGHT = Object.entries(KINDS).map(([name, k]) => {
  const q = rand(name.length), steps = [0, .04, .09, .15, .22, .3, .4, .52, .68, .9, 1.2, 1.6, 2, 2.5, 3, 3.7].filter(t => t <= k.life), last = steps.length - 1;
  const fly = steps.map((t, i) => { const [far, down] = spark(k, t); return `${pc(t)}${i === last ? ',100%' : ''}{transform:translateY(${n(down)}px) scale(${n(far)})}`; }).join('');
  const dim = Array.from({ length: k.tail * 3 }, (_, i) => { // the end of the tail dies first, and near the end everything flickers
    const g = i / 3 | 0, top = 1 - g / k.tail * .72, life = k.life * (1 - g / k.tail * .45), from = life * .45; let out = `0%,${pc(from)}{opacity:${n(top)}}`;
    for (let t = from + .07 + q() * .07; t < life - .08; t += .08 + q() * .06) out += `${pc(t)}{opacity:${n(top * (1 - (t - from) / (life - from)) ** .7 * (q() < .45 ? .25 : 1))}}`;
    return `@keyframes ${name}${i}{${out}${pc(life)},100%{opacity:0}}`; }).join('');
  return `@keyframes ${name}{${fly}}${dim}`;
}).join('\n') + `
@keyframes up{${[0, .15, .3, .45, .6, .75, .9, 1].map(u => `${pc(u * CLIMB)}{opacity:1;transform:translate(${n(26 * (1 - u) ** 2 + Math.sin(u * 19) * 1.6 * (1 - u))}px,${n(SKY * (1 - u) ** 2)}px)}`).join('')}${pc(CLIMB + .02)},100%{opacity:0;transform:none}}
@keyframes boom{0%{opacity:0;transform:scale(.2)}${pc(.05)}{opacity:.9;transform:scale(.7)}${pc(.2)}{opacity:.5;transform:none}${pc(1.1)},100%{opacity:0;transform:scale(1.2)}}
@keyframes pop{0%{opacity:0;transform:scale(.2)}${pc(.04)}{opacity:1;transform:scale(.7)}${pc(.16)}{opacity:1;transform:none}${pc(.34)},100%{opacity:0;transform:scale(1.15)}}`;

const CSS = `
.in{animation:in .7s cubic-bezier(.23,1,.32,1) both}@keyframes in{from{opacity:0}}
.on{animation:on .8s steps(1) backwards}@keyframes on{0%{opacity:.16}18%{opacity:.75}26%{opacity:.2}48%{opacity:.9}58%{opacity:.4}72%{opacity:1}}
.lit{animation:lit 1.2s cubic-bezier(.45,.05,.55,.95) 2.700s backwards}@keyframes lit{from{transform:translateY(600px)}}
.type{transform:translateX(520px);animation:type .55s steps(26) backwards}@keyframes type{from{transform:translateX(0)}}
.tw{animation:tw 2s ease-in-out infinite alternate}@keyframes tw{from{opacity:.3}to{opacity:1}}
.sp{opacity:0;animation:sp 2s linear infinite}@keyframes sp{0%,24%{opacity:0}5%,14%{opacity:1}}
.show{opacity:.3;animation:show ${LOOP}s linear ${START}s infinite}@keyframes show{0%,8%{opacity:1}14%,50%{opacity:.3}54%,88%{opacity:1}94%,98%{opacity:.3}100%{opacity:1}}
.win{animation:win 19s steps(1) infinite}@keyframes win{0%{opacity:1}55%{opacity:.12}}
.pen{stroke-dashoffset:0;animation:pen .2s linear backwards}@keyframes pen{from{stroke-dashoffset:1}}
.beam{opacity:0;animation:beam ${LOOP}s linear ${START}s infinite}@keyframes beam{0%,14%{opacity:0}18%,40%{opacity:1}46%,100%{opacity:0}}
.fly,.pop,.boom,.up{opacity:0;animation:0s linear infinite;animation-duration:${LOOP}s}
${FLIGHT}
.cur{animation:cur 1.1s steps(1) infinite}@keyframes cur{50%{opacity:0}}
text{font:500 13px ui-monospace,SFMono-Regular,"SF Mono",Menlo,Consolas,"Liberation Mono",monospace}
.typed text{font-weight:700;text-anchor:middle}.me text{font-size:${n(S.cell[1] * 1.06)}px}.swap{opacity:0;animation:swap 2s steps(1) infinite}@keyframes swap{0%{opacity:0}50%{opacity:1}}
#still:target *{animation:none!important}`;

const blend = (a, b, k) => '#' + [1, 3, 5].map(i => Math.round(parseInt(a.slice(i, i + 2), 16) * (1 - k) + parseInt(b.slice(i, i + 2), 16) * k).toString(16).padStart(2, '0')).join('');
function firework(x, y, r, kind, inks, at, seed) { // inks: one for the ball, one for its heart, ring or crackle
  const q = rand(seed), k = KINDS[kind], when = START + LOOP * at, unit = r / 100, size = (r > 60 ? 6.6 : 5) / unit, any = () => ABC[q() * ABC.length | 0], run = (name, t) => `style="animation-name:${name};animation-delay:${n(t)}s"`;
  const ball = (many, far) => Array.from({ length: many }, (_, i) => { const h = 1 - 2 * (i + .5) / many, w = Math.sqrt(1 - h * h) * Math.cos(i * 2.39996 + 1), f = far * (94 + q() * 10); return [w * f, h * f]; }); // sparks spread over a ball, seen from the side
  const ring = many => Array.from({ length: many }, (_, i) => { const a = i / many * 2 * Math.PI, u = Math.cos(a) * 122, v = Math.sin(a) * 34; return [u * .94 + v * .34, v * .94 - u * .34]; });
  const parts = { peony: () => [[ball(66, 1), inks[0]], [ball(26, .5), inks[1]]], saturn: () => [[ball(46, .66), inks[0]], [ring(34), inks[1]]], willow: () => [[ball(48, 1), inks[0]]] }[kind]();
  const sparks = parts.map(([list, ink]) => Array.from({ length: k.tail * 3 }, (_, i) => { const g = i / 3 | 0, z = size * (1 - g / k.tail * .3), hue = g ? blend(ink, blend(ink, '#5a2030', .6), g / k.tail) : blend(ink, '#ffffff', .62);
    return `<g class="fly" ${run(`${kind},${kind}${i}`, when + g * k.gap)}>${type(list.filter((_, m) => m % 3 === i % 3).map(([a, b]) => [a, b + z * .35, any()]), n(z), hue)}</g>`; }).reverse().join('')).join('');
  const crackle = kind === 'saturn' ? '' : ball(18, .95).map(([a, b]) => { const t = k.life * (.42 + q() * .42), [far, down] = spark(k, t), z = size * .8; // the last sparks break once more
    return `<g transform="translate(${n(a * far)} ${n(b * far + down)})"><g class="pop" ${run('pop', when + t)}>${type([[0, 0], [z, -z * .6], [-z, -z * .5], [z * .7, z * .9], [-z * .8, z * .8]].map(([c, d]) => [c, d + z * .35, any()]), n(z), kind === 'willow' ? '#fff3cf' : '#ffffff')}</g></g>`; }).join('');
  const rocket = Array.from({ length: 11 }, (_, i) => `<g opacity="${n(1 - i * .085)}"><g class="up" ${run('up', when - CLIMB + i * .03)}>${type([[0, 0, any()]], n(6.4 - i * .3), i < 2 ? '#ffffff' : i < 6 ? '#ffd98a' : '#e08a3c')}</g></g>`).reverse().join('');
  return `<g class="typed" transform="translate(${x} ${y})">${rocket}<g transform="scale(${n(unit)})"><circle class="boom" ${run('boom', when)} r="150" fill="url(#${kind}-light)"/>${sparks}${crackle}</g></g>`;
}
const LUNAR = 29.530588853, moon = d => (((d - Date.UTC(2000, 0, 6, 18, 14)) / 864e5 / LUNAR) % 1 + 1) % 1; // 0 new, .5 full
function moonlight(x, y, r, p) { // tonight's moon as Paris sees it: the full one, typed, under a shadow with a soft edge
  const young = p < .5, shade = d => { const k = Math.cos(Math.min(1, Math.max(0, p + d)) * 2 * Math.PI), e = r + .6; return `<path d="M0 ${-e}A${e} ${e} 0 0 ${young ? 0 : 1} 0 ${e}A${n(Math.abs(k) * e)} ${e} 0 0 ${young === k > 0 ? 0 : 1} 0 ${-e}z"/>`; };
  return `<g transform="translate(${x} ${y})"><circle r="${r * 2}" fill="url(#halo)"/><image x="${-r}" y="${-r}" width="${r * 2}" height="${r * 2}" href="${img('moon.webp')}"/><g transform="rotate(-18)" fill="${NIGHT}" fill-opacity=".42">${[-.03, -.015, 0, .015, .03].map(d => shade(d * Math.abs(Math.sin(p * 2 * Math.PI)))).join('')}</g></g>`;
}

// The boat: its picture, small lamps on a rope, and letters of light in the water.
const ROPE = [[2, -8.5, 30, -36, 8], [30, -36, 118, -34, 17], [118, -34, 172, -19, 11]].flatMap(([a, b, c, d, k]) => Array.from({ length: k }, (_, i) => [a + (c - a) * i / k, b + (d - b) * i / k + Math.sin(i / k * Math.PI) * 2.4 + 1.2, 'o']));
function boat(y) {
  const q = rand(100), glow = ['#ffd68a', '#eebb5c', '#7ea2ee'].map(c => type(Array.from({ length: 22 }, () => [6 + q() * 156, 5 + q() * 14, ABC[q() * ABC.length | 0]]), 4, c));
  return `<g class="near"><g transform="translate(0 ${y})"><path d="M-6 1H172L160 9H12z" fill="#0b1530" opacity=".6"/><image x="-14" y="-40" width="212" height="44" href="${img('boat.webp')}"/><g class="typed">${glow.map((d, i) => `<g class="tw" style="animation-duration:${[.8, 1.1, 1.4][i]}s;animation-delay:${-i * .4}s">${d}</g>`).join('')}${[0, 1].map(k => `<g class="tw" style="animation-duration:${.7 + k * .5}s">${type(ROPE.filter((_, i) => i % 2 === k), 3.8, k ? '#fff3cf' : GOLD)}</g>`).join('')}</g></g></g>`;
}

function rain(W, H, face) { // the opening: letters fall and leave the picture behind them, first where my face is
  const q = rand(3), w = 10.4, h = 11, tail = 11;
  return Array.from({ length: Math.ceil(W / w) }, (_, i) => {
    const x = i * w, ink = q() < .6 ? GOLD : BEAM, at = k => [x + w / 2, -k * h + 9, ABC[q() * ABC.length | 0]], some = (a, b) => Array.from({ length: b - a }, (_, k) => at(a + k));
    return `<g class="drop" style="animation-duration:${n((1 + q() * .8) * (H / 680) ** .5)}s;animation-delay:${n(.2 + Math.abs(x - face) / 900 + q() * .3)}s"><path fill="${NIGHT}" d="M${n(x - .5)} 0h${w + 1}v${H + 40}h-${w + 1}z"/>${type(some(0, 1), 11, '#ffffff')}${type(some(1, 4), 11, ink)}<g opacity=".5">${type(some(4, 7), 11, ink)}</g><g opacity=".2">${type(some(7, tail), 11, ink)}</g></g>`;
  }).join('');
}

function night({ W, H, at, text, tower, luna, sky, skyline = 0 }, s, now) {
  const phone = H > 680, r = rand(11), CH = 7.83, right = text.w, rows = [];
  const line = (label, value) => rows.push({ label, value }), head = t => rows.push({ head: t }), gap = () => rows.push({});
  head('anik@paris'); line('OS', 'macOS'); line('Uptime', age(s.since, now)); line('Host', 'aivancity, Paris'); line('Kernel', 'AI + data science student'); gap();
  line('Languages.Code', 'Swift, JavaScript, Python'); line('Languages.Page', 'HTML, CSS, GLSL'); line('Input.Devices', 'hands, face, iPhone'); line('Apps.Made', '8 for the Mac, 1 for the iPhone'); gap();
  head('Contact'); line('Website', 'aniikkvora.github.io'); line('LinkedIn', 'in/anikvora'); gap();
  head('GitHub'); line('Repos', `${s.repos}`); line('Stars', s.stars ? s.stars.toLocaleString('en') : '0, yours would be the first'); line('Followers', s.followers.toLocaleString('en'));
  const cover = (y, w, at) => `<g class="type" style="animation-delay:${n(at)}s"><rect x="-6" y="${y - 14}" width="${w}" height="20" fill="${NIGHT}"/><text x="-4" y="${y}" fill="${BEAM}">${Array.from({ length: 5 }, () => ABC[r() * ABC.length | 0]).join('')}</text></g>`; // a line is decoded: a few wrong letters run ahead of the right ones
  let y = 0, words = '', covers = '';
  rows.forEach((q, i) => {
    if (q.head) words += `<text y="${y}" fill="${PALE}">${q.head}</text><path d="M${n(q.head.length * CH + 10)} ${y - 4.5}H${right}" stroke="${LINE}"/>`;
    else if (q.label) words += `<text y="${y}" fill="${GOLD}">${q.label}</text><path d="M${n(q.label.length * CH + 12)} ${y - 1}H${n(right - q.value.length * CH - 9)}" stroke="${LINE}" stroke-width="1.8" stroke-dasharray="0 7.8" stroke-linecap="round"/><text x="${right}" y="${y}" text-anchor="end" fill="${PALE}">${q.value}</text>`;
    if (q.head || q.label) covers += cover(y, right + 14, 1.1 + i * .09);
    y += q.head || q.label ? 22.5 : 12;
  });
  covers += cover(y + 35, 110, 3);
  let t = 3.2; // signed by Tired Pen
  const sign = read('sign.json').map(q => { const d = q.n / 420, o = `<path class="pen" pathLength="1" stroke-dasharray="1" style="animation-duration:${n(Math.max(d, .04))}s;animation-delay:${n(t)}s" d="${q.d}"/>`; t += d + .05; return o; }).join('');

  const mid = l => l.map(([x, q, c]) => [x + 1.3, q + 3.3, c]), parts = (l, k) => Array.from({ length: k }, (_, i) => mid(l.filter((_, z) => z % k === i))); // letters that twinkle sit exactly on the painted ones
  const flash = parts(S.sparks, 12), panes = parts(S.windows, 6), water = parts(S.waves, 7);
  const [LW, LH] = S.cell, typed = Array.from({ length: 8 }, () => ''); S.restless.forEach(([x, q, c, ink, under], i) => { typed[i % 8] += `<path fill="${under}" d="M${x} ${q}h${LW}v${LH}h-${LW}z"/><text x="${n(x + LW / 2)}" y="${n(q + LH * .84)}" fill="${ink}">${c}</text>`; }); // letters that keep changing
  const LX = tower + at, LY = FOOT - LAMP, o = `${n(LX)}px,${n(LY)}px`;
  const [mw, mh, my] = S.me, iron = `<g transform="translate(${LX} ${FOOT})"><use href="#iron" opacity=".2"/><g clip-path="url(#l)"><use href="#iron"/></g><g class="show typed">${flash.map(g => `<g class="sp" style="animation-duration:${n(.7 + r() * 1.1)}s;animation-delay:${n(START - .5 + r() * .5)}s">${type(g, 4.3, '#ffffff')}</g>`).join('')}</g></g>`;
  return `<svg xmlns="http://www.w3.org/2000/svg" id="still" viewBox="0 0 ${W} ${H}" role="img" aria-labelledby="t"><title id="t">Anik Vora at night in Paris, with the Eiffel Tower and a boat on the Seine, all typed in letters and numbers. AI and data science student at aivancity. Writes Swift, JavaScript and Python. Website aniikkvora.github.io, LinkedIn in/anikvora. ${s.repos} public repos, ${s.stars} stars, ${s.followers} followers.</title>
<style>${CSS}.turn{transform:translate(${o}) rotate(-90deg);animation:turn ${LOOP}s cubic-bezier(.45,.05,.55,.95) ${START}s infinite}@keyframes turn{0%,14%{transform:translate(${o}) rotate(-160deg)}46%,100%{transform:translate(${o}) rotate(-40deg)}}.near{transform:translateX(${W - 330}px);animation:near 52s linear -4s infinite}@keyframes near{from{transform:translateX(${W + 24}px)}to{transform:translateX(-220px)}}.drop{transform:translateY(${H + 134}px);animation:drop 1s steps(${Math.round((H + 145) / 11)}) backwards}@keyframes drop{from{transform:translateY(-11px)}}</style>
<defs><image id="iron" x="${-TW / 2}" y="${-TH + 8}" width="${TW}" height="${TH}" href="${img('tower.webp')}"/><clipPath id="card"><rect width="${W}" height="${H}" rx="14"/></clipPath><clipPath id="l"><rect class="lit" x="${-TW / 2}" y="${-TH}" width="${TW}" height="600"/></clipPath>${sky.map(q => `<radialGradient id="${q[3]}-light"><stop stop-color="#ffffff" stop-opacity=".85"/><stop offset=".18" stop-color="${q[4][0]}" stop-opacity=".42"/><stop offset="1" stop-color="${q[4][0]}" stop-opacity="0"/></radialGradient>`).join('')}<radialGradient id="halo"><stop offset=".46" stop-color="#ff9dc0" stop-opacity=".26"/><stop offset=".62" stop-color="#ff9dc0" stop-opacity=".1"/><stop offset="1" stop-color="#ff9dc0" stop-opacity="0"/></radialGradient><linearGradient id="end" x2="0" y2="1"><stop stop-color="${NIGHT}" stop-opacity="0"/><stop offset=".85" stop-color="${NIGHT}"/></linearGradient></defs>
<g clip-path="url(#card)"><rect width="${W}" height="${H}" fill="${NIGHT}"/><image x="${-skyline}" width="1050" height="680" href="${img('back.webp')}" class="on" style="animation-delay:2.100s"/>
<g class="typed" transform="translate(${-skyline})">${panes.map(g => `<g class="win" style="animation-duration:${n(13 + r() * 14)}s;animation-delay:${n(-r() * 20)}s">${type(g, 4.3, '#ffcf73')}</g>`).join('')}</g>
${moonlight(...luna, moon(now))}
<g class="beam"><image class="turn" y="-46" width="660" height="92" href="${img('beam.webp')}"/></g>
${sky.map((q, i) => firework(...q, i + 1)).join('')}
<g class="typed" transform="translate(${-skyline})">${water.map(g => `<g class="tw" style="animation-duration:${n(.9 + r() * 1.5)}s;animation-delay:${n(-r() * 3)}s">${type(g.slice(0, g.length / 2), 4.3, '#ffd27a')}${type(g.slice(g.length / 2), 4.3, '#f5a9c6')}</g>`).join('')}</g>
${iron}
${phone ? '' : `<g class="in" style="animation-delay:2.700s">${boat(656)}</g>`}
<g transform="translate(${at})"><image y="${my}" width="${mw}" height="${mh}" href="${img('me.webp')}"/><g class="me typed">${typed.map(g => `<g class="swap" style="animation-duration:${n(1.6 + r() * 2.6)}s;animation-delay:${n(4.2 + r() * 2)}s">${g}</g>`).join('')}</g></g>
${phone ? `<rect y="600" width="${W}" height="81" fill="url(#end)"/>` : ''}<g transform="translate(${text.x} ${text.y})">${words}<g transform="translate(${right - 206} ${y - 4})" fill="none" stroke="${PALE}" stroke-width="2.300" stroke-linecap="round" stroke-linejoin="round">${sign}</g><text y="${y + 35}" fill="${GREY}">$ sign<tspan class="cur" dx="6" fill="${GOLD}">▍</tspan></text>${covers}</g>
${rain(W, H, at + 218)}
<rect x=".5" y=".5" width="${W - 1}" height="${H - 1}" rx="13.500" fill="none" stroke="#ffffff" stroke-opacity=".12"/></g></svg>\n`;
}

export { moon };
if (process.argv[1] === new URL(import.meta.url).pathname) {
  const s = await numbers(), now = new Date(), out = (f, t) => { writeFileSync(new URL(`../${f}`, here), t); console.log(f, Math.round(t.length / 1024), 'KB'); };
  const show = (x, y, r) => [[x, y, r, 'peony', ['#ffae2b', '#ff6f9f'], 0], [x - 3, y - 4, r * .94, 'saturn', ['#5e9bff', '#ff7fa8'], .52], [x, y - 14, r * .92, 'willow', ['#ffbe4a'], .76]];
  out('night.svg', night({ W: 1000, H: 680, at: -44, skyline: 44, tower: 532, luna: [502, 146, 72], sky: show(344, 104, 76), text: { x: 600, y: 70, w: 372 } }, s, now));
  out('night-phone.svg', night({ W: 440, H: 1190, at: -14, tower: 366, luna: [366, 138, 58], sky: show(150, 80, 56), skyline: 420, text: { x: 22, y: 726, w: 396 } }, s, now));
}
