---
type: projet
resume: <l'objectif, en une ligne>
domaine: <domaine principal>
statut: actif
echeance: AAAA-MM-JJ
prochaine_etape: <une phrase>
cree: AAAA-MM-JJ
maj: AAAA-MM-JJ
---
# <Nom du projet>

## Le projet
Ce qu'il est, pour qui le lit sans rien savoir : 2 ou 3 phrases. La première dit l'essentiel : la liste des projets la montre. Une ligne vide entre chaque paragraphe.

<Ce que c'est, en 2 ou 3 phrases.>

Pourquoi : <la cible de l'année qu'il sert>

Fini quand : <à quoi on reconnaîtra que c'est fait>

## Jalons
Les grandes étapes, dans l'ordre : `- [ ] <jalon> · <avancement> % · AAAA-MM-JJ`. Le pourcentage et la date sont facultatifs ; `[x]` quand le jalon est atteint. Les tâches d'un jalon s'écrivent en retrait dessous (`  - [ ] <tâche>`) : son avancement se calcule alors tout seul.
- [ ] <un jalon>

## Tâches
- [ ] <une tâche>

## Décisions
Ajout seul : `- AAAA-MM-JJ · <la décision> · pourquoi : <…> · écarté : <…>`

## Livrables
Ce que le projet produit : `- [<nom>](<chemin ou lien>) · <état>` ; état : à venir, en cours, à valider, livré. Un fichier reste rangé dans son domaine ; ici, on le lie.
- [<un livrable>](<chemin ou lien>) · à venir

## Sources
Ce qui nourrit le projet : `- [<nom>](<chemin ou lien>)`.

## Historique
Les bilans de session (skill `bilan`), le plus récent en haut ; les 3 derniers seulement, les autres dans `archives/historique/<slug>.md`.
