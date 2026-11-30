/* ---------- Sons 8-bit (Web Audio) ---------- */
import { store } from './store.js';
import { settings } from './settings.js';

export const SFX = (() => {
  let ctx = null, on = store.get('sound', true);
  function ac(){
    if(!ctx){ const A = window.AudioContext || window.webkitAudioContext; if(!A) return null; ctx = new A(); }
    if(ctx.state === 'suspended') ctx.resume();
    return ctx;
  }
  function tone(f, dur, type='square', vol=.05, slide=0, delay=0){
    const c = ac(); if(!c) return;
    const t = c.currentTime + delay, o = c.createOscillator(), g = c.createGain();
    o.type = type; o.frequency.setValueAtTime(f, t);
    if(slide) o.frequency.exponentialRampToValueAtTime(Math.max(30, f*slide), t + dur);
    g.gain.setValueAtTime(Math.max(.0001, vol * settings.volume), t); g.gain.exponentialRampToValueAtTime(.0001, t + dur);
    o.connect(g).connect(c.destination); o.start(t); o.stop(t + dur + .02);
  }
  function noise(dur, vol){
    const c = ac(); if(!c) return;
    const b = c.createBuffer(1, c.sampleRate*dur, c.sampleRate), d = b.getChannelData(0);
    for(let i=0;i<d.length;i++) d[i] = (Math.random()*2-1) * (1 - i/d.length);
    const s = c.createBufferSource(), g = c.createGain(), f = c.createBiquadFilter();
    f.type = 'lowpass'; f.frequency.value = 1200; g.gain.value = vol * settings.volume;
    s.buffer = b; s.connect(f).connect(g).connect(c.destination); s.start();
  }
  const P = {
    click:()=>tone(900,.03,'square',.03),
    open:()=>{ tone(523,.06,'square',.035); tone(784,.08,'square',.035,1,.06); },
    card:()=>tone(520,.05,'triangle',.08,.6),
    flip:()=>tone(300,.05,'square',.035,1.8),
    flag:()=>tone(1200,.04,'square',.03),
    bounce:()=>tone(420,.04,'square',.04),
    hit:()=>tone(660,.06,'square',.05),
    brick:()=>tone(880,.05,'square',.04,1.2),
    bumper:()=>tone(1300,.07,'square',.045,.5),
    launch:()=>tone(180,.25,'sawtooth',.05,4),
    eat:()=>{ tone(660,.05,'square',.05); tone(990,.07,'square',.05,1,.05); },
    point:()=>tone(220,.2,'square',.05,.8),
    die:()=>tone(400,.4,'sawtooth',.05,.25),
    line:()=>[660,880,1100].forEach((f,i)=>tone(f,.08,'square',.045,1,i*.06)),
    win:()=>[523,659,784,1047].forEach((f,i)=>tone(f,.14,'square',.045,1,i*.11)),
    // trophée : petite cloche, puis scintillement
    trophy:()=>{ [784,988,1319].forEach((f,i)=>tone(f,.5,'triangle',.06,1,i*.09)); [2093,2637].forEach((f,i)=>tone(f,.12,'sine',.03,1,.32+i*.07)); },
    // nouveau niveau atteint : montée rapide
    level:()=>[440,554,659,880,1109].forEach((f,i)=>tone(f,.09,'square',.04,1,i*.055)),
    lose:()=>[392,311,262].forEach((f,i)=>tone(f,i===2?.35:.15,'square',.045,1,i*.16)),
    boom:()=>{ noise(.45,.25); tone(120,.4,'sawtooth',.07,.3); },
    startup:()=>[392,523,659,784,1047].forEach((f,i)=>tone(f,.35,'triangle',.06,1,i*.13)),
    shutdown:()=>[784,659,523,392].forEach((f,i)=>tone(f,.4,'triangle',.06,1,i*.16))
  };
  const VIB = {hit: 15, bumper: 20, brick: 12, boom: [60, 40, 120], die: [80, 50, 80], lose: [120, 60, 200], win: [30, 40, 30, 40, 60], line: 25};
  return {
    play(n){
      if(window.__sfxLog) window.__sfxLog.push([window.__fi || 0, n]);
      if(on && P[n] && settings.volume > 0) try{ P[n](); }catch(e){}
      // vibrations courtes sur téléphone pour les chocs et les fins de partie
      if(settings.vibrate && VIB[n] && navigator.vibrate) try{ navigator.vibrate(VIB[n]); }catch(e){}
    },
    get on(){ return on; },
    toggle(){ on = !on; store.set('sound', on); if(on) ac(); return on; }
  };
})();
