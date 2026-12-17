const L = require('./lib.js');
const S = require('/tmp/ms/sol16.json');
(async()=>{
  const ending = process.argv[2] || 'boom';
  const {b,p} = await L.open('Démineur', {'demineur.js': s => s
    .replace("function plantNow(safe){", "function plantNow(safe){ if(window.__mines){ window.__mines.forEach(i => cells[i].mine = true); cells.forEach((c, i) => c.n = nb(i).filter(j => cells[j].mine).length); return; }")});
  await p.evaluate(m => { window.__mines = m; }, S.mines);
  await p.evaluate(() => [...document.querySelectorAll('button')].find(b => b.textContent.trim()==='Intermédiaire').click());
  await p.clock.runFor(500);
  const r = L.recorder(p, '/tmp/rec/ms_' + ending);
  const cell = i => `.ms-grid .cell[data-i="${i}"]`;
  const open = i => p.evaluate(s => { const e = document.querySelector(s); e.dispatchEvent(new PointerEvent('pointerdown',{bubbles:true,pointerType:'mouse',button:0})); e.dispatchEvent(new PointerEvent('pointerup',{bubbles:true,pointerType:'mouse'})); e.click(); }, cell(i));
  const flag = i => p.evaluate(s => { const e = document.querySelector(s); e.dispatchEvent(new PointerEvent('pointerdown',{bubbles:true,pointerType:'mouse',button:2})); e.dispatchEvent(new MouseEvent('contextmenu',{bubbles:true,cancelable:true})); e.dispatchEvent(new PointerEvent('pointerup',{bubbles:true,pointerType:'mouse'})); }, cell(i));
  for (let i=0;i<15;i++) await r.frame();
  for (const [k,i] of S.steps){ if(k==='o') await open(i); else await flag(i); await r.skip(650); await r.frame(1); }
  // stuck: 50/50
  for (let i=0;i<90;i++) await r.frame();
  const [a,c] = S.unk; const target = ending==='boom' ? S.mine : (S.mine===a?c:a);
  await open(target);
  for (let i=0;i<90;i++) await r.frame();
  const box = await p.locator(cell(a)).boundingBox(), box2 = await p.locator(cell(c)).boundingBox();
  console.log(JSON.stringify({frames:r.n, a:box, b:box2, steps:S.steps.length}));
  await b.close();
})();
