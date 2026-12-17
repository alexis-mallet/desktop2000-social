const { chromium } = require('playwright');
const fs = require('fs');
exports.open = async function(game, patches = {}, opts = {}){
  const b = await chromium.launch();
  const ctx = await b.newContext({ viewport:{width:540,height:960}, deviceScaleFactor:2, isMobile:true, hasTouch:true, locale:'fr-FR'});
  for (const [mod, fn] of Object.entries(patches)) {
    await ctx.route('**/src/games/' + mod, async route => {
      let body = fs.readFileSync('/tmp/site/' + mod, 'utf8'); body = fn(body);
      await route.fulfill({ status: 200, body, contentType: 'text/javascript' });
    });
  }
  const p = await ctx.newPage();
  if (opts.init) await p.addInitScript(opts.init);
  await p.clock.install();
  await p.goto('https://desktop2000.com/', {waitUntil:'networkidle', timeout:60000});
  await p.getByText('Refuser').click();
  await p.getByText('Jouer').first().click();
  await p.waitForTimeout(1500);
  await p.getByText(game, {exact:true}).first().click();
  await p.waitForTimeout(1500);
  const go = p.getByText('C’est parti !'); if (await go.count()) { await go.first().click(); await p.waitForTimeout(800); }
  await p.clock.pauseAt(Date.now() + 1000*3600*24);
  return { b, ctx, p };
};
// deterministic recorder: call frame() to advance 1/fps and save a screenshot
exports.recorder = function(p, dir, fps = 30){
  fs.rmSync(dir, {recursive:true, force:true}); fs.mkdirSync(dir, {recursive:true});
  let n = 0;
  return {
    get n(){ return n; },
    async frame(k = 1){ await p.clock.runFor(1000/fps * k); await p.screenshot({path:`${dir}/f${String(n++).padStart(6,'0')}.jpg`, type:'jpeg', quality:90}); },
    async skip(ms){ await p.clock.runFor(ms); },
  };
};
