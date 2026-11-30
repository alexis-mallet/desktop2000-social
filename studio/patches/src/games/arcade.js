/* ---------- Outils communs des jeux d'arcade sur canvas (Gratte-ciel, Coupe-légumes, Saute-nuages…) ----------
   stage(api, {w, h, cls, label}) crée le canvas (dessiné en 2× pour rester net), et renvoie :
     ctx, W, H        le contexte et les dimensions logiques du terrain
     toLocal(e)       position d'un événement de pointeur dans le terrain
     start(update, draw)  lance la boucle : update(dt en secondes, déjà multiplié par la vitesse des Réglages), puis draw()
     stop()           arrête la boucle (à appeler dans le nettoyage du jeu)
     paused           vrai quand la fenêtre n'est plus au premier plan (le jeu peut aussi le changer avec setPaused)
     panel(lines)     cartouche de texte au milieu de l'écran (titre jaune, lignes claires)
   Styles : .arc (src/styles.css) ; la taille suit la fenêtre, plein écran sur téléphone. */
import { $ } from '../core/store.js';
import { gameSpeed } from '../core/settings.js';

// Anciens navigateurs sans roundRect : un rectangle simple plutôt qu'une erreur à chaque image
if(typeof CanvasRenderingContext2D !== 'undefined' && !CanvasRenderingContext2D.prototype.roundRect) CanvasRenderingContext2D.prototype.roundRect = function(x, y, w, h){ this.rect(x, y, w, h); };

export function stage(api, {w = 360, h = 560, cls = '', label = ''} = {}){
  api.body.innerHTML = `<div class="arc ${cls}"><div class="arc-fit" style="--ar:${w / h};--aw:${w}"><canvas width="${w * 2}" height="${h * 2}" aria-label="${label}"></canvas></div></div>`;
  const cv = $('canvas', api.body), ctx = cv.getContext('2d');
  ctx.setTransform(2, 0, 0, 2, 0, 0);
  let raf = 0, last = 0, paused = false;
  const s = {
    cv, ctx, W: w, H: h,
    get paused(){ return paused; },
    setPaused(v){ paused = !!v; last = 0; },
    toLocal(e){ const r = cv.getBoundingClientRect(); return {x: (e.clientX - r.left) * w / r.width, y: (e.clientY - r.top) * h / r.height}; },
    start(update, draw){
      cancelAnimationFrame(raf);
      window.__stage = {frame: dt => { if(!paused) update(dt); draw(); }};
      const loop = t => { raf = requestAnimationFrame(loop); if(window.__manual) return; const dt = Math.min(.034, (t - (last || t)) / 1000) * gameSpeed(); last = t; if(!paused) update(dt); draw(); };
      raf = requestAnimationFrame(loop);
    },
    stop(){ cancelAnimationFrame(raf); },
    panel(lines, alpha = 1){
      ctx.save(); ctx.globalAlpha = alpha; const hh = 30 + lines.length * 26;
      ctx.fillStyle = 'rgba(8,14,30,.86)'; ctx.fillRect(26, h / 2 - hh / 2, w - 52, hh);
      ctx.strokeStyle = 'rgba(255,255,255,.25)'; ctx.lineWidth = 2; ctx.strokeRect(27, h / 2 - hh / 2 + 1, w - 54, hh - 2);
      ctx.textAlign = 'center'; ctx.textBaseline = 'alphabetic';
      lines.forEach((l, i) => { ctx.fillStyle = i ? '#dbeeff' : '#ffd23f'; ctx.font = (i ? 20 : 30) + 'px VT323, monospace'; ctx.fillText(l, w / 2, h / 2 - hh / 2 + 36 + i * 26, w - 70); });
      ctx.restore();
    }
  };
  api.pause = () => { paused = true; };
  api.resume = () => { paused = false; last = 0; };
  if(document.fonts) document.fonts.load('20px VT323').catch(() => {});
  return s;
}
// Tirage reproductible (pour des décors identiques d'une image à l'autre)
export const seeded = n => { let h = (n * 2654435761) >>> 0; return () => { h = Math.imul(h ^ (h >>> 15), 2246822507) >>> 0; h = Math.imul(h ^ (h >>> 13), 3266489909) >>> 0; return ((h ^= h >>> 16) >>> 0) / 4294967296; }; };
export const coarse = () => matchMedia('(pointer:coarse)').matches;
