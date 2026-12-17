const L = require('./lib.js');
(async()=>{
  const {b,p} = await L.open('Snake', {'snake.js': s => s
    .replace("if(q.length) dir = q.shift();", "if(window.__ham){ dir = window.__ham(snake, food); } else if(q.length) dir = q.shift();")
    .replace("if(snake.length === W*H) return die();", "if(snake.length === W*H){ state = 'win'; clearTimeout(tid); status(); frame(); return; }")
    .replace("function frame(){", "function frame(){ window.__sn = {len: snake.length, score, state};")});
  await p.evaluate(() => {
    const W=16,H=15,N=W*H, ord=new Array(N);
    // cycle: row0 left->right, then columns from W-1 to 0 zigzag rows 1..H-1
    const path=[]; for(let x=0;x<W;x++) path.push([x,0]);
    for(let x=W-1;x>=0;x--){ const down=(W-1-x)%2===0; for(let k=1;k<H;k++){ const y=down?k:H-k; path.push([x,y]); } }
    path.forEach(([x,y],i)=>ord[y*W+x]=i);
    const P=(c)=>ord[c.y*W+c.x];
    window.__ham = (snake, food) => {
      const h=snake[0], ph=P(h), d=(c)=>(P(c)-ph+N)%N;
      const tail=snake[snake.length-1], dt=d(tail), df=d(food);
      const nbs=[[1,0],[-1,0],[0,1],[0,-1]].map(([dx,dy])=>({dx,dy,c:{x:(h.x+dx+W)%W,y:(h.y+dy+H)%H}}));
      const body=new Set(snake.map(c=>c.y*W+c.x));
      let best=null;
      for(const n of nbs){ if(body.has(n.c.y*W+n.c.x)) continue; const dn=d(n.c); if(dn===1 && !best) best=n;
        if(snake.length < N*0.55 && dn>1 && dn<=df && dn < dt - 6){ if(!best || d(best.c)<dn) best=n; } }
      if(!best) best = nbs.find(n=>d(n.c)===1);
      return {x:best.dx,y:best.dy};
    };
  });
  // start
  const r = L.recorder(p, '/tmp/rec/snake');
  for (let i=0;i<10;i++) await r.frame();
  await p.keyboard.press('ArrowRight');
  const t0=Date.now(); let i=0;
  while(true){
    if (i%5===0) global.__sc = await p.evaluate(()=>+document.querySelector('.sn-score b').textContent); if (i < 300 || global.__sc >= 2250) await r.frame(); else await r.frame(Math.min(20, 2 + Math.floor((i-300)/60)));
    i++;
    if (i % 50 === 0){ const st = await p.evaluate(()=>({score:+document.querySelector('.sn-score b').textContent})); console.log(i, JSON.stringify(st), (Date.now()-t0)/1000); if(st.score>=2360){ for(let k=0;k<45;k++) await r.frame(); break; } }
  }
  for (let k=0;k<30;k++) await r.frame();
  console.log('done', r.n);
  await b.close();
})();
