/* Le pont (plugin pont) : la navigation de SM4RT autour d'un cockpit 3D.
   Tu es au centre ; autour de toi, un mur d'écrans par grand usage. Il y a un écran par onglet du menu SM4RT
   (window.SM4RT_MENU, publié par /assets/menu.js) : quand le menu change, le pont suit. Chaque écran montre ses chiffres,
   lus en direct dans l'interface (/local/…). Un clic déplie l'écran en vraie page SM4RT, dans le cadre du pont ; Échap
   la replie à sa place. Jarvis, celui du socle (/local/jarvis), s'appelle de partout avec « / ».
   Sans serveur à part, sans rien de propre à une machine : three.js est celui du socle (/assets/three-galaxie.js). */
(() => {
  'use strict';
  const G3 = window.GALAXIE3D;
  const $ = (id) => document.getElementById(id);
  if (!G3 || !(() => { try { return !!document.createElement('canvas').getContext('webgl2'); } catch (_) { return false; } })()) {
    $('sans-3d').hidden = false; $('boot').remove(); return;
  }
  const T = G3.T;
  const nf = new Intl.NumberFormat('fr-FR');
  /* Couleurs et police : celles de Réglages > Affichage (palette.js) ; sans lui, le bleu du pont */
  const PAL = window.PontPalette || { jour: false, c: '#3FD4FF', c2: '#A9EEFF', c3: '#E8FBFF', a: '#FFB547', o: '#FF7A3D', blanc: '#F4FDFF',
    fond: '#02070c', ecranHaut: '#092435', ecranBas: '#030e17', etoiles: '#6FBFE0', etoilesOpacite: 0.45, ciel: ['#0d1d29', '#193542', '#306378'], cielBande: 1, bloom: 0.34, ui: '"Space Grotesk", system-ui, sans-serif' };
  const COUL = { c: PAL.c, c2: PAL.c2, c3: PAL.c3, a: PAL.a, o: PAL.o };
  const rgbDe = (h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16));
  const rgba = (h, a) => `rgba(${rgbDe(h).join(',')},${a})`;
  const MONO = '"JetBrains Mono", ui-monospace, monospace', UI = PAL.ui;
  const DEG = Math.PI / 180;
  const enc = encodeURIComponent;
  const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
  const easeIO = (k) => k < 0.5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2;
  const easeOut = (k) => 1 - Math.pow(1 - k, 3);
  const wrap = (a) => { a = (a + Math.PI) % (2 * Math.PI); if (a < 0) a += 2 * Math.PI; return a - Math.PI; };
  const jj = (iso) => iso ? `${String(iso).slice(8, 10)}.${String(iso).slice(5, 7)}` : '';
  const params = new URLSearchParams(location.search);
  const pluriel = (n, un, plusieurs) => `${nf.format(n)} ${n > 1 ? plusieurs : un}`;

  /* ---------- Les réglages (gardés dans ce navigateur) ---------- */
  const store = {
    get(k, d) { try { const v = localStorage.getItem('pont:' + k); return v === null ? d : JSON.parse(v); } catch (_) { return d; } },
    set(k, v) { try { localStorage.setItem('pont:' + k, JSON.stringify(v)); } catch (_) { } },
  };
  const opt = { son: store.get('son', true), mouvement: store.get('mouvement', !matchMedia('(prefers-reduced-motion: reduce)').matches) };
  const wait = (ms) => new Promise((r) => setTimeout(r, opt.mouvement ? ms : 0));

  /* ---------- Les murs et les écrans ---------- */
  /* Un écran par onglet du menu SM4RT, rangé sur son mur. Un onglet que le pont ne connaît pas encore va sur le mur qui a
     le moins d'écrans ; un onglet retiré du menu disparaît du pont. */
  const MENU = (window.SM4RT_MENU && window.SM4RT_MENU.length) ? window.SM4RT_MENU : [
    { id: 'bureau', nom: 'Bureau', adresse: '/bureau/' }, { id: 'accueil', nom: 'Second cerveau', adresse: '/index.html' }, { id: 'projets', nom: 'Projets', adresse: '/projets/' },
    { id: 'skills', nom: 'Skills', adresse: '/competences/' }, { id: 'connecteurs', nom: 'Connecteurs', adresse: '/connecteurs/' },
    { id: 'routines', nom: 'Routines', adresse: '/routines/' }, { id: 'fichiers', nom: 'Fichiers', adresse: '/fichiers/' },
    { id: 'outbox', nom: 'Outbox', adresse: '/outbox/' }, { id: 'reglages', nom: 'Réglages', adresse: '/reglages/' },
  ];
  const PAR_MENU_FIL = () => MENU.some((m) => m.id === 'fil');
  const MURS_BASE = [
    { nom: "Aujourd'hui", sous: "Ce qui t'attend", court: 'AUJ', ids: ['bureau', 'outbox', 'projets'] },
    { nom: 'Savoir', sous: 'Ton second cerveau', court: 'SAV', ids: ['accueil', 'fichiers'] },
    { nom: 'Système', sous: "Ce qui fait tourner l'AIOS", court: 'SYS', ids: ['routines', 'skills', 'connecteurs', 'reglages'] },
  ];
  /* Dans le pont, l'Accueil est le second cerveau : sa page seule, /orbite/ (Galaxie, Bulles, Disque). Pas / : il peut
     ouvrir le pont lui-même ; ni /index.html : sa page y est dans un second cadre, que le pont ne peut pas habiller */
  const NOMS = { accueil: 'Second cerveau' };
  const adresseDe = (m) => m.adresse === '/' || m.adresse === '/index.html' ? '/orbite/' : m.adresse;
  const SECTEURS = MURS_BASE.map((m) => ({ ...m, ecrans: [] }));
  for (const m of MENU) {
    const mur = SECTEURS.find((s) => s.ids.includes(m.id)) || SECTEURS.slice().sort((a, b) => a.ecrans.length - b.ecrans.length)[0];
    mur.ecrans.push({ id: m.id, nom: NOMS[m.id] || m.nom, url: adresseDe(m) });
  }
  /* Un écran du pont lui-même, hors du menu : « Produit pour toi », le fil de ce qui a été fait (fil/), en tête du mur Aujourd'hui */
  if (!PAR_MENU_FIL()) SECTEURS[0].ecrans.unshift({ id: 'fil', nom: 'Produit pour toi', url: '/plugins/pont/fil/' });
  for (const s of SECTEURS) s.ecrans.sort((a, b) => (s.ids.indexOf(a.id) + 1 || 99) - (s.ids.indexOf(b.id) + 1 || 99));
  for (let i = SECTEURS.length - 1; i >= 0; i--) if (!SECTEURS[i].ecrans.length) SECTEURS.splice(i, 1);
  const N = SECTEURS.length, PAS = 2 * Math.PI / N;
  const ECRANS = [];
  SECTEURS.forEach((S, s) => S.ecrans.forEach((e) => { e.s = s; ECRANS.push(e); }));
  const PAR_ID = Object.fromEntries(ECRANS.map((e) => [e.id, e]));

  /* ---------- Les chiffres de chaque écran, lus dans l'interface ---------- */
  const D = {};
  const SOURCES = { bureau: ['bureau'], fil: ['fil'], outbox: ['outbox'], projets: ['projets'], accueil: ['meta', 'reglages'], fichiers: ['files'], skills: ['competences'],
    connecteurs: ['connecteurs'], routines: ['routines'], reglages: ['reglages'] };
  async function lire(cle) {
    try {
      const r = await fetch('/local/' + cle, { cache: 'no-store' });
      D[cle] = r.ok ? await r.json() : { error: 'HTTP ' + r.status };
    } catch (e) { D[cle] = { error: String(e.message || e) }; }
  }
  const auj = new Date().toISOString().slice(0, 10);
  const age = (ms) => { const j = Math.floor((Date.now() - ms) / 864e5); return j <= 0 ? 'AUJ.' : j + ' J'; };
  const barreMax = (liste) => { const m = Math.max(1, ...liste.map((x) => x[1])); return liste.map(([t, v]) => ({ t, v: nf.format(v), barre: v / m })); };
  /* le Bureau : ce qui t'attend dans le point du jour, les questions et les commentaires en attente */
  const sansMd = (s) => String(s).replace(/^\s*[-*]\s+/, '').replace(/\[([^\]]*)\]\([^)]*\)/g, '$1').replace(/\*\*|__|`/g, '');
  const CONTENUS = {
    bureau: ({ bureau: d }) => {
      const p = d.point, q = d.questions || 0, c = (d.commentaires || []).length, po = (d.pointsOuverts || {}).projets || 0;
      const attend = p ? ((p.texte.split(/^## /m).find((s) => /attend/i.test(s.split('\n')[0])) || '').split('\n').filter((l) => /^\s*[-*]\s+\S/.test(l))) : [];
      return { chiffre: attend.length, unite: "T'ATTEND", sous: p ? `POINT DU ${jj(p.date)}` : 'PAS ENCORE DE POINT DU JOUR',
        puce: `${pluriel(q, 'QUESTION', 'QUESTIONS')} · ${pluriel(c, 'COMMENTAIRE', 'COMMENTAIRES')} · ${pluriel(po, 'PROJET OUVERT', 'PROJETS OUVERTS')}`, titreListe: "CE QUI T'ATTEND",
        lignes: attend.slice(0, 5).map((l) => ({ t: sansMd(l), v: '' })) };
    },
    fil: ({ fil: d }) => {
      const c = d.comptes || {}, l = (d.items || []).slice(0, 5);
      return { chiffre: (c.manuel || 0) + (c.auto || 0), unite: 'PRODUITS · ' + (d.heures >= 48 && d.heures % 24 === 0 ? d.heures / 24 + ' J' : (d.heures || 72) + ' H'), sous: `${nf.format(c.manuel || 0)} AVEC TOI · ${nf.format(c.auto || 0)} AUTOMATIQUES · ${nf.format(c.ok || 0)} ROUTINES`,
        puce: c.plante ? pluriel(c.plante, 'ROUTINE PLANTÉE', 'ROUTINES PLANTÉES') : 'AUCUNE ROUTINE PLANTÉE', titreListe: 'LE FIL',
        lignes: l.map((x) => ({ t: (x.sorte === 'plante' ? '✕ ' : x.sorte === 'auto' || x.sorte === 'ok' ? '⚙ ' : '') + x.titre, v: new Date(x.m).toLocaleTimeString('fr-FR', { hour: '2-digit', minute: '2-digit' }) })) };
    },
    outbox: ({ outbox: d }) => {
      const l = (d.entrees || []).slice().sort((a, b) => String(b.depuis).localeCompare(String(a.depuis)));
      const q = d.questions || 0, arrives = l.filter((x) => x.depuis === (d.aujourdhui || auj)).length;
      return { chiffre: l.length, unite: 'À VALIDER', sous: q ? pluriel(q, 'QUESTION EN ATTENTE', 'QUESTIONS EN ATTENTE') : 'AUCUNE QUESTION EN ATTENTE',
        puce: `${nf.format(arrives)} ARRIVÉ${arrives > 1 ? 'S' : ''} AUJOURD'HUI`, titreListe: 'LES DERNIERS',
        lignes: l.slice(0, 5).map((x) => ({ t: x.titre || x.p, v: jj(x.depuis) })) };
    },
    projets: ({ projets: d }) => {
      const fin = d.fin || ['clos'], actifs = (d.projets || []).filter((p) => !fin.includes(p.statut));
      const pause = actifs.filter((p) => p.statut === 'bloque').length;
      const tries = actifs.slice().sort((a, b) => (a.statut === 'bloque') - (b.statut === 'bloque') || (b.m || 0) - (a.m || 0));
      return { chiffre: actifs.length, unite: 'ACTIFS', sous: pause ? `DONT ${nf.format(pause)} EN PAUSE` : 'UNE PROCHAINE ÉTAPE CHACUN',
        puce: `${nf.format(actifs.filter((p) => p.maj === auj).length)} TOUCHÉ(S) AUJOURD'HUI`, titreListe: 'L’AVANCEMENT',
        lignes: tries.slice(0, 5).map((p) => ({ t: p.titre || p.slug, v: (p.avancement || 0) + ' %', barre: (p.avancement || 0) / 100 })) };
    },
    accueil: ({ meta: m, reglages: r }) => {
      const doms = Object.entries((r && r.usage && r.usage.domaines) || {}).sort((a, b) => b[1] - a[1]);
      return { chiffre: m.totalFiles, unite: 'FICHIERS', sous: `${nf.format(m.totalDirs || 0)} DOSSIERS`, puce: pluriel(doms.length, 'DOMAINE', 'DOMAINES'),
        titreListe: 'FICHES PAR DOMAINE', lignes: barreMax(doms.slice(0, 5)) };
    },
    fichiers: ({ files: d }) => {
      const l = (d.files || []).slice().sort((a, b) => (b.m || 0) - (a.m || 0));
      const ajd = l.filter((f) => Date.now() - f.m < 864e5).length;
      return { chiffre: l.length, unite: 'FICHES', sous: `${pluriel((d.dirs || []).length, 'DOSSIER', 'DOSSIERS')}`, puce: `${nf.format(ajd)} TOUCHÉE(S) EN 24 H`,
        titreListe: 'LES DERNIÈRES', lignes: l.slice(0, 5).map((f) => ({ t: f.t || f.p, v: age(f.m) })) };
    },
    skills: ({ competences: d }) => {
      const noms = Object.fromEntries((d.familles || []).map((f) => [f.id, f.nom]));
      const par = {}; for (const s of d.skills || []) { const f = noms[s.famille] || s.famille || 'Autres'; par[f] = (par[f] || 0) + 1; }
      return { chiffre: (d.skills || []).length, unite: 'SKILLS', sous: 'PAR FAMILLE', puce: pluriel(Object.keys(par).length, 'FAMILLE', 'FAMILLES'),
        titreListe: 'LES FAMILLES', lignes: barreMax(Object.entries(par).sort((a, b) => b[1] - a[1]).slice(0, 5)) };
    },
    connecteurs: ({ connecteurs: d }) => {
      const l = d.connecteurs || [], hors = (d.horsListe || []).length;
      return { chiffre: l.length, unite: 'INSCRITS', sous: hors ? pluriel(hors, 'APPELÉ HORS LISTE', 'APPELÉS HORS LISTE') : 'DANS SYSTEME/CONNEXIONS.MD',
        puce: 'DU PLUS LÉGER AU PLUS LOURD', titreListe: 'LES CONNEXIONS', lignes: l.slice(0, 5).map((x) => ({ t: x.nom, v: String(x.methodeBrut || x.methode || '').toUpperCase() })) };
    },
    routines: ({ routines: d }) => {
      const l = d.routines || [], n = (k) => l.filter((r) => r.etat === k).length;
      const semaine = (d.passages || []).filter((p) => Date.now() - Date.parse(p.debut) < 7 * 864e5);
      const echecs = semaine.filter((p) => p.code !== 0).length;
      return { chiffre: l.length, unite: 'ROUTINES', sous: `${pluriel(semaine.length, 'PASSAGE', 'PASSAGES')} EN 7 JOURS${echecs ? ' · ' + pluriel(echecs, 'ÉCHEC', 'ÉCHECS') : ''}`,
        puce: `${nf.format(n('en place'))} EN PLACE · ${nf.format(n('à construire'))} À CONSTRUIRE`, titreListe: 'LES ROUTINES',
        lignes: l.slice(0, 5).map((r) => ({ t: r.nom, v: String(r.etat || '').toUpperCase(), alerte: r.etat === 'en pause' })) };
    },
    reglages: ({ reglages: d }) => {
      const n = (k) => ((d.socle && d.socle[k]) || []).length + ((d.tes && d.tes[k]) || []).length;
      return { chiffre: n('domaines'), unite: 'DOMAINES', sous: `${pluriel(n('types'), 'TYPE', 'TYPES')} · ${pluriel(n('champs'), 'CHAMP', 'CHAMPS')}`,
        puce: 'LE SOCLE SE LIT, LE RESTE SE RÈGLE', titreListe: 'CE QUI SE RÈGLE',
        lignes: ['Affichage', 'Domaines', 'Types et statuts', 'Champs', 'Familles de skills'].map((t) => ({ t })) };
    },
  };
  function contenuDe(e) {
    const src = SOURCES[e.id], f = CONTENUS[e.id];
    if (!src || !f) return { chiffre: '', unite: '', sous: 'UN ONGLET DE SM4RT', puce: '', titreListe: '', lignes: [] };
    if (src.some((k) => !D[k])) return { chiffre: '…', unite: '', sous: 'LECTURE…', puce: '', titreListe: '', lignes: [] };
    const err = src.map((k) => D[k].error).find(Boolean);
    if (err && src.length === 1) return { chiffre: '—', unite: '', sous: 'NE SE LIT PAS', puce: String(err).toUpperCase().slice(0, 60), titreListe: '', lignes: [] };
    try { return f(D); } catch (_) { return { chiffre: '—', unite: '', sous: 'NE SE LIT PAS', puce: '', titreListe: '', lignes: [] }; }
  }

  /* ---------- Le dessin d'un écran (Canvas 2D) ---------- */
  const CW = 1024, CH = 640, EW = 4.6, EH = EW * CH / CW, R = 10, COL_ECART = 13.6 * DEG;
  function ajuster(ctx, txt, poids, famille, taille, max) {
    let t = taille;
    for (; t > 12; t -= 2) { ctx.font = `${poids} ${t}px ${famille}`; if (ctx.measureText(txt).width <= max) break; }
    return t;
  }
  function couper(ctx, txt, max) {
    let d = String(txt ?? '');
    if (ctx.measureText(d).width <= max) return d;
    while (d.length && ctx.measureText(d + '…').width > max) d = d.slice(0, -1);
    return d.trimEnd() + '…';
  }
  function chanfrein(ctx, W, H, c) {
    ctx.beginPath(); ctx.moveTo(c, 0); ctx.lineTo(W, 0); ctx.lineTo(W, H - c); ctx.lineTo(W - c, H); ctx.lineTo(0, H); ctx.lineTo(0, c); ctx.closePath();
  }
  function dessinerEcran(ctx, d) {
    const W = CW, H = CH, m = 46;
    ctx.clearRect(0, 0, W, H);
    ctx.save();
    chanfrein(ctx, W, H, 36);
    const g = ctx.createLinearGradient(0, 0, 0, H); g.addColorStop(0, rgba(PAL.ecranHaut, 0.97)); g.addColorStop(1, rgba(PAL.ecranBas, 0.96));
    ctx.fillStyle = g; ctx.fill();
    ctx.lineWidth = 4; ctx.strokeStyle = rgba(COUL.c, 0.85); ctx.stroke();
    ctx.fillStyle = rgba(COUL.c, 0.06); ctx.fillRect(4, 4, W - 8, 84);
    ctx.textBaseline = 'alphabetic';
    ctx.letterSpacing = '3px'; ctx.font = `23px ${MONO}`; ctx.fillStyle = COUL.c;
    ctx.fillText(d.entete, m, 60);
    ctx.textAlign = 'right'; ctx.fillStyle = rgba(COUL.c2, 0.75);
    ctx.fillText(d.adresse || '', W - m, 60); ctx.textAlign = 'left';
    ctx.fillStyle = rgba(COUL.c, 0.45); ctx.fillRect(m, 82, W - 2 * m, 2);
    ctx.letterSpacing = '5px';
    const tn = ajuster(ctx, d.nom.toUpperCase(), 700, UI, 78, W - 2 * m);
    ctx.font = `700 ${tn}px ${UI}`; ctx.fillStyle = PAL.blanc; ctx.fillText(d.nom.toUpperCase(), m, 96 + tn * 0.82);
    const xl = W * 0.47 - m, yN = 352;
    ctx.letterSpacing = '0px';
    const ch = d.chiffre === undefined || d.chiffre === null ? '' : String(d.chiffre);
    if (ch) {
      const tc = ajuster(ctx, ch, 400, MONO, 118, xl);
      ctx.font = `${tc}px ${MONO}`; ctx.fillStyle = PAL.blanc; ctx.fillText(ch, m, yN);
      const lx = m + ctx.measureText(ch).width + 14;
      ctx.font = `27px ${MONO}`; ctx.fillStyle = COUL.c; ctx.letterSpacing = '2px';
      if (lx + ctx.measureText(d.unite || '').width < W * 0.47) ctx.fillText(d.unite || '', lx, yN);
      else ctx.fillText(d.unite || '', m, yN + 40);
    }
    ctx.letterSpacing = '1px'; ctx.font = `22px ${MONO}`; ctx.fillStyle = COUL.c2;
    ctx.fillText(couper(ctx, d.sous || '', xl), m, yN + 84);
    if (d.puce) { ctx.fillStyle = COUL.o; ctx.font = `20px ${MONO}`; ctx.fillText(couper(ctx, '● ' + d.puce, xl), m, yN + 124); }
    const x0 = W * 0.5, wc = W - m - x0;
    ctx.letterSpacing = '3px'; ctx.font = `19px ${MONO}`; ctx.fillStyle = COUL.c;
    ctx.fillText(d.titreListe || '', x0, 222);
    ctx.letterSpacing = '0px';
    (d.lignes || []).slice(0, 5).forEach((l, i) => {
      const y = 272 + i * 58;
      let wt = wc;
      if (l.v) {
        ctx.font = `21px ${MONO}`; ctx.textAlign = 'right'; ctx.fillStyle = l.alerte ? COUL.o : COUL.c2;
        ctx.fillText(l.v, W - m, y); wt = wc - ctx.measureText(l.v).width - 16; ctx.textAlign = 'left';
      }
      ctx.font = `600 27px ${UI}`; ctx.fillStyle = PAL.blanc;
      ctx.fillText(couper(ctx, l.t, wt), x0, y);
      if (l.barre !== undefined) {
        ctx.fillStyle = rgba(COUL.c, 0.18); ctx.fillRect(x0, y + 12, wc, 5);
        ctx.fillStyle = COUL.c; ctx.fillRect(x0, y + 12, Math.max(4, wc * clamp(l.barre)), 5);
      } else { ctx.fillStyle = rgba(COUL.c, 0.14); ctx.fillRect(x0, y + 14, wc, 1.5); }
    });
    ctx.letterSpacing = '3px'; ctx.font = `18px ${MONO}`; ctx.fillStyle = rgba(COUL.c2, 0.7);
    ctx.fillText('CLIC : OUVRIR L’ONGLET', m, H - 40);
    ctx.restore();
  }
  const enteteDe = (e) => e.virtuel ? 'HORS MUR' : `0${e.s + 1} · ${SECTEURS[e.s].nom.toUpperCase()}`;
  const specDe = (e) => ({ ...(e.virtuel ? { chiffre: '', sous: e.url, lignes: [] } : contenuDe(e)), nom: e.nom, adresse: e.url.split('?')[0], entete: enteteDe(e) });

  /* ---------- Les sons (synthétisés, rien à télécharger) ---------- */
  const sons = (() => {
    let ac = null;
    const ctx = () => {
      if (!opt.son) return null;
      if (!ac) { try { ac = new (window.AudioContext || window.webkitAudioContext)(); } catch (_) { return null; } }
      if (ac.state === 'suspended') ac.resume();
      return ac;
    };
    function bip(f, d, type = 'sine', v = 0.08, f2 = null, retard = 0) {
      const c = ctx(); if (!c) return;
      const t = c.currentTime + retard, o = c.createOscillator(), g = c.createGain();
      o.type = type; o.frequency.setValueAtTime(f, t); if (f2) o.frequency.exponentialRampToValueAtTime(f2, t + d);
      g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(v, t + 0.012); g.gain.exponentialRampToValueAtTime(0.0001, t + d);
      o.connect(g).connect(c.destination); o.start(t); o.stop(t + d + 0.05);
    }
    function souffle(d, monte, v = 0.05) {
      const c = ctx(); if (!c) return;
      const t = c.currentTime, n = Math.floor(c.sampleRate * d), b = c.createBuffer(1, n, c.sampleRate), x = b.getChannelData(0);
      for (let i = 0; i < n; i++) x[i] = Math.random() * 2 - 1;
      const s = c.createBufferSource(), f = c.createBiquadFilter(), g = c.createGain();
      s.buffer = b; f.type = 'bandpass'; f.Q.value = 2.2;
      f.frequency.setValueAtTime(monte ? 300 : 2200, t); f.frequency.exponentialRampToValueAtTime(monte ? 2400 : 280, t + d);
      g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(v, t + d * 0.3); g.gain.exponentialRampToValueAtTime(0.0001, t + d);
      s.connect(f).connect(g).connect(c.destination); s.start(t);
    }
    return {
      reveil: () => ctx(),
      survol: () => bip(2300, 0.035, 'sine', 0.03),
      clic: () => { bip(880, 0.07, 'triangle', 0.11); bip(1320, 0.09, 'triangle', 0.08, null, 0.07); },
      tourne: () => souffle(0.45, true, 0.035),
      deplie: () => { souffle(0.55, true); bip(520, 0.45, 'sine', 0.045, 1560); },
      replie: () => { souffle(0.45, false); bip(1400, 0.38, 'sine', 0.04, 480); },
      jOn: () => { bip(660, 0.12, 'sine', 0.07, 990); bip(990, 0.18, 'sine', 0.055, 1480, 0.09); },
      jOff: () => bip(990, 0.2, 'sine', 0.045, 440),
      analyse: () => { bip(1760, 0.05, 'square', 0.015); bip(1980, 0.05, 'square', 0.015, null, 0.08); },
      reponse: () => bip(2200, 0.07, 'sine', 0.045),
    };
  })();

  /* ---------- La scène ---------- */
  const hote = $('scene');
  const renderer = new T.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
  const dpr = Math.min(2, devicePixelRatio || 1);
  renderer.setPixelRatio(dpr); renderer.setSize(innerWidth, innerHeight); renderer.toneMapping = T.NoToneMapping;
  hote.append(renderer.domElement);
  const scene = new T.Scene();
  scene.background = new T.Color(PAL.fond);
  const camera = new T.PerspectiveCamera(52, innerWidth / innerHeight, 0.1, 400);
  const cam = { yaw: 0, pitch: 0, x: 0, y: 0, z: 0 };
  function appliquer(c, p) { c.position.set(p.x, p.y, p.z); c.rotation.set(p.pitch, -p.yaw, 0, 'YXZ'); c.updateMatrixWorld(); }
  const composer = new G3.EffectComposer(renderer, new T.WebGLRenderTarget(innerWidth * dpr, innerHeight * dpr, { type: T.HalfFloatType, samples: 4 }));
  composer.addPass(new G3.RenderPass(scene, camera));
  const bloom = new G3.UnrealBloomPass(new T.Vector2(innerWidth, innerHeight), PAL.bloom, 0.2, 0.66);
  composer.addPass(bloom);
  /* la sortie en sRGB (le rôle d'OutputPass, absent de la copie de three.js du socle) */
  composer.addPass(new G3.ShaderPass({ uniforms: { tDiffuse: { value: null } },
    vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: 'uniform sampler2D tDiffuse; varying vec2 vUv; vec3 srgb(vec3 c){ c = clamp(c, 0.0, 1.0); return mix(c * 12.92, 1.055 * pow(c, vec3(1.0 / 2.4)) - 0.055, step(vec3(0.0031308), c)); } void main(){ gl_FragColor = vec4(srgb(texture2D(tDiffuse, vUv).rgb), 1.0); }' }));

  scene.add(new T.Mesh(new T.SphereGeometry(200, 32, 16), new T.ShaderMaterial({
    side: T.BackSide, depthWrite: false,
    uniforms: { bas: { value: new T.Color(PAL.ciel[0]) }, haut: { value: new T.Color(PAL.ciel[1]) }, bande: { value: new T.Color(PAL.ciel[2]) }, fort: { value: PAL.cielBande } },
    vertexShader: 'varying vec3 vD; void main(){ vD = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: 'uniform vec3 bas; uniform vec3 haut; uniform vec3 bande; uniform float fort; varying vec3 vD; void main(){ vec3 d = normalize(vD); vec3 c = mix(bas, haut, smoothstep(-0.6, 0.7, d.y)); c = mix(c, bande, fort * pow(1.0 - abs(d.y + 0.08), 10.0)); gl_FragColor = vec4(c, 1.0); }',
  })));
  {
    const n = 1400, pos = new Float32Array(n * 3);
    for (let i = 0; i < n; i++) {
      const u = Math.random() * 2 - 1, th = Math.random() * Math.PI * 2, r = 90 + Math.random() * 60, s = Math.sqrt(1 - u * u);
      pos.set([r * s * Math.cos(th), r * u, r * s * Math.sin(th)], i * 3);
    }
    const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(pos, 3));
    scene.add(new T.Points(g, new T.PointsMaterial({ color: PAL.etoiles, size: 1.4, sizeAttenuation: false, transparent: true, opacity: PAL.etoilesOpacite, depthWrite: false })));
  }
  const ligne = (pts, couleur, op = 1) => new T.Line(new T.BufferGeometry().setFromPoints(pts),
    new T.LineBasicMaterial({ color: couleur, transparent: true, opacity: op, depthWrite: false }));
  const cercle = (r, y, couleur, op, a0 = 0, a1 = Math.PI * 2, n = 200) => {
    const pts = []; for (let i = 0; i <= n; i++) { const a = a0 + (a1 - a0) * i / n; pts.push(new T.Vector3(Math.sin(a) * r, y, -Math.cos(a) * r)); }
    return ligne(pts, couleur, op);
  };

  /* L'anneau du pont : l'horizon sous les écrans, avec un arc par mur */
  const pont = new T.Group(); scene.add(pont);
  const anneau = new T.Group(); pont.add(anneau);
  anneau.add(cercle(10.6, -3.5, COUL.c, 0.35));
  {
    const pts = [];
    for (let d = 0; d < 360; d += 5) {
      const a = d * DEG, l = d % 45 === 0 ? 0.55 : 0.2;
      pts.push(new T.Vector3(Math.sin(a) * 10.6, -3.5, -Math.cos(a) * 10.6), new T.Vector3(Math.sin(a) * (10.6 + l), -3.5, -Math.cos(a) * (10.6 + l)));
    }
    anneau.add(new T.LineSegments(new T.BufferGeometry().setFromPoints(pts), new T.LineBasicMaterial({ color: COUL.c, transparent: true, opacity: 0.5 })));
  }
  const arcs = SECTEURS.map((_, s) => { const l = cercle(10.3, -3.5, COUL.c, 0.6, s * PAS - 33 * DEG, s * PAS + 33 * DEG, 60); anneau.add(l); return l; });

  function texture(cv) { const t = new T.CanvasTexture(cv); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 4; return t; }
  const etiquettesSecteurs = SECTEURS.map((S, s) => {
    const cv = document.createElement('canvas'); cv.width = 1024; cv.height = 112;
    const mesh = new T.Mesh(new T.PlaneGeometry(6.6, 6.6 * 112 / 1024), new T.MeshBasicMaterial({ map: texture(cv), transparent: true, depthWrite: false, toneMapped: false }));
    const a = s * PAS; mesh.position.set(Math.sin(a) * R, 3.55, -Math.cos(a) * R); mesh.lookAt(0, 3.55, 0);
    mesh.userData.dessin = () => {
      const c = cv.getContext('2d'); c.clearRect(0, 0, 1024, 112); c.textBaseline = 'middle'; c.textAlign = 'center';
      c.letterSpacing = '10px'; c.font = `700 56px ${UI}`; c.fillStyle = PAL.blanc;
      const txt = S.nom.toUpperCase(); const w = c.measureText(txt).width;
      c.fillText(txt, 512, 50);
      c.letterSpacing = '3px'; c.font = `24px ${MONO}`; c.fillStyle = COUL.a; c.textAlign = 'right'; c.fillText(`0${s + 1}`, 512 - w / 2 - 24, 52);
      c.textAlign = 'left'; c.fillStyle = COUL.c2; c.font = `20px ${MONO}`; c.fillText(S.sous.toUpperCase(), 512 + w / 2 + 18, 54);
      mesh.material.map.needsUpdate = true;
    };
    pont.add(mesh); return mesh;
  });

  /* Les écrans : 1 ou 2 sur un rang ; 3 ou 4 sur deux rangs ; 5 ou 6 en trois colonnes, un peu plus petits */
  const contour = (() => {
    const c = 0.16, w = EW / 2, h = EH / 2;
    return [[-w + c, h], [w, h], [w, -h + c], [w - c, -h], [-w, -h], [-w, h - c], [-w + c, h]].map(([x, y]) => new T.Vector3(x, y, 0.012));
  })();
  function placer(e, k, n) {
    if (n <= 2) { e.taille = 1; e.col = n === 1 ? 0 : k ? 1 : -1; e.y = 0.05; }
    else if (n <= 4) { e.taille = 1; e.y = k < 2 ? 1.62 : -1.5; e.col = n === 3 && k === 2 ? 0 : k % 2 ? 1 : -1; }
    else { e.taille = 0.85; const haut = Math.ceil(n / 2), r = k < haut ? 0 : 1, i = r ? k - haut : k, m = r ? n - haut : haut;
      e.y = r ? -1.5 : 1.62; e.col = (i - (m - 1) / 2) * 2; }
    e.angle = e.s * PAS + e.col * COL_ECART * (n > 4 ? e.taille : 1);
  }
  ECRANS.forEach((e, i) => {
    const freres = SECTEURS[e.s].ecrans;
    e.i = i; placer(e, freres.indexOf(e), freres.length);
    e.canvas = document.createElement('canvas'); e.canvas.width = CW; e.canvas.height = CH;
    e.mat = new T.MeshBasicMaterial({ map: texture(e.canvas), transparent: true, depthWrite: false, toneMapped: false });
    e.mesh = new T.Mesh(new T.PlaneGeometry(EW, EH), e.mat); e.mesh.userData.ecran = e;
    e.cadre = ligne(contour, COUL.c, 1); e.cadre.material.toneMapped = false;
    e.groupe = new T.Group(); e.groupe.add(e.mesh, e.cadre);
    e.base = new T.Vector3(Math.sin(e.angle) * R, e.y, -Math.cos(e.angle) * R);
    e.groupe.position.copy(e.base); e.groupe.lookAt(0, e.y * 0.55, 0);
    e.h = 0; e.pulse = 0; e.app = 0; e.cache = false;
    pont.add(e.groupe);
  });
  function redessiner(e) { dessinerEcran(e.canvas.getContext('2d'), specDe(e)); e.mat.map.needsUpdate = true; }
  function redessinerTout() { ECRANS.forEach(redessiner); etiquettesSecteurs.forEach((m) => m.userData.dessin()); }
  /* Les chiffres arrivent un à un : chaque écran se redessine dès que ses données sont là */
  function chargerDonnees() {
    const cles = [...new Set(ECRANS.flatMap((e) => SOURCES[e.id] || []))];
    return Promise.all(cles.map((k) => lire(k).then(() => ECRANS.filter((e) => (SOURCES[e.id] || []).includes(k)).forEach(redessiner))));
  }

  /* ---------- Les animations ---------- */
  const tweens = new Set();
  function tween(dur, fn, ease = easeIO) { return new Promise((res) => tweens.add({ t0: performance.now(), dur: opt.mouvement ? dur : 1, fn, ease, res })); }
  function majTweens(now) {
    for (const t of tweens) { const k = clamp((now - t.t0) / t.dur); t.fn(t.ease(k)); if (k >= 1) { tweens.delete(t); t.res(); } }
  }
  const proche = (a) => cam.yaw + wrap(a - cam.yaw);
  function tweenCam(vers, dur, ease = easeIO) {
    const de = { ...cam };
    return tween(dur, (k) => { for (const c of ['yaw', 'pitch', 'x', 'y', 'z']) cam[c] = de[c] + (vers[c] - de[c]) * k; }, ease);
  }
  const dirDe = (yaw, pitch) => new T.Vector3(Math.sin(yaw) * Math.cos(pitch), Math.sin(pitch), -Math.cos(yaw) * Math.cos(pitch));
  const secteurDe = (yaw) => ((Math.round(yaw / PAS) % N) + N) % N;
  const poseSecteur = (s) => ({ yaw: proche(s * PAS), pitch: 0, x: 0, y: 0, z: 0 });
  function poseFace(e, avance = 0) {
    const yaw = proche(e.angle), pitch = Math.atan2(e.y, R) * 0.9, d = dirDe(yaw, pitch).multiplyScalar(avance);
    return { yaw, pitch, x: d.x, y: d.y, z: d.z };
  }
  const camTemp = new T.PerspectiveCamera();
  function rectEcran(e, pose) {
    const c = pose ? (camTemp.copy(camera), appliquer(camTemp, pose), camTemp) : camera;
    e.groupe.updateMatrixWorld(true);
    const xs = [], ys = [];
    for (const [x, y] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) {
      const v = new T.Vector3(x * EW / 2, y * EH / 2, 0).applyMatrix4(e.mesh.matrixWorld).project(c);
      xs.push((v.x + 1) / 2 * innerWidth); ys.push((1 - v.y) / 2 * innerHeight);
    }
    return { x: Math.min(...xs), y: Math.min(...ys), w: Math.max(...xs) - Math.min(...xs), h: Math.max(...ys) - Math.min(...ys) };
  }
  const milieu = () => ({ x: innerWidth * 0.4, y: innerHeight * 0.4, w: innerWidth * 0.2, h: innerHeight * 0.2 });

  /* ---------- L'état ---------- */
  const etat = { page: null, occupe: false, secteur: 0, boost: 0 };
  const J = { ouvert: false, phase: '', niveau: 0.1 };
  function majBoussole() {
    for (const b of document.querySelectorAll('#secteurs button')) b.setAttribute('aria-current', String(b.dataset.secteur === String(etat.secteur)));
    arcs.forEach((l, s) => { l.material.color.set(s === etat.secteur ? COUL.a : COUL.c); l.material.opacity = s === etat.secteur ? 1 : 0.5; });
  }
  function majStatut() {
    let fil = 'LE PONT', st;
    if (J.ouvert) st = 'JARVIS · ' + ($('j-etat').textContent || '');
    else if (etat.page) { const e = etat.page.ecran; st = 'ONGLET · ' + e.nom.toUpperCase(); fil += e.virtuel ? ' › ' + e.nom.toUpperCase() : ` › ${SECTEURS[e.s].nom.toUpperCase()} › ${e.nom.toUpperCase()}`; }
    else { st = 'PONT · ' + SECTEURS[etat.secteur].nom.toUpperCase(); fil += ' › ' + SECTEURS[etat.secteur].nom.toUpperCase(); }
    $('statut').textContent = st; $('fil').textContent = fil;
  }
  let titreMinuteur = 0;
  function flashSecteur(s) {
    const el = $('titre-secteur');
    el.querySelector('span').textContent = `0${s + 1}`; el.querySelector('b').textContent = SECTEURS[s].nom.toUpperCase(); el.querySelector('i').textContent = SECTEURS[s].sous.toUpperCase();
    el.classList.add('on'); clearTimeout(titreMinuteur); titreMinuteur = setTimeout(() => el.classList.remove('on'), 1300);
  }
  async function tourner(s, absolu = true) {
    if (etat.occupe) return;
    if (etat.page) await replier();
    const cible = absolu ? proche(((s % N) + N) % N * PAS) : (Math.round(cam.yaw / PAS) + s) * PAS;
    sons.tourne(); etat.boost = 1;
    flashSecteur(secteurDe(cible));
    await tweenCam({ yaw: cible, pitch: 0, x: 0, y: 0, z: 0 }, 560);
  }

  /* ---------- L'onglet déplié : la vraie page SM4RT, dans le cadre du pont ---------- */
  const pageEl = $('page'), corps = $('page-corps');
  function flip(de, vers, dur) {
    const F = { x: 0, y: 70, w: innerWidth, h: innerHeight - 70 };
    const tr = (r) => r ? `translate(${r.x - F.x}px, ${r.y - F.y}px) scale(${r.w / F.w}, ${r.h / F.h})` : 'none';
    pageEl.style.transition = 'none'; pageEl.style.transform = tr(de); void pageEl.offsetWidth;
    if (!opt.mouvement) { pageEl.style.transform = tr(vers); return Promise.resolve(); }
    pageEl.style.transition = `transform ${dur}ms cubic-bezier(.2,.85,.25,1), opacity ${dur}ms`;
    pageEl.style.transform = tr(vers);
    return wait(dur);
  }
  function apercuDe(e) {
    const cv = document.createElement('canvas'); cv.className = 'apercu'; cv.width = CW; cv.height = CH;
    if (e.canvas) cv.getContext('2d').drawImage(e.canvas, 0, 0); else dessinerEcran(cv.getContext('2d'), specDe(e));
    return cv;
  }
  function pret(vue) { if (vue.dataset.anim === 'fini' && vue.dataset.charge === '1') vue.classList.add('prete'); }
  function creerVue(e, url) {
    const vue = document.createElement('div'); vue.className = 'vue';
    vue.append(apercuDe(e));
    const f = document.createElement('iframe'); f.title = e.nom; f.allow = 'clipboard-write';
    f.src = url;
    f.onload = () => { habiller(f); vue.dataset.charge = '1'; pret(vue); };
    vue.append(f);
    return vue;
  }
  function majBarre(e, url) {
    $('page-secteur').textContent = enteteDe(e);
    const nav = $('page-onglets'); nav.replaceChildren();
    for (const x of e.virtuel ? [e] : SECTEURS[e.s].ecrans) {
      const b = document.createElement('button'); b.type = 'button'; b.textContent = x.nom;
      b.setAttribute('aria-current', String(x === e)); b.onclick = () => deplier(x);
      nav.append(b);
    }
    $('page-seule').href = url;
  }
  /* Une page qui n'a pas d'écran sur les murs (une fiche, Vidéos, Jarvis…) : elle s'ouvre quand même, depuis le centre */
  const ecranVirtuel = (nom, url) => ({ id: 'hors-mur', nom, url, virtuel: true });
  const nomPage = (u) => { const p = u.split('?')[0].split('/').filter(Boolean)[0] || 'accueil'; return ({ competences: 'Skills', fichiers: 'Fichiers' })[p] || p.charAt(0).toUpperCase() + p.slice(1); };
  function ouvrirAdresse(url) {
    const u = new URL(url, location.origin); if (u.origin !== location.origin) return;
    const chemin = u.pathname + u.search + u.hash;
    const e = ECRANS.find((x) => x.url === chemin) || ecranVirtuel(nomPage(u.pathname), chemin);
    return deplier(e, { url: chemin });
  }
  const ouvrirFiche = (chemin) => deplier(PAR_ID.fichiers || ecranVirtuel('Fichiers', '/fichiers/'), { url: '/fichiers/?f=' + enc(chemin) });
  async function deplier(e, o = {}) {
    if (etat.occupe) return;
    if (J.ouvert) fermerJarvis();
    const url = o.url || e.url;
    if (etat.page) return basculer(e, url);
    etat.occupe = true; sons.deplie(); etat.boost = 1;
    let de = milieu();
    if (!e.virtuel) {
      const face = poseFace(e);
      if (Math.abs(wrap(face.yaw - cam.yaw)) > 0.02 || Math.abs(face.pitch - cam.pitch) > 0.02) await tweenCam(face, 300);
      de = rectEcran(e); e.cache = true;
    }
    const vue = creerVue(e, url);
    corps.replaceChildren(vue); majBarre(e, url);
    etat.page = { ecran: e, url, vue, de };
    pageEl.hidden = false; pageEl.style.opacity = 1; pageEl.classList.add('anime');
    document.body.classList.add('page-ouverte'); majStatut();
    if (!e.virtuel) tweenCam(poseFace(e, 2.4), 540);
    await flip(de, null, 540);
    pageEl.classList.remove('anime');
    vue.dataset.anim = 'fini'; pret(vue);
    etat.occupe = false;
  }
  async function replier() {
    if (!etat.page || etat.occupe) return;
    etat.occupe = true;
    const { ecran: e, vue } = etat.page;
    sons.replie(); etat.boost = 1;
    vue.classList.remove('prete'); pageEl.classList.add('anime');
    await wait(110);
    let vers;
    if (!e.virtuel) { const face = poseFace(e); vers = rectEcran(e, face); tweenCam(face, 440); }
    else { vers = etat.page.de; pageEl.style.opacity = 0; }
    await flip(null, vers, 440);
    pageEl.hidden = true; corps.replaceChildren(); pageEl.classList.remove('anime');
    document.body.classList.remove('page-ouverte');
    if (!e.virtuel) { e.cache = false; e.pulse = 0.8; }
    etat.page = null; etat.occupe = false; majStatut();
    /* de retour sur le pont : les chiffres se relisent, pour montrer ce qui vient de changer */
    chargerDonnees();
  }
  async function basculer(e, url) {
    const cur = etat.page;
    if (etat.occupe || (cur.ecran === e && url === cur.url)) return;
    etat.occupe = true; sons.tourne(); etat.boost = 0.7;
    const sens = (e.i ?? 99) >= (cur.ecran.i ?? 99) ? 1 : -1;
    if (!cur.ecran.virtuel) cur.ecran.cache = false;
    if (!e.virtuel) { e.cache = true; tweenCam(poseFace(e, 2.4), 380); }
    const vue = creerVue(e, url);
    vue.style.transform = `translateX(${sens * 7}%)`; vue.style.opacity = 0;
    corps.append(vue); void vue.offsetWidth;
    cur.vue.style.transform = `translateX(${-sens * 7}%)`; cur.vue.style.opacity = 0;
    vue.style.transform = ''; vue.style.opacity = '';
    majBarre(e, url);
    etat.page = { ecran: e, url, vue, de: cur.de };
    majStatut();
    await wait(320);
    cur.vue.remove(); vue.dataset.anim = 'fini'; pret(vue);
    etat.occupe = false;
  }
  async function retour() {
    if (J.ouvert) return fermerJarvis();
    if (etat.page) return replier();
  }

  /* ---------- Les pages, vues de l'intérieur (même adresse que le pont) ---------- */
  /* Le menu de gauche de la page se cache (le pont a le sien) ; la page garde les couleurs choisies dans Réglages > Affichage,
     comme le pont. Échap et « / » dans la page reviennent au pont. */
  function habiller(f) {
    let d; try { d = f.contentDocument; } catch (_) { return; }
    if (!d || !d.head) return;
    const st = d.createElement('style');
    st.textContent = '#menu{display:none!important}body.avec-menu{--menu-larg:0px!important}body.avec-menu #reglages{left:12px!important}';
    d.head.append(st);
    const w = f.contentWindow;
    w.addEventListener('keydown', (ev) => {
      const champ = ev.target && ev.target.closest && ev.target.closest('input, textarea, select, [contenteditable=""], [contenteditable="true"]');
      if (champ) return;
      if (ev.key === 'Escape' && !ev.defaultPrevented) retour();
      else if (ev.key === '/') { ev.preventDefault(); ouvrirJarvis(); }
    });
  }
  /* Ce que les pages SM4RT demandent à leur cadre : changer d'onglet, ouvrir une fiche */
  addEventListener('message', (ev) => {
    if (ev.origin !== location.origin || !ev.data) return;
    const d = ev.data;
    if (d.type === 'sm4rt-menu' && typeof d.vue === 'string') {
      const id = { competences: 'skills' }[d.vue] || d.vue;
      if (PAR_ID[id]) deplier(PAR_ID[id]); else ouvrirAdresse('/' + id + '/');
    } else if (/-copy-edit$/.test(d.type || '') && typeof d.path === 'string') ouvrirFiche(d.path);
  });

  /* ---------- Jarvis : celui du socle (/local/jarvis) ---------- */
  const SUGGESTIONS = ['Ouvre mes projets', 'Qu’est-ce qui attend ma validation ?', 'Ouvre les routines', 'Cherche une fiche sur mes objectifs'];
  function ouvrirJarvis() {
    if (J.ouvert) return $('j-texte').focus();
    J.ouvert = true; J.phase = ''; sons.jOn(); etat.boost = 1;
    const el = $('jarvis'); el.hidden = false; el.classList.remove('repond');
    requestAnimationFrame(() => el.classList.add('ouvert'));
    document.body.classList.add('jarvis-ouvert');
    $('j-etat').textContent = "À L'ÉCOUTE"; $('j-etat').className = ''; $('j-moi').textContent = ''; $('j-lui').textContent = ''; $('j-carte').replaceChildren();
    const s = $('j-suggestions'); s.replaceChildren();
    for (const t of SUGGESTIONS) { const b = document.createElement('button'); b.type = 'button'; b.textContent = t; b.onclick = () => envoyer(t); s.append(b); }
    majStatut(); setTimeout(() => $('j-texte').focus(), 50);
  }
  function fermerJarvis() {
    if (!J.ouvert) return;
    J.ouvert = false; sons.jOff();
    const el = $('jarvis'); el.classList.remove('ouvert'); document.body.classList.remove('jarvis-ouvert');
    setTimeout(() => { if (!J.ouvert) el.hidden = true; }, 300);
    $('j-texte').blur(); majStatut();
  }
  function etatJ(t, cls = '') { $('j-etat').textContent = t; $('j-etat').className = cls; majStatut(); }
  async function envoyer(texte) {
    texte = String(texte || '').trim(); if (!texte || J.phase === 'analyse') return;
    $('jarvis').classList.add('repond'); $('j-moi').textContent = texte; $('j-lui').textContent = ''; $('j-carte').replaceChildren();
    J.phase = 'analyse'; etatJ('ANALYSE', 'analyse'); sons.analyse();
    let d;
    try {
      const r = await fetch('/local/jarvis', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ texte }) });
      d = await r.json();
    } catch (_) { d = { error: 'L’interface ne répond pas.' }; }
    J.phase = '';
    if (d.error) { etatJ('ERREUR', 'erreur'); $('j-lui').textContent = d.error; return; }
    sons.reponse(); etatJ('RÉPONSE');
    $('j-lui').textContent = d.reponse || '';
    if (d.resultats && d.resultats.length) {
      const c = document.createElement('div'); c.className = 'carte';
      c.innerHTML = '<h4>CE QUE J’AI TROUVÉ</h4><ul></ul>';
      for (const x of d.resultats.slice(0, 6)) {
        const li = document.createElement('li'), b = document.createElement('button'); b.type = 'button';
        b.innerHTML = '<b></b><small></small>'; b.querySelector('b').textContent = x.titre || x.chemin; b.querySelector('small').textContent = x.resume || x.chemin;
        b.onclick = () => ouvrirFiche(x.chemin); li.append(b); c.querySelector('ul').append(li);
      }
      $('j-carte').append(c);
    }
    if (d.outil === 'ouvrir_page' && (d.page || d.adresse)) {
      const id = { competences: 'skills' }[d.page] || d.page;
      setTimeout(() => { if (PAR_ID[id]) deplier(PAR_ID[id]); else if (d.adresse) ouvrirAdresse(d.adresse); }, 700);
    }
  }

  /* ---------- Le dessin du réacteur, de l'onde et de la règle ---------- */
  const rc = $('reacteur'), rctx = rc.getContext('2d');
  const onde = $('onde'), octx = onde.getContext('2d');
  const regle = $('regle'), gctx = regle.getContext('2d');
  function taille(cv) { cv.width = Math.round(cv.clientWidth * dpr); cv.height = Math.round(cv.clientHeight * dpr); }
  function dessinerReacteur(t, dt) {
    const W = rc.width, H = rc.height; if (!W) return;
    const k = W / 380, cx = W / 2, cy = H / 2;
    const cible = J.phase === 'analyse' ? 0.32 : 0.1 + 0.08 * Math.abs(Math.sin(t * 1.3));
    J.niveau += (cible - J.niveau) * (1 - Math.exp(-dt * 14));
    const L = J.niveau, col = rgbDe(J.phase === 'analyse' ? COUL.a : COUL.c);
    const rgba = (a) => `rgba(${col[0]},${col[1]},${col[2]},${a})`;
    const vit = J.phase === 'analyse' ? 3.2 : 1;
    rctx.clearRect(0, 0, W, H); rctx.save(); rctx.translate(cx, cy);
    const g = rctx.createRadialGradient(0, 0, 0, 0, 0, W * 0.5);
    g.addColorStop(0, rgba(0.16 + 0.22 * L)); g.addColorStop(0.4, rgba(0.04)); g.addColorStop(1, rgba(0));
    rctx.fillStyle = g; rctx.fillRect(-cx, -cy, W, H);
    rctx.lineWidth = 4 * k;
    for (let i = 0; i < 72; i++) {
      const a0 = i / 72 * Math.PI * 2 + t * 0.12 * vit;
      rctx.strokeStyle = rgba(i % 6 === 0 ? 0.95 : 0.4); rctx.beginPath(); rctx.arc(0, 0, 172 * k, a0, a0 + Math.PI * 2 / 72 * 0.6); rctx.stroke();
    }
    rctx.lineWidth = 6 * k; rctx.strokeStyle = rgba(0.9);
    for (let i = 0; i < 3; i++) { const a0 = -t * 0.7 * vit + i * Math.PI * 2 / 3; rctx.beginPath(); rctx.arc(0, 0, 150 * k, a0, a0 + Math.PI * 0.42); rctx.stroke(); }
    rctx.lineWidth = 1.5 * k; rctx.strokeStyle = rgba(0.35); rctx.beginPath(); rctx.arc(0, 0, 134 * k, 0, Math.PI * 2); rctx.stroke();
    rctx.lineWidth = 3 * k;
    for (let i = 0; i < 96; i++) {
      const a = i / 96 * Math.PI * 2, n = 0.5 + 0.5 * Math.sin(i * 1.7 + t * 6) * Math.sin(i * 0.43 - t * 3.3);
      const r0 = 100 * k, len = (5 + 30 * L * n + 4 * L) * k;
      rctx.strokeStyle = rgba(0.35 + 0.65 * n * L + 0.15);
      rctx.beginPath(); rctx.moveTo(Math.cos(a) * r0, Math.sin(a) * r0); rctx.lineTo(Math.cos(a) * (r0 + len), Math.sin(a) * (r0 + len)); rctx.stroke();
    }
    rctx.save(); rctx.rotate(t * 0.25 * vit);
    for (let i = 0; i < 10; i++) {
      rctx.rotate(Math.PI * 2 / 10); rctx.fillStyle = rgba(0.22 + 0.4 * L);
      rctx.beginPath(); rctx.moveTo(-9 * k, -58 * k); rctx.lineTo(9 * k, -58 * k); rctx.lineTo(13 * k, -86 * k); rctx.lineTo(-13 * k, -86 * k); rctx.closePath(); rctx.fill();
    }
    rctx.restore();
    const r0 = (36 + 12 * L) * k, g2 = rctx.createRadialGradient(0, 0, 0, 0, 0, r0);
    g2.addColorStop(0, 'rgba(255,255,255,0.95)'); g2.addColorStop(0.45, rgba(0.9)); g2.addColorStop(1, rgba(0));
    rctx.fillStyle = g2; rctx.beginPath(); rctx.arc(0, 0, r0, 0, Math.PI * 2); rctx.fill();
    rctx.lineWidth = 2 * k; rctx.strokeStyle = rgba(0.9); rctx.beginPath(); rctx.arc(0, 0, 48 * k, 0, Math.PI * 2); rctx.stroke();
    rctx.restore();
  }
  function dessinerOnde(t) {
    const W = onde.width, H = onde.height; if (!W) return;
    octx.clearRect(0, 0, W, H);
    etat.boost *= 0.96;
    const amp = 0.16 + 0.75 * etat.boost;
    [[COUL.c, 1, 0], [COUL.c2, 0.6, 1.7], [COUL.a, 0.35, 3.1]].forEach(([c, a, ph], i) => {
      octx.beginPath(); octx.lineWidth = 1.4 * dpr; octx.strokeStyle = c; octx.globalAlpha = a;
      for (let x = 0; x <= W; x += 2) {
        const env = Math.pow(Math.sin(Math.PI * x / W), 1.6);
        const y = H / 2 + Math.sin(x / dpr * 0.045 + t * (2.6 + i) + ph) * Math.sin(x / dpr * 0.013 - t * 1.3) * env * H * 0.42 * amp;
        x ? octx.lineTo(x, y) : octx.moveTo(x, y);
      }
      octx.stroke();
    });
    octx.globalAlpha = 1;
  }
  const PAS_DEG = 360 / N;
  function dessinerRegle() {
    const W = regle.width, H = regle.height; if (!W) return;
    gctx.clearRect(0, 0, W, H);
    const centre = cam.yaw / DEG, span = 70;
    gctx.font = `${10 * dpr}px ${MONO}`; gctx.textAlign = 'center'; gctx.textBaseline = 'top';
    for (let d = Math.ceil((centre - span) / 5) * 5; d <= centre + span; d += 5) {
      const x = W / 2 + (d - centre) / span * W / 2, a = 1 - Math.abs(d - centre) / span;
      const m = ((d % 360) + 360) % 360, mur = Math.abs(m / PAS_DEG - Math.round(m / PAS_DEG)) < 1e-6;
      const haut = mur ? 0.62 : m % 15 === 0 ? 0.36 : 0.2;
      gctx.strokeStyle = rgba(COUL.c, 0.15 + 0.7 * a); gctx.lineWidth = dpr;
      gctx.beginPath(); gctx.moveTo(x, H); gctx.lineTo(x, H - H * haut); gctx.stroke();
      if (mur) { gctx.fillStyle = rgba(COUL.c2, 0.2 + 0.8 * a); gctx.fillText(SECTEURS[Math.round(m / PAS_DEG) % N].court, x + 16 * dpr, 0); }
    }
    gctx.fillStyle = COUL.a; gctx.beginPath(); gctx.moveTo(W / 2 - 6 * dpr, 0); gctx.lineTo(W / 2 + 6 * dpr, 0); gctx.lineTo(W / 2, 9 * dpr); gctx.closePath(); gctx.fill();
  }

  /* ---------- La souris ---------- */
  const ray = new T.Raycaster(), souris = new T.Vector2(-9, -9);
  let glisse = null, survol = null, sourisPx = { x: 0, y: 0 };
  function viser() {
    if ((glisse && glisse.bouge) || J.ouvert || etat.page || etat.occupe) return null;
    ray.setFromCamera(souris, camera);
    const hit = ray.intersectObjects(ECRANS.filter((e) => !e.cache && e.app > 0.5).map((e) => e.mesh), false)[0];
    return hit ? hit.object.userData.ecran : null;
  }
  function majViseur(e) {
    const v = $('viseur');
    if (!e) { v.hidden = true; document.body.classList.remove('survol'); return; }
    document.body.classList.add('survol');
    v.querySelector('b').textContent = e.nom; v.querySelector('span').textContent = `CLIC : OUVRIR L’ONGLET · ${e.url.split('?')[0]}`;
    v.hidden = false;
    v.style.left = Math.min(innerWidth - v.offsetWidth - 12, sourisPx.x + 20) + 'px'; v.style.top = Math.min(innerHeight - v.offsetHeight - 12, sourisPx.y + 22) + 'px';
  }
  function lireSouris(ev) { sourisPx = { x: ev.clientX, y: ev.clientY }; souris.set(ev.clientX / innerWidth * 2 - 1, -(ev.clientY / innerHeight) * 2 + 1); }
  hote.addEventListener('pointerdown', (ev) => {
    sons.reveil(); lireSouris(ev);
    glisse = { x: ev.clientX, y: ev.clientY, yaw: cam.yaw, pitch: cam.pitch, bouge: false };
    hote.setPointerCapture(ev.pointerId);
  });
  hote.addEventListener('pointermove', (ev) => {
    lireSouris(ev);
    if (!glisse) return;
    const dx = ev.clientX - glisse.x, dy = ev.clientY - glisse.y;
    if (!glisse.bouge && Math.abs(dx) + Math.abs(dy) > 5) { glisse.bouge = true; document.body.classList.add('glisse'); }
    if (!glisse.bouge || etat.occupe || etat.page || J.ouvert) return;
    cam.yaw = glisse.yaw - dx * 0.0042; cam.pitch = clamp(glisse.pitch + dy * 0.0016, -0.2, 0.2);
  });
  hote.addEventListener('pointerup', (ev) => {
    lireSouris(ev);
    const g = glisse; glisse = null; document.body.classList.remove('glisse');
    if (!g) return;
    if (g.bouge) { if (!etat.page) { const s = secteurDe(cam.yaw); if (s !== etat.secteur) flashSecteur(s); tweenCam(poseSecteur(s), 380); } return; }
    const e = viser(); if (!e) return;
    sons.clic(); deplier(e);
  });
  hote.addEventListener('pointerleave', () => { souris.set(-9, -9); });

  /* ---------- Le clavier ---------- */
  addEventListener('keydown', (ev) => {
    const champ = ev.target.closest && ev.target.closest('input, textarea, [contenteditable="true"]');
    if (ev.key === 'Escape') { ev.preventDefault(); if (champ) champ.blur(); retour(); return; }
    if (champ) return;
    if (ev.key === '/' || (ev.key.toLowerCase() === 'k' && (ev.metaKey || ev.ctrlKey))) { ev.preventDefault(); ouvrirJarvis(); return; }
    if (J.ouvert || etat.page || etat.occupe) return;
    if (ev.key === 'ArrowRight') tourner(1, false);
    else if (ev.key === 'ArrowLeft') tourner(-1, false);
    else if (/^[1-9]$/.test(ev.key) && +ev.key <= N) tourner(+ev.key - 1);
  });

  /* ---------- Les boutons ---------- */
  SECTEURS.forEach((S, s) => {
    const b = document.createElement('button'); b.type = 'button'; b.dataset.secteur = String(s);
    b.innerHTML = `<kbd>${s + 1}</kbd>`; b.append(S.nom); b.onclick = () => { sons.clic(); tourner(s); };
    $('secteurs').append(b);
  });
  $('onde-btn').onclick = () => ouvrirJarvis();
  $('page-jarvis').onclick = () => ouvrirJarvis();
  $('page-pont').onclick = () => replier();
  $('j-form').addEventListener('submit', (ev) => { ev.preventDefault(); const v = $('j-texte').value; $('j-texte').value = ''; envoyer(v); });
  $('jarvis').addEventListener('pointerdown', (ev) => { if (ev.target === $('jarvis')) fermerJarvis(); });
  function majOptions() {
    $('opt-son').setAttribute('aria-pressed', String(opt.son));
    $('opt-mouvement').setAttribute('aria-pressed', String(opt.mouvement));
  }
  $('opt-son').onclick = () => { opt.son = !opt.son; store.set('son', opt.son); majOptions(); };
  $('opt-mouvement').onclick = () => { opt.mouvement = !opt.mouvement; store.set('mouvement', opt.mouvement); majOptions(); };
  majOptions();

  /* ---------- La taille ---------- */
  function redimensionner() {
    renderer.setSize(innerWidth, innerHeight); composer.setSize(innerWidth, innerHeight); bloom.setSize(innerWidth, innerHeight);
    camera.aspect = innerWidth / innerHeight; camera.updateProjectionMatrix();
    taille(onde); taille(regle); taille(rc);
  }
  addEventListener('resize', redimensionner);

  /* ---------- La boucle ---------- */
  let dernier = performance.now(), image = 0, seconde = -1;
  const JOURS = ['DIM.', 'LUN.', 'MAR.', 'MER.', 'JEU.', 'VEN.', 'SAM.'];
  function boucle(now) {
    requestAnimationFrame(boucle);
    const dt = Math.min(0.05, (now - dernier) / 1000); dernier = now; image++;
    const t = now / 1000;
    majTweens(now);
    appliquer(camera, cam);
    const s = secteurDe(cam.yaw);
    if (s !== etat.secteur) { etat.secteur = s; majBoussole(); majStatut(); }
    const c = image % 2 ? survol : viser();
    if (c !== survol) { if (c) sons.survol(); survol = c; }
    majViseur(survol);
    const ouvert = !!etat.page;
    for (const e of ECRANS) {
      e.pulse = Math.max(0, e.pulse - dt * 0.8);
      const cible = Math.max(survol === e ? 1 : 0, e.pulse > 0 ? Math.min(1, e.pulse) * (0.5 + 0.5 * Math.sin(t * 9)) : 0);
      e.h += (cible - e.h) * (1 - Math.exp(-dt * 14));
      const op = e.app * (e.cache ? 0 : 1) * (ouvert ? 0.18 : 1);
      e.mat.opacity = op; e.mat.color.setScalar(1 + 0.3 * e.h);
      e.cadre.material.opacity = op; e.cadre.material.color.set(COUL.c).lerp(new T.Color(COUL.a), e.h).multiplyScalar(1.4 + 0.6 * e.h);
      e.groupe.scale.set(e.taille, e.taille * Math.max(0.02, easeOut(e.app)), e.taille);
    }
    etiquettesSecteurs.forEach((m) => { m.material.opacity = clamp(ECRANS[0].app * 1.2); });
    if (J.ouvert || !$('jarvis').hidden) dessinerReacteur(t, dt);
    dessinerOnde(t); dessinerRegle();
    const sec = Math.floor(Date.now() / 1000);
    if (sec !== seconde) {
      seconde = sec; const d = new Date();
      $('heure').textContent = d.toLocaleTimeString('fr-FR');
      $('date').textContent = `${JOURS[d.getDay()]} ${String(d.getDate()).padStart(2, '0')}.${String(d.getMonth() + 1).padStart(2, '0')}.${d.getFullYear()}`;
    }
    /* un onglet ouvert et rien ne bouge : on rend moins souvent */
    if (ouvert && !tweens.size && !J.ouvert && image % 4) return;
    composer.render();
  }

  /* ---------- Le démarrage ---------- */
  /* Réglages > Affichage changé ailleurs (une page dépliée, un autre onglet) : le pont se recharge à sa place,
     sans l'intro, sur le même mur ou la même page, avec la nouvelle couleur, le nouveau mode ou la nouvelle police. */
  addEventListener('storage', (ev) => {
    if (ev.key !== 'sm4rt-apparence') return;
    const u = new URL(location.href); u.searchParams.set('sans-intro', '1');
    u.hash = etat.page && !etat.page.ecran.virtuel ? etat.page.ecran.id : `mur-${etat.secteur + 1}`;
    history.replaceState(null, '', u.href); location.reload(); /* replace() seul ne recharge pas une adresse qui ne change que par son # */
  });
  async function demarrer() {
    try { await Promise.race([Promise.all([`700 40px ${UI}`, `600 30px ${UI}`, `24px ${MONO}`].map((f) => document.fonts.load(f))), new Promise((r) => setTimeout(r, 2500))]); } catch (_) { }
    redessinerTout(); redimensionner(); majBoussole(); majStatut();
    requestAnimationFrame(boucle);
    let agent = '';
    try { const h = await (await fetch('/api/health', { cache: 'no-store' })).json(); agent = typeof h.agent === 'string' ? h.agent : ''; } catch (_) { }
    if (agent) $('nom-agent').textContent = agent.toUpperCase();
    const donnees = chargerDonnees();
    const boot = $('boot'), pre = boot.querySelector('pre');
    const lignes = [`<b>${(agent || 'MON AIOS').toUpperCase().replace(/[&<>]/g, '')}</b> · LE PONT`, `${pluriel(N, 'MUR', 'MURS')} · ${pluriel(ECRANS.length, 'ÉCRAN', 'ÉCRANS')}, UN PAR ONGLET DE SM4RT`, 'LECTURE DE L’AIOS…', '<b>BONJOUR.</b>'];
    if (params.has('sans-intro') || !opt.mouvement) { boot.remove(); ECRANS.forEach((e) => (e.app = 1)); }
    else {
      for (let i = 0; i < lignes.length; i++) {
        if (i === 3) { await Promise.race([donnees, new Promise((r) => setTimeout(r, 1500))]); lignes[2] = `${nf.format((D.meta && D.meta.totalFiles) || 0)} FICHIERS · ${nf.format(((D.projets && D.projets.projets) || []).length)} PROJETS`; }
        pre.innerHTML = lignes.slice(0, i + 1).join('\n'); await wait(i === lignes.length - 1 ? 420 : 170);
      }
      boot.classList.add('fini'); setTimeout(() => boot.remove(), 600);
      sons.deplie(); etat.boost = 1; flashSecteur(0);
      const ordre = [...ECRANS].sort((a, b) => Math.abs(wrap(a.angle)) - Math.abs(wrap(b.angle)));
      await tween(1300, (k) => ordre.forEach((e, i) => (e.app = easeOut(clamp(k * 2.2 - i * 0.07)))), (k) => k);
    }
    const h = decodeURIComponent(location.hash.slice(1));
    if (PAR_ID[h]) deplier(PAR_ID[h]);
    else if (h === 'jarvis') ouvrirJarvis();
    else if (/^mur-[1-9]$/.test(h)) tourner(+h.slice(-1) - 1);
  }
  demarrer();
})();
