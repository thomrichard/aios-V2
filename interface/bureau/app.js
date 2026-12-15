/* SM4RT Bureau: the home page (/bureau/, and / with "accueil": "bureau" in os-config.json). What is on the desk this
   morning, read from bureau/ through /local/bureau: what waits for your answer (the Outbox, the questions of the tidying,
   the comments left on fiches, the projects under way), those projects with their next step, the fiches not validated
   yet (touched in the last 7 days, the rest behind « Voir tout »), grouped by project, with the file each one describes
   (a picture, a PDF, a page), the latest point du jour, written each night, and the open points of the active projects
   (the paused ones wait for the weekly review). What is validated is put away: it is not here. Nothing is written
   here: a click opens the fiche above the page (assets/calque.js), or the tab that answers it. */
(() => {
  'use strict';
  const $ = id => document.getElementById(id);
  const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const pluriel = (n, un, plusieurs) => (n > 1 ? plusieurs : un);
  const dateDe = key => { const [y, m, d] = String(key).split('-').map(Number); return new Date(y, m - 1, d); };
  const jour = key => dateDe(key).toLocaleDateString('fr-FR', { weekday: 'long', day: 'numeric', month: 'long' });
  let D = null, tout = false;
  const RECENT = 7;
  const ilya = key => { const j = Math.round((dateDe(D.aujourdhui) - dateDe(key)) / 864e5); return j <= 0 ? 'aujourd’hui' : j === 1 ? 'hier' : 'il y a ' + j + ' j'; };
  const QUOI = [[/\.(png|jpe?g|gif|webp|svg|avif)$/i, 'l’image'], [/\.pdf$/i, 'le PDF'], [/\.html?$/i, 'la page'], [/\.(mp4|mov|webm|m4v)$/i, 'la vidéo'], [/\.(mp3|wav|m4a)$/i, 'le son']];
  const quoi = nom => (QUOI.find(([r]) => r.test(nom)) || [0, 'le fichier'])[1];
  /* the file beside a fiche, opened in a new tab (fetched with the page's token, if any) */
  async function ouvrirBrut(chemin, b) {
    const w = window.open('', '_blank');
    try {
      const r = await fetch('/local/files/raw?path=' + encodeURIComponent(chemin), { cache: 'no-store' });
      if (!r.ok) throw new Error('HTTP ' + r.status);
      const u = URL.createObjectURL(await r.blob());
      if (w) w.location.href = u; else location.href = u;
    } catch (e) { if (w) w.close(); b.textContent = 'Fichier introuvable'; b.disabled = true; }
  }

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
      { n: (d.projets || []).length, t: pluriel((d.projets || []).length, 'projet en cours', 'projets en cours'), va: () => $('projets').scrollIntoView({ behavior: 'smooth' }) }
    ];
    const box = $('tuiles'); box.innerHTML = '';
    for (const x of l) {
      const b = document.createElement('button'); b.type = 'button'; b.className = 'tuile panneau ' + (x.n ? 'chaud' : 'calme');
      b.innerHTML = `<b>${x.n}</b><span>${esc(x.t)}</span>`; b.onclick = x.va; box.append(b);
    }
  }

  function projets(d) {
    const l = d.projets || [], ul = $('projets-liste');
    $('projets-titre').textContent = l.length ? `Tes projets en cours · ${l.length}` : 'Tes projets en cours';
    ul.innerHTML = l.length ? l.map(p => `<li class="ligne"><button type="button" class="titre" data-chemin="${esc(p.chemin)}">${esc(p.titre)}</button>${p.echeance ? `<span class="puce">pour le ${esc(dateDe(p.echeance).toLocaleDateString('fr-FR', { day: 'numeric', month: 'short' }))}</span>` : ''}${p.maj ? `<span class="quand">${esc(ilya(p.maj))}</span>` : ''}${p.prochaine ? `<span class="sous">→ ${esc(p.prochaine)}</span>` : ''}</li>`).join('')
      : '<li class="vide">Aucun projet en cours.</li>';
    const pa = $('projets-pause'); pa.hidden = !d.enPause; pa.textContent = d.enPause ? `Et ${d.enPause} en pause, dans l’onglet Projets.` : '';
  }
  function ligneFiche(f) {
    const c = f.cible, ext = c ? (c.lourd ? `<span class="aide">+ ${esc(c.nom)} (fichier lourd, sur l’ordinateur)</span>` : `<button type="button" class="ouvrir-fichier" data-brut="${esc(c.chemin)}">Ouvrir ${esc(quoi(c.nom))}</button>`) : '';
    return `<li class="ligne"><button type="button" class="titre" data-chemin="${esc(f.p)}">${esc(f.titre)}</button><span class="puce">${esc(f.type)}</span>${f.statut === 'a-valider' ? '<span class="puce attente">à valider</span>' : ''}${ext}<span class="quand">${esc(ilya(f.maj))}</span>${f.resume ? `<span class="sous">${esc(f.resume)}</span>` : ''}</li>`;
  }
  function enCours(d) {
    const l = d.enCours || [], lim = new Date(dateDe(d.aujourdhui) - RECENT * 864e5), recents = l.filter(f => dateDe(f.maj) >= lim);
    const vus = tout ? l : recents, groupes = new Map();
    for (const f of vus) { const k = f.projet || ''; if (!groupes.has(k)) groupes.set(k, []); groupes.get(k).push(f); }
    const ordre = [...groupes.keys()].sort((a, b) => (a === '') - (b === '') || (groupes.get(b)[0].maj).localeCompare(groupes.get(a)[0].maj));
    const pr = new Map((d.projets || []).map(p => [p.slug, p.chemin]));
    $('encours-titre').textContent = `En cours, pas encore validé · ${l.length}`;
    $('encours-aide').textContent = tout ? 'Tout' : `Touchés ces ${RECENT} derniers jours`;
    $('encours-liste').innerHTML = !vus.length ? `<p class="vide">${l.length ? `Rien de touché ces ${RECENT} derniers jours.` : 'Rien en cours : tout est validé et rangé.'}</p>`
      : ordre.map(k => { const g = groupes.get(k), titre = k ? g[0].projetTitre : 'Sans projet';
        return `<div class="groupe"><h3>${k && pr.get(k) ? `<button type="button" data-chemin="${esc(pr.get(k))}">${esc(titre)}</button>` : esc(titre)} · ${g.length}</h3><ul class="lignes">${g.map(ligneFiche).join('')}</ul></div>`; }).join('');
    const reste = l.length - recents.length, b = $('encours-tout');
    b.hidden = !reste; b.textContent = tout ? `Seulement les ${RECENT} derniers jours` : `Voir tout (${reste} de plus)`;
  }
  $('encours-tout').onclick = () => { tout = !tout; enCours(D); };
  document.addEventListener('click', e => { const b = e.target.closest('[data-brut]'); if (b && !b.disabled) { e.preventDefault(); ouvrirBrut(b.dataset.brut, b); } });

  function dessine(d) {
    $('sous').textContent = `${jour(d.aujourdhui).replace(/^./, c => c.toUpperCase())}. Le point de la nuit, ce qui attend ta réponse et tes projets en cours.`;
    tuiles(d); projets(d); enCours(d);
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
