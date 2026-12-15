---
name: pont
description: Le pont. La navigation de SM4RT autour d'un cockpit 3D : tu es au centre, entouré de murs d'écrans, un écran par onglet du menu, avec ses chiffres du moment. Un clic déplie l'écran en vraie page SM4RT ; Jarvis s'appelle de partout avec « / ». Il devient ton accueil.
---
# Plugin · pont

Pour qui veut piloter son AIOS depuis un cockpit plutôt que depuis un menu. Sans lui, SM4RT marche exactement pareil : le pont ne fait que montrer ses onglets autrement.

## Ce qu'il fait

- **Les murs.** Trois murs d'écrans autour de toi : Aujourd'hui (Bureau, Outbox, Projets), Savoir (le second cerveau, Fichiers) et Système (Routines, Skills, Connecteurs, Réglages). On tourne avec les flèches, les chiffres 1 à 3, la boussole en bas, ou en glissant.
- **Un écran par onglet du menu SM4RT.** Le pont lit la liste du menu (`interface/assets/menu.js`) : quand le menu du socle change, le pont suit. Un onglet qu'il ne connaît pas encore se range sur le mur qui a le moins d'écrans.
- **Les chiffres du moment.** Chaque écran montre ce qui compte dans son onglet (ce qui attend ta validation, l'avancement des projets, les passages des routines…), lu en direct dans l'interface (`/local/…`), et relu à chaque retour sur le pont.
- **La vraie page au clic.** L'écran se déplie en page SM4RT, dans le cadre du pont, son menu masqué, avec les couleurs choisies dans Réglages > Affichage. Échap la replie à sa place.
- **Tes couleurs, ton mode, ta police.** Le pont suit Réglages > Affichage, comme les pages de SM4RT : la couleur (turquoise, braise, glacier, violet) devient celle de ses écrans et de son décor, le mode jour l'éclaircit, la police devient celle de ses titres (les petites étiquettes restent en JetBrains Mono). `web/palette.js` lit le réglage (`/assets/apparence.js`) et pose les couleurs ; un réglage changé ailleurs (une page dépliée, un autre onglet) recharge le pont à sa place, sur le même mur ou la même page.
- **Produit pour toi.** En tête du mur Aujourd'hui, un écran de plus, hors du menu : le fil de ce qui a été produit dans ton AIOS (3 jours par défaut, ou 24 h, ou 7 jours), le plus récent en haut, une pastille par ligne. Bleu : un document fait avec toi (une fiche sans champ `source:`) ; jaune : un document fait par une automatisation (avec `source:`) ; vert : une routine qui a produit quelque chose ; rouge : une routine plantée. Un clic ouvre les détails : pour un document, son résumé, la session Claude Code et les skills qui l'ont fait, son chemin ; pour une routine, sa skill, la fin de sa sortie, sa durée, son coût. Une recherche, et la légende qui filtre. Autour, un petit tableau de bord : les cibles du plugin okr s'il est branché, ce qui t'attend (Outbox, questions, commentaires), la santé (passages des dernières 24 h, prochaine routine, sauvegarde, fichiers pas enregistrés, alertes) et le coût des 7 derniers jours. Un bouton ramène au pont. Sa page : `plugins/pont/web/fil/`, lue dans `/local/fil`.
- **Jarvis.** « / » (ou le bouton en haut) ouvre le Jarvis du socle (`/local/jarvis`) : il ouvre une page, une app, ou cherche une fiche, et le pont suit.

Rien ne tourne à part : c'est une page servie par l'interface, avec le three.js et les polices du socle. Il marche sur Mac, Linux et Windows.

## Ce qu'il ajoute

| Quoi | Où |
|---|---|
| La page du pont | `plugins/pont/web/`, servie par l'interface à `/plugins/pont/` |
| Ses couleurs et sa police, d'après Réglages > Affichage | `plugins/pont/web/palette.js` (chargé par le pont et par le fil) |
| Le fil « Produit pour toi » | `plugins/pont/web/fil/`, servi à `/plugins/pont/fil/`, avec ses données dans `/local/fil` (le serveur du socle) |
| Le pont comme accueil : `/` ouvre le pont ; SM4RT sans le pont reste sur `/bureau/` (bouton « Accueil classique » du pont) | `interface/os-config.json`, `"accueil": "pont"` |
| Ou le pont ouvert sur le Bureau : `/` ouvre le pont, l'écran Bureau déplié ; Échap ramène aux murs | `interface/os-config.json`, `"accueil": "pont#bureau"` |
| Ou le pont ouvert sur la Galaxie : `/` ouvre le pont, l'écran Second cerveau déplié ; Échap ramène aux murs | `interface/os-config.json`, `"accueil": "pont#accueil"` |
| 1 question d'installation | `questions.md` |

## Brancher

Quand l'utilisateur dit « branche le plugin pont ».

1. Vérifie que `plugins/pont/web/index.html` existe. S'il manque, le socle est trop ancien : propose `git pull socle main` d'abord.
2. **La question.** Pose `pont-1` de `questions.md` (ou reprends la réponse d'un profil).
3. **L'accueil.** Si la réponse est oui : dans `interface/os-config.json`, note la valeur actuelle de `"accueil"` (par défaut `"bureau"`), puis mets `"accueil": "pont#bureau"` (le pont, ouvert sur le Bureau), ou `"pont"` s'il veut arriver sur les murs, ou `"pont#accueil"` sur la Galaxie. Rien d'autre ne change dans le fichier. Pas besoin de relancer l'interface : elle relit ce réglage à chaque visite de `/`.
4. **Vérifie.** Ouvre l'adresse de l'interface (`http://localhost:<port>/`, le port est `"port"` dans `os-config.json`) : le pont s'ouvre, ou ouvre `/plugins/pont/` si l'utilisateur l'a gardé à part. Les écrans montrent des chiffres, un clic ouvre la page.
5. Note dans `journal/log.md` : `- AAAA-MM-JJ · plugin pont branché | accueil : pont (avant : <ancienne valeur>)` (ou `pont#accueil`), ou `| à part, sur /plugins/pont/`.

## Débrancher

Quand l'utilisateur dit « débranche le plugin pont ». Le pont ne garde aucune donnée : rien à archiver.

1. Dans `interface/os-config.json`, si `"accueil"` commence par `"pont"`, remets la valeur notée au branchement dans `journal/log.md` (par défaut `"bureau"`).
2. Note dans `journal/log.md` : `- AAAA-MM-JJ · plugin pont débranché`.

La page reste joignable sur `/plugins/pont/` (elle arrive avec le socle) ; seul l'accueil change.

## Mettre à jour

`git pull socle main` met le pont à jour. Ses réglages (son, mouvement) vivent dans ton navigateur, pas dans le dépôt.

## Ce qui viendra

La voix de Jarvis, le micro, un chat avec ton agent et l'atelier (un agent qui fait lui-même ce qu'on lui confie) viendront en options, chacune facultative.
