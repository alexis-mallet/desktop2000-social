const L = require('./lib.js');
const games = ['Solitaire','Démineur','Spider','Snake','Casse-briques','Mahjong','Échecs','Bataille navale','Pendu','Envahisseurs','Croque-pixels','Dames'];
(async()=>{
  await Promise.all([0,1,2].map(async w => {
    for (let k=w;k<games.length;k+=3){
      const g=games[k];
      try{
        const {b,p} = await L.open(g);
        await p.clock.runFor(1500);
        await p.screenshot({path:`/tmp/d2k/g${String(k).padStart(2,'0')}.jpg`, type:'jpeg', quality:92});
        await b.close();
      }catch(e){ console.log('fail',g,e.message.slice(0,80)); }
    }
  }));
})();
