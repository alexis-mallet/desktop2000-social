const L = require('./lib.js');
(async()=>{
  const secs = +process.argv[2] || 16;
  const {b,p} = await L.open('Casse-briques', {'briques.js': s => s.replace("function frame(t){", "function frame(t){ if(paddle && balls && balls.length){ const bl = balls.reduce((a,c)=> c.y>a.y?c:a); if(bl.stuck && state==='play'){ if(!window.__w) window.__w=0; if(++window.__w>20){ window.__w=0; launch(); } } const tx = bl.x - paddle.w/2 + (Math.sin(t/700)*paddle.w*0.3); paddle.x = clampX(paddle.x + (tx-paddle.x)*0.35); }")});
  const r = L.recorder(p, '/tmp/rec/brk', 30);
  for (let i=0;i<secs*30;i++) await r.frame();
  console.log(r.n, (await p.evaluate(()=>document.body.innerText)).match(/Score[^\n]*/g));
  await b.close();
})();
