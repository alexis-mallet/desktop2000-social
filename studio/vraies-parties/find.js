const R=+process.argv[2]||16, C=+process.argv[3]||16, M=+process.argv[4]||40;
function nb(i){const r=i/C|0,c=i%C,o=[];for(let a=-1;a<=1;a++)for(let b=-1;b<=1;b++){if(!a&&!b)continue;const rr=r+a,cc=c+b;if(rr>=0&&rr<R&&cc>=0&&cc<C)o.push(rr*C+cc);}return o;}
function solve(mines,first){
  const n=mines.map((m,i)=>nb(i).filter(j=>mines[j]).length);
  const open=Array(R*C).fill(false), flag=Array(R*C).fill(false); const steps=[];
  function reveal(i){const st=[i];while(st.length){const j=st.pop();if(open[j]||flag[j])continue;open[j]=true;if(n[j]===0)for(const k of nb(j))if(!open[k])st.push(k);}}
  if(mines[first]||n[first]!==0) return null;
  reveal(first); steps.push(['o',first]);
  for(let it=0;it<500;it++){
    let prog=false;
    const cons=[];
    for(let i=0;i<R*C;i++){ if(!open[i]||!n[i])continue; const u=nb(i).filter(j=>!open[j]&&!flag[j]); if(!u.length)continue; const f=nb(i).filter(j=>flag[j]).length; cons.push({u,k:n[i]-f}); }
    for(const c of cons){ if(c.k===0){for(const j of c.u) if(!open[j]){ if(mines[j]) throw 'bad'; reveal(j); steps.push(['o',j]); prog=true;} } else if(c.k===c.u.length){ for(const j of c.u) if(!flag[j]){flag[j]=true;steps.push(['f',j]);prog=true;} } }
    if(prog) continue;
    // subset rule
    outer: for(const a of cons) for(const b of cons){ if(a===b)continue; if(a.u.every(x=>b.u.includes(x))){ const d=b.u.filter(x=>!a.u.includes(x)); if(!d.length) continue; const dk=b.k-a.k; if(dk===0){ for(const j of d){ if(mines[j]) throw 'bad2'; reveal(j); steps.push(['o',j]);} prog=true; break outer;} if(dk===d.length){ for(const j of d){ flag[j]=true; steps.push(['f',j]);} prog=true; break outer;} } }
    if(!prog) break;
  }
  const unk=[...Array(R*C).keys()].filter(i=>!open[i]&&!flag[i]);
  const left=M-flag.filter(Boolean).length;
  return {unk,left,steps};
}
for(let t=0;t<200000;t++){
  const first=(R>>1)*C+(C>>1);
  const mines=Array(R*C).fill(false); let k=0; while(k<M){const i=Math.random()*R*C|0; if(i!==first&&!mines[i]){mines[i]=true;k++;}}
  const s=solve(mines,first); if(!s) continue;
  if(s.unk.length===2&&s.left===1){ const [a,b]=s.unk; const adj=nb(a).includes(b); if(!adj) continue; console.log(JSON.stringify({R,C,M,first,mines:mines.map((m,i)=>m?i:-1).filter(i=>i>=0),unk:s.unk,mine:mines[a]?a:b,steps:s.steps})); process.exit(0); }
}
console.log('none');
