const L = require('./lib.js');
(async()=>{
  const N = +process.argv[2] || 100, MAXF = +process.argv[3] || 99999;
  const {b,p} = await L.open('Gratte-ciel', {'tour.js': s => s
    .replace("mover.x += mover.dir * speed() * dt;", "const px0 = mover.x; mover.x += mover.dir * speed() * dt; if(window.__auto){ const top = floors[floors.length-1], n = floors.length-1; if(n < window.__auto){ if((px0 - top.x) * (mover.x - top.x) <= 0){ mover.x = top.x + (window.__messy ? (Math.random()<.5?-1:1)*(3+Math.random()*Math.max(2,top.w*0.09)) : (Math.random()*4-2)); drop(); } } else if(mover.dir>0 && mover.x > top.x + top.w - 1){ mover.x = top.x + top.w - 1; drop(); } } if(!mover) return;")
    .replace("cam += (target - cam) * Math.min(1, dt * 5);", "cam += (target - cam) * Math.min(1, dt * 5); window.__tour = {n: floors.length-1, state};")});
  const r = L.recorder(p, '/tmp/rec/tour');
  const t0 = Date.now();
  for (let i=0;i<20;i++) await r.frame();
  await p.evaluate(n => { window.__auto = n; window.__messy = true; }, N);
  let over = 0;
  const ns=[]; while (r.n < MAXF) { await r.frame(); ns.push(await p.evaluate(()=>window.__tour.n + (window.__tour.state==='over'?1000:0))); if (r.n % 30 === 0){ const st = await p.evaluate(()=>window.__tour); if (r.n % 300 === 0) console.log(r.n, JSON.stringify(st), (Date.now()-t0)/1000); if (st.state==='over' && !over) over = r.n; if (over && r.n - over > 75) break; } }
  console.log('done', r.n, (Date.now()-t0)/1000); require('fs').writeFileSync('/tmp/rec/tour_n.json', JSON.stringify(ns));
  await b.close();
})();
