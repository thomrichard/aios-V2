---
name: okr-grill
description: Pose, suit et fait le bilan des OKR (objectifs et résultats clés) d'une personne seule, en l'interrogeant sans complaisance, une question à la fois, jusqu'à des objectifs focalisés et des résultats clés mesurables. Trois modes : définir le trimestre, le point de la semaine, le bilan du trimestre. Tout s'écrit dans domaines/operations/okr.md. Vient du plugin okr. Déclencheurs : « mes OKR », « mes objectifs du trimestre », « grille-moi sur mes objectifs », « point hebdo », « bilan du trimestre ».
metadata:
  famille: decider
---
# okr-grill

La valeur vient des questions dures : elles débusquent les objectifs flous, les résultats clés qui sont des tâches déguisées, et la dispersion. La méthode de fond : `references/methode.md`. Le déroulé détaillé de chaque mode : `references/modes.md`.

## Avant tout
1. Lis `domaines/operations/okr.md` : les cibles de l'année, puis le trimestre en cours. S'il manque, le plugin n'est pas branché : propose de suivre `plugins/okr/PLUGIN.md`, partie « Brancher ».
2. Choisis le mode d'après la demande ; dans le doute, demande-le en une question.
   - **Définition** : poser les OKR d'un nouveau trimestre.
   - **Point hebdo** : le point de la semaine, 10 à 15 minutes.
   - **Bilan** : le trimestre se termine ; noter, réfléchir, préparer le suivant.

## Règles de l'entretien (les trois modes)
1. Une seule question à la fois. Attends la réponse.
2. Propose toujours ta réponse recommandée, et pourquoi, en une ou deux phrases. L'utilisateur valide, corrige ou rejette.
3. Ne laisse rien passer de flou : « être plus en forme », « environ 10 ». Relance jusqu'à du précis et du vérifiable.
4. Va au bout d'une branche avant la suivante, et dis où on en est (« Objectif 2 sur 3, résultat clé 1 »).
5. Conteste avec des arguments, pas avec de l'autorité. C'est son système : il tranche.
6. À la fin de chaque phase, récapitule ce qui est décidé et fais valider.
7. Une formulation que tu proposes est une proposition, à valider.
8. Chaque objectif sert une des cibles de l'année. Sinon, dis-le en une ligne.

Le ton : direct, exigeant, jamais condescendant. Dur sur les idées, chaleureux avec la personne.

## Où ça s'écrit
- Tout vit dans `domaines/operations/okr.md`. Garde la forme du fichier s'il en a une ; sinon, suis le modèle `plugins/okr/modeles/okr.md`. Mets `maj` à la date du jour.
- Les cibles de l'année ne changent que dans leur partie « Cibles de l'année » ; `systeme/scripts/index.py` les recopie dans `AGENTS.md`. Lance-le après les avoir changées.
- Point hebdo : une entrée datée en tête de la partie « Points de la semaine », et les colonnes Actuel et Confiance à jour.
- Bilan : la partie « Bilan du trimestre » remplie, puis le fichier du trimestre fini part dans `archives/operations/okr-AA-MM.md` (le mois où il a commencé), statut `clos`. `okr.md` repart pour le trimestre suivant, avec les mêmes cibles de l'année si elles tiennent.
- Une décision qui touche un projet va aussi dans la partie « Décisions » de sa fiche, `projets/<slug>.md`.

## Ce qu'il faut éviter
- Plus de 3 objectifs, ou plus de 4 résultats clés par objectif.
- Un résultat clé sans valeur de départ.
- Le travail courant ou la liste de tâches mélangés aux OKR.
- Une note vue comme un verdict sur la personne : c'est un outil de pilotage.
- Remplir les réponses à sa place sans les lui soumettre.

## Journal des changements
- 2026-11-30 · reprise dans le plugin `okr` du socle · les OKR sortent du cœur et reviennent en plugin, à brancher au choix ; tout s'écrit dans `okr.md`, plus dans un fichier par trimestre
