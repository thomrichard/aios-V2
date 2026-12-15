/* SM4RT Bureau: the home page (/bureau/, and / with "accueil": "bureau" in os-config.json). What is on the desk this
   morning, read from bureau/ through /local/bureau: what waits for your answer (the Outbox, the questions of the tidying,
   the comments left on fiches, the active projects with an open point), the latest point du jour, written each night,
   and the open points of the active projects (the paused ones wait for the weekly review). Nothing is written here: a
   click opens the file above the page (assets/calque.js), or the tab that answers it. */
(() => {
  'use strict';
  const $ = id => document.getElementById(id);
  const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const pluriel = (n, un, plusieurs) => (n > 1 ? plusieurs : un);
  const dateDe = key => { const [y, m, d] = String(key).split('-').map(Number); return new Date(y, m - 1, d); };
  const jour = key => dateDe(key).toLocaleDateString('fr-FR', { weekday: 'long', day: 'numeric', month: 'long' });
  let D = null;

  const ouvrir = chemin => { if (chemin) window.SM4RTCalque.ouvrir(chemin, charge); };
  /* a link of a file, read from the file's own folder: a fiche opens above the page, an address opens as it is */
  function cible(href, depuis) {
    if (!href || /^[a-z]+:/i.test(href) || href.startsWith('#')) return null;
    let h = href.split('#')[0]; try { h = decodeURIComponent(h); } catch (_) { }
    if (h.startsWith('/')) return h.slice(1);
    const parts = depuis.split('/').slice(0, -1);
    for (const p of h.split('/')) { if (p === '..') parts.pop(); else if (p && p !== '.') parts.push(p); }
    return parts.join('/');
  }
  function rendu(el, texte, depuis) {
    el.innerHTML = window.marked ? marked.parse(texte) : '<pre>' + esc(texte) + '</pre>';
    el.querySelectorAll('a[href]').forEach(a => {
      const c = cible(a.getAttribute('href'), depuis);
      if (c) { a.dataset.chemin = c; a.removeAttribute('href'); a.setAttribute('role', 'link'); a.tabIndex = 0; } else { a.target = '_blank'; a.rel = 'noopener'; }
    });
    /* the heading of each project in the open points is its file: it opens too */
    el.querySelectorAll('h3').forEach(h => { const t = h.textContent.trim(); if (/^[\w./-]+\.md$/.test(t)) h.innerHTML = `<a role="link" tabindex="0" data-chemin="${esc(t)}">${esc(t.replace(/^projets\//, '').replace(/\.md$/, ''))}</a>`; });
  }
  document.addEventListener('click', e => { const a = e.target.closest('[data-chemin]'); if (a) { e.preventDefault(); ouvrir(a.dataset.chemin); } });
  document.addEventListener('keydown', e => { if (e.key === 'Enter' && e.target.dataset && e.target.dataset.chemin) ouvrir(e.target.dataset.chemin); });

  function tuiles(d) {
    const c = d.commentaires || [], po = d.pointsOuverts || {};
    const l = [
      { n: d.outbox || 0, t: pluriel(d.outbox, 'fichier à valider', 'fichiers à valider'), va: () => { location.href = '/outbox/'; } },
      { n: d.questions || 0, t: pluriel(d.questions, 'question du rangement', 'questions du rangement'), va: () => ouvrir('bureau/questions.md') },
      { n: c.length, t: pluriel(c.length, 'commentaire sur une fiche', 'commentaires sur tes fiches'), va: () => { location.href = '/fichiers/' + (c.length === 1 && c[0].fiche ? '?f=' + encodeURIComponent(c[0].fiche) : ''); } },
      { n: po.projets || 0, t: pluriel(po.projets, 'projet actif avec un point ouvert', 'projets actifs avec un point ouvert'), va: () => $('ouverts').scrollIntoView({ behavior: 'smooth' }) }
    ];
    const box = $('tuiles'); box.innerHTML = '';
    for (const x of l) {
      const b = document.createElement('button'); b.type = 'button'; b.className = 'tuile panneau ' + (x.n ? 'chaud' : 'calme');
      b.innerHTML = `<b>${x.n}</b><span>${esc(x.t)}</span>`; b.onclick = x.va; box.append(b);
    }
  }

  function dessine(d) {
    $('sous').textContent = `${jour(d.aujourdhui).replace(/^./, c => c.toUpperCase())}. Le point de la nuit, ce qui attend ta réponse et tes projets en cours.`;
    tuiles(d);
    const p = d.point, avis = $('avis');
    avis.hidden = !p || p.date === d.aujourdhui;
    if (p && p.date !== d.aujourdhui) avis.textContent = `Pas encore de point aujourd’hui : voici celui du ${jour(p.date)}. Le rangement l’écrit chaque nuit.`;
    $('point-titre').textContent = p ? 'Le point du jour · ' + dateDe(p.date).toLocaleDateString('fr-FR', { day: 'numeric', month: 'long' }) : 'Le point du jour';
    $('point-ouvrir').hidden = !p; $('point-ouvrir').onclick = () => ouvrir(p && p.chemin);
    if (p) rendu($('point-corps'), p.texte, p.chemin);
    else $('point-corps').innerHTML = '<p class="vide">Pas encore de point du jour. Le rangement l’écrit chaque nuit dans <code>bureau/points/</code>.</p>';
    const po = d.pointsOuverts || {};
    $('ouverts-ouvrir').hidden = !po.texte; $('ouverts-ouvrir').onclick = () => ouvrir(po.chemin);
    if (po.texte) rendu($('ouverts-corps'), po.texte, po.chemin);
    else $('ouverts-corps').innerHTML = '<p class="vide">Aucun point ouvert sur un projet actif.</p>';
  }

  async function charge() {
    let d;
    try { const r = await fetch('/local/bureau', { cache: 'no-store' }); d = await r.json(); }
    catch (e) { d = { error: 'L’OS ne répond pas. Tourne-t-il (node server.js) ?' }; }
    if (d.error) { $('sous').textContent = d.error; return; }
    D = d; dessine(d);
  }
  document.addEventListener('visibilitychange', () => { if (!document.hidden && D) charge(); });
  charge();
})();
