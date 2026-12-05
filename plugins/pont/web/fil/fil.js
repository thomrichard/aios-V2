/* Le fil (plugin pont) : lit /local/fil et montre ce qui a été produit, le plus récent en haut, rangé par jour.
   Un clic sur une fiche l'ouvre dans l'onglet Fichiers ; sur une routine plantée, dans l'onglet Routines.
   Les chiffres du haut filtrent le fil. La période choisie reste dans ce navigateur. */
(() => {
  'use strict';
  const $ = (id) => document.getElementById(id);
  const nf = new Intl.NumberFormat('fr-FR');
  const NOMS = { manuel: 'à la main', auto: 'tout seul', plante: 'planté' };
  const store = {
    get(k, d) { try { const v = localStorage.getItem('pont-fil:' + k); return v === null ? d : JSON.parse(v); } catch (_) { return d; } },
    set(k, v) { try { localStorage.setItem('pont-fil:' + k, JSON.stringify(v)); } catch (_) { } },
  };
  let heures = store.get('heures', 48), filtre = null, donnees = null;

  const el = (tag, cls, texte) => { const e = document.createElement(tag); if (cls) e.className = cls; if (texte !== undefined) e.textContent = texte; return e; };
  const heure = (ms) => new Date(ms).toLocaleTimeString('fr-FR', { hour: '2-digit', minute: '2-digit' });
  const cleJour = (ms) => { const d = new Date(ms); return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0'); };
  function nomJour(ms) {
    const auj = cleJour(Date.now()), hier = cleJour(Date.now() - 864e5), k = cleJour(ms);
    if (k === auj) return "AUJOURD'HUI";
    if (k === hier) return 'HIER';
    return new Date(ms).toLocaleDateString('fr-FR', { weekday: 'long', day: 'numeric', month: 'long' }).toUpperCase();
  }

  function ligne(i) {
    const li = el('li', 'fil-item ' + i.sorte);
    li.append(el('span', 'fil-heure', heure(i.m)), el('span', 'pastille ' + i.sorte));
    const corps = el('div', 'fil-corps');
    const lien = el('a', 'fil-titre', i.n > 1 ? `${i.titre} · et ${nf.format(i.n - 1)} autre${i.n > 2 ? 's' : ''}` : i.titre);
    lien.href = i.genre === 'routine' ? '/routines/' : '/fichiers/?f=' + encodeURIComponent(i.p);
    lien.target = '_top';
    corps.append(lien);
    const meta = el('div', 'fil-meta');
    meta.append(el('span', i.sorte, NOMS[i.sorte]));
    if (i.genre === 'routine') meta.append(el('span', 'doux', ` · routine · code ${i.code}`));
    else {
      if (i.type) meta.append(el('span', 'doux', ' · ' + i.type));
      if (i.statut === 'a-valider') meta.append(el('span', 'auto', ' · à valider'));
    }
    corps.append(meta);
    if (i.genre === 'routine' && i.message) corps.append(el('p', 'fil-resume', i.message));
    else if (i.resume) corps.append(el('p', 'fil-resume', i.resume));
    if (i.n > 1) {
      const ul = el('ul', 'fil-autres');
      for (const t of i.titres.slice(1, 6)) ul.append(el('li', '', t));
      if (i.titres.length > 6) ul.append(el('li', '', `et ${nf.format(i.titres.length - 6)} de plus`));
      corps.append(ul);
    }
    li.append(corps);
    return li;
  }

  function dessiner() {
    const liste = $('fil-liste');
    document.querySelectorAll('.fil-periode button').forEach((b) => b.setAttribute('aria-pressed', String(+b.dataset.h === heures)));
    document.querySelectorAll('.fil-chiffre[data-filtre]').forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.filtre === filtre)));
    $('fil-filtre').hidden = !filtre;
    $('fil-filtre-nom').textContent = filtre ? NOMS[filtre] : '';
    if (!donnees) return;
    if (donnees.error) { liste.replaceChildren(el('li', 'fil-vide', 'Le fil ne se lit pas : ' + donnees.error)); return; }
    const c = donnees.comptes || {};
    $('n-manuel').textContent = nf.format(c.manuel || 0);
    $('n-auto').textContent = nf.format(c.auto || 0);
    $('n-plante').textContent = nf.format(c.plante || 0);
    $('n-ok').textContent = nf.format(c.routinesOk || 0);
    $('fil-sous').textContent = `Ce qui a été fait dans ton AIOS ${heures === 168 ? 'ces 7 derniers jours' : `ces ${heures} dernières heures`}, à la main ou tout seul, et ce qui a planté.`;
    const items = (donnees.items || []).filter((i) => !filtre || i.sorte === filtre);
    if (!items.length) { liste.replaceChildren(el('li', 'fil-vide', filtre ? `Rien « ${NOMS[filtre]} » sur cette période.` : 'Rien de produit sur cette période.')); return; }
    const noeuds = []; let jour = '';
    for (const i of items) {
      const j = nomJour(i.m);
      if (j !== jour) { noeuds.push(el('li', 'fil-jour', j)); jour = j; }
      noeuds.push(ligne(i));
    }
    liste.replaceChildren(...noeuds);
  }

  async function charger() {
    try {
      const r = await fetch('/local/fil?heures=' + heures, { cache: 'no-store' });
      donnees = r.ok ? await r.json() : { error: 'HTTP ' + r.status };
    } catch (e) { donnees = { error: String(e.message || e) }; }
    dessiner();
  }

  document.querySelectorAll('.fil-periode button').forEach((b) => b.addEventListener('click', () => { heures = +b.dataset.h; store.set('heures', heures); charger(); }));
  document.querySelectorAll('.fil-chiffre[data-filtre]').forEach((b) => b.addEventListener('click', () => { filtre = filtre === b.dataset.filtre ? null : b.dataset.filtre; dessiner(); }));
  $('fil-tout').addEventListener('click', () => { filtre = null; dessiner(); });
  addEventListener('focus', charger);
  charger();
})();
