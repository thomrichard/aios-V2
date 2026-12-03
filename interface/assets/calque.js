/* SM4RT calque: opens a file above the page you are on, so you stay in its context (the Outbox, Projets).
   The file shows in the page Fichiers, in a frame (/fichiers/?f=<path>&calque=1): no menu, no list, a « Fermer » button.
   It closes with that button, Échap, or a click beside it; Fichiers asks first if the file has unsaved changes.
   A page uses it with <script src="../assets/calque.js"></script> and SM4RTCalque.ouvrir(chemin, quandFerme). */
(() => {
  'use strict';
  let boite = null, cadre = null, quandFerme = null;
  const style = document.createElement('style');
  style.textContent = `
#calque{position:fixed;inset:0;z-index:60;display:flex;align-items:stretch;justify-content:flex-end;background:rgba(0,0,0,.45);animation:calque-fond .16s ease-out}
#calque iframe{width:min(920px,calc(100% - 48px));height:100%;border:0;border-left:1px solid var(--bord-fort);background:var(--fond);box-shadow:-24px 0 48px rgba(0,0,0,.35);animation:calque-entre .2s ease-out}
@media (max-width:700px){#calque iframe{width:100%}}
@keyframes calque-fond{from{opacity:0}}
@keyframes calque-entre{from{transform:translateX(40px);opacity:0}}
@media (prefers-reduced-motion:reduce){#calque,#calque iframe{animation:none}}`;
  document.head.append(style);

  function fermer() {
    if (!boite) return;
    boite.remove(); boite = cadre = null;
    const f = quandFerme; quandFerme = null;
    if (f) f();
  }
  /* Fichiers decides: it closes at once, or asks first about unsaved changes */
  const demander = () => { if (cadre) cadre.contentWindow.postMessage({ type: 'calque-fermer-demande' }, location.origin); };

  function ouvrir(chemin, rappel) {
    if (!chemin) return;
    if (boite) fermer();
    quandFerme = rappel || null;
    boite = document.createElement('div');
    boite.id = 'calque'; boite.setAttribute('role', 'dialog'); boite.setAttribute('aria-modal', 'true'); boite.setAttribute('aria-label', 'Fiche ' + chemin.split('/').pop());
    cadre = document.createElement('iframe');
    cadre.src = '/fichiers/?calque=1&f=' + encodeURIComponent(chemin);
    cadre.title = chemin;
    boite.append(cadre);
    boite.addEventListener('click', e => { if (e.target === boite) demander(); });
    document.body.append(boite);
    cadre.addEventListener('load', () => { try { cadre.contentWindow.focus(); } catch (_) { } });
  }

  addEventListener('message', e => {
    if (!cadre || e.source !== cadre.contentWindow || e.origin !== location.origin) return;
    if (e.data && e.data.type === 'calque-fermer') fermer();
  });
  /* capture: Échap closes the calque before the page reads it (the page would go back home) */
  addEventListener('keydown', e => { if (e.key === 'Escape' && boite) { e.preventDefault(); e.stopImmediatePropagation(); demander(); } }, true);

  window.SM4RTCalque = { ouvrir, fermer: demander, ouvert: () => !!boite };
})();
