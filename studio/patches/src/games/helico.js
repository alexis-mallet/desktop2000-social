/* ============================================================
   MISSION TORTUE (ex-Pigeon Express, ex-Hélico ; identifiant « helico » et record « heli-best » gardés)
   Une tortue de mer traverse les fonds marins. Maintenez appuyé (doigt, souris, Espace ou flèche du haut) pour monter,
   relâchez pour descendre. Évitez les parois, les rochers, et ce que l'homme a laissé traîner : sacs plastiques qui
   dérivent et filets de pêche abandonnés. Le couloir se resserre et accélère, et le décor change tous les 250 m
   (récif, forêt d'algues, épave, fosse volcanique, abysses).
   L'aire de jeu occupe toute la fenêtre (et tout l'écran avec « Plein écran »).
   ============================================================ */
import { $, store } from '../core/store.js';
import { T } from '../core/i18n.js';
import { isNative } from '../core/share.js';
import { recordResult } from '../core/stats.js';
import { SFX } from '../core/sfx.js';
import { gameSpeed } from '../core/settings.js';
import { reachLevel } from '../core/levels.js';

const H = 300, SEG = 8, ZONE = 2500, TS = .44;   // hauteur logique, largeur d'une colonne de paroi, longueur d'une zone (250 m), échelle de la tortue (≈ 11 % de la largeur d'un téléphone tenu droit)
// Zones successives : eau (haut, bas), roche (ombre, lumière), croûte du bord, relief lointain, couleurs des coraux, algues, ambiance
const ZONES = [
  {name: 'Récif corallien', bg: ['#6fd8ea', '#0f4fa8'], wall: ['#8a3f5a', '#e58a6a'], edge: '#ffd0a8', far: '#2f9fc8', coral: ['#ff5f8f', '#ffb03a', '#b56cff', '#3fe0c0'], weed: '#2fbf8f', ray: .2, fx: 'plankton'},
  {name: 'Forêt d’algues', bg: ['#8ff0c0', '#0a4a52'], wall: ['#274f3a', '#6fa860'], edge: '#c8f08a', far: '#1f8a78', coral: ['#ffd23f', '#ff7a5a', '#7fe9ff', '#e6ff7a'], weed: '#3fd070', ray: .15, fx: 'plankton', kelp: 1},
  {name: 'Épave engloutie', bg: ['#4f8fb0', '#0d2238'], wall: ['#3a2a22', '#8a6a4a'], edge: '#d9b98a', far: '#24506a', coral: ['#ff8a5c', '#7fe9ff', '#ffd23f', '#c98cff'], weed: '#4f9a8a', ray: .08, fx: 'plankton', wreck: 1},
  {name: 'Fosse volcanique', bg: ['#3a1230', '#120308'], wall: ['#2a1418', '#b0452a'], edge: '#ffd23f', far: '#4a1420', coral: ['#ff7a2c', '#ffd23f', '#ff4f6a', '#ffb347'], weed: '#8a3a4a', ray: 0, fx: 'ember', dark: .45},
  {name: 'Abysses', bg: ['#1a1f5a', '#04040f'], wall: ['#12142e', '#3a3f7a'], edge: '#6f7fe0', far: '#141a48', coral: ['#4ff0ff', '#ff4fd8', '#7dffb0', '#b98cff'], weed: '#2f6fd0', ray: 0, fx: 'spark', dark: .75}
];
const hex = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16));
const mix = (a, b, t) => { const x = hex(a), y = hex(b); return `rgb(${x.map((v, i) => Math.round(v + (y[i] - v) * t)).join(',')})`; };
const rnd = n => { const x = Math.sin(n * 127.1) * 43758.5453; return x - Math.floor(x); };

