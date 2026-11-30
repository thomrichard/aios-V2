---
name: okr
description: Les OKR. Tes trois cibles de l'année, sous les yeux de l'agent dans AGENTS.md, et tes objectifs et résultats clés du trimestre dans un seul fichier, avec une skill pour les poser, les suivre chaque semaine et faire le bilan du trimestre.
---
# Plugin · okr

Pour qui pilote son année avec des cibles chiffrées et son trimestre avec des OKR (objectifs et résultats clés). Sans lui, l'AIOS marche très bien : rien dans le cœur ne lit les OKR.

## Ce qu'il ajoute

| Quoi | Où |
|---|---|
| Le fichier des OKR : les cibles de l'année, puis le trimestre | `domaines/operations/okr.md` (modèle : `modeles/okr.md`) |
| Le type `okr` et sa vue | `systeme/metadonnees.md`, section « Ce workspace » ; `vues/okr.md`, générée |
| La section Objectifs d'`AGENTS.md` : les cibles, recopiées par `index.py`, et le filtre « chaque proposition rapproche d'une cible » | `AGENTS.md`, juste après la section Qui (texte : `agents.md`) |
| Deux lignes dans le routeur `operations` | `routers/operations.md` |
| La skill `okr-grill` : poser ses OKR, le point hebdo, le bilan du trimestre | `skills/okr-grill`, un lien vers `plugins/okr/skills/okr-grill` |
| 2 questions d'installation | `questions.md` |

## Brancher

Quand l'utilisateur dit « branche le plugin okr ». Chaque étape vérifie d'abord ce qui existe déjà : un AIOS qui a déjà des OKR garde les siens, rien ne s'écrase.

1. **Le fichier.** Si `domaines/operations/okr.md` manque, copie `modeles/okr.md` à sa place, avec la date du jour dans `cree` et `maj`. S'il existe, garde-le tel quel. S'il manque mais qu'un débranchement passé l'a rangé dans `archives/operations/`, propose de le reprendre (statut `en-cours`) plutôt que de partir du modèle.
2. **Le type.** Si aucun tableau de `systeme/metadonnees.md` n'a déjà le type `okr`, ajoute cette ligne au tableau des types de la section « Ce workspace » :
   `| okr | Les objectifs et résultats clés du trimestre | en-cours, clos | clos | `domaines/<domaine>/<slug>.md` |`
3. **AGENTS.md.** Si la section `## Objectifs` manque, colle le contenu de `agents.md` juste avant `## Les deux portes et le bureau`. Il tient en 5 lignes écrites à la main : `AGENTS.md` a un plafond de 150.
4. **Le routeur.** Dans `routers/operations.md`, partie « Où vit quoi », ajoute `- OKR du trimestre : `domaines/operations/okr.md``, et dans la partie « Skills », `- `okr-grill` : poser ses OKR, faire le point de la semaine, faire le bilan du trimestre`.
5. **La skill.** Si `skills/okr-grill` manque : `ln -s ../plugins/okr/skills/okr-grill skills/okr-grill`.
6. **Les questions.** Pose celles de `questions.md` restées sans réponse (ou reprends les réponses d'un profil), une à la fois, et écris-les dans `okr.md`. Pour un trimestre bien construit, propose `okr-grill`, mode Définition.
7. Lance `python3 systeme/scripts/index.py`, puis `python3 systeme/scripts/verifier.py`, jusqu'à « Tout est en ordre ». Les cibles apparaissent dans `AGENTS.md`.
8. Note dans `journal/log.md` : `- AAAA-MM-JJ · plugin okr branché`.

## Débrancher

Quand l'utilisateur dit « débranche le plugin okr ». Rien ne se supprime : ses OKR partent dans les archives, et il les retrouve s'il rebranche.

1. Déplace `domaines/operations/okr.md` dans `archives/operations/` (et tout autre fichier de type `okr`, listé par `vues/okr.md`), en passant leur statut à `clos`. Si le nom y est déjà pris, ajoute la date du jour : `okr-AAAA-MM-JJ.md`.
2. Retire la ligne du type `okr` de `systeme/metadonnees.md`.
3. Retire de `AGENTS.md` toute la section `## Objectifs` (jusqu'à `## Les deux portes et le bureau`), et la ligne « Les objectifs du trimestre » du tableau « Où chercher » s'il en a une.
4. Retire les deux lignes du routeur `operations` (étape 4 de « Brancher »).
5. Retire le lien `skills/okr-grill` (`rm skills/okr-grill` : c'est un lien, la skill reste dans le plugin).
6. Lance `index.py` (la vue `vues/okr.md` disparaît seule), puis `verifier.py`, jusqu'à « Tout est en ordre ».
7. Note dans `journal/log.md` : `- AAAA-MM-JJ · plugin okr débranché`.

## Tu avais déjà des OKR avant le 30 novembre 2026

Ce jour-là, les OKR sont sortis du cœur. Ta mise à jour suivante (`git pull socle main`) bute sur des conflits : `AGENTS.md` (ta section Objectifs), `domaines/operations/okr.md` et `vues/okr.md` (supprimés dans le socle, gardés chez toi), et quelques `_index.md`. Garde ta version partout, puis relance `index.py`. Ensuite, `verifier.py` signale « type « okr » absent » : c'est normal, branche le plugin. Il garde ton `okr.md` et tes cibles, et remet le type et sa vue.

## Mettre à jour

`git pull socle main` met le plugin à jour, la skill comprise (c'est un lien). Ton `okr.md` ne bouge pas : il vit chez toi, pas dans le plugin.
