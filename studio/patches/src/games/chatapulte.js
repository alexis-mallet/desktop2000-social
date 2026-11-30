/* ============================================================
   CHATAPULTE
   Deux équipes de trois chats sur une île. À tour de rôle, un chat peut marcher un peu (boutons, ou chevrons à côté de lui), sauter, puis lancer un projectile :
   le poisson (file droit, sensible au vent, explose au contact) ou la pelote de laine (rebondit, explose après 3 s).
   Les explosions creusent le terrain et repoussent les chats ; un chat qui tombe à l'eau est éliminé.
   Visée au lance-pierre : poser le doigt, tirer en arrière (direction et force), relâcher. Clavier : flèches, Espace.
   Modes : contre l'ordinateur, à deux sur le même appareil, en ligne (l'hôte a les roux).
   En ligne : le terrain vient d'une graine envoyée par l'hôte ; le tireur envoie son tir, puis l'état exact après
   l'explosion (positions, vies, cratères), que l'autre appareil applique : les deux restent toujours d'accord.
   ============================================================ */
import { store } from '../core/store.js';
import { T } from '../core/i18n.js';
import { recordResult } from '../core/stats.js';
import { SFX } from '../core/sfx.js';
import { netGame } from '../core/online.js';
import { stage, seeded, coarse } from './arcade.js';

const W = 360, H = 560, HUD = 104, HH = H - HUD, WW = 560, WH = 486, Z = W / WW, WATER = WH - 28, STEP = 1 / 120, TURN = 30, WALK = 110;
const TEAMS = [{c: '#f08a2c', d: '#b85e10', l: '#ffc27a', o: '#5e2c05', n: 'Roux'}, {c: '#8f9bb3', d: '#5a657c', l: '#d3dcee', o: '#2a3142', n: 'Gris'}];
/* Mondes : tirés de la graine de la partie (les deux joueurs en ligne ont donc le même). Terrain peint pixel par pixel :
   matière en dégradé et grain, croûte de surface, liseré sombre et relief éclairé d'en haut à gauche, façon jeux des années 2000. */
const THEMES = [
  {n: 'Prairie', sky: ['#2f7fd8', '#bfe6ff'], soil: [[156, 100, 50], [92, 54, 24]], crust: [[150, 228, 92], [52, 142, 44]], crustH: 9, water: ['rgba(70,160,235,.9)', 'rgba(16,60,150,.96)'], foam: 'rgba(255,255,255,.7)', sun: ['#fff7c2', 286, 66, 24], far: ['#9ccdb0', '#5f9f6c'], cloud: '255,255,255', cloudD: '170,200,230', prop: 'tree', splash: ['#bfe3ff', '#fff', '#6fb4e8']},
  {n: 'Désert', sky: ['#e8742c', '#ffe6ad'], soil: [[232, 184, 112], [170, 112, 54]], crust: [[255, 232, 164], [232, 190, 112]], crustH: 6, strata: 1, water: ['rgba(60,190,190,.9)', 'rgba(10,90,110,.96)'], foam: 'rgba(255,255,255,.7)', sun: ['#fff3b8', 78, 86, 32], far: ['#e0a468', '#b87840'], cloud: '255,240,214', cloudD: '236,190,140', prop: 'cactus', splash: ['#c8f3ef', '#fff', '#5cc9c4']},
  {n: 'Banquise', sky: ['#0a1740', '#4f86c6'], soil: [[158, 208, 240], [78, 132, 198]], crust: [[255, 255, 255], [206, 232, 250]], crustH: 11, water: ['rgba(40,110,170,.9)', 'rgba(6,26,64,.97)'], foam: 'rgba(220,240,255,.75)', sun: ['#f4f8ff', 70, 66, 19], far: ['#8fb3de', '#5f88c0'], stars: 1, cloud: '214,230,250', cloudD: '110,140,190', prop: 'pine', splash: ['#dff2ff', '#fff', '#8fc4ee']},
  {n: 'Volcan', sky: ['#1c070b', '#c2401c'], soil: [[98, 78, 76], [40, 30, 34]], crust: [[150, 128, 120], [76, 60, 60]], crustH: 5, water: ['rgba(255,190,50,.96)', 'rgba(214,50,8,.98)'], foam: 'rgba(255,240,150,.9)', sun: ['#ffb347', 282, 104, 20], far: ['#5c1f18', '#35100f'], cloud: '96,62,60', cloudD: '50,28,30', prop: 'crystal', lava: 1, splash: ['#ffd23f', '#ff7a2c', '#fff3a0']},
  {n: 'Pays des bonbons', sky: ['#ff8fc6', '#fff0f7'], soil: [[246, 156, 196], [196, 92, 148]], crust: [[255, 252, 244], [250, 216, 176]], crustH: 10, strata: 1, water: ['rgba(176,112,60,.94)', 'rgba(96,50,20,.98)'], foam: 'rgba(255,236,206,.8)', sun: ['#fffbe0', 284, 66, 22], far: ['#f9bfdc', '#e58fbe'], cloud: '255,255,255', cloudD: '250,190,220', prop: 'lolly', splash: ['#d9a877', '#fff', '#8a5326']},
  {n: 'Lune', sky: ['#04050d', '#1d2040'], soil: [[166, 166, 176], [92, 92, 108]], crust: [[224, 224, 234], [168, 168, 184]], crustH: 5, water: ['rgba(130,90,220,.55)', 'rgba(36,16,84,.92)'], foam: 'rgba(210,190,255,.6)', sun: ['#6fb4e8', 284, 78, 27], far: ['#3d4060', '#26283f'], stars: 1, cloud: null, prop: 'flag', splash: ['#cdb8ff', '#fff', '#8a66e0']}
];
const css = c => `rgb(${c[0]},${c[1]},${c[2]})`;
// poisson : tout droit, sensible au vent · pelote : rebondit, explose après 3 s · croquettes : le sac s'ouvre en vol et sème 5 croquettes
// souris mécanique : court sur le sol jusqu'au premier chat · coup de patte : au contact, envoie valser l'adversaire
const WEAPONS = [{id: 'poisson', n: 'Poisson', d: 'File en cloche, dévié par le vent', i: '🐟', r: 30, dmg: 46, g: 300, ammo: Infinity}, {id: 'pelote', n: 'Pelote', d: 'Rebondit, explose après 3 s', i: '🧶', r: 38, dmg: 52, g: 430, ammo: Infinity},
  {id: 'croquettes', n: 'Croquettes', d: 'Le sac sème 5 croquettes explosives', i: '🥣', r: 16, dmg: 18, g: 300, ammo: 2}, {id: 'souris', n: 'Souris', d: 'Court au sol jusqu’au premier chat', i: '🐭', r: 34, dmg: 50, g: 430, ammo: 2}, {id: 'patte', n: 'Coup de patte', d: 'Au contact : griffe et repousse l’adversaire', i: '🐾', r: 0, dmg: 24, g: 0, ammo: Infinity}];
const KIBBLE = 5;   // croquette semée par le sac (projectile interne, mêmes dégâts que WEAPONS[2])

