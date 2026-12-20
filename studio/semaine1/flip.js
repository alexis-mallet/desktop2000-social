const L = require('./lib.js');
const fs = require('fs');
(async()=>{
  const secs = +process.argv[2] || 16;
  const {b,p} = await L.open('Flipper', {'flipper.js': s => s.replace("function frame(t){", "function frame(t){ if(window.__bot) window.__bot({ball, keys, st: state, startCharge, release, inLane, charging});")});
  await p.evaluate(() => {
    let launchT = 0, hold = 0;
    window.__log = [];
    window.__bot = (o) => {
      const bl = o.ball; if(!bl) return;
      if(o.inLane() && !o.charging && launchT === 0){ o.startCharge(); launchT = 1; }
      else if(launchT > 0){ launchT++; if(launchT > 55){ o.release(); launchT = 0; } }
      const near = bl.y > 430 && bl.vy > 40;
      if(hold > 0){ hold--; }
      else {
        o.keys.L = near && bl.x < 165;
        o.keys.R = near && bl.x > 137 && bl.x < 266;
        if(o.keys.L || o.keys.R) hold = 8;
      }
      window.__log.push([Math.round(bl.x), Math.round(bl.y)]);
    };
  });
  const r = L.recorder(p, '/tmp/rec/flip', 30);
  for (let i=0;i<secs*30;i++) await r.frame();
  const info = await p.evaluate(() => document.querySelector('.status, .statusbar')?.innerText || document.body.innerText.slice(-200));
  console.log(r.n, info.replace(/\n/g,' | ').slice(0,200));
  await b.close();
})();
