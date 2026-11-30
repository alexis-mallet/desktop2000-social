// node rec.js <game> <seconds> <outdir> [skipSeconds]
const { chromium } = require('playwright');
const fs = require('fs');
const [game, secs, out, skip = '0'] = process.argv.slice(2);
(async () => {
  fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch();
  const ctx = await b.newContext({ viewport: { width: 360, height: 640 }, deviceScaleFactor: 3, isMobile: true, hasTouch: true, locale: 'fr-FR' });
  const p = await ctx.newPage();
  p.on('pageerror', e => console.log('ERR', e.message));
  await p.clock.install();
  await p.addInitScript(() => { window.__autoplay = true; for (const g of ['helico','chatapulte']) localStorage.setItem('recre:seen-' + g, 'true'); localStorage.setItem('recre:boot-seen', 'true'); });
  await p.goto('http://localhost:8420/?g=' + game);
  const btn = p.getByRole('button', { name: /parti/i });
  for (let k = 0; k < 60 && !(await btn.count()); k++) await p.clock.runFor(200);
  if (await btn.count()) await btn.first().click();
  await p.clock.runFor(500);
  let deaths = 0;
  let holding = false;
  await p.mouse.move(180, 400);
  const setHold = async h => { if (h === holding) return; holding = h; if (h) await p.mouse.down(); else await p.mouse.up(); };
  let wasDead = false;
  const N = Math.round(parseFloat(secs) * 30), S = Math.round(parseFloat(skip) * 30);
  for (let i = 0; i < S + N; i++) {
    if (game === 'helico') {
      const s = await p.evaluate(() => window.__helico && window.__helico.state);
      if (s) {
        let target = s.mid;
        const r = s.rocks.find(r => r.x + r.w > s.hx - 20 && r.x < s.hx + 120);
        if (r) { const up = r.y - s.top, dn = s.bot - (r.y + r.h); target = up > dn ? s.top + up / 2 : r.y + r.h + dn / 2; }
        await setHold(s.state !== 'play' ? true : s.y > target - 2);
        if (s.state === 'dead' && !wasDead) deaths++; wasDead = s.state === 'dead';
        if (s.state === 'dead') { await setHold(false); const rb = p.getByRole('button', { name: /Rejouer/i }); if (await rb.count()) await rb.first().click(); }
      }
    }
    await p.clock.runFor(1000 / 30);
    if (i >= S) await p.screenshot({ path: `${out}/f${String(i - S).padStart(4, '0')}.jpg`, type: 'jpeg', quality: 92 });
  }
  console.log('deaths', deaths);
  await b.close();
})();
