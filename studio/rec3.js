// node rec3.js <game> <seconds> <outdir> [warm_s] [click-mode]
const { chromium } = require('playwright');
const fs = require('fs');
const [game, secs, out, warm = '0'] = process.argv.slice(2);
(async () => {
  fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch();
  const ctx = await b.newContext({ viewport: { width: 360, height: 640 }, deviceScaleFactor: 3, isMobile: true, hasTouch: true, locale: 'fr-FR' });
  await ctx.addInitScript(() => { try { localStorage.setItem('recre:seen-' + location.search.slice(3), 'true'); for (const g of ['helico','chatapulte']) localStorage.setItem('recre:seen-' + g, 'true'); } catch (e) {} window.__autoplay = true; });
  const p = await ctx.newPage();
  p.on('pageerror', e => console.log('ERR', e.message));
  await p.goto('http://localhost:8420/?g=' + game);
  await p.waitForTimeout(2500);
  await p.evaluate(() => { window.__manual = true; window.__sfxLog = []; });
  const W = Math.round(parseFloat(warm) * 30), N = Math.round(parseFloat(secs) * 30);
  for (let i = 0; i < W + N; i++) {
    await p.evaluate(k => { window.__fi = k; window.__stage.frame(1 / 30); }, i - W);
    if (i >= W) await p.screenshot({ path: `${out}/f${String(i - W).padStart(4, '0')}.jpg`, type: 'jpeg', quality: 92 });
  }
  fs.writeFileSync(out + '/sfx.json', JSON.stringify(await p.evaluate(() => window.__sfxLog)));
  await b.close();
})();
