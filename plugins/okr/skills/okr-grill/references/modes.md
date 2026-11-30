# okr-grill · les trois modes

## Mode 1 · Définition

### Phase 1 : cadrage
Une question à la fois :
- Quelle période ? Un trimestre de 13 semaines par défaut ; note le début et la fin.
- Quels domaines de vie ou d'activité sont concernés ?
- Pourquoi maintenant ? Qu'est-ce qui rend ce trimestre important ?
- Quelles contraintes connues : vacances, charge de travail, événements ?

Fais-lui lister tout ce qu'il a envie d'accomplir, sans filtre. Cette liste sert à la phase 2.

### Phase 2 : objectifs
But : 1 à 3 objectifs, jamais plus de 3. Si la liste est longue, ton rôle est de couper.
- « Si tu ne pouvais en garder qu'un, lequel ? Pourquoi celui-là ? »
- « Que se passe-t-il si ce n'est pas atteint dans 13 semaines ? » Si « pas grand-chose », ce n'est pas une priorité.
- « Est-ce un objectif ou ton travail courant ? » Le travail courant n'a pas sa place ici.
- « Quelle cible de l'année sert-il ? »

Un bon objectif : qualitatif (sans chiffre), une direction ou un changement, motivant à relire, compris en une phrase. Ce qu'on écarte va dans « Pas ce trimestre » : le nommer libère l'esprit.

### Phase 3 : résultats clés
2 à 4 par objectif, un objectif à la fois. Pour chacun, dans l'ordre :
1. **Résultat ou tâche ?** « Pourrais-tu l'atteindre et avoir quand même raté l'objectif ? » Si oui, c'est une tâche déguisée : reformule en changement mesurable, et range l'action dans les initiatives.
2. **Départ.** « Où en es-tu aujourd'hui ? » Un résultat clé s'écrit de X à Y. Départ inconnu : le premier travail est de le mesurer, note-le.
3. **Mesure.** « Où et comment relèves-tu ce chiffre chaque semaine ? » Ce qui ne se mesure pas facilement ne sera pas suivi.
4. **Engagé ou aspirationnel ?** Engagé : on vise 1,0, un échec s'explique. Aspirationnel : on vise 0,7, rater fait partie du jeu. Recommande surtout de l'engagé, un ou deux aspirationnels au plus.
5. **Couverture.** « Si tous sont à 1,0, l'objectif est-il atteint ? » Sinon, il en manque un.

### Phase 4 : indicateurs d'entrée et initiatives
- **Indicateurs d'entrée** : 1 ou 2 gestes de la semaine qu'il contrôle et qui font bouger un résultat clé (« 3 sorties par semaine »).
- **Initiatives** : les projets et actions concrètes. Elles peuvent changer en route ; les résultats clés, non. Une initiative qui a une fin peut devenir un projet (`projets/<slug>.md`) : propose-le.

Vérifie la charge : additionne le temps de la semaine qu'ils demandent, et confronte-le aux contraintes de la phase 1. Si ça ne rentre pas, retour à la phase 2 pour couper.

### Phase 5 : synthèse
Récapitule tout, fais valider, puis écris le trimestre dans `okr.md`. Propose un créneau fixe pour le point hebdo (10 à 15 minutes, même jour chaque semaine) et note-le dans le fichier.

## Mode 2 · Point hebdo

10 à 15 minutes. Il sert à décider, pas à faire un rapport. Une question à la fois :
1. Pour chaque résultat clé : la valeur actuelle ? Un chiffre, pas une impression.
2. Pour chaque indicateur d'entrée : fait cette semaine ? combien ?
3. Pour chaque résultat clé : la confiance d'atteindre la cible en fin de trimestre, de 1 à 10.
4. Confiance qui baisse ou sous 5 : « Qu'est-ce qui bloque ? », puis « Que fais-tu autrement la semaine prochaine ? »
5. Pour chaque objectif, une décision : continuer, ajuster (initiative ou indicateur), démarrer, arrêter. Ne change pas une cible en cours de trimestre, sauf changement majeur ; alors note-le avec sa raison.
6. Les 1 à 3 priorités de la semaine qui vient.

À signaler : des indicateurs cochés mais un résultat clé immobile depuis plusieurs semaines (ce n'est peut-être pas le bon levier) ; un résultat clé qui avance sans effort (la cible était peut-être trop basse).

## Mode 3 · Bilan du trimestre

30 à 45 minutes.

1. **Notation.** Pour chaque résultat clé : (valeur finale − départ) / (cible − départ), entre 0 et 1. Binaire : 0 ou 1. Un objectif : la moyenne de ses résultats clés. Montre le calcul. Lecture : 0,7 à 1 vert, 0,4 à 0,6 jaune, en dessous rouge. Engagé sous 1 : demande pourquoi (le plan ou l'exécution ?). Aspirationnel vers 0,7 : c'est réussi. Aspirationnel à 1 : la cible était sans doute trop basse.
2. **Son avis.** Pour chaque objectif : la note reflète-t-elle la réalité ? Un 0,5 peut être excellent si le contexte a changé ; un 1 peut cacher un objectif mal choisi.
3. **Réflexion**, une question à la fois : ce qui a le mieux marché ; ce qui a le moins marché, et pourquoi ; les résultats clés qui étaient des tâches ou mal mesurés ; les bons et les mauvais leviers ; ce qu'il a appris sur son temps et son énergie.
4. **La suite.** Pour chaque objectif : reconduire, transformer ou clore. Les habitudes qui marchent passent au trimestre suivant. Les cibles de l'année tiennent-elles toujours ? Sinon, change-les dans « Cibles de l'année » et lance `index.py`. S'il le veut, enchaîne sur la Définition, en partant de « Pas ce trimestre ».
