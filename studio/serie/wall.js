const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({viewport:{width:1404,height:2496}});
  await p.goto('https://desktop2000.com/', {waitUntil:'networkidle'});
  const svg = await p.evaluate(()=>document.querySelector('#wall').outerHTML);
  await p.setContent(`<html><body style="margin:0">${svg.replace('<svg','<svg style="width:1404px;height:2496px;display:block"')}</body></html>`);
  await p.screenshot({path:'/tmp/ep/wall_big.png'});
  require('fs').writeFileSync('/tmp/ep/wall.svg', svg);
  await b.close();
})();
