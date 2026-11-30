// node rec2.js helico <seconds> <outdir> [warmup_s]
const { chromium } = require('playwright');
const fs = require('fs');
const [game, secs, out, warm = '0', jump = '0'] = process.argv.slice(2);
(async () => {
  fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch();
  const ctx = await b.newContext({ viewport: { width: 360, height: 640 }, deviceScaleFactor: 3, isMobile: true, hasTouch: true, locale: 'fr-FR' });
  await ctx.addInitScript(() => { try { for (const g of ['helico', 'chatapulte']) localStorage.setItem('recre:seen-' + g, 'true'); } catch (e) {} });
  const p = await ctx.newPage();
  p.on('pageerror', e => console.log('ERR', e.message));
  p.on('framenavigated', f => { if (f === p.mainFrame()) console.log('NAV', f.url()); });
  await p.goto('http://localhost:8420/?g=' + game);
  await p.waitForTimeout(2500);
  await p.evaluate(() => { window.__manual = true; });
  // pilote automatique dans la page
  await p.evaluate(() => {
    window.__bot = () => {
      const s = window.__helico.state;
      let target = s.mid;
      const r = s.rocks.find(r => r.x + r.w > s.hx - 25 && r.x < s.hx + 110);
      if (r) { const up = r.y - s.top, dn = s.bot - (r.y + r.h); target = up > dn ? s.top + up / 2 : r.y + r.h + dn / 2; }
      return s.y > target - 2 + s.vy * 0.06;
    };
  });
  if (+jump) await p.evaluate(j => { window.__helico.frame(1/30, true); window.__helico.jump(j); }, +jump);
  const W = Math.round(parseFloat(warm) * 30), N = Math.round(parseFloat(secs) * 30);
  let deaths = 0;
  for (let i = 0; i < W + N; i++) {
    const st = await p.evaluate(() => window.__helico.frame(1 / 30, window.__bot()));
    if (st === 'dead') deaths++;
    if (i >= W) await p.screenshot({ path: `${out}/f${String(i - W).padStart(4, '0')}.jpg`, type: 'jpeg', quality: 92 });
  }
  console.log('dead frames', deaths, await p.evaluate(() => window.__helico.state.dist));
  await b.close();
})();
