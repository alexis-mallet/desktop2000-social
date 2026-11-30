// node rec_stage.js <game> <seconds> <outdir> [seed]
// Joue automatiquement un jeu « arcade » de Desktop 2000, image par image (temps maîtrisé), et enregistre des JPG 1080x1920.
const { chromium } = require('playwright');
const fs = require('fs');
const [game, secs, out, seedArg = '1'] = process.argv.slice(2);
let seed = +seedArg;
const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
(async () => {
  fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch();
  const ctx = await b.newContext({ viewport: { width: 360, height: 640 }, deviceScaleFactor: 3, isMobile: false, hasTouch: false, locale: 'fr-FR' });
  await ctx.addInitScript(g => { try { localStorage.setItem('recre:seen-' + g, 'true'); } catch (e) {} }, game);
  const p = await ctx.newPage();
  p.on('pageerror', e => console.log('ERR', e.message));
  await p.goto('http://localhost:8420/?g=' + game);
  await p.waitForTimeout(2500);
  const box = await p.evaluate(() => { const c = document.querySelector('.win canvas') || document.querySelector('canvas'); const r = c.getBoundingClientRect(); return { x: r.left, y: r.top, w: r.width, h: r.height }; });
  await p.evaluate(() => { window.__manual = true; window.__sfxLog = []; });
  const N = Math.round(parseFloat(secs) * 30);
  const P = (fx, fy) => [box.x + box.w * fx, box.y + box.h * fy];
  let held = null;
  const press = async k => { await p.keyboard.press(k); };
  const hold = async k => { if (held === k) return; if (held) await p.keyboard.up(held); held = k; if (k) await p.keyboard.down(k); };
  // démarrage : un clic au centre + Espace
  await p.mouse.click(...P(0.5, 0.5)); await p.keyboard.press(' ').catch(() => {});
  for (let i = 0; i < N; i++) {
    const t = i / 30;
    if (game === 'legumes') {
      const a = t * 2.1, x = 0.5 + 0.42 * Math.sin(a * 1.7), y = 0.55 + 0.3 * Math.sin(a * 2.9 + 1);
      await p.mouse.move(...P(x, y), { steps: 2 });
      if (i % 90 === 0) await p.mouse.down(); if (i % 90 === 45) await p.mouse.up();
    } else if (game === 'course') {
      if (i % 22 === 0) await press(rnd() < .5 ? 'ArrowLeft' : 'ArrowRight');
      if (i % 37 === 15) await press('ArrowUp');
    } else if (game === 'croque') {
      if (i % 14 === 0) await press(['ArrowLeft', 'ArrowRight', 'ArrowUp', 'ArrowDown'][Math.floor(rnd() * 4)]);
    } else if (game === 'saut') {
      if (i % 18 === 0) await hold(rnd() < .5 ? 'ArrowLeft' : 'ArrowRight');
    } else if (game === 'tour') {
      if (i % 26 === 13) await p.mouse.click(...P(0.5, 0.6));
    } else if (game === 'pingpong') {
      await p.mouse.move(...P(0.5 + 0.35 * Math.sin(t * 2.3), 0.85));
    }
    if (i % 10 === 0) { const rb = p.getByRole('button', { name: /Rejouer/i }); if (await rb.count()) { await rb.first().click().catch(() => {}); await p.mouse.move(...P(0.5, 0.5)); } }
    await p.evaluate(k => { window.__fi = k; window.__stage && window.__stage.frame(1 / 30); }, i);
    await p.screenshot({ path: `${out}/f${String(i).padStart(4, '0')}.jpg`, type: 'jpeg', quality: 90 });
  }
  fs.writeFileSync(out + '/sfx.json', JSON.stringify(await p.evaluate(() => window.__sfxLog || [])));
  await b.close();
})();