export function Helico(api){
  let W = 480, HX = 100, SC = 1, OY = 0, EXT = 0, cave, rocks, smoke, bits, motes, y, vy, speed, dist, state, hold = false, raf = 0, last = 0, smokeT = 0, deadT = 0, rotor = 0, sw = 0, eff = .5, seedC, seedV, rockT, banner = null;
  let best = store.get('heli-best', 0);
  api.btn(T('Nouvelle partie'), () => { reset(); });
  // Pas de bouton « Niveaux » (décision d'Alexis) : on repart toujours du début, sinon le record n'a plus de sens
  let from = 0;
  // Pas de bouton dans l'app native : le jeu y occupe déjà tout l'écran
  const fsBtn = document.fullscreenEnabled && !isNative() ? api.btn('⛶ ' + T('Plein écran'), () => toggleFS()) : null;
  api.body.innerHTML = `<div class="hc"><canvas aria-label="${T('Écran du jeu Mission Tortue')}"></canvas></div>`;
  const zone = $('.hc', api.body), cv = $('canvas', api.body), ctx = cv.getContext('2d');

  // ---------- Taille : la largeur logique suit la forme de la fenêtre (hauteur fixe de 300) ----------
  function fit(){
    const r = zone.getBoundingClientRect(); if(!r.width || !r.height) return;
    const dpr = Math.min(2, devicePixelRatio || 1);
    cv.width = Math.round(r.width * dpr); cv.height = Math.round(r.height * dpr);
    // On voit toujours au moins 280 unités devant soi : sur un écran en hauteur, la grotte est centrée et ses parois prolongées
    SC = Math.min(cv.height / H, cv.width / 280);
    W = Math.min(1100, Math.round(cv.width / SC));
    OY = Math.max(0, (cv.height - H * SC) / 2); EXT = OY / SC;
    HX = Math.round(Math.min(160, W * .22));
    if(cave){ while(cave.length < W / SEG + 3) cave.push(column()); }
  }
  const ro = new ResizeObserver(fit); ro.observe(zone);
  function toggleFS(){
    if(document.fullscreenElement) document.exitFullscreen().catch(() => {});
    else zone.requestFullscreen({navigationUI: 'hide'}).catch(() => {});
  }

  // ---------- Grotte ----------
  function column(){
    // les 150 premiers mètres sont plus calmes : grotte large et parois douces, pour prendre le coup de main
    const calm = Math.min(1, dist / 1500);
    seedV += (Math.random() - .5) * 2.2 * (.4 + .6 * calm); seedV *= .97; seedV = Math.max(-2.6, Math.min(2.6, seedV));
    const gap = Math.max(118, 210 + 30 * (1 - calm) - dist * .045);
    seedC = Math.min(H - gap / 2 - 14, Math.max(gap / 2 + 14, seedC + seedV));
    return {t: seedC - gap / 2, b: seedC + gap / 2};
  }
  function reset(z = 0){
    if(state === 'play') recordResult('helico', null);
    seedC = H / 2; seedV = 0; dist = z * ZONE; from = dist; speed = Math.min(330, (z ? 150 : 130) + z * 45); rockT = z ? 1.5 : 3; banner = z ? {t: 0, text: T(ZONES[z % ZONES.length].name), m: z * ZONE / 10} : null;
    cave = []; for(let x = 0; x <= W + 3 * SEG; x += SEG) cave.push({t: 46, b: H - 46});
    cave.off = 0; cave.n = 0;
    rocks = []; smoke = []; bits = []; motes = []; y = H / 2; vy = 0; state = 'ready'; hold = false; status();
  }
  const zoneAt = d => Math.floor(d / ZONE);
  // Couleurs du décor : fondu de 20 m à l'entrée de chaque zone
  function palette(){
    const k = zoneAt(dist), into = dist - k * ZONE, t = Math.min(1, into / 200);
    const a = ZONES[(k + ZONES.length - 1) % ZONES.length], b = ZONES[k % ZONES.length];
    const m = (p, q) => k === 0 ? q : mix(p, q, t);
    return {bg0: m(a.bg[0], b.bg[0]), bg1: m(a.bg[1], b.bg[1]), w0: m(a.wall[0], b.wall[0]), w1: m(a.wall[1], b.wall[1]), edge: m(a.edge, b.edge), far: m(a.far, b.far), fx: b.fx, k, z: b, ray: (k === 0 ? b.ray : a.ray + (b.ray - a.ray) * t), dark: (k === 0 ? 0 : (a.dark || 0) + ((b.dark || 0) - (a.dark || 0)) * t)};
  }
  function status(){ api.status([T('Distance : {0} m', Math.floor(dist / 10)), T('Record : {0} m', best)]); }
  function crash(){
    state = 'dead'; deadT = 0; SFX.play('lose');
    for(let k = 0; k < 26; k++){ const a = Math.random() * 7, v = 40 + Math.random() * 150; bits.push({x: HX, y, vx: Math.cos(a) * v * .6, vy: Math.sin(a) * v * .5 - 30, t: 0, r: 1.5 + Math.random() * 4}); }
    const m = Math.floor(dist / 10);
    if(!from && m > best){ best = m; store.set('heli-best', best); }
    recordResult('helico', null, 'end'); status();
  }
  function update(dt){
    rotor += dt * 40;
    // nage : l'effort monte quand on appuie (battements amples et rapides), retombe en glissade
    // chaque appui déclenche un coup de nageoires (voir press) ; doigt levé, elles se rangent vite et la tortue glisse
    const want = state === 'play' ? (hold ? 1 : .1) : .5; eff += (want - eff) * Math.min(1, dt * (want > eff ? 14 : 5)); sw += dt * (1.2 + 9.3 * eff);
    bits.forEach(b => { b.t += dt * .6; b.vx *= 1 - dt * 1.5; b.x += b.vx * dt + Math.sin(b.t * 9 + b.r) * 20 * dt; b.y += b.vy * dt; b.vy = b.vy * (1 - dt * 2) - 110 * dt; }); bits = bits.filter(b => b.t < 1);   // des bulles qui remontent
    if(banner) banner.t += dt;
    if(state === 'dead'){ deadT += dt; return; }
    if(state !== 'play'){ y = H / 2 + Math.sin(rotor / 12) * 6; return; }
    // Contrôle précis : la vitesse verticale rejoint vite une vitesse cible (montée ou descente), sans élan qui s'accumule
    const target = hold ? -175 : 185;
    vy += (target - vy) * Math.min(1, dt * 9);
    y += vy * dt;
    speed = Math.min(330, speed + 4 * dt);
    const dx = speed * dt, before = zoneAt(dist); dist += dx;
    if(zoneAt(dist) !== before){ banner = {t: 0, text: T(ZONES[zoneAt(dist) % ZONES.length].name), m: zoneAt(dist) * ZONE / 10}; SFX.play('win'); reachLevel('helico', Math.min(ZONES.length, zoneAt(dist) + 1)); }
    cave.off += dx;
    while(cave.off >= SEG){ cave.off -= SEG; cave.shift(); cave.n++; cave.push(column()); }
    while(cave.length < W / SEG + 3) cave.push(column());
    rocks.forEach(r => r.x -= dx); rocks = rocks.filter(r => r.x > -40);
    rockT -= dt;
    if(rockT <= 0){
      // un rocher laisse toujours au moins un passage large (50 px), d'un côté ou de l'autre
      const c = cave[cave.length - 1], gap = c.b - c.t, h = Math.min(46 + Math.random() * 24, gap - 62), free = gap - h;
      if(h > 20){ const wide = 50 + Math.random() * (free - 50), up = Math.random() < .5 ? wide : free - wide; rocks.push({x: W + 10, y: c.t + up, w: 26, h, k: Math.random() * 3 | 0, s: Math.random() * 9}); }   // k : rocher, filet abandonné ou sacs plastiques
      rockT = Math.max(.9, 2.2 - dist / 9000);
    }
    smokeT -= dt; if(smokeT <= 0){ smoke.push({x: HX - 15, y: y - 1, t: 0, r: 1.2 + Math.random() * 2.2}); smokeT = hold ? .07 : .2; }
    smoke.forEach(s => { s.x -= dx * .9; s.y -= 26 * dt; s.t += dt; }); smoke = smoke.filter(s => s.t < 1.1);   // bulles dans le sillage
    // particules d'ambiance de la zone
    const fx = ZONES[zoneAt(dist) % ZONES.length].fx;
    if(fx && Math.random() < dt * (fx === 'plankton' ? 14 : 30)) motes.push({x: W + 5, y: Math.random() * H, t: 0, fx, s: Math.random()});
    motes.forEach(m => { m.t += dt; m.x -= dx * (.6 + m.s * .6); m.y += (m.fx === 'ember' ? -40 : m.fx === 'plankton' ? 6 : 0) * dt; });
    motes = motes.filter(m => m.x > -10 && m.t < 6);
    // collisions (boîte de la tortue, un peu indulgente : 28 × 11)
    const x0 = HX - 13, x1 = HX + 15, y0 = y - 7, y1 = y + 4;
    for(let k = Math.floor((x0 + cave.off) / SEG); k <= Math.ceil((x1 + cave.off) / SEG); k++){ const c = cave[k]; if(c && (y0 < c.t || y1 > c.b)) return crash(); }
    if(rocks.some(r => x1 > r.x && x0 < r.x + r.w && y1 > r.y && y0 < r.y + r.h)) return crash();
    status();
  }
  // ---------- Dessin ----------
  function coral(x, y, k, Z, sc){
    const col = Z.coral[Math.floor(k * 4) % 4], ty = Math.floor(k * 30) % 3; ctx.save(); ctx.translate(x, y); ctx.scale(sc, sc); ctx.lineCap = 'round';
    if(ty === 0){ for(const [w, cl] of [[6.5, 'rgba(0,0,0,.4)'], [4.5, col]]){ ctx.strokeStyle = cl; ctx.lineWidth = w; ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(0, -20); ctx.moveTo(0, -9); ctx.lineTo(-10, -24); ctx.moveTo(0, -13); ctx.lineTo(9, -27); ctx.moveTo(-10, -24); ctx.lineTo(-13, -33); ctx.moveTo(9, -27); ctx.lineTo(13, -36); ctx.stroke(); } ctx.fillStyle = 'rgba(255,255,255,.75)'; for(const q of [[0, -20], [-13, -33], [13, -36]]){ ctx.beginPath(); ctx.arc(q[0], q[1], 1.8, 0, 7); ctx.fill(); } }
    else if(ty === 1){ const g = ctx.createRadialGradient(-5, -13, 2, 0, -7, 17); g.addColorStop(0, '#fff'); g.addColorStop(.3, col); g.addColorStop(1, 'rgba(0,0,0,.55)'); ctx.fillStyle = g; ctx.beginPath(); ctx.arc(0, -1, 15, Math.PI, 0); ctx.fill(); ctx.strokeStyle = 'rgba(0,0,0,.25)'; ctx.lineWidth = 1.1; for(let i = -2; i <= 2; i++){ ctx.beginPath(); ctx.arc(i * 4.6, -1, 13 - Math.abs(i) * 3, Math.PI * 1.1, Math.PI * 1.9); ctx.stroke(); } }
    else { for(let i = -3; i <= 3; i++){ const a = -Math.PI / 2 + i * .28 + Math.sin(rotor * .06 + x * .05 + i) * .18; ctx.strokeStyle = col; ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(i * 2, 0); ctx.quadraticCurveTo(Math.cos(a) * 11, Math.sin(a) * 11, Math.cos(a) * 22, Math.sin(a) * 22); ctx.stroke(); ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.arc(Math.cos(a) * 22, Math.sin(a) * 22, 1.5, 0, 7); ctx.fill(); } }
    if(Z.dark){ ctx.globalAlpha = .3 + Math.sin(rotor * .08 + x) * .15; const g = ctx.createRadialGradient(0, -14, 2, 0, -14, 30); g.addColorStop(0, col); g.addColorStop(1, 'rgba(0,0,0,0)'); ctx.fillStyle = g; ctx.fillRect(-32, -46, 64, 64); ctx.globalAlpha = 1; }
    ctx.restore();
  }
  function weed(x, y, k, Z, up, len){ ctx.lineCap = 'round'; for(const [w, cl] of [[5, 'rgba(0,0,0,.3)'], [3.2, Z.weed]]){ ctx.strokeStyle = cl; ctx.lineWidth = w; ctx.beginPath(); ctx.moveTo(x, y); for(let i = 1; i <= len; i++) ctx.lineTo(x + Math.sin(rotor * .045 + i * .7 + k * 9) * (2 + i * 1.3), y + up * i * (7 + k * 4)); ctx.stroke(); } }
  function bag(x, y, ph){
    ctx.save(); ctx.translate(x, y + Math.sin(rotor * .03 + ph) * 2); ctx.rotate(Math.sin(rotor * .022 + ph) * .22); const s = Math.sin(rotor * .06 + ph) * 1.6;
    ctx.fillStyle = 'rgba(240,250,255,.6)'; ctx.strokeStyle = 'rgba(255,255,255,.95)'; ctx.lineWidth = 1.2; ctx.lineJoin = 'round';
    ctx.beginPath(); ctx.moveTo(-9, -9); ctx.quadraticCurveTo(-12 + s, 2, -8, 12); ctx.quadraticCurveTo(-3, 15 + s, 2, 11); ctx.quadraticCurveTo(7, 15, 10, 10); ctx.quadraticCurveTo(12 - s, 0, 8, -9); ctx.quadraticCurveTo(0, -7, -9, -9); ctx.fill(); ctx.stroke();
    ctx.lineWidth = 1.9; ctx.beginPath(); ctx.moveTo(-8, -9); ctx.quadraticCurveTo(-9, -18, -4, -17); ctx.quadraticCurveTo(-2.5, -13, -3, -9); ctx.moveTo(7, -9); ctx.quadraticCurveTo(9, -18, 4, -17); ctx.quadraticCurveTo(2.5, -13, 3, -9); ctx.stroke();
    ctx.fillStyle = 'rgba(230,60,60,.8)'; ctx.fillRect(-3.5, -2, 7, 4.5);
    ctx.restore();
  }
  function draw(){
    const P = palette(), Z = P.z;
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    if(OY){ ctx.fillStyle = P.w0; ctx.fillRect(0, 0, cv.width, cv.height); }
    ctx.setTransform(SC, 0, 0, SC, 0, OY);
    const g = ctx.createLinearGradient(0, 0, 0, H); g.addColorStop(0, P.bg0); g.addColorStop(1, P.bg1);
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
    // rayons de soleil près de la surface
    if(P.ray > .01) for(let i = 0; i < Math.ceil(W / 110) + 1; i++){ const x = ((i * 110 - dist * .12) % (W + 160) + W + 160) % (W + 160) - 60; ctx.fillStyle = `rgba(255,255,255,${P.ray * (.55 + .45 * Math.sin(rotor * .02 + i))})`; ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x + 26, 0); ctx.lineTo(x - 50, H); ctx.lineTo(x - 96, H); ctx.fill(); }
    // relief lointain qui défile lentement ; forêt de grandes algues ou silhouette d'épave selon la zone
    ctx.fillStyle = P.far; ctx.globalAlpha = .6; ctx.beginPath(); ctx.moveTo(0, H);
    for(let x = 0; x <= W + 8; x += 8){ const u = x + dist * .25; ctx.lineTo(x, H - 96 - Math.sin(u * .02) * 22 - Math.sin(u * .053) * 10); }
    ctx.lineTo(W, H); ctx.fill();
    ctx.beginPath(); ctx.moveTo(0, 0); for(let x = 0; x <= W + 8; x += 8){ const u = x + dist * .25; ctx.lineTo(x, 70 + Math.sin(u * .017 + 2) * 20 + Math.sin(u * .047) * 9); } ctx.lineTo(W, 0); ctx.fill();
    ctx.globalAlpha = 1;
    if(Z.kelp) for(let k = 0; k < Math.ceil(W / 46) + 2; k++){ const x = ((k * 46 - dist * .4) % (W + 60) + W + 60) % (W + 60) - 30; ctx.strokeStyle = 'rgba(20,110,80,.55)'; ctx.lineWidth = 5; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(x, H); for(let i = 1; i <= 9; i++) ctx.lineTo(x + Math.sin(rotor * .03 + i * .6 + k) * 7, H - i * 30); ctx.stroke(); }
    if(Z.wreck){ const x = ((300 - dist * .4) % (W + 500) + W + 500) % (W + 500) - 250; ctx.fillStyle = 'rgba(20,34,48,.7)'; ctx.beginPath(); ctx.moveTo(x - 120, H - 40); ctx.quadraticCurveTo(x - 100, H - 130, x + 60, H - 120); ctx.lineTo(x + 150, H - 150); ctx.lineTo(x + 120, H - 40); ctx.fill(); ctx.fillRect(x - 30, H - 230, 7, 110); ctx.fillRect(x + 40, H - 200, 6, 82); ctx.fillRect(x - 60, H - 205, 68, 5); ctx.fillStyle = 'rgba(255,214,130,.35)'; for(let i = 0; i < 4; i++){ ctx.beginPath(); ctx.arc(x - 60 + i * 40, H - 88, 6, 0, 7); ctx.fill(); } }
    if(P.fx === 'ember'){ const lg = ctx.createLinearGradient(0, H - 70, 0, H); lg.addColorStop(0, 'rgba(255,111,60,0)'); lg.addColorStop(1, 'rgba(255,111,60,.4)'); ctx.fillStyle = lg; ctx.fillRect(0, H - 70, W, 70); }
    // petits poissons au loin
    for(let i = 0; i < 6; i++){ const fx = ((i * 97 - dist * .55 + rnd(i) * 60) % (W + 60) + W + 60) % (W + 60) - 30, fy = 70 + rnd(i + 3) * 160 + Math.sin(rotor * .05 + i) * 4; ctx.fillStyle = Z.coral[i % 4]; ctx.globalAlpha = .6; ctx.beginPath(); ctx.ellipse(fx, fy, 5.5, 2.6, 0, 0, 7); ctx.fill(); ctx.beginPath(); ctx.moveTo(fx + 5, fy); ctx.lineTo(fx + 10, fy - 3); ctx.lineTo(fx + 10, fy + 3); ctx.fill(); } ctx.globalAlpha = 1;
    // algues qui pendent du plafond (derrière la roche)
    cave.forEach((c, k) => { const id = cave.n + k; if(rnd(id + .5) > .86) weed(k * SEG - cave.off, c.t - 2, rnd(id), Z, 1, 4 + (rnd(id + .2) * 3 | 0)); if(rnd(id + .3) > .88) weed(k * SEG - cave.off, c.b + 2, rnd(id + .1), Z, -1, 4 + (rnd(id + .4) * 3 | 0)); });
    // parois : roche en dégradé, croûte claire au bord, cailloux
    const wall = top => {
      const edge = top ? -EXT - 2 : H + EXT + 2;
      ctx.beginPath(); ctx.moveTo(-SEG, edge);
      cave.forEach((c, k) => ctx.lineTo(k * SEG - cave.off, top ? c.t : c.b));
      ctx.lineTo(W + SEG, edge); ctx.closePath();
      const wg = ctx.createLinearGradient(0, top ? 0 : H, 0, top ? 110 : H - 110);
      wg.addColorStop(0, P.w0); wg.addColorStop(1, P.w1); ctx.fillStyle = wg; ctx.fill();
      ctx.strokeStyle = 'rgba(0,0,0,.35)'; ctx.lineWidth = 5; ctx.beginPath(); cave.forEach((c, k) => ctx[k ? 'lineTo' : 'moveTo'](k * SEG - cave.off, (top ? c.t - 3 : c.b + 3))); ctx.stroke();
      ctx.strokeStyle = P.edge; ctx.lineWidth = 3; ctx.beginPath(); cave.forEach((c, k) => ctx[k ? 'lineTo' : 'moveTo'](k * SEG - cave.off, top ? c.t : c.b)); ctx.stroke();
      cave.forEach((c, k) => { const id = cave.n + k; if(id % 4) return; const x = k * SEG - cave.off + rnd(id) * 20, yy = top ? c.t - 12 - rnd(id + 5) * 40 : c.b + 12 + rnd(id + 6) * 40; ctx.fillStyle = 'rgba(0,0,0,.16)'; ctx.beginPath(); ctx.ellipse(x, yy, 4 + rnd(id + 1) * 7, 3 + rnd(id + 2) * 4, 0, 0, 7); ctx.fill(); ctx.fillStyle = 'rgba(255,255,255,.12)'; ctx.beginPath(); ctx.ellipse(x - 1.5, yy - 1.5, 2.4, 1.6, 0, 0, 7); ctx.fill(); });
    };
    wall(true); wall(false);
    // coraux sur le fond, et quelques déchets oubliés (bouteille, canette)
    cave.forEach((c, k) => {
      const id = cave.n + k, x = k * SEG - cave.off;
      if(rnd(id + .7) > .82) coral(x, c.b + 2, rnd(id + .9), Z, .62 + rnd(id + .8) * .3);
      if(rnd(id + .15) > .972){ ctx.save(); ctx.translate(x, c.b - 4); ctx.rotate(-.35 + rnd(id) * .7);
        if(rnd(id + .25) > .5){ ctx.fillStyle = 'rgba(170,225,245,.8)'; ctx.strokeStyle = 'rgba(255,255,255,.85)'; ctx.lineWidth = 1; ctx.beginPath(); ctx.roundRect(-10, -4, 16, 8, 3); ctx.fill(); ctx.stroke(); ctx.fillStyle = '#3d7be0'; ctx.fillRect(6, -2.5, 4, 5); }
        else { const cg = ctx.createLinearGradient(-5, 0, 5, 0); cg.addColorStop(0, '#e0e4ea'); cg.addColorStop(.5, '#ff5a4a'); cg.addColorStop(1, '#a3261c'); ctx.fillStyle = cg; ctx.beginPath(); ctx.roundRect(-5, -7, 10, 14, 2); ctx.fill(); ctx.fillStyle = '#cfd3de'; ctx.fillRect(-5, -7, 10, 2.5); }
        ctx.restore(); }
    });
    // obstacles : rocher couvert de corail, filet de pêche abandonné, ou sacs plastiques à la dérive
    rocks.forEach(r => {
      if(r.k === 1){   // filet fantôme : flotteurs en haut, mailles, plombs en bas
        ctx.strokeStyle = 'rgba(230,240,230,.85)'; ctx.lineWidth = 1; const sw = Math.sin(rotor * .04 + r.s) * 2;
        for(let i = 0; i <= 3; i++){ ctx.beginPath(); ctx.moveTo(r.x + i * r.w / 3, r.y + 4); ctx.quadraticCurveTo(r.x + i * r.w / 3 + sw, r.y + r.h / 2, r.x + i * r.w / 3, r.y + r.h - 3); ctx.stroke(); }
        for(let yy = r.y + 10; yy < r.y + r.h - 4; yy += 8){ ctx.beginPath(); ctx.moveTo(r.x, yy); ctx.quadraticCurveTo(r.x + r.w / 2, yy + 3 + sw * .5, r.x + r.w, yy); ctx.stroke(); }
        for(let i = 0; i <= 2; i++){ ctx.fillStyle = '#ff8a2c'; ctx.strokeStyle = '#7a3a08'; ctx.beginPath(); ctx.ellipse(r.x + i * r.w / 2, r.y + 3, 4.5, 3.4, 0, 0, 7); ctx.fill(); ctx.stroke(); ctx.fillStyle = '#5a5f6a'; ctx.beginPath(); ctx.arc(r.x + i * r.w / 2, r.y + r.h - 2, 2.4, 0, 7); ctx.fill(); }
      } else if(r.k === 2){ const n = Math.max(1, Math.round(r.h / 26)); for(let i = 0; i < n; i++) bag(r.x + r.w / 2 + Math.sin(i * 2 + r.s) * 3, r.y + (i + .5) * r.h / n + 3, r.s + i * 1.7); }
      else {
        const rg = ctx.createLinearGradient(r.x, 0, r.x + r.w, 0); rg.addColorStop(0, P.edge); rg.addColorStop(.3, P.w1); rg.addColorStop(1, P.w0);
        ctx.fillStyle = rg; ctx.strokeStyle = 'rgba(15,8,25,.75)'; ctx.lineWidth = 1.6; ctx.beginPath(); ctx.roundRect(r.x, r.y, r.w, r.h, 9); ctx.fill(); ctx.stroke();
        ctx.strokeStyle = 'rgba(0,0,0,.2)'; ctx.lineWidth = 1.2; for(let yy = r.y + 12; yy < r.y + r.h - 6; yy += 13){ ctx.beginPath(); ctx.moveTo(r.x + 4, yy); ctx.quadraticCurveTo(r.x + r.w / 2, yy + 4, r.x + r.w - 4, yy); ctx.stroke(); }
        coral(r.x + r.w / 2, r.y + 3, (r.s / 9), Z, .6);
      }
    });
    motes.forEach(m => {
      ctx.globalAlpha = m.fx === 'spark' ? .5 + .5 * Math.sin(m.t * 8 + m.s * 9) : m.fx === 'ember' ? .8 : .35;
      ctx.fillStyle = {plankton: '#ffffff', ember: '#ffb347', spark: Z.coral[(m.s * 4) | 0]}[m.fx] || '#fff';
      const z = m.fx === 'ember' ? 2.4 : 1.6; ctx.fillRect(m.x, m.y, z, z);
    });
    ctx.globalAlpha = 1;
    // bulles du sillage
    smoke.forEach(s => { ctx.strokeStyle = `rgba(255,255,255,${.75 * (1 - s.t / 1.1)})`; ctx.lineWidth = 1; ctx.beginPath(); ctx.arc(s.x, s.y, s.r, 0, 7); ctx.stroke(); });
    // dans les zones sombres, seule la tortue éclaire
    if(P.dark > .02){ const v = ctx.createRadialGradient(HX + 20, y, 50, HX + 20, y, Math.max(W, H) * .75); v.addColorStop(0, 'rgba(0,0,10,0)'); v.addColorStop(1, `rgba(0,0,10,${P.dark})`); ctx.fillStyle = v; ctx.fillRect(0, -EXT, W, H + 2 * EXT); }
    if(state !== 'dead') turtle(HX, y, Math.max(-.3, Math.min(.3, vy / 650)), P.dark);
    bits.forEach(b => { ctx.globalAlpha = Math.max(0, 1 - b.t); ctx.strokeStyle = '#fff'; ctx.lineWidth = 1.2; ctx.beginPath(); ctx.arc(b.x, b.y, b.r, 0, 7); ctx.stroke(); });
    ctx.globalAlpha = 1;
    // distance, record, et nom de la zone qui s'affiche en entrant
    ctx.font = '22px VT323, monospace'; ctx.textBaseline = 'top'; ctx.fillStyle = '#ffffff'; ctx.shadowColor = 'rgba(0,0,0,.6)'; ctx.shadowBlur = 4;
    ctx.textAlign = 'left'; ctx.fillText(T('{0} m', Math.floor(dist / 10)), 10, 8);
    ctx.textAlign = 'right'; ctx.fillStyle = '#ffd23f'; ctx.fillText(T('Record : {0} m', best), W - 10, 8);
    ctx.shadowBlur = 0;
    // (pas de nom de décor affiché en cours de partie : décision d'Alexis, aucun texte pendant qu'on joue)
    if(state === 'ready') panel([T('MISSION TORTUE'), T('Maintiens appuyé pour monter, relâche pour descendre.')].concat(OY > 40 ? [T('Tourne le téléphone pour mieux voir.')] : []));
    if(state === 'dead' && deadT > .4) panel([T('Aïe !'), T('{0} m', Math.floor(dist / 10)), from ? T('Départ en cours de route : pas de record') : '', T('Appuie pour rejouer')].filter(Boolean));
    if(state === 'pause') panel([T('PAUSE')]);
  }
  // Tortue de mer vue de profil, modelée en volume : carapace en goutte à écailles rayonnantes, peau écaillée,
  // grandes nageoires avant qui « volent » (descente vive, remontée souple, pale qui se vrille et traîne au bout),
  // petites nageoires arrière en gouvernail. Dessinée dans un repère de 64 unités de long, réduite par TS.
  function turtle(x, y, tilt, dark){
    const O = 'rgba(28,24,14,.9)', s1 = Math.sin(sw + .35 * Math.sin(sw)), c1 = Math.cos(sw);
    ctx.save(); ctx.translate(x, y + s1 * 1.1 * eff); ctx.rotate(tilt - s1 * .035 * eff); ctx.scale(TS, TS); ctx.lineJoin = 'round'; ctx.lineCap = 'round';
    if(dark > .05){ const gl = ctx.createRadialGradient(0, 0, 6, 0, 0, 150); gl.addColorStop(0, `rgba(190,255,200,${.5 * dark})`); gl.addColorStop(1, 'rgba(190,255,200,0)'); ctx.fillStyle = gl; ctx.fillRect(-150, -150, 300, 300); }
    // peau : fond clair, plaques sombres serrées (comme les écailles d'une tortue verte), ombre du dessous
    const skin = (path, x0, y0, x1, y1, pts, shade) => {
      const g = ctx.createLinearGradient(x0, y0, x1, y1); g.addColorStop(0, shade ? '#8f8a62' : '#d8caa0'); g.addColorStop(1, shade ? '#4f5238' : '#8c8a5c');
      ctx.fillStyle = g; ctx.beginPath(); path(); ctx.closePath(); ctx.fill();
      ctx.save(); ctx.clip(); ctx.fillStyle = shade ? 'rgba(30,34,22,.75)' : 'rgba(52,58,36,.86)';
      for(const q of pts){ ctx.beginPath(); ctx.ellipse(q[0], q[1], q[2], q[3] || q[2] * .8, q[4] || 0, 0, 7); ctx.fill(); }
      ctx.restore(); ctx.strokeStyle = O; ctx.lineWidth = .9; ctx.beginPath(); path(); ctx.closePath(); ctx.stroke();
    };
    // grande nageoire avant : bras court, puis pale longue et effilée qui suit avec un temps de retard
    const front = (ox, oy, ph, far) => {
      const s = Math.sin(ph + .35 * Math.sin(ph)), c = Math.cos(ph), amp = .12 + .86 * eff;
      const th = 1.08 + amp * s, lag = -.5 * amp * c, tw = .72 + .28 * Math.abs(c);   // tw : la pale se vrille, on la voit plus ou moins de face
      ctx.save(); ctx.translate(ox, oy); ctx.rotate(th); if(far) ctx.globalAlpha = .9;
      skin(() => { ctx.moveTo(-4.5, -2); ctx.quadraticCurveTo(-6, 7, -4 * tw, 13); ctx.lineTo(4.5 * tw, 13); ctx.quadraticCurveTo(6, 6, 4.5, -2); }, -5, 0, 6, 12, [[0, 3, 2.6], [-1.5, 9, 2.2], [2, 8, 1.8]], far);
      ctx.translate(0, 12); ctx.rotate(lag);
      skin(() => { ctx.moveTo(-4.4 * tw, -1); ctx.bezierCurveTo(-8 * tw, 10, -7 * tw, 26, -3.5, 37); ctx.quadraticCurveTo(-1, 40, .5, 36); ctx.bezierCurveTo(5 * tw, 24, 7 * tw, 9, 4.8 * tw, -1); },
        -6, 0, 6, 36, [[-3 * tw, 4, 2.4], [1.5 * tw, 5, 2.6], [-4 * tw, 11, 2.3], [.5 * tw, 12, 2.8], [3.6 * tw, 12, 1.8], [-3.6 * tw, 18.5, 2.2], [.6 * tw, 19.5, 2.5], [-2.6 * tw, 25.5, 2], [.6 * tw, 26.5, 1.9], [-1.6, 32, 1.6]], far);
      if(!far){ ctx.strokeStyle = 'rgba(255,250,220,.5)'; ctx.lineWidth = 1; ctx.beginPath(); ctx.moveTo(4.4 * tw, 1); ctx.bezierCurveTo(6.4 * tw, 10, 4.6 * tw, 24, .5, 35); ctx.stroke(); }
      ctx.restore();
    };
    // petite nageoire arrière : elle traîne, godille doucement et sert de gouvernail quand la tortue monte ou descend
    const rear = (ox, oy, ph, far) => {
      ctx.save(); ctx.translate(ox, oy); ctx.rotate(1.32 + Math.sin(ph) * (.1 + .12 * eff) - tilt * 1.5); if(far) ctx.globalAlpha = .9;
      skin(() => { ctx.moveTo(-3.6, -1); ctx.bezierCurveTo(-6.5, 6, -6, 13, -2, 17); ctx.quadraticCurveTo(1, 18.5, 3, 15); ctx.bezierCurveTo(5.4, 9, 4.6, 3, 3.6, -1); }, -5, 0, 5, 17, [[-1.5, 3.5, 2.3], [1.4, 8, 2.2], [-2.6, 9.5, 1.8], [-.5, 13.5, 2]], far);
      ctx.restore();
    };
    front(15, 1, sw + .55, true); rear(-23, 3, sw * .5 + 2.2, true);
    // queue
    ctx.fillStyle = '#6f7048'; ctx.strokeStyle = O; ctx.lineWidth = .9; ctx.beginPath(); ctx.moveTo(-29, 2); ctx.lineTo(-38, 5.5 + Math.sin(sw * .5) * .8); ctx.lineTo(-29, 6.5); ctx.closePath(); ctx.fill(); ctx.stroke();
    // cou et tête (bec légèrement crochu, œil sombre) : la tête compense le tangage du corps
    ctx.save(); ctx.translate(25, -1); ctx.rotate(-tilt * .45 + s1 * .04 * eff - .05);
    skin(() => { ctx.moveTo(-8, -7); ctx.quadraticCurveTo(2, -8.5, 9, -8); ctx.bezierCurveTo(16, -9, 22.5, -5.5, 23.5, -.5); ctx.quadraticCurveTo(23.8, 2.2, 21.5, 3.2); ctx.quadraticCurveTo(15, 6.5, 8, 6); ctx.quadraticCurveTo(0, 7.5, -8, 7); },
      0, -9, 4, 8, [[-3, -4, 2.6], [2.5, -5, 2.4], [-1, 1, 2.2], [8, -5.5, 2.6, 2], [13.5, -5.5, 2.4, 1.8], [18.2, -3.6, 2, 1.6], [9, .2, 2, 1.6], [12.5, 2.6, 1.8, 1.3], [4.5, 2.6, 1.8]]);
    ctx.fillStyle = 'rgba(255,246,214,.55)'; ctx.beginPath(); ctx.moveTo(-8, 3); ctx.quadraticCurveTo(6, 4.2, 20, 2.4); ctx.quadraticCurveTo(14, 6.4, 8, 6); ctx.quadraticCurveTo(0, 7.5, -8, 7); ctx.closePath(); ctx.fill();   // gorge claire
    ctx.strokeStyle = O; ctx.lineWidth = .9; ctx.beginPath(); ctx.moveTo(23.2, 1.2); ctx.quadraticCurveTo(19, 2.4, 15.5, 1.4); ctx.stroke();   // bec
    ctx.fillStyle = '#0d0f0a'; ctx.beginPath(); ctx.ellipse(15.2, -2.4, 2.1, 1.9, 0, 0, 7); ctx.fill(); ctx.strokeStyle = 'rgba(232,214,160,.9)'; ctx.lineWidth = .7; ctx.stroke();
    ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.arc(15.9, -3, .65, 0, 7); ctx.fill();
    ctx.restore();
    // plastron clair
    const pg = ctx.createLinearGradient(0, 2, 0, 13); pg.addColorStop(0, '#f4e7b4'); pg.addColorStop(1, '#a89a62');
    ctx.fillStyle = pg; ctx.strokeStyle = O; ctx.lineWidth = .9; ctx.beginPath(); ctx.moveTo(-29, 3); ctx.bezierCurveTo(-16, 13, 12, 14, 28, 3); ctx.closePath(); ctx.fill(); ctx.stroke();
    // carapace en goutte : plus haute à l'avant, effilée vers l'arrière
    const shell = () => { ctx.beginPath(); ctx.moveTo(-33, 3); ctx.bezierCurveTo(-30, -9, -14, -21, 3, -22); ctx.bezierCurveTo(17, -22.5, 28, -13, 29.5, 2); ctx.bezierCurveTo(12, 7.5, -14, 7.5, -33, 3); ctx.closePath(); };
    const sg = ctx.createRadialGradient(-2, -19, 2, 0, -2, 38); sg.addColorStop(0, '#e2b56a'); sg.addColorStop(.3, '#a86f38'); sg.addColorStop(.7, '#5f3d22'); sg.addColorStop(1, '#2c1d12');
    shell(); ctx.fillStyle = sg; ctx.fill();
    ctx.save(); ctx.clip();
    // écailles : rangée du dos, rangée des flancs, bordure ; stries qui rayonnent dans chaque écaille
    const sc = [[-20, -9, 7.5], [-8, -15.5, 8], [5, -17, 8], [17, -12.5, 7.5], [-24, 0, 7], [-12, -4, 8.2], [1, -5.5, 8.6], [14, -3.5, 8.2], [25, -1, 6.5]];
    for(const [cx, cy, r] of sc){
      ctx.strokeStyle = 'rgba(255,214,140,.2)'; ctx.lineWidth = .8; ctx.beginPath();
      for(let i = 0; i < 9; i++){ const a = i * .7 + cx; ctx.moveTo(cx + Math.cos(a) * 1.4, cy + Math.sin(a) * 1.2); ctx.lineTo(cx + Math.cos(a) * r * .82, cy + Math.sin(a) * r * .7); } ctx.stroke();
      ctx.strokeStyle = 'rgba(22,13,6,.8)'; ctx.lineWidth = 1.15; ctx.beginPath();
      for(let i = 0; i < 6; i++){ const a = i * Math.PI / 3 + Math.PI / 6; ctx.lineTo(cx + Math.cos(a) * r, cy + Math.sin(a) * r * .84); } ctx.closePath(); ctx.stroke();
    }
    ctx.strokeStyle = 'rgba(22,13,6,.7)'; ctx.lineWidth = 1; ctx.beginPath(); ctx.moveTo(-33, .5); ctx.bezierCurveTo(-14, 4.6, 12, 4.6, 29.5, -.5); ctx.stroke();
    for(let i = -5; i <= 5; i++){ ctx.beginPath(); ctx.moveTo(i * 5.4, 4.2 - Math.abs(i) * .12); ctx.lineTo(i * 5.4 + .6, 8); ctx.stroke(); }
    // lumière venue de la surface, ombre du ventre, reflet mouillé
    const lg = ctx.createLinearGradient(0, -22, 0, 8); lg.addColorStop(0, 'rgba(255,240,200,.3)'); lg.addColorStop(.45, 'rgba(255,240,200,0)'); lg.addColorStop(1, 'rgba(0,0,0,.42)'); ctx.fillStyle = lg; ctx.fillRect(-34, -24, 66, 34);
    ctx.fillStyle = 'rgba(255,255,255,.4)'; ctx.beginPath(); ctx.ellipse(1, -18.2, 12, 2.3, -.03, 0, 7); ctx.fill();
    ctx.fillStyle = 'rgba(255,255,255,.2)'; ctx.beginPath(); ctx.ellipse(-17, -11.5, 6, 1.6, -.6, 0, 7); ctx.fill();
    ctx.restore();
    shell(); ctx.strokeStyle = O; ctx.lineWidth = 1.2; ctx.stroke();
    ctx.strokeStyle = 'rgba(244,231,180,.75)'; ctx.lineWidth = 1; ctx.beginPath(); ctx.moveTo(-31, 3.8); ctx.bezierCurveTo(-14, 7.6, 12, 7.6, 28, 3); ctx.stroke();
    rear(-21, 5, sw * .5 + 1.2, false); front(14, 4, sw, false);
    ctx.restore();
  }
  // Message centré ; les lignes trop longues passent à la ligne
  function panel(lines){
    const w = Math.min(W * .86, 420), out = [];
    lines.forEach((t, i) => {
      ctx.font = (i ? 20 : 40) + 'px VT323, monospace';
      if(!i){ out.push([t, 0]); return; }
      let cur = '';
      for(const word of t.split(' ')){ const tryL = cur ? cur + ' ' + word : word; if(ctx.measureText(tryL).width > w - 24 && cur){ out.push([cur, i]); cur = word; } else cur = tryL; }
      out.push([cur, i]);
    });
    const h = 52 + (out.length - 1) * 24 + 14;
    ctx.fillStyle = 'rgba(0,0,0,.6)'; ctx.fillRect((W - w) / 2, H * .26, w, h);
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    out.forEach(([t, i], k) => { ctx.font = (i ? 20 : 40) + 'px VT323, monospace'; ctx.fillStyle = i ? '#ffffff' : '#ffd23f'; ctx.fillText(t, W / 2, H * .26 + 30 + (k ? 34 + (k - 1) * 24 : 0)); });
  }
  function loop(t){ raf = requestAnimationFrame(loop); if(window.__manual) return; const dt = Math.min(1 / 30, (t - (last || t)) / 1000) * gameSpeed(); last = t; update(dt); draw(); }
  function press(){
    if(state === 'ready'){ state = 'play'; SFX.play('launch'); }
    else if(state === 'dead'){ if(deadT < .6) return; reset(from / ZONE); state = 'play'; }
    else if(state === 'pause'){ state = 'play'; }
    hold = true; sw = 1.2; eff = Math.max(eff, .85);   // les nageoires partent d'en haut et battent tout de suite, au rythme du doigt
  }
  zone.addEventListener('pointerdown', e => { e.preventDefault(); try{ zone.setPointerCapture(e.pointerId); }catch(_){} press(); });
  ['pointerup', 'pointercancel', 'lostpointercapture'].forEach(ev => zone.addEventListener(ev, () => { hold = false; }));
  const onKey = e => {
    if(![' ', 'ArrowUp', 'Enter', 'w', 'z'].includes(e.key)) return;
    e.preventDefault();
    if(e.type === 'keydown'){ if(!e.repeat) press(); } else hold = false;
  };
  api.listen('keydown', onKey); api.listen('keyup', onKey);
  api.pause = () => { hold = false; if(state === 'play') state = 'pause'; };
  api.resume = () => {};
  // en local seulement : sauter à une distance pour vérifier les zones (tests)
  if(['localhost', '127.0.0.1'].includes(location.hostname)) window.__helico = {frame: (dt, h) => { hold = h; if(h && state === 'ready'){ state = 'play'; } if(state === 'dead' && deadT > 1){ reset(0); state = 'play'; } update(dt); draw(); return state; }, step: (dt, h) => { hold = h; if(state === 'ready') state = 'play'; update(dt); }, jump: d => { dist = d; cave.forEach((c, k) => { cave[k] = column(); }); }, get state(){ const c = cave[Math.round((HX + cave.off) / SEG) + 6]; return {dist, zone: zoneAt(dist), y, vy, mid: c ? (c.t + c.b) / 2 : H / 2, top: c ? c.t : 0, bot: c ? c.b : H, rocks: rocks.map(r => ({...r})), hx: HX, state}; }};
  fit(); reset(); raf = requestAnimationFrame(loop);
  if(document.fonts) document.fonts.load('22px VT323').catch(() => {});
  return () => { cancelAnimationFrame(raf); ro.disconnect(); if(document.fullscreenElement === zone) document.exitFullscreen().catch(() => {}); };
}
