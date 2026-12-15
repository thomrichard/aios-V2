/* Le pont suit Réglages > Affichage : la couleur, le mode (nuit ou jour) et la police choisis pour SM4RT
   (window.Apparence, /assets/apparence.js, à charger avant ce fichier). Il pose ses variables CSS sur <html>
   et publie window.PontPalette, que pont.js lit pour dessiner ses écrans et son décor 3D.
   Un réglage changé ailleurs (une page SM4RT, un autre onglet) recharge la page à sa place : voir pont.js et fil.js. */
(() => {
  'use strict';
  const A = window.Apparence ? Apparence.get() : { couleur: 'turquoise', police: 'systeme' };
  const jour = document.documentElement.dataset.mode === 'jour';
  /* par couleur : l'accent (celui de SM4RT, theme.css) et sa teinte pâle, la nuit puis le jour */
  const TEINTES = {
    turquoise: { nuit: ['#2EE6C9', '#A6F5E8'], jour: ['#0B8F7C', '#2F6F66'] },
    braise: { nuit: ['#FF7A45', '#FFC9AE'], jour: ['#D4521B', '#8A4A2E'] },
    glacier: { nuit: ['#4DA8FF', '#B5DCFF'], jour: ['#1D6FD0', '#3A5E86'] },
    violet: { nuit: ['#A594FF', '#DAD2FF'], jour: ['#6248E0', '#5B4E99'] },
  };
  const POLICES = {
    systeme: 'system-ui, -apple-system, "Segoe UI", Roboto, sans-serif',
    space: '"Space Grotesk", system-ui, sans-serif',
    outfit: 'Outfit, system-ui, sans-serif',
  };
  const rvb = (h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16));
  const melange = (a, b, t) => '#' + rvb(a).map((v, i) => Math.round(v + (rvb(b)[i] - v) * t).toString(16).padStart(2, '0')).join('');
  const [c, c2] = (TEINTES[A.couleur] || TEINTES.turquoise)[jour ? 'jour' : 'nuit'];
  const braise = A.couleur === 'braise'; /* l'accent est déjà orange : le repère passe au jaune, l'alerte au rouge */
  const P = jour ? {
    jour, c, c2, c3: '#13232B', blanc: '#08141B',
    a: braise ? '#A16207' : '#B45309', o: braise ? '#B91C1C' : '#C2410C',
    fond: '#E6EDF0', sombre: '246, 249, 251', ecranHaut: '#FFFFFF', ecranBas: melange('#EEF3F5', c, 0.05),
    cadre: '#F4F8FA', barreHaut: '#FFFFFF', barreBas: '#EAF0F3', page: '#F4F7F9',
    etoiles: c, etoilesOpacite: 0.2, ciel: ['#C9D5DC', '#F3F6F8', melange('#FFFFFF', c, 0.25)], cielBande: 0.35, bloom: 0.06,
  } : {
    jour, c, c2, c3: melange(c2, '#FFFFFF', 0.7), blanc: '#F4FDFF',
    a: braise ? '#FDE047' : '#FFB547', o: braise ? '#FF4D4D' : '#FF7A3D',
    fond: '#02070c', sombre: '2, 12, 20', ecranHaut: melange(c, '#000000', 0.85), ecranBas: melange(c, '#000000', 0.94),
    cadre: melange(c, '#000000', 0.93), barreHaut: melange(c, '#000000', 0.84), barreBas: melange(c, '#000000', 0.91), page: '#0b1117',
    etoiles: melange(c2, '#6FBFE0', 0.5), etoilesOpacite: 0.45, ciel: [melange('#0d1d29', c, 0.04), melange('#193542', c, 0.06), melange('#306378', c, 0.3)], cielBande: 1, bloom: 0.34,
  };
  P.ui = POLICES[A.police] || POLICES.systeme;
  P.rvb = (h) => rvb(h).join(', ');
  P.rgba = (h, a) => `rgba(${P.rvb(h)}, ${a})`;
  window.PontPalette = P;

  const s = document.documentElement.style;
  const vars = {
    '--c': c, '--c2': c2, '--c3': P.c3, '--a': P.a, '--o': P.o, '--blanc': P.blanc, '--fond': P.fond,
    '--c-rgb': P.rvb(c), '--c2-rgb': P.rvb(c2), '--o-rgb': P.rvb(P.o), '--sombre-rgb': P.sombre,
    '--verre': `rgba(${P.sombre}, 0.9)`, '--bord': P.rgba(c, 0.45), '--cadre-fond': P.cadre,
    '--barre-haut': P.barreHaut, '--barre-bas': P.barreBas, '--page-fond': P.page, '--ui': P.ui,
    /* les noms du fil (fil/fil.css) */
    '--texte': P.c3, '--doux': jour ? '#4A5E68' : melange(c2, '#6A8796', 0.55), '--accent': c,
  };
  for (const k in vars) s.setProperty(k, vars[k]);
  s.colorScheme = jour ? 'light' : 'dark';
})();
