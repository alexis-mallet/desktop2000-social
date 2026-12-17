const L = require('./lib.js');
(async()=>{
  const STOP = +process.argv[2] || 10060;
  const {b,p} = await L.open('Mission Tortue', {'helico.js': s => s
    .replace("const target = hold ? -175 : 185;", `if(window.__bot){
      if(dist > window.__bot){ hold = false; } else {
        const DT = 1/60, K = 48, SEGN = 8;
        const hit = (yy, xo) => { const x0 = HX - 13 + xo, x1 = HX + 15 + xo, y0 = yy - 7, y1 = yy + 4; let cl = 1e9;
          for(let k = Math.floor((x0 + cave.off) / SEG); k <= Math.ceil((x1 + cave.off) / SEG); k++){ const c = cave[k]; if(!c) continue; if(y0 < c.t || y1 > c.b) return -1; cl = Math.min(cl, y0 - c.t, c.b - y1); }
          for(const r of rocks){ if(x1 > r.x && x0 < r.x + r.w){ if(y1 > r.y && y0 < r.y + r.h) return -1; cl = Math.min(cl, Math.max(r.y - y1, y0 - r.y - r.h)); } }
          return cl; };
        let best = -1e18, act = false;
        for(let m = 0; m < 64; m++){
          let yy = y, v = vy, sc = 0, mincl = 1e9, alive = K;
          for(let k = 0; k < K; k++){ const h = (m >> Math.min(5, Math.floor(k / 8))) & 1; v += ((h ? -175 : 185) - v) * Math.min(1, DT * 9); yy += v * DT; const cl = hit(yy, speed * DT * (k + 1)); if(cl < 0){ alive = k; break; } mincl = Math.min(mincl, cl); }
          sc = alive * 1000 + Math.min(mincl, 30);
          if(sc > best){ best = sc; act = !!(m & 1); }
        }
        hold = act;
      } }
    const target = hold ? -175 : 185;`)
    .replace("status();\n  }\n  function update", "status();\n  }\n  function update")
    .replace("    status();\n  }", "    status(); window.__tt = {dist, state};\n  }")});
  const r = L.recorder(p, '/tmp/rec/tortue');
  for (let i=0;i<15;i++) await r.frame();
  await p.evaluate(s => { window.__bot = s; }, STOP);
  // start: tap canvas
  await p.evaluate(() => { const z = document.querySelector('.hc'); z.dispatchEvent(new PointerEvent('pointerdown',{bubbles:true,pointerId:1})); z.dispatchEvent(new PointerEvent('pointerup',{bubbles:true,pointerId:1})); });
  const ds=[]; let dead=0;
  while (r.n < 4000) { await r.frame(); const t = await p.evaluate(()=>window.__tt||{}); ds.push(t.dist||0); if (r.n%150===0) console.log(r.n, JSON.stringify(t)); if (t.state==='dead' && !dead) dead=r.n; if (dead && r.n-dead>60) break; }
  require('fs').writeFileSync('/tmp/rec/tortue_d.json', JSON.stringify(ds));
  console.log('done', r.n, dead);
  await b.close();
})();
