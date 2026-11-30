const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 360, height: 640 }, deviceScaleFactor: 3, isMobile: true, hasTouch: true });
  p.on('pageerror', e => console.log('ERR', e.message));
  for (const g of ['helico', 'chatapulte']) {
    await p.goto('http://localhost:8420/?g=' + g, { waitUntil: 'networkidle' });
    await p.waitForTimeout(2500);
    await p.screenshot({ path: '/home/claude/px/g_' + g + '.png' });
  }
  await b.close();
})();