export function Chatapulte(api){
  const MODES = {c: T('Contre l’ordi'), p: T('À deux'), o: T('En ligne')};
  let mode = api.join ? 'o' : store.get('cat-mode', 'c'); if(!MODES[mode] || (mode === 'o' && !api.join)) mode = 'c';
  const mb = {};
  Object.keys(MODES).forEach(k => { mb[k] = api.btn(MODES[k], () => { mode = k; if(k !== 'o') store.set('cat-mode', k); Object.keys(mb).forEach(j => mb[j].setAttribute('aria-pressed', j === k)); newGame(); }, k === mode); });
  const st = stage(api, {w: W, h: H, cls: 'chatapulte', label: T('Écran du jeu Chatapulte')}), {ctx} = st;
  const land = document.createElement('canvas'); land.width = WW; land.height = WH; const lctx = land.getContext('2d');
  // Effets visuels (jamais synchronisés en ligne) : particules, secousse, griffures, fantômes, panneau des armes
  let parts = [], shake = 0, slashes = [], ghosts = [], menuOpen = false, menuK = 0, trailT = 0;
  function puff(x, y, n, o){
    for(let i = 0; i < n; i++){
      const a = (o.a ?? -Math.PI / 2) + (Math.random() - .5) * (o.spread ?? 6.28), v = (o.v || 100) * (.4 + Math.random() * .8);
      parts.push({x, y, vx: Math.cos(a) * v, vy: Math.sin(a) * v, g: o.g ?? 300, life: (o.life || .7) * (.6 + Math.random() * .6), t: 0, r: (o.r || 3) * (.6 + Math.random() * .8), c: Array.isArray(o.c) ? o.c[Math.random() * o.c.length | 0] : o.c, k: o.k || 'dot', rot: Math.random() * 6});
    }
    if(parts.length > 260) parts.splice(0, parts.length - 260);
  }
  const splash = x => { if(x > -20 && x < WW + 20){ puff(x, WATER, 14, {spread: 1.5, v: 230, g: 600, r: 3.4, c: theme.splash, life: .8}); booms.push({x, y: WATER, r: 16, t: 0, w: 1}); } };
  const ghost = c => { ghosts.push({x: c.x, y: c.y - 14, t: 0}); puff(c.x, c.y - 12, 10, {v: 90, g: 60, r: 3, c: ['#fff', '#ffd23f'], life: .7}); };
  let theme = THEMES[0], crust, nz, props = [];
  const bg = document.createElement('canvas'); bg.width = W * 2; bg.height = HH * 2;
  let mask, seed, craters, cats, team, active, state, wind, rnd, projs = [], ammo, booms, texts, timer, fuel, jumps, weapon, drag, aim, charge, winner, acc = 0, time = 0, me = 0, keys = {}, held = null, lastSent = 0, waitSync = false, cpuPlan = null, turnNo = 0, step = null;

  const net = netGame(api, 'chatapulte', {
    onStart(isHost){ me = isHost ? 0 : 1; if(isHost){ seed = 1 + (Math.random() * 1e6 | 0); net.send({t: 'init', seed}); begin(seed); } else { state = 'wait'; } },
    onMessage(m){
      if(m.t === 'init' && Number.isInteger(m.seed) && me === 1) begin(m.seed);
      else if(!cats) return;
      else if(m.t === 'cat' && team !== me && state === 'aim'){ const c = cats[active]; if(c && Number.isFinite(m.x) && Number.isFinite(m.y)){ c.x = m.x; c.y = m.y; c.face = m.f < 0 ? -1 : 1; c.ground = true; c.vx = c.vy = 0; } }
      else if(m.t === 'fire' && team !== me && state === 'aim' && [m.x, m.y, m.a, m.p].every(Number.isFinite)){ const c = cats[active]; c.x = m.x; c.y = m.y; weapon = Number.isInteger(m.w) && WEAPONS[m.w] ? m.w : 0; waitSync = true; fire(m.a, Math.max(0, Math.min(1, m.p))); }
      else if(m.t === 'skip' && team !== me && state === 'aim') nextTurn();
      else if(m.t === 'sync' && team !== me && Array.isArray(m.cats) && Array.isArray(m.craters)){
        // état exact envoyé par le tireur : on l'adopte, puis le tour passe
        build(seed); m.craters.slice(0, 400).forEach(q => { if(q.every(Number.isFinite)) carve(q[0], q[1], Math.min(80, q[2])); });
        m.cats.forEach((q, i) => { const c = cats[i]; if(c && q.every(Number.isFinite)){ c.x = q[0]; c.y = q[1]; c.hp = q[2]; c.alive = !!q[3]; c.vx = c.vy = 0; c.ground = true; } });
        projs = []; waitSync = false; settled();
      }
      else if(m.t === 'new' && winner != null && me === 1 && Number.isInteger(m.seed)) begin(m.seed);
    },
    onLeft(){ state = 'wait'; cats = null; }
  });
  const localTurn = () => !window.__autoplay && (mode === 'p' || (mode === 'c' && team === 0)) || (mode === 'o' && team === me);
  const teamName = t => mode === 'p' ? T(TEAMS[t].n) : mode === 'o' ? (t === me ? T('Toi') : net.who()) : t === 0 ? T('Toi') : T('Ordi');

  /* ---------- Terrain ---------- */
  const solid = (x, y) => { x |= 0; y |= 0; return x >= 0 && x < WW && y >= 0 && y < WH && mask[y * WW + x] === 1; };
  // Bruit doux (valeurs tirées sur une grille de 14 px, lissées) : donne le grain de la matière
  const NG = 14, NW = Math.ceil(WW / NG) + 2;
  function noise(x, y){
    const gx = x / NG, gy = y / NG, ix = gx | 0, iy = gy | 0, fx = gx - ix, fy = gy - iy, u = fx * fx * (3 - 2 * fx), v = fy * fy * (3 - 2 * fy), i = iy * NW + ix;
    return (nz[i] * (1 - u) + nz[i + 1] * u) * (1 - v) + (nz[i + NW] * (1 - u) + nz[i + NW + 1] * u) * v;
  }
  // Peint une zone du terrain d'après le masque (toute l'île au départ, puis seulement autour de chaque cratère)
  function render(x0, y0, x1, y1){
    x0 = Math.max(0, x0 | 0); y0 = Math.max(0, y0 | 0); x1 = Math.min(WW - 1, x1 | 0); y1 = Math.min(WH - 1, y1 | 0); if(x1 < x0 || y1 < y0) return;
    const w = x1 - x0 + 1, h = y1 - y0 + 1, img = lctx.createImageData(w, h), d = img.data, T = theme, s0 = T.soil[0], s1 = T.soil[1], c0 = T.crust[0], c1 = T.crust[1];
    for(let y = y0; y <= y1; y++) for(let x = x0; x <= x1; x++){
      const i = y * WW + x; if(!mask[i]) continue;
      const o = ((y - y0) * w + (x - x0)) * 4, n = Math.min(1, noise(x, y) * .45 + noise(x * .37 + 9, y * .37 + 5) * .45 + (((x * 374761393 ^ y * 668265263) >>> 0) % 16) / 130); let r, g, b;
      if(crust[i]){ const t = Math.min(1, (crust[i] - 1) / T.crustH + n * .25); r = c0[0] + (c1[0] - c0[0]) * t; g = c0[1] + (c1[1] - c0[1]) * t; b = c0[2] + (c1[2] - c0[2]) * t; }
      else {
        let t = n; if(T.strata) t = t * .5 + .5 * (.5 + .5 * Math.sin(y * .24 + n * 5 + x * .02));
        let k = 1 - .2 * (y / WH); if(((x * 73856093 ^ y * 19349663) >>> 0) % 37 === 0) k *= .82;         // petits cailloux
        r = (s0[0] + (s1[0] - s0[0]) * t) * k; g = (s0[1] + (s1[1] - s0[1]) * t) * k; b = (s0[2] + (s1[2] - s0[2]) * t) * k;
      }
      // relief : éclairé en haut et à gauche, dans l'ombre en bas et à droite, liseré sombre sur tout le contour
      const up = !solid(x, y - 1), dn = !solid(x, y + 1), lf = !solid(x - 1, y), rt = !solid(x + 1, y);
      let f = 1; if(up || lf || !solid(x, y - 3) || !solid(x - 3, y)) f += .22; if(dn || rt || !solid(x, y + 3) || !solid(x + 3, y)) f -= .26;
      if(up || dn || lf || rt) f = .42;
      d[o] = r * f; d[o + 1] = g * f; d[o + 2] = b * f; d[o + 3] = 255;
    }
    lctx.putImageData(img, x0, y0);
  }
  function build(sd){
    const r = seeded(sd), a = r() * 6, b = r() * 6, c = r() * 6, hs = new Float32Array(WW);
    theme = THEMES[Math.floor(r() * THEMES.length) % THEMES.length]; const kind = Math.floor(r() * 9);
    // relief : 0 collines · 1 deux îles · 2 plateaux en marches · 3 pic central dentelé · 4 collines percées de grottes, avec un îlot suspendu
    // 5 îles flottantes au-dessus d'un sol bas · 6 deux îles reliées par une arche · 7 forteresse : tours, galeries et corniches · 8 gruyère : falaise percée de tunnels sur deux étages
    for(let x = 0; x < WW; x++){
      let y = 300 + 52 * Math.sin(x * .011 + a) + 32 * Math.sin(x * .027 + b) + 14 * Math.sin(x * .063 + c);
      if(kind === 1) y += 200 * Math.exp(-(((x - WW / 2) / 46) ** 2));
      else if(kind === 2) y = Math.round(y / 38) * 38 + 5 * Math.sin(x * .06 + c);
      else if(kind === 3) y += -80 * Math.exp(-(((x - WW / 2) / 58) ** 2)) + 24 * Math.abs(((x * .05 + a) % 2) - 1) - 12;
      else if(kind === 5) y = 372 + 16 * Math.sin(x * .03 + a) + 8 * Math.sin(x * .071 + b);
      else if(kind === 6) y += 26 + 190 * Math.exp(-(((x - WW / 2) / 40) ** 2));
      else if(kind === 7) y = 250 + Math.round((40 * Math.sin(x * .017 + a) + 30 * Math.sin(x * .041 + b)) / 34) * 34 + ((x / 28 | 0) % 5 === 2 ? 26 : 0);
      else if(kind === 8) y = 232 + 14 * Math.sin(x * .02 + a) + 8 * Math.sin(x * .057 + b);
      const edge = Math.min(x, WW - 1 - x); if(edge < 70) y += (70 - edge) ** 1.6 * .28;   // l'île plonge dans l'eau sur les bords
      hs[x] = Math.max(170, y);
    }
    mask = new Uint8Array(WW * WH);
    for(let x = 0; x < WW; x++) for(let y = Math.ceil(hs[x]); y < WH; y++) mask[y * WW + x] = 1;
    if(kind === 4){
      for(let k = 0; k < 3; k++){ const cx = 80 + r() * (WW - 160), cy = hs[cx | 0] + 44 + r() * 30, rx = 34 + r() * 24, ry = 14 + r() * 8; for(let y = cy - ry | 0; y <= cy + ry; y++) for(let x = cx - rx | 0; x <= cx + rx; x++) if(x >= 0 && x < WW && y >= 0 && y < WH && ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1) mask[y * WW + x] = 0; }
      const cy = Math.max(70, hs[WW / 2 | 0] - 86) | 0; for(let dx = -50; dx <= 50; dx++) for(let y = cy; y < cy + 18 - (dx / 50) ** 2 * 12; y++) mask[y * WW + (WW / 2 + dx | 0)] = 1;
    }
    // formes ajoutées ou creusées dans le masque : ellipse pleine (v = 1) ou vide (v = 0), et dalle à dessus plat
    const blob = (cx, cy, rx, ry, v, flat) => { for(let y = Math.max(0, (flat ? cy : cy - ry) | 0); y <= Math.min(WH - 1, cy + ry); y++) for(let x = Math.max(0, cx - rx | 0); x <= Math.min(WW - 1, cx + rx); x++) if(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1) mask[y * WW + x] = v; };
    if(kind === 5){
      // six îles suspendues, en quinconce : trois hautes, trois basses, de quoi se percher ou s'abriter dessous
      for(let k = 0; k < 6; k++) blob(60 + k * 88 + (r() - .5) * 26, (k % 2 ? 268 : 200) + (r() - .5) * 34, 34 + r() * 16, 18 + r() * 10, 1, true);
      blob(WW / 2 + (r() - .5) * 60, 128, 44, 20, 1, true);
    } else if(kind === 6){
      // arche de pierre entre les deux îles, et une grotte dans chacune
      const top = Math.min(hs[WW / 2 - 96 | 0], hs[WW / 2 + 96 | 0]) + 6; for(let dx = -104; dx <= 104; dx++){ const yy = top - 58 * Math.cos(dx / 104 * Math.PI / 2) | 0; for(let y = yy; y < yy + 15; y++) if(y >= 0 && y < WH) mask[y * WW + (WW / 2 + dx | 0)] = 1; }
      for(const sx of [-1, 1]){ const cx = WW / 2 + sx * (150 + r() * 40); blob(cx, hs[cx | 0] + 50 + r() * 16, 40 + r() * 14, 15, 0); }
    } else if(kind === 7){
      // galeries qui traversent les tours, corniches en surplomb
      for(let k = 0; k < 3; k++){ const cx = 110 + k * 170 + (r() - .5) * 50; blob(cx, hs[cx | 0] + 46 + r() * 22, 58 + r() * 18, 13 + r() * 4, 0); }
      for(let k = 0; k < 4; k++){ const cx = 80 + k * 134 + (r() - .5) * 40; blob(cx, hs[cx | 0] - 62 - r() * 30, 26 + r() * 12, 12, 1, true); }
    } else if(kind === 8){
      // deux étages de tunnels reliés par des puits, et une crevasse au milieu
      for(let k = 0; k < 4; k++){ const cx = 70 + k * 140 + (r() - .5) * 40; blob(cx, 292 + (r() - .5) * 16, 52 + r() * 16, 14, 0); }
      for(let k = 0; k < 3; k++){ const cx = 140 + k * 140 + (r() - .5) * 40; blob(cx, 352 + (r() - .5) * 14, 48 + r() * 16, 13, 0); blob(cx + (r() - .5) * 50, 322, 11, 34, 0); }
      for(let k = 0; k < 2; k++){ const cx = 150 + k * 260 + (r() - .5) * 60; blob(cx, 250, 12, 44, 0); }
      const cx = WW / 2 + (r() - .5) * 40; for(let y = 200; y < WH; y++){ const w = 9 + (y - 200) * .05; for(let x = cx - w | 0; x <= cx + w; x++) mask[y * WW + x] = 0; }
    }
    nz = new Float32Array(NW * (Math.ceil(WH / NG) + 2)); for(let i = 0; i < nz.length; i++) nz[i] = r();
    // croûte (herbe, sable, neige…) : les premiers pixels sous une surface à l'air libre, au moment de la création seulement
    crust = new Uint8Array(WW * WH);
    for(let x = 0; x < WW; x++){ let run = 99; for(let y = 0; y < WH; y++){ if(!mask[y * WW + x]) run = 0; else { run++; if(run <= theme.crustH + (noise(x * 3, 7) * 4 | 0)) crust[y * WW + x] = run; } } }
    lctx.clearRect(0, 0, WW, WH); render(0, 0, WW - 1, WH - 1);
    // décor planté sur l'île (il disparaît quand le sol saute dessous)
    props = []; for(let k = 0; k < 7; k++){ const x = 26 + r() * (WW - 52) | 0, y = topY(x); if(y < WATER - 30) props.push({x, y: y - 1, k: r(), s: .8 + r() * .5}); }
    paintBg(r);
    craters = [];
  }
  function topY(x){ x |= 0; for(let y = 0; y < WH; y++) if(mask[y * WW + x]) return y; return WH; }
  function carve(x, y, r){
    craters.push([Math.round(x), Math.round(y), r]);
    const x0 = Math.max(0, x - r | 0), x1 = Math.min(WW - 1, x + r | 0), y0 = Math.max(0, y - r | 0), y1 = Math.min(WH - 1, y + r | 0);
    for(let yy = y0; yy <= y1; yy++) for(let xx = x0; xx <= x1; xx++) if((xx - x) ** 2 + (yy - y) ** 2 <= r * r) mask[yy * WW + xx] = 0;
    lctx.clearRect(x0 - 4, y0 - 4, x1 - x0 + 9, y1 - y0 + 9); render(x0 - 4, y0 - 4, x1 + 4, y1 + 4);
  }
  // Fond du monde : ciel, astre brillant, deux lignes de relief dans la brume, et un détail propre à chaque monde
  function paintBg(r){
    const c = bg.getContext('2d'), T = theme; c.setTransform(2, 0, 0, 2, 0, 0);
    let g = c.createLinearGradient(0, 0, 0, HH); g.addColorStop(0, T.sky[0]); g.addColorStop(1, T.sky[1]); c.fillStyle = g; c.fillRect(0, 0, W, HH);
    if(T.stars) for(let i = 0; i < 90; i++){ c.fillStyle = `rgba(255,255,255,${.25 + r() * .7})`; const z = r() < .12 ? 2 : 1; c.fillRect(r() * W, r() * HH * .75, z, z); }
    const [sc, sx, sy, sr] = T.sun;
    g = c.createRadialGradient(sx, sy, sr * .5, sx, sy, sr * 3.4); g.addColorStop(0, 'rgba(255,255,255,.45)'); g.addColorStop(1, 'rgba(255,255,255,0)'); c.fillStyle = g; c.fillRect(0, 0, W, HH);
    g = c.createRadialGradient(sx - sr * .35, sy - sr * .35, sr * .1, sx, sy, sr); g.addColorStop(0, '#fff'); g.addColorStop(.5, sc); g.addColorStop(1, T.n === 'Lune' ? '#1f4f8a' : sc); c.fillStyle = g; c.beginPath(); c.arc(sx, sy, sr, 0, 7); c.fill();
    if(T.n === 'Lune'){ c.save(); c.beginPath(); c.arc(sx, sy, sr, 0, 7); c.clip(); c.fillStyle = 'rgba(96,190,110,.85)'; for(let i = 0; i < 5; i++){ c.beginPath(); c.ellipse(sx - sr + r() * sr * 2, sy - sr + r() * sr * 2, 5 + r() * 9, 4 + r() * 6, r() * 3, 0, 7); c.fill(); } c.fillStyle = 'rgba(0,0,20,.4)'; c.beginPath(); c.arc(sx + sr * .5, sy + sr * .4, sr * 1.1, 0, 7); c.fill(); c.restore(); }
    if(T.n === 'Banquise'){ for(let i = 0; i < 3; i++){ g = c.createLinearGradient(0, 30 + i * 22, 0, 150 + i * 20); g.addColorStop(0, 'rgba(90,255,190,0)'); g.addColorStop(.5, `rgba(${90 + i * 50},255,${190 + i * 20},.2)`); g.addColorStop(1, 'rgba(90,255,190,0)'); c.fillStyle = g; c.beginPath(); c.moveTo(0, 40 + i * 20); for(let x = 0; x <= W; x += 20) c.lineTo(x, 60 + i * 22 + Math.sin(x * .02 + i * 2) * 26); c.lineTo(W, 170 + i * 20); c.lineTo(0, 170 + i * 20); c.fill(); } }
    for(let l = 0; l < 2; l++){
      const base = HH * (.6 + l * .13), amp = 46 - l * 10, p1 = r() * 6, p2 = r() * 6, jag = T.n === 'Volcan' || T.n === 'Banquise' || T.n === 'Lune' ? 1 : 0;
      const yAt = x => base - amp * (.5 + .5 * Math.sin(x * .013 + p1)) - 16 * Math.sin(x * .041 + p2) - (jag ? 14 * Math.abs(((x * .03 + p1) % 2) - 1) : 0);
      g = c.createLinearGradient(0, base - amp - 30, 0, HH); g.addColorStop(0, T.far[l]); g.addColorStop(1, T.sky[1]); c.fillStyle = g;
      c.beginPath(); c.moveTo(0, HH); for(let x = 0; x <= W; x += 4) c.lineTo(x, yAt(x)); c.lineTo(W, HH); c.fill();
      c.strokeStyle = 'rgba(255,255,255,.22)'; c.lineWidth = 1.5; c.beginPath(); for(let x = 0; x <= W; x += 4) c.lineTo(x, yAt(x)); c.stroke();   // arête éclairée
      if(l) continue;
      // un détail au loin, posé sur la première ligne de relief
      for(let i = 0; i < 3; i++){
        const x = 40 + i * 120 + r() * 50, y = yAt(x) + 6, z = 26 + r() * 22;
        if(T.n === 'Désert'){ c.fillStyle = '#e8b878'; c.beginPath(); c.moveTo(x - z, y); c.lineTo(x, y - z * 1.2); c.lineTo(x + z * .2, y); c.fill(); c.fillStyle = '#b07a44'; c.beginPath(); c.moveTo(x + z * .2, y); c.lineTo(x, y - z * 1.2); c.lineTo(x + z, y); c.fill(); }
        else if(T.n === 'Banquise'){ c.fillStyle = '#eaf6ff'; c.beginPath(); c.moveTo(x - z, y); c.lineTo(x - z * .4, y - z); c.lineTo(x + z * .1, y - z * .6); c.lineTo(x + z * .5, y - z * 1.2); c.lineTo(x + z, y); c.fill(); c.fillStyle = '#9cc4ea'; c.beginPath(); c.moveTo(x + z * .1, y); c.lineTo(x + z * .1, y - z * .6); c.lineTo(x + z * .5, y - z * 1.2); c.lineTo(x + z, y); c.fill(); }
        else if(T.n === 'Volcan' && i === 1){ c.fillStyle = '#2a0c0c'; c.beginPath(); c.moveTo(x - z * 2.4, y + 20); c.lineTo(x - z * .5, y - z * 2); c.lineTo(x + z * .5, y - z * 2); c.lineTo(x + z * 2.4, y + 20); c.fill(); g = c.createRadialGradient(x, y - z * 2, 2, x, y - z * 2, z * 1.6); g.addColorStop(0, 'rgba(255,200,80,.95)'); g.addColorStop(1, 'rgba(255,90,20,0)'); c.fillStyle = g; c.fillRect(x - z * 2, y - z * 4, z * 4, z * 3); c.strokeStyle = '#ff8a2c'; c.lineWidth = 3; c.beginPath(); c.moveTo(x - 4, y - z * 2); c.quadraticCurveTo(x - 14, y - z, x - 8, y + 16); c.stroke(); }
        else if(T.n === 'Pays des bonbons'){ c.strokeStyle = '#fff'; c.lineWidth = 3; c.beginPath(); c.moveTo(x, y); c.lineTo(x, y - z * 1.5); c.stroke(); for(let k = 4; k > 0; k--){ c.fillStyle = k % 2 ? '#ff5fa2' : '#fff'; c.beginPath(); c.arc(x, y - z * 1.5, k * z * .14, 0, 7); c.fill(); } }
        else if(T.n === 'Prairie'){ c.fillStyle = '#4c8a57'; for(let k = 0; k < 4; k++){ c.beginPath(); c.arc(x - 18 + k * 12, y - 6 - (k % 2) * 5, 9, 0, 7); c.fill(); } }
        else if(T.n === 'Lune'){ c.strokeStyle = 'rgba(0,0,0,.35)'; c.lineWidth = 2; c.beginPath(); c.ellipse(x, y + 14, z * .7, z * .2, 0, 0, 7); c.stroke(); }
      }
    }
    bg.ready = true;
  }
  // Décor du premier plan, selon le monde : arbre, cactus, sapin enneigé, cristal, sucette, drapeau
  function drawProp(q){
    const k = theme.prop, z = q.s; ctx.save(); ctx.translate(q.x, q.y); ctx.scale(z, z); ctx.lineJoin = 'round'; ctx.lineWidth = 1.6; ctx.strokeStyle = 'rgba(30,20,10,.8)';
    const shape = (fill, f) => { ctx.fillStyle = fill; ctx.beginPath(); f(); ctx.fill(); ctx.stroke(); };
    if(k === 'tree'){ shape('#8a5a2b', () => ctx.rect(-3, -20, 6, 21)); shape('#3f9a3a', () => { ctx.arc(-8, -24, 9, 0, 7); }); shape('#3f9a3a', () => ctx.arc(8, -25, 9, 0, 7)); shape('#58bb48', () => ctx.arc(0, -33, 11, 0, 7)); ctx.fillStyle = 'rgba(255,255,255,.3)'; ctx.beginPath(); ctx.arc(-4, -37, 4, 0, 7); ctx.fill(); }
    else if(k === 'cactus'){ shape('#3f9a5a', () => ctx.roundRect(-5, -34, 10, 35, 5)); shape('#3f9a5a', () => ctx.roundRect(-15, -24, 7, 14, 3.5)); shape('#3f9a5a', () => ctx.roundRect(8, -28, 7, 15, 3.5)); ctx.fillStyle = 'rgba(255,255,255,.3)'; ctx.fillRect(-3, -31, 2, 26); if(q.k > .5){ ctx.fillStyle = '#ff6fa8'; ctx.beginPath(); ctx.arc(0, -35, 3, 0, 7); ctx.fill(); } }
    else if(k === 'pine'){ shape('#6b4a2a', () => ctx.rect(-2.5, -8, 5, 9)); for(let i = 0; i < 3; i++){ shape('#2f7d5a', () => { ctx.moveTo(-14 + i * 3, -6 - i * 10); ctx.lineTo(0, -24 - i * 10); ctx.lineTo(14 - i * 3, -6 - i * 10); ctx.closePath(); }); ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.moveTo(-6 + i, -16 - i * 10); ctx.lineTo(0, -24 - i * 10); ctx.lineTo(6 - i, -16 - i * 10); ctx.quadraticCurveTo(0, -12 - i * 10, -6 + i, -16 - i * 10); ctx.fill(); } }
    else if(k === 'crystal'){ const col = q.k > .5 ? ['#ff8a3c', '#ffd27a'] : ['#b05cff', '#e6c2ff']; shape(col[0], () => { ctx.moveTo(-9, 1); ctx.lineTo(-5, -22); ctx.lineTo(0, -30); ctx.lineTo(6, -18); ctx.lineTo(9, 1); ctx.closePath(); }); ctx.fillStyle = col[1]; ctx.beginPath(); ctx.moveTo(-5, -22); ctx.lineTo(0, -30); ctx.lineTo(0, 0); ctx.lineTo(-7, 0); ctx.fill(); ctx.globalAlpha = .35 + Math.sin(time * 3 + q.x) * .2; ctx.fillStyle = col[1]; ctx.beginPath(); ctx.arc(0, -16, 16, 0, 7); ctx.fill(); ctx.globalAlpha = 1; }
    else if(k === 'lolly'){ shape('#fff', () => ctx.rect(-1.5, -24, 3, 25)); ctx.save(); ctx.translate(0, -32); ctx.rotate(time * .6 + q.x); for(let i = 5; i > 0; i--){ ctx.fillStyle = i % 2 ? (q.k > .5 ? '#ff5fa2' : '#4fc3f7') : '#fff'; ctx.beginPath(); ctx.arc(i % 2 ? 0 : 1.5, 0, i * 2.4, 0, 7); ctx.fill(); } ctx.restore(); ctx.beginPath(); ctx.arc(0, -32, 12, 0, 7); ctx.stroke(); ctx.fillStyle = 'rgba(255,255,255,.45)'; ctx.beginPath(); ctx.ellipse(-4, -37, 4, 2, -.6, 0, 7); ctx.fill(); }
    else { shape('#d7dbe6', () => ctx.rect(-1, -34, 2.4, 35)); const wv = Math.sin(time * 2 + q.x) * 2; shape(q.k > .5 ? '#ff5a4a' : '#ffd23f', () => { ctx.moveTo(1.4, -34); ctx.quadraticCurveTo(10, -36 + wv, 19, -32); ctx.lineTo(19, -22); ctx.quadraticCurveTo(10, -26 + wv, 1.4, -24); ctx.closePath(); }); }
    ctx.restore();
  }

  /* ---------- Partie ---------- */
  function begin(sd){
    seed = sd; build(sd); rnd = seeded(sd + 99);
    cats = []; const xs = [62, 132, 202, WW - 202, WW - 132, WW - 62].map(x => x + (rnd() - .5) * 30);
    xs.forEach((x, i) => { const t = i < 3 ? 0 : 1; cats.push({x, y: topY(x) - 1, vx: 0, vy: 0, hp: 100, team: t, alive: true, face: t === 0 ? 1 : -1, ground: true, n: i % 3}); });
    // les six chats sont rangés [roux, roux, roux, gris, gris, gris]
    team = 1; active = -1; projs = []; ammo = [0, 1].map(() => WEAPONS.map(w => w.ammo)); booms = []; texts = []; parts = []; slashes = []; ghosts = []; shake = 0; menuOpen = false; winner = null; turnNo = 0; waitSync = false; state = 'aim'; nextTurn();
  }
  function newGame(){
    net.close(); cats = null; winner = null;
    if(mode === 'o'){ state = 'wait'; net.open(api.join); api.join = null; } else { me = 0; begin(1 + (Math.random() * 1e6 | 0)); }
    status();
  }
  function status(){
    if(!cats){ api.status([T('Chatapulte'), mode === 'o' ? T('En attente d’un adversaire en ligne') : '']); return; }
    const hp = t => cats.filter(c => c.team === t && c.alive).reduce((a, c) => a + c.hp, 0);
    api.status([`${teamName(0)} : ${hp(0)}`, `${teamName(1)} : ${hp(1)}`, winner != null ? T('{0} gagne la partie !', teamName(winner)) : T('Au tour de : {0}', teamName(team))]);
  }
  function nextTurn(){
    const aliveT = t => cats.some(c => c.team === t && c.alive);
    if(!aliveT(0) || !aliveT(1)){
      winner = aliveT(0) ? 0 : aliveT(1) ? 1 : 1 - team; state = 'over';
      const mine = mode === 'o' ? me : 0;
      if(mode === 'p') recordResult('chatapulte', null, 'end'); else recordResult('chatapulte', winner === mine, 'end');
      SFX.play(mode === 'p' || winner === mine ? 'win' : 'lose'); status(); return;
    }
    team = 1 - team; turnNo++;
    // chat suivant de l'équipe, à tour de rôle
    const mineIdx = cats.map((c, i) => i).filter(i => cats[i].team === team && cats[i].alive);
    const prev = cats.findIndex((c, i) => c.team === team && c.last === true); cats.forEach(c => { if(c.team === team) c.last = false; });
    active = mineIdx.find(i => i > prev) ?? mineIdx[0]; cats[active].last = true;
    wind = Math.round((rnd() * 2 - 1) * 10) / 10; timer = TURN; fuel = WALK; jumps = 2; weapon = 0; drag = null; aim = team === 0 ? -Math.PI / 4 : -Math.PI * 3 / 4; charge = 0; state = 'aim'; cpuPlan = null; held = null; menuOpen = false;
    status();
  }
  function settled(){ if(state === 'over') return; state = 'next'; setTimeout(() => { if(state === 'next') nextTurn(); }, 700); }

  /* ---------- Physique (pas fixe) ---------- */
  function groundY(x, y){ for(let up = 0; up <= 9; up++) if(!solid(x, y - up) && solid(x, y - up + 1)) return y - up; return null; }
  function walk(c, dir, dt){
    if(fuel <= 0 || !c.ground) return;
    const nx = c.x + dir * 46 * dt; c.face = dir;
    const gy = groundY(nx, c.y);
    if(gy != null){ fuel -= Math.abs(nx - c.x); c.x = nx; c.y = gy; }
    else if(!solid(nx, c.y - 2)){ fuel -= Math.abs(nx - c.x); c.x = nx; c.ground = false; }   // bord : le chat tombe
  }
  function jump(c){ if(!c.ground || jumps <= 0) return; jumps--; c.ground = false; c.vy = -235; c.vx = c.face * 105; c.y -= 2; c.rot = 0; c.spin = c.face * 8.2; SFX.play('bounce'); puff(c.x, c.y, 5, {spread: 2.6, v: 50, g: 80, r: 3, c: 'rgba(255,255,255,1)', k: 'smoke', life: .4}); }
  function stepCats(){
    let moving = false;
    for(const c of cats){
      if(!c.alive) continue;
      if(c.ground){ if(!solid(c.x, c.y + 1)){ c.ground = false; } else continue; }
      moving = true; c.vy += 620 * STEP; c.x += c.vx * STEP; c.y += c.vy * STEP; c.rot = (c.rot || 0) + (c.spin || 0) * STEP;
      if(c.y > WATER + 6){ c.alive = false; c.hp = 0; texts.push({x: c.x, y: WATER - 10, text: '💦', t: 0}); splash(Math.max(6, Math.min(WW - 6, c.x))); shake = Math.max(shake, 5); SFX.play('point'); continue; }
      if(c.vy > 0 && solid(c.x, c.y)){ let up = 0; while(up < 12 && solid(c.x, c.y - up)) up++; c.y -= up; c.ground = true; c.vx = 0; c.vy = 0; c.rot = 0; c.spin = 0; c.land = time; puff(c.x, c.y, 4, {spread: 2.8, v: 45, g: 60, r: 3, c: 'rgba(255,255,255,1)', k: 'smoke', life: .35}); }
      else if(c.vy < 0 && solid(c.x, c.y - 16)) c.vy = 20;
      else if(solid(c.x + Math.sign(c.vx) * 7, c.y - 8)) c.vx = -c.vx * .3;
    }
    return moving;
  }
  function explode(x, y, w){
    carve(x, y, w.r); booms.push({x, y, r: w.r, t: 0}); SFX.play('boom'); shake = Math.max(shake, w.r * .3);
    puff(x, y, Math.round(w.r * .45), {v: 210, g: 560, r: 3.6, c: [css(theme.soil[0]), css(theme.soil[1]), css(theme.crust[1])], k: 'sq', life: 1});
    puff(x, y, Math.round(w.r * .2), {v: 45, g: -35, r: w.r * .34, c: 'rgba(110,110,120,1)', k: 'smoke', life: 1.1});
    puff(x, y, Math.round(w.r * .3), {v: 260, g: 220, r: 2.2, c: ['#ffd23f', '#fff', '#ff7a2c'], life: .45});
    for(const c of cats){
      if(!c.alive) continue;
      const d = Math.hypot(c.x - x, c.y - 9 - y), reach = w.r * 1.7; if(d > reach) continue;
      const k = 1 - d / reach, dmg = Math.round(w.dmg * k);
      c.hp = Math.max(0, c.hp - dmg); texts.push({x: c.x, y: c.y - 30, text: '-' + dmg, t: 0});
      const a = Math.atan2(c.y - 9 - y, c.x - x); c.vx = Math.cos(a) * 190 * k; c.vy = Math.sin(a) * 190 * k - 90 * k; c.ground = false; c.y -= 2; c.hurt = time; c.rot = 0; c.spin = (c.vx < 0 ? -1 : 1) * (5 + 12 * k);
      if(c.hp <= 0){ c.alive = false; ghost(c); }
    }
    status();
  }
  // Un pas du projectile ; renvoie 'boom', 'lost' ou null. sim = vrai : calcul de l'ordinateur, sans effet sur la partie
  function stepProj(p, sim){
    const k = p.w;
    if(k === 3 && p.run){
      // souris au sol : elle file droit devant, grimpe les petites marches, tombe dans les trous
      p.fuse -= STEP; p.t += STEP; if(p.fuse <= 0) return 'boom';
      for(const c of cats) if(c.alive && !(c === p.own && p.t < .8) && Math.hypot(c.x - p.x, c.y - 6 - p.y) < 14) return 'boom';
      if(!solid(p.x, p.y + 1)){
        p.vy += 620 * STEP; p.y += p.vy * STEP; if(p.y > WATER + 4) return 'lost';
        if(solid(p.x, p.y)){ let up = 0; while(up < 12 && solid(p.x, p.y - up)) up++; p.y -= up; p.vy = 0; }
        return null;
      }
      p.vy = 0; const nx = p.x + p.dir * 85 * STEP; if(nx < 4 || nx > WW - 4) return 'lost';
      const gy = groundY(nx, p.y); if(gy != null){ p.x = nx; p.y = gy; } else if(!solid(nx, p.y - 2)) p.x = nx; else return 'boom';   // un mur : elle explose
      return null;
    }
    if(k === 0) p.vx += wind * 70 * STEP;
    p.vy += (k === KIBBLE ? 300 : WEAPONS[k].g) * STEP; if(k === 1) p.fuse -= STEP;
    p.x += p.vx * STEP; p.y += p.vy * STEP; p.t += STEP;
    if(p.x < -60 || p.x > WW + 60 || p.y > WATER + 4) return 'lost';
    if(k === 1){
      if(p.fuse <= 0) return 'boom';
      if(solid(p.x, p.y)){
        // rebond : la normale du terrain est estimée en regardant les pixels pleins autour
        let nx = 0, ny = 0; for(let dy = -3; dy <= 3; dy++) for(let dx = -3; dx <= 3; dx++) if(solid(p.x + dx, p.y + dy)){ nx -= dx; ny -= dy; }
        const l = Math.hypot(nx, ny) || 1; nx /= l; ny /= l;
        const dot = p.vx * nx + p.vy * ny; if(dot < 0){ p.vx = (p.vx - 2 * dot * nx) * .5; p.vy = (p.vy - 2 * dot * ny) * .5; }
        let q = 0; while(q < 8 && solid(p.x, p.y)){ p.x += nx; p.y += ny; q++; }
        if(!sim && Math.hypot(p.vx, p.vy) > 40) SFX.play('click');
      }
      return null;
    }
    const ground = solid(p.x, p.y), hitCat = p.t > .12 && cats.some(c => c.alive && Math.hypot(c.x - p.x, c.y - 9 - p.y) < 12);
    if(k === 2){ if(p.t >= .9 || ground || hitCat) return 'split'; }
    else if(k === 3){
      if(hitCat) return 'boom';
      if(ground){ let up = 0; while(up < 14 && solid(p.x, p.y - up)) up++; p.y -= up; p.run = true; p.dir = p.vx < 0 ? -1 : 1; p.fuse = 4; p.vy = 0; if(!sim) SFX.play('click'); }
    }
    else if(ground || hitCat) return 'boom';
    return null;
  }
  // Coup de patte : pas de projectile, tout chat à portée devant est griffé et projeté
  function swipe(c, ang, pow){
    const qx = c.x + Math.cos(ang) * 20, qy = c.y - 10 + Math.sin(ang) * 20, k = .6 + pow * .6;
    slashes.push({x: qx, y: qy, ang, t: 0}); SFX.play('hit'); shake = Math.max(shake, 6);
    for(const o of cats){
      if(!o.alive || o === c || Math.hypot(o.x - qx, o.y - 9 - qy) > 34) continue;
      const dmg = WEAPONS[4].dmg; o.hp = Math.max(0, o.hp - dmg); texts.push({x: o.x, y: o.y - 30, text: '-' + dmg, t: 0});
      o.vx = Math.cos(ang) * 150 * k; o.vy = Math.sin(ang) * 150 * k - 85; o.ground = false; o.y -= 2; o.hurt = time; o.rot = 0; o.spin = (o.vx < 0 ? -1 : 1) * 9;
      puff(o.x, o.y - 12, 8, {v: 150, g: 200, r: 2.4, c: ['#fff', '#ffd23f'], life: .4});
      if(o.hp <= 0){ o.alive = false; ghost(o); }
    }
    status();
  }
  function fire(ang, pow){
    const c = cats[active], sp = 150 + 390 * pow;
    if(ammo[team][weapon] !== Infinity) ammo[team][weapon] = Math.max(0, ammo[team][weapon] - 1);
    c.face = Math.cos(ang) < 0 ? -1 : 1; drag = null; charge = 0; menuOpen = false; c.land = time;
    if(weapon === 4){ swipe(c, ang, pow); state = 'settle'; return; }
    projs = [{x: c.x + Math.cos(ang) * 14, y: c.y - 12 + Math.sin(ang) * 14, vx: Math.cos(ang) * sp, vy: Math.sin(ang) * sp, w: weapon, fuse: 3, t: 0, own: c}];
    state = 'fly'; SFX.play('launch'); puff(projs[0].x, projs[0].y, 6, {a: ang, spread: 1, v: 120, g: 0, r: 3, c: 'rgba(255,255,255,1)', k: 'smoke', life: .35});
  }
  const pickWeapon = i => { if(WEAPONS[i] && ammo[team][i] > 0){ weapon = i; SFX.play('flip'); const c = cats[active]; if(c){ texts.push({x: c.x, y: c.y - 74, text: T(WEAPONS[i].n), t: 0}); c.land = time; } } };
  function shoot(ang, pow){
    if(state !== 'aim' || !localTurn() || !(ammo[team][weapon] > 0)) return;
    const c = cats[active];
    if(mode === 'o') net.send({t: 'fire', x: c.x, y: c.y, a: ang, p: pow, w: weapon});
    fire(ang, pow);
  }

  /* ---------- Ordinateur : il essaie des tirs en simulation et garde celui qui tombe le plus près d'un chat adverse ---------- */
  function cpuThink(){
    const c = cats[active]; let best = null, bd = 1e9;
    for(let a = 0; a < 44; a++) for(let pw = 3; pw <= 10; pw++){
      const ang = -Math.PI * (a + 2) / 48, pow = pw / 10, sp = 150 + 390 * pow;
      const p = {x: c.x + Math.cos(ang) * 14, y: c.y - 12 + Math.sin(ang) * 14, vx: Math.cos(ang) * sp, vy: Math.sin(ang) * sp, w: 0, fuse: 3, t: 0};
      let res = null; for(let i = 0; i < 900 && !res; i++) res = stepProj(p, true);
      if(res !== 'boom') continue;
      let d = 1e9, own = 1e9;
      for(const o of cats){ if(!o.alive) continue; const dd = Math.hypot(o.x - p.x, o.y - 9 - p.y); if(o.team !== c.team) d = Math.min(d, dd); else own = Math.min(own, dd); }
      if(own < 55) d += 200;                 // pas sur ses propres chats
      if(d < bd){ bd = d; best = {ang, pow}; }
    }
    if(!best) best = {ang: c.team === 0 ? -1 : -Math.PI + 1, pow: .6};
    // un adversaire tout près : coup de patte vers lui (de quoi le pousser à l'eau) ; sinon, parfois, le sac de croquettes
    const near = cats.find(o => o.alive && o.team !== c.team && Math.hypot(o.x - c.x, o.y - c.y) < 34);
    if(near){ cpuPlan = {ang: Math.atan2(near.y - c.y - 14, near.x - c.x), pow: 1, at: 1.1, w: 4}; return; }
    const w = ammo[team][2] > 0 && Math.abs(wind) < .4 && bd < 30 && rnd() < .35 ? 2 : 0;
    cpuPlan = {ang: best.ang + (rnd() - .5) * .09, pow: Math.max(.2, Math.min(1, best.pow + (rnd() - .5) * .08)), at: 1.3, w};
  }

  function update(dt){
    time += dt;
    booms.forEach(b => b.t += dt); booms = booms.filter(b => b.t < .45);
    texts.forEach(x => x.t += dt); texts = texts.filter(x => x.t < 1.2);
    parts.forEach(q => { q.t += dt; q.vy += q.g * dt; q.x += q.vx * dt; q.y += q.vy * dt; q.rot += dt * 8; }); parts = parts.filter(q => q.t < q.life && q.y < WATER + 8);
    slashes.forEach(q => q.t += dt); slashes = slashes.filter(q => q.t < .32); ghosts.forEach(q => q.t += dt); ghosts = ghosts.filter(q => q.t < 1.8);
    shake *= Math.exp(-dt * 8); menuK = Math.max(0, Math.min(1, menuK + (menuOpen ? 1 : -1) * dt * 6));
    trailT += dt; if(trailT > .03){ trailT = 0; projs.forEach(p => { if(p.run) puff(p.x - p.dir * 6, p.y, 1, {spread: 1.5, v: 30, g: -20, r: 2.4, c: 'rgba(255,255,255,1)', k: 'smoke', life: .3}); else puff(p.x, p.y, 1, {v: 10, g: -15, r: p.w === KIBBLE ? 1.4 : 2.6, c: 'rgba(255,255,255,1)', k: 'smoke', life: .4}); }); }
    if(!cats || state === 'wait') return;
    acc = Math.min(.1, acc + dt);
    while(acc >= STEP){
      acc -= STEP;
      const moving = stepCats();
      if(state === 'aim'){
        const c = cats[active];
        if(!c.alive){ if(localTurn() && mode === 'o') net.send({t: 'skip'}); if(localTurn() || mode !== 'o') nextTurn(); continue; }
        if(localTurn()){
          const dir = (keys.right || held === 'right' ? 1 : 0) - (keys.left || held === 'left' ? 1 : 0);
          if(dir) walk(c, dir, STEP);
          if(keys.up) aim -= 1.4 * STEP * (Math.cos(aim) < 0 ? -1 : 1); if(keys.down) aim += 1.4 * STEP * (Math.cos(aim) < 0 ? -1 : 1);
          if(keys.fire) charge = Math.min(1, charge + STEP * .9);
        }
      } else if(state === 'fly'){
        for(const p of projs.slice()){
          const res = stepProj(p, false); if(!res) continue;
          projs.splice(projs.indexOf(p), 1);
          if(res === 'boom') explode(p.x, p.y, WEAPONS[p.w === KIBBLE ? 2 : p.w]);
          else if(res === 'split'){
            // le sac s'ouvre : cinq croquettes partent en éventail
            let q = 0; while(q < 14 && solid(p.x, p.y)){ p.x -= p.vx * STEP; p.y -= p.vy * STEP; q++; }
            SFX.play('bounce'); puff(p.x, p.y, 10, {v: 110, g: 200, r: 2.6, c: ['#c98a3c', '#f4e3b5'], k: 'sq', life: .5}); for(let i = 0; i < 5; i++) projs.push({x: p.x, y: p.y - 2, vx: p.vx * .5 + (i - 2) * 38, vy: Math.min(p.vy, 0) * .4 - 70 - (i % 2) * 30, w: KIBBLE, fuse: 9, t: 0});
          }
          else { if(p.y > WATER) splash(p.x); SFX.play('point'); }
        }
        if(!projs.length) state = 'settle';
      } else if(state === 'settle' && !moving && !booms.length){
        if(waitSync) continue;               // en ligne : on attend l'état exact envoyé par le tireur
        if(mode === 'o' && team === me) net.send({t: 'sync', cats: cats.map(c => [Math.round(c.x * 10) / 10, Math.round(c.y * 10) / 10, c.hp, c.alive ? 1 : 0]), craters});
        settled();
      }
    }
    if(state === 'aim'){
      timer -= dt;
      if(mode === 'c' && (team === 1 || window.__autoplay)){
        if(!cpuPlan) cpuThink(); cpuPlan.at -= dt; aim = cpuPlan.ang;
        weapon = cpuPlan.w || 0; if(cpuPlan.at <= 0) fire(cpuPlan.ang, cpuPlan.pow);
      } else if(localTurn()){
        if(mode === 'o' && time - lastSent > .12){ lastSent = time; const c = cats[active]; net.send({t: 'cat', x: Math.round(c.x * 10) / 10, y: Math.round(c.y * 10) / 10, f: c.face}); }
        if(timer <= 0){ if(mode === 'o') net.send({t: 'skip'}); nextTurn(); }
      }
    }
  }

  /* ---------- Dessin ---------- */
  // Tout le monde (île, chats, tirs) est dessiné dans un repère réduit : l'île entière tient dans la largeur de l'écran
  function cat(c, isActive){
    const t = TEAMS[c.team], since = time - (c.land ?? -9), hurt = time - (c.hurt ?? -9) < .9, won = winner === c.team;
    let sx = 1, sy = 1 + Math.sin(time * 3 + c.n * 2) * .025, ox = 0, oy = 0;
    if(since < .25){ const k = 1 - since / .25; sy -= .28 * k; sx += .22 * k; }                       // il s'écrase un peu en retombant
    const pull = isActive && state === 'aim' ? (drag ? drag.pow : keys.fire ? charge : 0) : 0;
    if(pull > .05){ sy -= .2 * pull; sx += .12 * pull; if(pull > .75) ox = Math.sin(time * 70) * 1.2; }   // il se ramasse avant de tirer
    if(won) oy = -Math.abs(Math.sin(time * 7 + c.n * 1.3)) * 16;                                         // danse de la victoire
    ctx.save(); ctx.translate(c.x + ox, c.y + oy);
    if(!c.ground && c.rot){ ctx.translate(0, -14); ctx.rotate(c.rot); ctx.translate(0, 14); }             // salto, ou vol plané après une explosion
    ctx.scale(c.face * 1.3 * sx, 1.3 * sy);
    ctx.strokeStyle = t.d; ctx.lineWidth = 3.5; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(-8, -6); ctx.quadraticCurveTo(-18, -8, -15, -20 + Math.sin(time * (won ? 14 : 5) + c.n) * (won ? 4 : 2)); ctx.stroke();   // queue
    const vol = (x, y, r) => { const g = ctx.createRadialGradient(x - r * .35, y - r * .45, r * .1, x, y, r * 1.15); g.addColorStop(0, t.l); g.addColorStop(.55, t.c); g.addColorStop(1, t.d); return g; };
    ctx.lineWidth = 1.3; ctx.strokeStyle = t.o;
    ctx.fillStyle = vol(0, -8, 10); ctx.beginPath(); ctx.ellipse(0, -8, 10, 8, 0, 0, 7); ctx.fill(); ctx.stroke();                                 // corps
    ctx.fillStyle = t.d; ctx.fillRect(-7, -2, 4, 3); ctx.fillRect(3, -2, 4, 3);                                            // pattes
    ctx.fillStyle = t.c; ctx.beginPath(); ctx.moveTo(-1, -22); ctx.lineTo(1, -29); ctx.lineTo(5, -24); ctx.fill(); ctx.stroke(); ctx.beginPath(); ctx.moveTo(6, -24); ctx.lineTo(11, -29); ctx.lineTo(11, -21); ctx.fill(); ctx.stroke();
    ctx.fillStyle = vol(5, -18, 7.5); ctx.beginPath(); ctx.arc(5, -18, 7.5, 0, 7); ctx.fill(); ctx.stroke(); ctx.fillStyle = t.c;                                          // tête
    ctx.beginPath(); ctx.moveTo(-1, -22); ctx.lineTo(1, -29); ctx.lineTo(5, -24); ctx.fill(); ctx.beginPath(); ctx.moveTo(6, -24); ctx.lineTo(11, -29); ctx.lineTo(11, -21); ctx.fill();   // oreilles
    // visage : croix dans les yeux quand il vient d'être touché, yeux ronds quand un tir approche, clin d'œil de temps en temps, yeux rieurs à la victoire
    const scared = !hurt && projs.some(p => p.own !== c && Math.hypot(p.x - c.x, p.y - c.y) < 90), blink = (time * .9 + c.n * .37 + c.team * .5) % 3 < .12;
    ctx.strokeStyle = '#1a1a1a'; ctx.lineWidth = 1.3;
    if(hurt){ for(const ex of [3, 8.5]){ ctx.beginPath(); ctx.moveTo(ex - 1.8, -20.8); ctx.lineTo(ex + 1.8, -17.2); ctx.moveTo(ex + 1.8, -20.8); ctx.lineTo(ex - 1.8, -17.2); ctx.stroke(); } ctx.fillStyle = '#7a1f2b'; ctx.beginPath(); ctx.arc(6.5, -13.6, 1.9, 0, 7); ctx.fill(); }
    else if(won){ for(const ex of [3, 8.5]){ ctx.beginPath(); ctx.arc(ex, -18.2, 2, Math.PI, 0); ctx.stroke(); } }
    else if(blink && !scared){ for(const ex of [3, 8.5]){ ctx.beginPath(); ctx.moveTo(ex - 2, -19); ctx.lineTo(ex + 2, -19); ctx.stroke(); } }
    else {
      const r = scared ? 3 : 2.2; ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.arc(3, -19, r, 0, 7); ctx.arc(8.5, -19, r, 0, 7); ctx.fill();
      ctx.fillStyle = '#1a1a1a'; ctx.beginPath(); ctx.arc(3.6, -19, scared ? .8 : 1.1, 0, 7); ctx.arc(9.1, -19, scared ? .8 : 1.1, 0, 7); ctx.fill();
    }
    if(!hurt){ ctx.fillStyle = '#ff8fa3'; ctx.beginPath(); ctx.arc(6.5, -15.5, 1.1, 0, 7); ctx.fill(); }
    if(c.hp < 35 && !won){ ctx.save(); ctx.translate(3, -25); ctx.rotate(-.35); ctx.fillStyle = '#f7efd8'; ctx.fillRect(-4.5, -1.4, 9, 2.8); ctx.fillStyle = '#d9c9a0'; ctx.fillRect(-1.2, -1.4, 2.4, 2.8); ctx.restore(); }   // pansement
    ctx.restore();
    // points de vie, et flèche au-dessus du chat qui joue
    const x = c.x, y = c.y + oy;
    ctx.fillStyle = 'rgba(0,0,0,.5)'; ctx.fillRect(x - 17, y - 52, 34, 8); ctx.fillStyle = c.hp > 50 ? '#5fd35f' : c.hp > 25 ? '#ffc93f' : '#ff5a4a'; ctx.fillRect(x - 15.5, y - 50.5, 31 * c.hp / 100, 5);
    if(isActive && state === 'aim' && localTurn() && !drag && fuel > 0 && c.ground){
      // chevrons de déplacement de chaque côté du chat : on les touche (ou on les maintient) pour marcher
      const sl = Math.sin(time * 7) * 3; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
      for(const d of [-1, 1]){ const on = held === (d < 0 ? 'left' : 'right'), cx = x + d * (33 + sl), cy = y - 13; ctx.globalAlpha = on ? 1 : fuel >= WALK ? .95 : .6;
        ctx.fillStyle = on ? '#ffd23f' : 'rgba(20,30,50,.55)'; ctx.beginPath(); ctx.arc(cx, cy, 13, 0, 7); ctx.fill();
        ctx.strokeStyle = on ? '#23324a' : '#fff'; ctx.lineWidth = 3.5; ctx.beginPath(); ctx.moveTo(cx - d * 3, cy - 6); ctx.lineTo(cx + d * 4, cy); ctx.lineTo(cx - d * 3, cy + 6); ctx.stroke(); }
      ctx.globalAlpha = 1;
    }
    if(isActive && state === 'aim'){ const b = Math.sin(time * 6) * 4; ctx.fillStyle = '#fff'; ctx.strokeStyle = t.d; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(x - 9, y - 72 + b); ctx.lineTo(x + 9, y - 72 + b); ctx.lineTo(x, y - 59 + b); ctx.closePath(); ctx.fill(); ctx.stroke(); }
  }
  // Dessin d'une arme (0 poisson, 1 pelote, 2 sac de croquettes, 3 souris mécanique, 4 patte), centré, dans un carré de 24
  function icon(i, x, y, s, spin = 0){
    ctx.save(); ctx.translate(x, y); ctx.scale(s / 24, s / 24); ctx.lineCap = 'round';
    if(i === 0){
      ctx.rotate(-.3); ctx.fillStyle = '#4f97d1'; ctx.beginPath(); ctx.moveTo(-7, 0); ctx.lineTo(-13, -6); ctx.lineTo(-13, 6); ctx.fill();
      ctx.fillStyle = '#6fb4e8'; ctx.beginPath(); ctx.ellipse(1, 0, 10, 5.6, 0, 0, 7); ctx.fill(); ctx.fillStyle = '#cfe8fa'; ctx.beginPath(); ctx.ellipse(2, 2.2, 7, 2.4, 0, 0, 7); ctx.fill();
      ctx.fillStyle = '#4f97d1'; ctx.beginPath(); ctx.moveTo(-1, -5); ctx.lineTo(3, -9); ctx.lineTo(5, -5); ctx.fill();
      ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.arc(6.5, -1.4, 2, 0, 7); ctx.fill(); ctx.fillStyle = '#1a1a1a'; ctx.beginPath(); ctx.arc(7, -1.4, .9, 0, 7); ctx.fill();
    } else if(i === 1){
      ctx.strokeStyle = '#ffb3d5'; ctx.lineWidth = 1.6; ctx.beginPath(); ctx.moveTo(7, 7); ctx.quadraticCurveTo(13, 12, 9, 13); ctx.stroke();
      ctx.rotate(spin); ctx.fillStyle = '#e8559a'; ctx.beginPath(); ctx.arc(0, 0, 10, 0, 7); ctx.fill();
      ctx.lineWidth = 1.4; for(let k = 0; k < 3; k++){ ctx.beginPath(); ctx.ellipse(0, 0, 9.4, 3.8, k * 1.05, 0, 7); ctx.stroke(); }
      ctx.fillStyle = 'rgba(255,255,255,.35)'; ctx.beginPath(); ctx.arc(-3.5, -4, 2.6, 0, 7); ctx.fill();
    } else if(i === 2){
      ctx.rotate(spin); ctx.fillStyle = '#8a5a1e'; ctx.fillRect(-6, -12, 12, 4);
      ctx.fillStyle = '#c98a3c'; ctx.beginPath(); ctx.roundRect(-8.5, -9, 17, 20, 3); ctx.fill();
      ctx.fillStyle = '#f4e3b5'; ctx.fillRect(-8.5, -3, 17, 8); ctx.fillStyle = '#a8632a'; ctx.beginPath(); ctx.arc(0, 2, 1.9, 0, 7); ctx.arc(-3, -.6, 1.1, 0, 7); ctx.arc(0, -1.6, 1.1, 0, 7); ctx.arc(3, -.6, 1.1, 0, 7); ctx.fill();
    } else if(i === 3){
      ctx.strokeStyle = '#e59ab0'; ctx.lineWidth = 1.5; ctx.beginPath(); ctx.moveTo(-8, 3); ctx.quadraticCurveTo(-14, 5, -13, -2); ctx.stroke();
      ctx.fillStyle = '#aab3c2'; ctx.beginPath(); ctx.ellipse(0, 3, 10, 6, 0, 0, 7); ctx.fill(); ctx.fillStyle = '#c8d0dc'; ctx.beginPath(); ctx.ellipse(1, 1.5, 6, 2.6, 0, 0, 7); ctx.fill();
      ctx.fillStyle = '#e59ab0'; ctx.beginPath(); ctx.arc(4, -3, 3.4, 0, 7); ctx.fill(); ctx.fillStyle = '#1a1a1a'; ctx.beginPath(); ctx.arc(7, 2.5, 1.1, 0, 7); ctx.fill(); ctx.fillStyle = '#ff8fa3'; ctx.beginPath(); ctx.arc(10, 4, 1, 0, 7); ctx.fill();
      ctx.strokeStyle = '#f2c230'; ctx.lineWidth = 1.8; const kx = Math.cos(spin * 2 + time * 6) * 3.4; ctx.beginPath(); ctx.moveTo(-3, -3); ctx.lineTo(-3, -9); ctx.moveTo(-3 - kx, -9); ctx.lineTo(-3 + kx, -9); ctx.stroke();
    } else {
      ctx.fillStyle = '#ffe4c4'; ctx.beginPath(); ctx.ellipse(0, 4, 7.5, 6.5, 0, 0, 7); ctx.fill();
      for(const [tx, ty] of [[-8.5, -3], [-3.2, -8], [3.2, -8], [8.5, -3]]){ ctx.beginPath(); ctx.arc(tx, ty, 3.2, 0, 7); ctx.fill(); }
      ctx.fillStyle = '#ff8fa3'; ctx.beginPath(); ctx.ellipse(0, 4.6, 4.4, 3.6, 0, 0, 7); ctx.fill(); for(const [tx, ty] of [[-8.5, -3], [-3.2, -8], [3.2, -8], [8.5, -3]]){ ctx.beginPath(); ctx.arc(tx, ty, 1.6, 0, 7); ctx.fill(); }
    }
    ctx.restore();
  }
  function drawProj(p){
    if(p.w === KIBBLE){ ctx.fillStyle = '#a8632a'; ctx.beginPath(); ctx.arc(p.x, p.y, 4.4, 0, 7); ctx.fill(); ctx.fillStyle = '#d9954f'; ctx.beginPath(); ctx.arc(p.x - 1.2, p.y - 1.2, 1.8, 0, 7); ctx.fill(); return; }
    ctx.save(); ctx.translate(p.x, p.y);
    if(p.w === 0){ ctx.rotate(Math.atan2(p.vy, p.vx) + .3); icon(0, 0, 0, 34); }
    else if(p.w === 3){ const d = p.run ? p.dir : (p.vx < 0 ? -1 : 1); ctx.scale(d, 1); if(p.run) ctx.translate(0, -9 + Math.abs(Math.sin(p.t * 22)) * -2); else ctx.rotate(Math.atan2(p.vy, Math.abs(p.vx)) * .5); icon(3, 0, 0, 32, p.t * 5); }
    else icon(p.w, 0, 0, 30, p.t * (p.w === 1 ? 8 : 5));
    ctx.restore();
    if(p.w === 1 || p.run){ ctx.font = '22px VT323, monospace'; ctx.textAlign = 'center'; ctx.lineWidth = 3; ctx.strokeStyle = 'rgba(0,0,0,.6)'; const n = Math.ceil(p.fuse); ctx.strokeText(n, p.x, p.y - 22); ctx.fillStyle = n <= 1 ? '#ff5a4a' : '#fff'; ctx.fillText(n, p.x, p.y - 22); }
  }
  // boutons en toutes lettres sur toute la largeur (le vent et le temps sont maintenant en haut de l'écran)
  const BTN = [{id: 'left', x: 6, w: 104, t: '◀ ' + T('Gauche')}, {id: 'right', x: 114, w: 104, t: T('Droite') + ' ▶'}, {id: 'jump', x: 222, w: 132, t: T('Sauter')}];
  const ROWH = 50, PANH = 40 + WEAPONS.length * ROWH + 6;
  // Panneau des armes : il monte du bandeau, une ligne par arme (dessin, nom, effet, munitions)
  function drawMenu(){
    if(menuK <= 0) return; const e = 1 - (1 - menuK) ** 3, y0 = HH - PANH * e;
    ctx.save(); ctx.beginPath(); ctx.rect(0, 0, W, HH); ctx.clip();
    ctx.fillStyle = `rgba(5,10,25,${.5 * e})`; ctx.fillRect(0, 0, W, HH);
    ctx.fillStyle = '#17253d'; ctx.beginPath(); ctx.roundRect(5, y0, W - 10, PANH + 30, 16); ctx.fill(); ctx.strokeStyle = '#5c7fb5'; ctx.lineWidth = 2; ctx.stroke();
    ctx.textBaseline = 'middle'; ctx.textAlign = 'center'; ctx.font = '24px VT323, monospace'; ctx.fillStyle = '#ffd23f'; ctx.fillText(T('Choisir une arme'), W / 2, y0 + 21);
    WEAPONS.forEach((w, i) => {
      const ry = y0 + 40 + i * ROWH, n = ammo[team][i], on = i === weapon, h = ROWH - 6;
      ctx.globalAlpha = n > 0 ? 1 : .38;
      ctx.fillStyle = on ? '#36558a' : '#22344f'; ctx.beginPath(); ctx.roundRect(11, ry, W - 22, h, 11); ctx.fill(); if(on){ ctx.strokeStyle = '#ffd23f'; ctx.lineWidth = 2.5; ctx.stroke(); }
      ctx.fillStyle = on ? '#1c3157' : '#162338'; ctx.beginPath(); ctx.arc(37, ry + h / 2, 18, 0, 7); ctx.fill();
      icon(i, 37, ry + h / 2 + (on ? Math.sin(time * 6) * 1.5 : 0), 27, on ? Math.sin(time * 3) * .25 : 0);
      ctx.textAlign = 'left'; ctx.font = '22px VT323, monospace'; ctx.fillStyle = on ? '#ffd23f' : '#fff'; ctx.fillText(T(w.n), 64, ry + 14, W - 64 - 62);
      ctx.font = '16px VT323, monospace'; ctx.fillStyle = '#b9cdea'; ctx.fillText(T(w.d), 64, ry + 31, W - 64 - 62);
      ctx.textAlign = 'right'; ctx.font = '22px VT323, monospace'; ctx.fillStyle = n === Infinity ? '#8fd3a0' : '#ffb86b'; ctx.fillText(n === Infinity ? '∞' : '×' + n, W - 22, ry + h / 2);
    });
    ctx.globalAlpha = 1; ctx.textBaseline = 'alphabetic'; ctx.restore();
  }
  function draw(){
    // décor du monde (peint une fois par partie), puis nuages ou étoiles qui bougent
    if(bg.ready) ctx.drawImage(bg, 0, 0, W, HH); else { ctx.fillStyle = '#7cc4f5'; ctx.fillRect(0, 0, W, HH); }
    if(theme.cloud) for(let i = 0; i < 4; i++){
      const x = ((i * 190 + time * (5 + i)) % (W + 200) + W + 200) % (W + 200) - 100, y = 34 + (i * 53) % 130, k = .8 + (i % 3) * .2;
      ctx.fillStyle = `rgba(${theme.cloudD},.75)`; ctx.beginPath(); ctx.arc(x, y + 3, 16 * k, 0, 7); ctx.arc(x + 18 * k, y + 7, 12 * k, 0, 7); ctx.arc(x - 17 * k, y + 8, 11 * k, 0, 7); ctx.fill();
      ctx.fillStyle = `rgba(${theme.cloud},.95)`; ctx.beginPath(); ctx.arc(x, y, 16 * k, 0, 7); ctx.arc(x + 18 * k, y + 4, 12 * k, 0, 7); ctx.arc(x - 17 * k, y + 5, 11 * k, 0, 7); ctx.fill();
    }
    else for(let i = 0; i < 9; i++){ const a = .5 + Math.sin(time * 3 + i * 2.1) * .5; ctx.fillStyle = `rgba(255,255,255,${a})`; ctx.fillRect((i * 83 + 20) % W, (i * 47 + 12) % 200, 2, 2); }
    ctx.save(); ctx.beginPath(); ctx.rect(0, 0, W, HH); ctx.clip();
    if(shake > .3) ctx.translate((Math.random() - .5) * shake, (Math.random() - .5) * shake);
    ctx.translate(0, HH - WH * Z); ctx.scale(Z, Z);
    if(cats){
      props = props.filter(q => solid(q.x, q.y + 2)); props.forEach(drawProp);
      ctx.drawImage(land, 0, 0);
      cats.forEach((c, i) => { if(c.alive) cat(c, i === active); else if(c.y < WATER){ ctx.fillStyle = '#9aa3b5'; ctx.beginPath(); ctx.roundRect(c.x - 8, c.y - 18, 16, 18, [6, 6, 0, 0]); ctx.fill(); ctx.fillStyle = '#6f7a8f'; ctx.fillRect(c.x - 1, c.y - 14, 2, 8); ctx.fillRect(c.x - 4, c.y - 11, 8, 2); } });
      // visée : lance-pierre tiré, ou angle au clavier
      const c = cats[active];
      if(state === 'aim' && c && c.alive){
        let ang = aim, pow = keys.fire ? charge : .5, show = !coarse() || (mode === 'c' && team === 1);
        if(drag && drag.pow > .05){ ang = drag.ang; pow = drag.pow; show = true; }
        if(show && weapon === 4){   // coup de patte : une courte flèche devant le chat
          ctx.strokeStyle = 'rgba(255,255,255,.9)'; ctx.lineWidth = 4; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(c.x + Math.cos(ang) * 12, c.y - 10 + Math.sin(ang) * 12); ctx.lineTo(c.x + Math.cos(ang) * (26 + pow * 16), c.y - 10 + Math.sin(ang) * (26 + pow * 16)); ctx.stroke();
        } else if(show){
          const sp = 150 + 390 * pow, gr = WEAPONS[weapon].g; let x = c.x + Math.cos(ang) * 14, y = c.y - 12 + Math.sin(ang) * 14, vx = Math.cos(ang) * sp, vy = Math.sin(ang) * sp;
          for(let i = 0; i < 26; i++){ for(let k = 0; k < 4; k++){ if(weapon === 0) vx += wind * 70 * STEP; vy += gr * STEP; x += vx * STEP; y += vy * STEP; } if(solid(x, y)) break; ctx.fillStyle = `rgba(255,255,255,${.95 - i * .025})`; ctx.beginPath(); ctx.arc(x, y, (3.6 - i * .07) * (1 + Math.sin(time * 8 - i * .7) * .18), 0, 7); ctx.fill(); }
        }
        if(show && drag){
          // l'élastique : deux brins tendus vers le doigt, jaune puis rouge quand la force monte
          const ex = c.x - Math.cos(ang) * pow * 80, ey = c.y - 12 - Math.sin(ang) * pow * 80;
          ctx.strokeStyle = pow > .85 ? '#ff5a4a' : pow > .5 ? '#ffb03a' : '#ffe9a8'; ctx.lineWidth = 3; ctx.lineCap = 'round';
          for(const o of [-7, 7]){ ctx.beginPath(); ctx.moveTo(c.x + o, c.y - 16); ctx.lineTo(ex, ey); ctx.stroke(); }
          icon(weapon, ex, ey, 26);
        }
      }
      projs.forEach(drawProj);
      parts.forEach(q => {
        const k = q.t / q.life;
        if(q.k === 'smoke'){ ctx.globalAlpha = (1 - k) * .5; ctx.fillStyle = q.c; ctx.beginPath(); ctx.arc(q.x, q.y, q.r * (1 + k * 1.7), 0, 7); ctx.fill(); }
        else if(q.k === 'sq'){ ctx.globalAlpha = Math.min(1, (1 - k) * 2.5); ctx.fillStyle = q.c; ctx.save(); ctx.translate(q.x, q.y); ctx.rotate(q.rot); ctx.fillRect(-q.r, -q.r, q.r * 2, q.r * 2); ctx.restore(); }
        else { ctx.globalAlpha = 1 - k * .5; ctx.fillStyle = q.c; ctx.beginPath(); ctx.arc(q.x, q.y, q.r * (1 - k * .7), 0, 7); ctx.fill(); }
      }); ctx.globalAlpha = 1;
      booms.forEach(b => {
        const k = b.t / .45;
        if(b.w){ ctx.globalAlpha = 1 - k; ctx.strokeStyle = '#eaf6ff'; ctx.lineWidth = 3; ctx.beginPath(); ctx.ellipse(b.x, b.y, b.r * (.6 + k * 2), b.r * (.2 + k * .5), 0, 0, 7); ctx.stroke(); return; }   // rond dans l'eau
        ctx.globalAlpha = 1 - k; ctx.fillStyle = '#ffd23f'; ctx.beginPath(); ctx.arc(b.x, b.y, b.r * (.5 + k * .8), 0, 7); ctx.fill(); ctx.fillStyle = '#ff7a2c'; ctx.beginPath(); ctx.arc(b.x, b.y, b.r * (.3 + k * .5), 0, 7); ctx.fill();
        if(k < .3){ ctx.globalAlpha = 1 - k / .3; ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.arc(b.x, b.y, b.r * (.7 - k), 0, 7); ctx.fill(); }
        ctx.globalAlpha = (1 - k) * .9; ctx.strokeStyle = '#fff'; ctx.lineWidth = 5 * (1 - k); ctx.beginPath(); ctx.arc(b.x, b.y, b.r * (.7 + k * 1.5), 0, 7); ctx.stroke();
      }); ctx.globalAlpha = 1;
      slashes.forEach(q => { const k = q.t / .32; ctx.save(); ctx.translate(q.x, q.y); ctx.rotate(q.ang); ctx.strokeStyle = '#fff'; ctx.lineCap = 'round'; ctx.lineWidth = 4.5 * (1 - k); for(const j of [-1, 0, 1]){ ctx.beginPath(); ctx.moveTo(-12, j * 9 - 8); ctx.quadraticCurveTo(10, j * 9 - 2, -6 + 30 * Math.min(1, k * 2.4), j * 9 + 10); ctx.stroke(); } ctx.restore(); });
      ghosts.forEach(q => {   // petit fantôme qui s'envole
        const k = q.t / 1.8, x = q.x + Math.sin(q.t * 5) * 6, y = q.y - q.t * 46; ctx.globalAlpha = Math.min(1, (1 - k) * 2) * .9;
        ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.arc(x, y, 10, Math.PI, 0); ctx.lineTo(x + 10, y + 13); ctx.lineTo(x + 5, y + 9); ctx.lineTo(x, y + 13); ctx.lineTo(x - 5, y + 9); ctx.lineTo(x - 10, y + 13); ctx.closePath(); ctx.fill();
        ctx.beginPath(); ctx.moveTo(x - 9, y - 6); ctx.lineTo(x - 7, y - 15); ctx.lineTo(x - 2, y - 9); ctx.fill(); ctx.beginPath(); ctx.moveTo(x + 9, y - 6); ctx.lineTo(x + 7, y - 15); ctx.lineTo(x + 2, y - 9); ctx.fill();
        ctx.fillStyle = '#44506a'; ctx.beginPath(); ctx.arc(x - 3.5, y, 1.6, 0, 7); ctx.arc(x + 3.5, y, 1.6, 0, 7); ctx.fill();
        ctx.strokeStyle = '#ffd23f'; ctx.lineWidth = 2; ctx.beginPath(); ctx.ellipse(x, y - 19, 8, 2.6, 0, 0, 7); ctx.stroke();
      }); ctx.globalAlpha = 1;
      ctx.textAlign = 'center'; texts.forEach(q => { const x = {...q, x: Math.max(70, Math.min(WW - 70, q.x))}; ctx.globalAlpha = Math.max(0, 1 - x.t / 1.2); ctx.font = Math.round(30 * (1 + Math.max(0, .16 - x.t) * 3.5)) + 'px VT323, monospace'; ctx.lineWidth = 4; ctx.strokeStyle = 'rgba(0,0,0,.6)'; ctx.strokeText(x.text, x.x, x.y - x.t * 30); ctx.fillStyle = x.text[0] === '-' ? '#ffd9d2' : '#fff'; ctx.fillText(x.text, x.x, x.y - x.t * 30); }); ctx.globalAlpha = 1;
    }
    // eau, par-dessus le bas de l'île
    {
      const wv = x => WATER + Math.sin(x * .04 + time * 2.4) * 4, wg = ctx.createLinearGradient(0, WATER - 4, 0, WH); wg.addColorStop(0, theme.water[0]); wg.addColorStop(1, theme.water[1]);
      if(theme.lava){ const lg = ctx.createLinearGradient(0, WATER - 46, 0, WATER); lg.addColorStop(0, 'rgba(255,120,20,0)'); lg.addColorStop(1, 'rgba(255,140,30,.38)'); ctx.fillStyle = lg; ctx.fillRect(0, WATER - 46, WW, 50); }
      ctx.fillStyle = wg; ctx.beginPath(); ctx.moveTo(0, WH); for(let x = 0; x <= WW; x += 14) ctx.lineTo(x, wv(x)); ctx.lineTo(WW, WH); ctx.fill();
      ctx.strokeStyle = theme.foam; ctx.lineWidth = 2.5; ctx.beginPath(); for(let x = 0; x <= WW; x += 14) ctx.lineTo(x, wv(x)); ctx.stroke();
      ctx.lineWidth = 1.5; ctx.globalAlpha = .35; for(const o of [9, 17]){ ctx.beginPath(); for(let x = 0; x <= WW; x += 14) ctx.lineTo(x, WATER + o + Math.sin(x * .05 - time * 1.7 + o) * 2.5); ctx.stroke(); } ctx.globalAlpha = 1;
      if(theme.lava) for(let i = 0; i < 7; i++){ const k = (time * .5 + i * .37) % 1, x = (i * 97 + 40) % WW; ctx.fillStyle = `rgba(255,230,120,${1 - k})`; ctx.beginPath(); ctx.arc(x, WATER + 14 - k * 10, 2 + k * 4, 0, 7); ctx.fill(); }
    }
    ctx.restore();
    if(cats && winner == null) drawMenu();
    // bandeau de commandes : déplacement et infos en haut, l'arme choisie en bas (on la touche pour ouvrir le panneau)
    ctx.fillStyle = '#23324a'; ctx.fillRect(0, HH, W, HUD);
    if(cats && winner == null){
      const mine = state === 'aim' && localTurn();
      ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      for(const b of BTN){
        ctx.globalAlpha = mine ? 1 : .35; ctx.fillStyle = held === b.id ? '#5c7fb5' : '#3d5479'; ctx.beginPath(); ctx.roundRect(b.x, HH + 6, b.w, 34, 8); ctx.fill();
        if(mine && fuel >= WALK && jumps === 2){ ctx.globalAlpha = .55 + Math.sin(time * 6) * .45; ctx.strokeStyle = '#ffd23f'; ctx.lineWidth = 2.5; ctx.stroke(); ctx.globalAlpha = 1; }   // pas encore bougé : les boutons clignotent
        ctx.fillStyle = '#fff'; ctx.font = '22px VT323, monospace';
        if(b.id === 'jump'){   // « Sauter » + petit chat qui bondit (flèche en arc) + sauts restants
          const cx = b.x + 20, cy = HH + 23; ctx.strokeStyle = '#ffd23f'; ctx.lineWidth = 2.5; ctx.beginPath(); ctx.arc(cx, cy + 9, 11, Math.PI * 1.05, Math.PI * 1.95); ctx.stroke();
          ctx.fillStyle = '#ffd23f'; ctx.beginPath(); ctx.moveTo(cx + 12, cy + 10); ctx.lineTo(cx + 7, cy + 3); ctx.lineTo(cx + 15, cy + 3); ctx.fill();
          ctx.fillStyle = '#fff'; ctx.textAlign = 'left'; ctx.fillText(b.t + ' ×' + jumps, b.x + 38, HH + 24, b.w - 42); ctx.textAlign = 'center';
        } else ctx.fillText(b.t, b.x + b.w / 2, HH + 24, b.w - 8);
      }
      const n = ammo[team][weapon];
      ctx.globalAlpha = mine ? 1 : .45; ctx.fillStyle = menuOpen ? '#36558a' : '#2f4670'; ctx.beginPath(); ctx.roundRect(6, HH + 54, W - 12, 44, 11); ctx.fill(); ctx.strokeStyle = '#ffd23f'; ctx.lineWidth = 2; ctx.stroke();
      ctx.fillStyle = '#162338'; ctx.beginPath(); ctx.arc(32, HH + 76, 18, 0, 7); ctx.fill(); icon(weapon, 32, HH + 76, 27, Math.sin(time * 3) * .2);
      ctx.textAlign = 'left'; ctx.font = '24px VT323, monospace'; ctx.fillStyle = '#ffd23f'; ctx.fillText(T(WEAPONS[weapon].n), 58, HH + 77, W - 58 - 96);
      ctx.textAlign = 'right'; ctx.font = '22px VT323, monospace'; ctx.fillStyle = n === Infinity ? '#8fd3a0' : '#ffb86b'; ctx.fillText(n === Infinity ? '∞' : '×' + n, W - 52, HH + 77);
      ctx.fillStyle = '#cfe2ff'; ctx.beginPath(); const ax = W - 28, ay = HH + 76, up = menuOpen ? -1 : 1; ctx.moveTo(ax - 8, ay + 4 * up); ctx.lineTo(ax + 8, ay + 4 * up); ctx.lineTo(ax, ay - 5 * up); ctx.fill();
      ctx.globalAlpha = 1;
      // jauge de marche sous les boutons de déplacement
      ctx.fillStyle = '#1b2638'; ctx.fillRect(6, HH + 44, 212, 5); ctx.fillStyle = '#7fe9ff'; ctx.fillRect(6, HH + 44, 212 * Math.max(0, fuel) / WALK, 5);
      // en haut de l'écran, bien visibles : à qui le tour et temps restant (à gauche), vent (à droite)
      const pill = (x, w) => { ctx.fillStyle = 'rgba(16,24,40,.72)'; ctx.beginPath(); ctx.roundRect(x, 6, w, 30, 15); ctx.fill(); };
      pill(6, 170);
      ctx.fillStyle = TEAMS[team].c; ctx.beginPath(); ctx.arc(24, 21, 7, 0, 7); ctx.fill();
      ctx.textAlign = 'left'; ctx.font = '20px VT323, monospace'; ctx.fillStyle = '#fff'; ctx.fillText(teamName(team), 36, 22, 82);
      if(state === 'aim'){
        const sec = Math.max(0, Math.ceil(timer)), hot = timer < 6;
        ctx.globalAlpha = hot ? .55 + Math.sin(time * 12) * .45 : 1; ctx.font = '24px VT323, monospace'; ctx.fillStyle = hot ? '#ff6a5a' : '#ffd23f'; ctx.textAlign = 'right'; ctx.fillText('⏱ ' + sec + ' s', 170, 22); ctx.globalAlpha = 1;
      }
      pill(W - 150, 144);
      ctx.textAlign = 'left'; ctx.font = '20px VT323, monospace'; ctx.fillStyle = '#cfe2ff'; ctx.fillText(T('Vent'), W - 140, 22, 46);
      // force du vent : 5 barres, la flèche montre le sens
      const lvl = Math.round(Math.abs(wind) * 5), bx = W - 88;
      for(let i = 0; i < 5; i++){ ctx.fillStyle = i < lvl ? (lvl >= 4 ? '#ff8a5a' : '#7fe9ff') : 'rgba(255,255,255,.18)'; ctx.fillRect(bx + i * 9, 26 - (i + 2) * 2.4, 6, (i + 2) * 2.4); }
      ctx.fillStyle = '#fff'; ctx.font = '24px VT323, monospace'; ctx.textAlign = 'center'; ctx.fillText(wind === 0 ? '·' : wind > 0 ? '→' : '←', W - 22, 21);
      ctx.textBaseline = 'alphabetic';
    }
    if(state === 'wait') st.panel([T('Chatapulte'), T('En attente d’un adversaire en ligne')]);
    else if(winner != null) st.panel([T('{0} gagne la partie !', teamName(winner)), coarse() ? T('Touche pour rejouer') : T('Clique pour rejouer')]);
    else if(state === 'aim' && localTurn() && timer > TURN - 2.2 && turnNo <= 2) st.panel([T(theme.n), T('Au tour de : {0}', teamName(team)), coarse() ? T('Tire en arrière puis relâche') : T('Glisse en arrière puis relâche, ou Espace'), coarse() ? T('◀ Gauche / Droite ▶ pour te déplacer, « Sauter » pour sauter') : T('Flèches ← → : se déplacer · Entrée : sauter')], Math.min(1, (timer - (TURN - 2.2)) * 3));
    if(st.paused && winner == null && mode !== 'o') st.panel([T('PAUSE')]);
  }

  /* ---------- Commandes ---------- */
  st.cv.addEventListener('pointerdown', e => {
    e.preventDefault(); try{ st.cv.setPointerCapture(e.pointerId); }catch(_){}
    if(winner != null){ if(mode === 'o'){ if(net.on && me === 0){ const sd = 1 + (Math.random() * 1e6 | 0); net.send({t: 'new', seed: sd}); begin(sd); } } else newGame(); return; }
    if(!cats || state !== 'aim' || !localTurn()) return;
    const p = st.toLocal(e);
    if(menuOpen && p.y < HH){   // panneau ouvert : on choisit une ligne, ou on touche ailleurs pour le fermer
      const i = Math.floor((p.y - (HH - PANH) - 40) / ROWH); if(i >= 0 && i < WEAPONS.length && p.x > 11 && p.x < W - 11) pickWeapon(i);
      menuOpen = false; return;
    }
    if(p.y >= HH){
      if(p.y >= HH + 52){ menuOpen = !menuOpen; SFX.play('click'); return; }
      menuOpen = false;
      const b = BTN.find(q => p.x >= q.x && p.x <= q.x + q.w); if(!b) return;
      if(b.id === 'jump') jump(cats[active]); else held = b.id;
      return;
    }
    // un chevron à côté du chat : marcher tant qu'on appuie (si le doigt glisse, c'est une visée : voir pointermove)
    const c = cats[active], wx = p.x / Z, wy = (p.y - (HH - WH * Z)) / Z, dx = wx - c.x;
    if(c.ground && fuel > 0 && Math.abs(dx) > 16 && Math.abs(dx) < 54 && Math.abs(wy - (c.y - 13)) < 24){ held = dx < 0 ? 'left' : 'right'; step = {x: p.x, y: p.y, id: e.pointerId}; return; }
    drag = {x: p.x, y: p.y, ang: aim, pow: 0, id: e.pointerId};
  });
  st.cv.addEventListener('pointermove', e => {
    if(step && step.id === e.pointerId){ const q = st.toLocal(e); if(Math.hypot(q.x - step.x, q.y - step.y) > 14){ held = null; drag = {x: step.x, y: step.y, ang: aim, pow: 0, id: e.pointerId}; step = null; } }
    if(!drag || drag.id !== e.pointerId) return; const p = st.toLocal(e), dx = drag.x - p.x, dy = drag.y - p.y, len = Math.hypot(dx, dy);
    drag.pow = Math.min(1, len / 120); if(len > 6){ drag.ang = Math.atan2(dy, dx); aim = drag.ang; }
  });
  const release = e => {
    held = null; step = null;
    if(drag && drag.id === e.pointerId){ const d = drag; drag = null; if(d.pow > .12 && e.type === 'pointerup') shoot(d.ang, d.pow); }
  };
  st.cv.addEventListener('pointerup', release); st.cv.addEventListener('pointercancel', release);
  const onKey = e => {
    const d = e.type === 'keydown', k = e.key;
    if(k === 'ArrowLeft'){ keys.left = d; e.preventDefault(); } else if(k === 'ArrowRight'){ keys.right = d; e.preventDefault(); }
    else if(k === 'ArrowUp'){ keys.up = d; e.preventDefault(); } else if(k === 'ArrowDown'){ keys.down = d; e.preventDefault(); }
    else if(k === ' '){ e.preventDefault(); if(d && !e.repeat){ keys.fire = true; charge = 0; } else if(!d && keys.fire){ keys.fire = false; if(cats && state === 'aim' && localTurn()) shoot(aim, Math.max(.15, charge)); } }
    else if(d && k === 'Enter'){ e.preventDefault(); if(cats && state === 'aim' && localTurn()) jump(cats[active]); }
    else if(d && k === 'Tab'){ e.preventDefault(); if(cats && state === 'aim' && localTurn()){ let i = weapon; do i = (i + 1) % WEAPONS.length; while(!(ammo[team][i] > 0)); pickWeapon(i); } }
    else if(d && (k === 'p' || k === 'P') && mode !== 'o') st.setPaused(!st.paused);
  };
  api.listen('keydown', onKey); api.listen('keyup', onKey);
  newGame(); st.start(update, draw);
  return () => { st.stop(); net.close(); };
}
