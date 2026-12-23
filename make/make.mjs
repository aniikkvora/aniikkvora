// Draws the pictures in this README. Run: node make/make.mjs (a GitHub Action does it once a day, so the numbers stay true)
import { readFileSync, writeFileSync } from 'node:fs';
const USER = 'aniikkvora', here = new URL('.', import.meta.url), read = f => JSON.parse(readFileSync(new URL(f, here)));
const CARD = '#1b181d', APRICOT = '#ffb27d', CREAM = '#fbeee2', GREY = '#aea59f', LINE = '#4b4547', MONO = 'ui-monospace,SFMono-Regular,"SF Mono",Menlo,Consolas,"Liberation Mono",monospace';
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

const rand = s => () => { s = (s + 0x6d2b79f5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
const img = f => `data:image/webp;base64,${readFileSync(new URL(f, here)).toString('base64')}`;

// One evening in Paris, again and again: the sun goes down, the tower lights up, the northern lights come by, morning is skipped.
const DAY = 40, SET = 9, DARK = 14, RISE = 35; // seconds: one round, when the sun starts to sink, when it is dark, when it gets light again
const pc = t => `${n(t / DAY * 100)}%`;
function evening({ W, H, left = 0, me, boat }) {
  const E = read('evening.json'), r = rand(7), D = 1000, at = (x, y, w, h, f, more = '') => `<image x="${x}" y="${y}" width="${w}" height="${h}" href="${img(f)}"${more}/>`;
  const dots = (list, size) => `<path stroke-width="${size}" d="${list.map(([x, y]) => `M${n(x + 1.6)} ${n(y + 2.5)}h.01`).join('')}"/>`, parts = (l, k) => Array.from({ length: k }, (_, i) => l.filter((_, z) => z % k === i));
  const stars = Array.from({ length: 70 }, () => [r() * D, r() ** 1.5 * 300]), step = 100 / E.moments; // the northern lights: a ring of soft pictures, each fades into the next
  const lights = Array.from({ length: E.moments }, (_, i) => `<image width="${D}" height="414" preserveAspectRatio="none" href="${img(`aurora${i}.webp`)}"${i ? ` class="a${i === E.moments - 1 ? ' z' : ''}" style="animation-delay:${n((i / E.moments - 1) * 20)}s"` : ''}/>`).join('');
  return `<svg xmlns="http://www.w3.org/2000/svg" id="still" viewBox="0 0 ${W} ${H}" role="img" aria-labelledby="t"><title id="t">A doodle of Anik Vora in glasses and a leather jacket. Behind them Paris at sunset, typed in letters: the Eiffel Tower, the Seine and a cruise boat. Then it gets dark, the tower lights up and northern lights cross the sky.</title>
<style>.night{opacity:0;animation:night ${DAY}s ease-in-out infinite}@keyframes night{0%,${pc(SET)}{opacity:0}${pc(DARK)},${pc(RISE)}{opacity:1}100%{opacity:0}}
.sun{animation:sun ${DAY}s cubic-bezier(.45,.05,.55,.95) infinite}@keyframes sun{0%{transform:none}${pc(DARK)},${pc(RISE)}{transform:translateY(92px)}100%{transform:none}}
.a{opacity:0;animation:a 20s linear infinite}@keyframes a{0%{opacity:0}${n(step)}%,${n(step * 2)}%{opacity:1}${n(step * 2 + .01)}%,100%{opacity:0}}.z{animation-name:z}@keyframes z{0%{opacity:0}${n(step)}%{opacity:1}${n(step * 2)}%,100%{opacity:0}}
.tw{animation:tw 2s ease-in-out infinite alternate}@keyframes tw{from{opacity:.05}to{opacity:1}}
.sp{opacity:0;animation:sp 1s linear infinite}@keyframes sp{0%,26%{opacity:0}6%,16%{opacity:1}}
.boat{transform:translateX(${boat}px);animation:boat 64s linear ${n(-64 * (W + 30 - boat) / (W + 300))}s infinite}@keyframes boat{from{transform:translateX(${W + 30}px)}to{transform:translateX(-270px)}}
.blink{opacity:0;animation:blink 5.2s steps(1) infinite}@keyframes blink{0%{opacity:0}96%{opacity:1}98.5%,100%{opacity:0}}
.come{animation:come 1.1s cubic-bezier(.23,1,.32,1) .5s backwards}@keyframes come{from{transform:translateY(${n(H * .3)}px)}}
.up{animation:up 1.4s cubic-bezier(.23,1,.32,1) .1s backwards}@keyframes up{from{transform:translateY(46px);opacity:0}}
#still:target *{animation:none!important}</style>
<defs><clipPath id="card"><rect width="${W}" height="${H}" rx="14"/></clipPath><pattern id="abc" width="${E.tile[0]}" height="${E.tile[1]}" patternUnits="userSpaceOnUse">${at(0, 0, ...E.tile, 'screen.webp')}</pattern><radialGradient id="glow"><stop offset=".16" stop-color="#fff0c0" stop-opacity=".95"/><stop offset=".24" stop-color="#ffdc94" stop-opacity=".42"/><stop offset="1" stop-color="#ffc07a" stop-opacity="0"/></radialGradient></defs>
<g clip-path="url(#card)"><g transform="translate(${-left})">
${at(0, 0, D, 540, 'sky.webp', ' preserveAspectRatio="none"')}<g class="sun"><circle cx="${E.sun}" cy="334" r="130" fill="url(#glow)"/><circle cx="${E.sun}" cy="334" r="22" fill="#fff6d8"/></g>
<g class="night">${lights}<g fill="none" stroke="#fff" stroke-linecap="round">${parts(stars, 5).map((g, i) => `<g class="tw" style="animation-duration:${n(1.6 + r() * 2.4)}s;animation-delay:${n(-r() * 4)}s">${dots(g, [1, 1.3, 1, 1.7, 1.2][i])}</g>`).join('')}</g><rect width="${D}" height="414" fill="url(#abc)"/></g>
<g class="up">${at(0, 0, D, 540, 'land-dusk.webp')}</g><g class="night">${at(0, 0, D, 540, 'land-night.webp')}
<g fill="none" stroke="#fffbe6" stroke-linecap="round">${parts(E.sparks, 13).map(g => `<g class="sp" style="animation-duration:${n(.8 + r() * 1.2)}s;animation-delay:${n(-r() * 2)}s">${dots(g, 2.3)}</g>`).join('')}</g></g>
<g fill="none" stroke="#fff0c8" stroke-linecap="round" stroke-opacity=".8">${parts(E.glints, 8).map(g => `<g class="tw" style="animation-duration:${n(.9 + r() * 1.6)}s;animation-delay:${n(-r() * 3)}s"><path stroke-width="1.300" d="${g.map(([x, y]) => `M${x} ${n(y + 2.5)}h3.200`).join('')}"/></g>`).join('')}</g></g>
<g class="boat"><g transform="translate(0 446)">${at(0, 0, E.boat[0], E.boat[1], 'boat-dusk.webp')}<g class="night">${at(0, 0, E.boat[0], E.boat[1], 'boat-night.webp')}</g></g></g>
<g transform="translate(${me.x} ${H - me.size + 1})"><g class="come">${['dusk', 'night'].map(w => `<g${w === 'night' ? ' class="night"' : ''}>${at(0, 0, me.size, me.size, `${me.file}-${w}.webp`)}<g class="blink">${at(n(me.size * .36), n(me.size * .33), n(me.size * .30), n(me.size * .14), `${me.file}-${w}-shut.webp`)}</g></g>`).join('')}</g></g>
</g></svg>\n`;
}

function about({ W, cols, pad }, s, now) { // the text under the picture, like the code window under a screen
  const CH = 7.83, blocks = [
    ['anik@paris', ['OS', 'macOS'], ['Uptime', age(s.since, now)], ['Host', 'aivancity, Paris'], ['Kernel', 'AI + data science student']],
    ['Tools', ['Languages.Code', 'Swift, JavaScript, Python'], ['Languages.Page', 'HTML, CSS, GLSL'], ['Input.Devices', 'hands, face, iPhone'], ['Apps.Made', '8 for the Mac, 1 for the iPhone']],
    ['Contact', ['Website', 'aniikkvora.github.io'], ['LinkedIn', 'in/anikvora']],
    ['GitHub', ['Repos', `${s.repos}`], ['Stars', s.stars ? s.stars.toLocaleString('en') : '0, yours would be the first'], ['Followers', s.followers.toLocaleString('en')]]];
  const w = (W - pad * 2 - (cols - 1) * 56) / cols, y = Array(cols).fill(46); let out = '', k = 0;
  blocks.forEach(([head, ...rows], i) => {
    const c = i % cols, x = pad + c * (w + 56), line = t => { out += `<g class="in" style="animation-delay:${n(.25 + k++ * .045)}s" transform="translate(${n(x)} ${n(y[c])})">${t}</g>`; y[c] += 24; };
    line(`<text fill="${CREAM}" style="font-weight:700">${head}</text><path d="M${n(head.length * CH + 12)} -4.500H${n(w)}" stroke="${LINE}"/>`);
    for (const [a, b] of rows) line(`<text fill="${APRICOT}">${a}</text><path d="M${n(a.length * CH + 12)} -1H${n(w - b.length * CH - 9)}" stroke="${LINE}" stroke-width="1.800" stroke-dasharray="0 7.800" stroke-linecap="round"/><text x="${n(w)}" text-anchor="end" fill="${CREAM}">${b}</text>`);
    y[c] += 16;
  });
  const foot = Math.max(...y) + 24, H = foot + 26; let t = 1.4; // signed by Tired Pen
  const sign = read('sign.json').map(q => { const d = q.n / 420, o = `<path class="pen" pathLength="1" stroke-dasharray="1" style="animation-duration:${n(Math.max(d, .04))}s;animation-delay:${n(t)}s" d="${q.d}"/>`; t += d + .05; return o; }).join('');
  return `<svg xmlns="http://www.w3.org/2000/svg" id="still" viewBox="0 0 ${W} ${H}" role="img" aria-labelledby="t"><title id="t">Anik Vora, AI and data science student at aivancity in Paris. Writes Swift, JavaScript and Python. Website aniikkvora.github.io, LinkedIn in/anikvora. ${s.repos} public repos, ${s.stars} stars, ${s.followers} followers.</title>
<style>text{font:500 13px ${MONO}}.in{animation:in .6s ease-out backwards}@keyframes in{from{opacity:0}}.pen{stroke-dashoffset:0;animation:pen .2s linear backwards}@keyframes pen{from{stroke-dashoffset:1}}.cur{animation:cur 1.1s steps(1) infinite}@keyframes cur{50%{opacity:0}}#still:target *{animation:none!important}</style>
<rect x=".5" y=".5" width="${W - 1}" height="${H - 1}" rx="13.500" fill="${CARD}" stroke="#fff" stroke-opacity=".1"/><g fill="none">${out}</g>
<text x="${pad}" y="${foot - 8}" fill="${GREY}">$ sign<tspan class="cur" dx="6" fill="${APRICOT}">▍</tspan></text><g transform="translate(${W - pad - 206} ${foot - 46})" fill="none" stroke="${CREAM}" stroke-width="2.300" stroke-linecap="round" stroke-linejoin="round">${sign}</g></svg>\n`;
}

// The two buttons at the end of the page. They stand under the tiles and share their width, and their colour.
const ICONS = {
  globe: '<g fill="none" stroke="#fbeee2" stroke-width="1.700"><circle r="9.500"/><ellipse rx="4.200" ry="9.500"/><path d="M-9.500 0h19M-8.300-4.600h16.600M-8.300 4.600h16.600"/></g>',
  linkedin: `<path fill="#fbeee2" d="M-7.600-10h15.200a2.400 2.400 0 0 1 2.400 2.400v15.200a2.400 2.400 0 0 1-2.400 2.400h-15.200a2.400 2.400 0 0 1-2.400-2.400v-15.200a2.400 2.400 0 0 1 2.400-2.400z"/><path fill="${CARD}" d="M-6.900-2.500h2.900v9.400h-2.900zM-5.450-7.100a1.700 1.700 0 1 1 0 3.400 1.700 1.700 0 0 1 0-3.400zM-2.200-2.500h2.800v1.300c.4-.8 1.400-1.600 2.900-1.600 3 0 3.600 2 3.600 4.600v5.100h-2.900v-4.500c0-1.100 0-2.500-1.500-2.500s-1.800 1.200-1.800 2.400v4.600h-2.900z"/>` };
const button = (icon, name, where) => `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 419 64" role="img" aria-label="${name}: ${where}">
<rect x=".5" y=".5" width="418" height="63" rx="12" fill="${CARD}" stroke="#fff" stroke-opacity=".1"/>
<g transform="translate(32 32)">${ICONS[icon]}</g><g font-family='${MONO}'><text x="58" y="28" font-size="14" font-weight="700" fill="#fbeee2">${name}</text><text x="58" y="46" font-size="11" font-weight="500" fill="${GREY}">${where}</text></g>
<path d="M382 37l10-10M384 27h8v8" fill="none" stroke="${APRICOT}" stroke-width="1.800" stroke-linecap="round" stroke-linejoin="round"/></svg>\n`;

if (process.argv[1] === new URL(import.meta.url).pathname) {
  const s = await numbers(), now = new Date(), out = (f, t) => { writeFileSync(new URL(`../${f}`, here), t); console.log(f, Math.round(t.length / 1024), 'KB'); };
  out('evening.svg', evening({ W: 1000, H: 540, me: { file: 'me', x: 28, size: 442 }, boat: 560 }));
  out('evening-phone.svg', evening({ W: 440, H: 540, left: 352, me: { file: 'me-phone', x: -34, size: 340 }, boat: 230 }));
  out('about.svg', about({ W: 1000, cols: 2, pad: 40 }, s, now));
  out('about-phone.svg', about({ W: 440, cols: 1, pad: 22 }, s, now));
  out('website.svg', button('globe', 'My website', 'aniikkvora.github.io'));
  out('linkedin.svg', button('linkedin', 'LinkedIn', 'in/anikvora'));
}
