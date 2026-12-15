/* Le fil (plugin pont) : lit /local/fil et montre ce qui a été produit, le plus récent en haut, rangé par jour, avec une
   pastille de couleur par ligne (manuel, auto, ok, plante). Un clic ouvre les détails : pour une fiche, son résumé, la
   session et les skills qui l'ont faite, son chemin ; pour une routine, sa skill, ce qu'elle a dit, sa durée, son coût.
   La légende filtre ; la recherche cherche dans tout ce qu'une ligne sait (sans accents). Autour, le tableau de bord.
   La période choisie reste dans ce navigateur. */
(() => {
  'use strict';
  const $ = (id) => document.getElementById(id);
  const nf = new Intl.NumberFormat('fr-FR');
  const store = {
    get(k, d) { try { const v = localStorage.getItem('pont-fil:' + k); return v === null ? d : JSON.parse(v); } catch (_) { return d; } },
    set(k, v) { try { localStorage.setItem('pont-fil:' + k, JSON.stringify(v)); } catch (_) { } },
  };
  let heures = store.get('heures', 72), genre = '', q = '', donnees = null;
  if (![24, 72, 168].includes(heures)) heures = 72;
  /* dans le cadre du pont, le bouton de retour n'a pas lieu d'être */
  if (window.top !== window.self) $('retour').hidden = true;

  const el = (tag, cls, texte) => { const e = document.createElement(tag); if (cls) e.className = cls; if (texte !== undefined) e.textContent = texte; return e; };
  const heure = (ms) => new Date(ms).toLocaleTimeString('fr-FR', { hour: '2-digit', minute: '2-digit' });
  const cleJour = (ms) => { const d = new Date(ms); return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0'); };
  function nomJour(ms) {
    const k = cleJour(ms), date = new Date(ms).toLocaleDateString('fr-FR', { weekday: 'long', day: 'numeric', month: 'long' });
    if (k === cleJour(Date.now())) return "Aujourd'hui · " + date;
    if (k === cleJour(Date.now() - 864e5)) return 'Hier · ' + date;
    return date;
  }
  const sansAccent = (s) => String(s ?? '').normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();
  const texteDe = (i) => sansAccent([i.titre, i.resume, i.p, i.type, i.statut, i.session, i.skill, i.cle, (i.skills || []).join(' '), (i.titres || []).join(' '), (i.sortie || []).join(' ')].join(' '));
  const mots = () => sansAccent(q).split(/\s+/).filter(Boolean);
  const trouve = (i) => !q || mots().every((m) => texteDe(i).includes(m));
  /* le titre, avec les mots cherchés surlignés (comparés sans accents, lettre à lettre) */
  function titreSurligne(t) {
    const frag = document.createDocumentFragment(), ms = mots().filter((m) => m.length > 1);
    if (!ms.length) { frag.append(t); return frag; }
    const bas = sansAccent(t);
    if (bas.length !== t.length) { frag.append(t); return frag; }
    const marque = new Array(t.length).fill(false);
    for (const m of ms) { let i = bas.indexOf(m); while (i >= 0) { for (let j = i; j < i + m.length; j++) marque[j] = true; i = bas.indexOf(m, i + m.length); } }
    let i = 0;
    while (i < t.length) { let j = i; while (j < t.length && marque[j] === marque[i]) j++; if (marque[i]) frag.append(el('mark', '', t.slice(i, j))); else frag.append(t.slice(i, j)); i = j; }
    return frag;
  }
  const duree = (s) => s < 60 ? s + ' s' : Math.round(s / 60) + ' min';
  const code = (t) => el('code', '', t);
  function p(...parts) { const e = el('p'); e.append(...parts); return e; }
  function lien(texte, href) { const a = el('a', '', texte); a.href = href; a.target = '_top'; return a; }

  function details(i) {
    const d = el('div', 'd');
    if (i.genre === 'fiche') {
      if (i.resume) d.append(p(i.resume));
      if (i.n > 1) { d.append(p('Avec, dans le même dossier :')); const ul = el('ul'); for (const t of i.titres.slice(1, 12)) ul.append(el('li', '', t)); if (i.titres.length > 12) ul.append(el('li', '', `et ${nf.format(i.titres.length - 12)} de plus`)); d.append(ul); }
      if (i.sorte === 'manuel') {
        const parts = [];
        if (i.skills && i.skills.length) { parts.push('Skills de la session : '); i.skills.forEach((s, k) => { if (k) parts.push(', '); parts.push(code(s)); }); parts.push('.'); }
        else parts.push('Aucune skill relevée.');
        if (i.session) parts.push(` Session « ${i.session} ».`);
        d.append(p(...parts));
      }
      d.append(p(i.sorte === 'manuel' ? 'Écrit avec toi, en session.' : 'Écrit par une routine.', i.type ? ` Type : ${i.type}.` : '', i.statut ? ` Statut : ${i.statut}.` : ''));
      d.append(p(code(i.p), ' · ', lien('ouvrir dans Fichiers', '/fichiers/?f=' + encodeURIComponent(i.p))));
    } else {
      d.append(p(...(i.skill ? ['Skill : ', code(i.skill), '.'] : ['Sans skill : une commande lancée directement.'])));
      const ou = i.ou ? `Sur le ${i.ou}, ` : '';
      d.append(p(i.sorte === 'plante' ? `A planté (code ${i.code})${i.ou ? ', sur le ' + i.ou : ''}, après ${duree(i.duree)}.` : `${ou}en ${duree(i.duree)}${i.cout ? ', ' + i.cout.toFixed(2).replace('.', ',') + ' $ au tarif API' : ''}.`));
      if (i.sortie && i.sortie.length) { d.append(p('La fin de sa sortie :')); d.append(el('pre', '', i.sortie.join('\n'))); }
      d.append(p(lien('ouvrir dans Routines', '/routines/')));
    }
    return d;
  }

  function ligne(i) {
    const li = el('li'), det = el('details'), s = el('summary');
    s.append(el('span', 'h', heure(i.m)), el('i', 'pt ' + i.sorte));
    const t = el('span', 't'); t.append(titreSurligne(i.titre));
    if (i.genre === 'fiche' && i.n > 1) t.append(el('small', '', `et ${nf.format(i.n - 1)} autre${i.n > 2 ? 's' : ''}`));
    s.append(t); det.append(s);
    det.addEventListener('toggle', () => { if (det.open && !det.querySelector('.d')) det.append(details(i)); });
    li.append(det);
    return li;
  }

  function dessinerFil() {
    document.querySelectorAll('#periode button').forEach((b) => b.setAttribute('aria-pressed', String(+b.dataset.h === heures)));
    document.querySelectorAll('#genre button').forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.g === genre)));
    const fil = $('fil');
    if (!donnees) return;
    if (donnees.error) { fil.replaceChildren(el('p', 'vide', 'Le fil ne se lit pas : ' + donnees.error)); return; }
    const dans = (donnees.items || []).filter(trouve);
    const n = (s) => dans.filter((i) => i.sorte === s).reduce((a, i) => a + (i.n || 1), 0);
    $('n-tout').textContent = nf.format(['manuel', 'auto', 'ok', 'plante'].reduce((a, s) => a + n(s), 0));
    for (const s of ['manuel', 'auto', 'ok', 'plante']) $('n-' + s).textContent = nf.format(n(s));
    $('q-n').textContent = q ? `${nf.format(dans.length)} trouvé${dans.length > 1 ? 's' : ''}` : '';
    const liste = dans.filter((i) => !genre || i.sorte === genre);
    if (!liste.length) { fil.replaceChildren(el('p', 'vide', q ? `Rien ne correspond à « ${q} » sur cette période.${heures < 168 ? ' Essaie 7 jours.' : ''}` : 'Rien de produit sur cette période.')); return; }
    const noeuds = []; let jour = '', ol = null;
    for (const i of liste) {
      const j = nomJour(i.m);
      if (j !== jour) { noeuds.push(el('div', 'jour', j)); ol = el('ol'); noeuds.push(ol); jour = j; }
      ol.append(ligne(i));
    }
    fil.replaceChildren(...noeuds);
  }

  function rangee(n, texte, detail, href, cls) {
    const r = el(href ? 'a' : 'div', 'ligne');
    if (href) { r.href = href; r.target = '_top'; }
    const b = el('b', cls || '', n); const s = el('span', '', texte);
    if (detail) s.append(el('small', '', detail));
    r.append(b, s);
    return r;
  }
  function dessinerTableau() {
    const T = (donnees && donnees.tableau) || {};
    /* les cibles */
    const C = T.cibles, zc = $('cibles');
    zc.hidden = !(C && C.lignes && C.lignes.length);
    if (!zc.hidden) zc.replaceChildren(...C.lignes.map((c) => {
      const d = el('div', 'cible panneau');
      d.append(el('div', 'nom', c.nom));
      const v = el('div', 'val'); v.append(el('b', '', nf.format(c.valeur)), ` / ${nf.format(c.cible)}${c.unite ? ' ' + c.unite : ''}`); d.append(v);
      const j = el('div', 'jauge'), i = el('i'); i.style.width = Math.min(100, Math.round(100 * c.valeur / c.cible)) + '%'; j.append(i); d.append(j);
      d.append(el('div', 'note', [c.detail, C.releve ? 'relevé du ' + new Date(C.releve + 'T12:00').toLocaleDateString('fr-FR', { day: 'numeric', month: 'long' }) : ''].filter(Boolean).join(' · ').replace(/\(relevé du [^)]*\)\s*·?\s*/, '')));
      return d;
    }));
    /* ce qui t'attend : un bloc à zéro disparaît */
    const A = T.attente || [];
    $('attente').hidden = !A.length;
    $('attente-l').replaceChildren(...A.map((a) => rangee(nf.format(a.n), a.texte, a.detail, a.lien)));
    /* la santé */
    const S = T.sante, sl = [];
    if (S) {
      sl.push(rangee(nf.format(S.passages24), `passages de routine en 24 h, ${S.plantes24 ? nf.format(S.plantes24) + ' planté' + (S.plantes24 > 1 ? 's' : '') : '0 planté'}`,
        S.prochaine ? `Prochaine : ${S.prochaine.nom} à ${heure(S.prochaine.t).replace(':', ' h ')}` : '', '/routines/', S.plantes24 ? 'plante-txt' : 'ok-txt'));
      if (S.nonEnregistres !== null && S.nonEnregistres !== undefined) sl.push(rangee(nf.format(S.nonEnregistres), S.nonEnregistres > 1 ? 'fichiers pas enregistrés' : 'fichier pas enregistré',
        S.sauvegarde ? `${S.sauvegarde.nom} OK, ${cleJour(S.sauvegarde.t) === cleJour(Date.now()) ? 'à ' + heure(S.sauvegarde.t).replace(':', ' h ') : 'le ' + new Date(S.sauvegarde.t).toLocaleDateString('fr-FR', { day: 'numeric', month: 'long' })}` : 'Aucune sauvegarde réussie en 8 jours'));
      if (S.alertes) sl.push(rangee(nf.format(S.alertes.n), S.alertes.n > 1 ? 'alertes du vérificateur' : 'alerte du vérificateur', 'La plus vieille date du ' + new Date(S.alertes.depuis + 'T12:00').toLocaleDateString('fr-FR', { day: 'numeric', month: 'long' })));
    }
    $('sante').hidden = !sl.length; $('sante-l').replaceChildren(...sl);
    /* le coût */
    const K = T.cout, kl = [];
    if (K) {
      kl.push(rangee(nf.format(Math.round(K.total)), '$ au tarif API, toutes sessions', 'Pas ta facture : ce que coûteraient les jetons'));
      if (K.top) kl.push(rangee(nf.format(Math.round(K.top.cout * 10) / 10), `$ pour ${K.top.nom}, la skill la plus chère`, '', '/competences/'));
    }
    $('cout').hidden = !kl.length; $('cout-l').replaceChildren(...kl);
  }

  let attente = null;
  async function charger() {
    try {
      const r = await fetch('/local/fil?heures=' + heures, { cache: 'no-store' });
      donnees = r.ok ? await r.json() : { error: 'HTTP ' + r.status };
    } catch (e) { donnees = { error: String(e.message || e) }; }
    dessinerTableau(); dessinerFil();
    /* les journaux de session se lisent en arrière-plan au premier passage : on relit une fois quand c'est fait */
    clearTimeout(attente);
    if (donnees && !donnees.error && donnees.sessionsLues === false) attente = setTimeout(charger, 8000);
  }

  document.querySelectorAll('#periode button').forEach((b) => b.addEventListener('click', () => { heures = +b.dataset.h; store.set('heures', heures); charger(); }));
  document.querySelectorAll('#genre button').forEach((b) => b.addEventListener('click', () => { genre = b.dataset.g; dessinerFil(); }));
  $('q').addEventListener('input', (e) => { q = e.target.value.trim(); dessinerFil(); });
  addEventListener('focus', charger);
  dessinerFil();
  charger();
  /* Réglages > Affichage changé ailleurs : la page se recharge avec la nouvelle couleur, le nouveau mode ou la nouvelle police */
  addEventListener('storage', (ev) => { if (ev.key === 'sm4rt-apparence') location.reload(); });
})();
