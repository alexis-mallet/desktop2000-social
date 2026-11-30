const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch();
  const ctx = await b.newContext({ viewport: { width: 360, height: 640 }, deviceScaleFactor: 1, isMobile: true, hasTouch: true, locale: 'fr-FR' });
  const p = await ctx.newPage();
  await p.clock.install();
  await p.goto('http://localhost:8420/?g=helico');
  await p.clock.runFor(2500);
  const btn = p.getByRole('button', { name: /parti/i });
  console.log('btn', await btn.count());
  if (await btn.count()) await btn.first().click();
  await p.clock.runFor(300);
  for (let i = 0; i < 40; i++) {
    const s = await p.evaluate(() => window.__helico && window.__helico.state);
    console.log(i, s && [s.state, Math.round(s.y), Math.round(s.mid), Math.round(s.top), Math.round(s.bot), Math.round(s.dist), s.rocks.length]);
    await p.clock.runFor(1000/30);
  }
  await b.close();
})();
