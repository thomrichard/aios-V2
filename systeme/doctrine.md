# Doctrine : qui fait foi, où va quoi

## Qui fait foi

| Objet | Fait foi | Index |
|---|---|---|
| Règles | `AGENTS.md` | — |
| Domaines, champs d'un en-tête, types et statuts | `systeme/metadonnees.md` | la carte d'`AGENTS.md` (générée) |
| Fichier texte | son en-tête | `_index.md` du dossier, et `vues/<type>.md`, tous domaines confondus (générés) |
| Image | sa ligne dans `_images.md` du dossier | — |
| Projet | `projets/<slug>.md` | `projets/_index.md`, les projets actifs d'`AGENTS.md`, et `vues/projet-<slug>.md` pour ses fichiers, où qu'ils soient (générés) |
| Souvenir | `memory/<type>_<sujet>.md` | `memory/MEMORY.md` |
| Skill | `skills/<nom>/SKILL.md` | `skills/_index.md` (généré), et le routeur du domaine qui l'utilise |
| Process | le tableau des étapes de `processus/<slug>.md` | `processus/_index.md` (généré), et le routeur du domaine qui le porte |
| Modèle d'une skill | `systeme/modeles.md` | — |
| Routine | `systeme/routines.md` | — |
| Connexion | `systeme/connexions.md` | — |
| Décision d'un projet | la partie « Décisions » de `projets/<slug>.md` | — |
| Un fichier validé (bouton « Valider » de l'interface, ou validation de nuit après 3 jours) | son statut de fin (`clos`) et `maj` dans son en-tête ; la fiche ne bouge pas et quitte le bureau. Le fichier qu'elle faisait attendre dans `outbox/` la rejoint dans son dossier, et son champ `fichier` suit. Validé par la nuit ne veut pas dire lu : sa ligne dans `outbox/ranges.md` porte « nuit, non lu » | — |
| Règle (vaut pour tout le workspace) | `journal/regles.md` | la ligne courte dans `AGENTS.md` |

## Où va quoi

La place exacte d'un fichier se déduit de son en-tête : colonne « Chemin » de son type dans `systeme/metadonnees.md`. La skill `classer` choisit l'en-tête, `systeme/scripts/ranger.py` range le fichier, et `verifier.py` signale un fichier qui n'est pas à sa place.

| Ce que c'est | Où ça va |
|---|---|
| Un objet d'un domaine | `domaines/<domaine>/` ; un dossier à lui s'il a plusieurs fichiers, qui peut contenir des sous-objets (un dossier à leur nom, avec leur fiche) ; seule la fiche de l'objet du haut a une place réglée |
| Une production datée (post, newsletter) | `domaines/<domaine>/<slug>-AA-MM.md`, sans dossier par type |
| Une fiche (un livrable compris) | à sa place finale dès sa naissance, dans son domaine : elle ne bouge plus. Tant qu'elle n'a pas son statut de fin (`en-cours` comme `a-valider`), elle est sur le bureau ; validée, elle le quitte |
| Ce que l'utilisateur récupère (`outbox/`) | les fichiers à joindre ou à envoyer (un PDF, une image, une page HTML), sous le nom de leur fiche, qui les nomme (champ `fichier: outbox/<nom>`). Validé, le fichier rejoint sa fiche : `outbox/` ne garde que ce qui n'est pas encore utilisé. L'onglet Outbox montre les fiches en `a-valider` sans champ `source:` (ce qu'une routine produit seule, le point du jour le cite) ; ce qu'on écrit ensemble en session naît dans son statut de fin. Y vivent aussi la trace de ce qui est validé (`outbox/ranges.md`), la page `outbox/index.html` (générée) et `outbox/poubelle/` : la validation de nuit y met les doubles et ce qu'aucune fiche ne cite depuis 7 jours. L'utilisateur la parcourt et la vide ; aucun script n'y supprime rien |
| Le bureau | pas un dossier : une vue. L'écran Bureau de l'interface, ou l'agent quand on lui demande « qu'y a-t-il sur mon bureau ? ». Il montre les fiches qui n'ont pas leur statut de fin, les projets en cours, les questions et le point du jour. Ses fichiers de service vivent dans `systeme/bureau/` : le point du jour (`points/`), les questions du rangement (`questions.md`), les points ouverts (`points-ouverts.md`) et les commentaires laissés sur les fiches (`commentaires.json`) |
| Un projet | `projets/<slug>.md` ; ses fichiers restent dans leur domaine |
| Une idée « un jour, peut-être » | dans son domaine, type `idee` (skill `idees`) ; toutes les idées : `vues/idee.md` |
| Un process (une suite de skills qui revient) | `processus/<slug>.md` ; ses skills restent dans `skills/` |
| Une connaissance durable (concept, source) | `savoir/<slug>.md` |
| Un média généré, un composant d'interface | `bibliotheques/medias/`, `bibliotheques/composants/` |
| Une capture de l'extérieur (veille, e-mail) | `inbox/`, avec `source:` dans l'en-tête ; le rangement de 2 h la classe |
| Un PDF, un lien, un fichier qui ne peut pas porter d'en-tête | une fiche à son nom (skill `fiche`), qui le résume et lui sert d'index ; le fichier va à côté d'elle |
| Une vidéo, un son | le dossier des fichiers lourds (`FICHIERS_LOURDS` dans `.env`, un dossier Google Drive synchronisé par exemple), hors du dépôt ; sa fiche reste dans le workspace, champ `fichier` |
| Des données de collecte (ce qu'un script rapporte en volume : captures, exports, planches, sous-titres) | hors du dépôt, dans le dossier de l'outil ou du plugin qui les produit, avec sa propre sauvegarde ; le workspace n'en garde que la fiche |
| Une image | le dossier qui s'en sert, avec sa ligne dans `_images.md` |
| Une question du rangement qui attend ta réponse | `systeme/bureau/questions.md` ; l'élément attend dans l'inbox. Sans réponse après 14 jours, le rangement applique la proposition si elle se défait (jamais supprimer, installer, envoyer ni dépenser) |
| Ce qui reste ouvert (prochaines étapes des projets, points de reprise des bilans, alertes qui durent) | `systeme/bureau/points-ouverts.md`, généré chaque nuit par `systeme/scripts/points_ouverts.py` ; l'agent le passe en revue en session |
| Un profil d'installation | `inbox/`, puis `archives/inbox/` une fois installé |
| Un entretien (`grill-me`) | `journal/entretiens/<sujet>-AA-MM.md` |
| Le bilan d'une session (`bilan`) | la partie « Historique » de `projets/<slug>.md` (les 3 derniers) ; les plus anciens : `archives/historique/<slug>.md` |
| Un plugin partagé : son code, ses modèles, ses skills | son propre dépôt GitHub, listé dans `plugins/catalogue.json` ; une fois branché, `plugins/<nom>/`, décrit par son `PLUGIN.md`, avec sa version dans `VERSION`. Il garde ses propres règles (pas d'en-tête, pas d'`_index.md`). Ce qu'il crée vit à sa place dans le workspace |
| L'interface (le code de Jay, devenu un plugin le 2026-12-18) | le plugin `plugins/interface/`, avec sa licence ; ses réglages à toi : `systeme/interface/os-config.json` |
| Un élément de l'inbox déjà traité | `archives/inbox/AAAA-MM/` |
| Un point du jour vieux de plus de 7 jours | `archives/bureau/` |

## Le cœur et les plugins

Le socle garde le cœur : les fiches et leurs en-têtes, les deux portes (inbox et outbox) et la vue du bureau, les projets, la mémoire, les routines et leur alerte, les skills système, les connexions, les réglages, et l'interface qui les montre. Tout le reste est un plugin : une veille, un éditeur vidéo, un tableau de bord, le lien avec une plateforme.

- Un plugin apporte ce qu'il lui faut : son code, ses données, ses routines, ses skills. Rien de lui ne vit dans le cœur, et le cœur marche sans lui.
- L'interface les lance depuis une page à vignettes (à construire) : une vignette par plugin, avec un lien vers lui ; un plugin pas encore installé reste visible, grisé.
- Un plugin est personnel (il sert un seul workspace et y reste) ou partagé (il se publie, et d'autres le branchent).
- Une action sur les fiches (valider, clore un projet, régler une routine, traiter un commentaire) vit dans le socle, dans une commande de `systeme/scripts/` : l'agent la fait sans aucun plugin. L'interface et chaque plugin qui montre ces fiches proposent l'action et lancent la même commande ; aucun n'en écrit sa propre version.
- Une nouvelle fonction naît en plugin. Ce qui vit déjà dans un workspace migre quand on y touche.
- Le contrat d'un plugin partagé :
  - **Où il vit** : dans son propre dépôt GitHub public (`thomrichard/aios-plugin-<nom>`), une version par tag (`v1.0.0`). Le socle ne garde que le catalogue, `plugins/catalogue.json` : pour chaque plugin, son nom, son titre, ce qu'il fait, son poids, son dépôt, sa version de repli, les plugins qu'il demande (`requiert`) et, pour un écran sorti d'un autre plugin, d'où et depuis quelle version (`sortie_de` : `plugins.py maj` le branche alors chez qui avait cet écran ; ainsi Projets, sorti de l'interface 1.2.0). Rien ne se télécharge chez un membre tant qu'il ne branche pas le plugin.
  - **Un plugin à toi seul** : même forme, dans un dépôt privé. Sa ligne va dans `plugins/catalogue-perso.json` (même forme que le catalogue, avec `"prive": true`), que le socle ne livre pas. `plugins.py` le télécharge et le met à jour comme les autres, par la CLI de GitHub (`gh`) connectée à ton compte.
  - **Comment il se déclare** : `PLUGIN.md` à la racine de son dépôt, avec un en-tête `name` et `description` (comme une skill), `contrat` s'il lit ou écrit les fichiers de l'AIOS (les numéros qu'il comprend : `1`, ou `1-2`), `garder` s'il écrit en marchant (ce qui passe d'une version à l'autre), ce qu'il ajoute et où, puis trois parties, « Brancher », « Débrancher » et « Mettre à jour ». S'il a des questions d'installation : `questions.md`.
  - **Comment on le branche** : « branche le plugin <nom> ». L'agent lit le catalogue, lance `python3 systeme/scripts/plugins.py telecharger <nom>`, qui pose l'archive de la version dans `plugins/<nom>/` et l'écrit dans `plugins/<nom>/VERSION`, puis suit « Brancher ». Ce sont des fichiers normaux, sans dépôt Git imbriqué : la sauvegarde privée les prend avec le reste. « Brancher » copie les modèles du plugin à leur place sans écraser ce qui existe, relie ses skills (`skills/<skill>`, un lien vers `plugins/<nom>/skills/<skill>`), ajoute ses types dans la section « Ce workspace » de `systeme/metadonnees.md`, pose ses questions, puis lance `index.py` et `verifier.py`. `index.py` et `verifier.py` ne lisent pas `plugins/`.
  - **Comment on le met à jour** : `python3 systeme/scripts/plugins.py maj` (ou `maj <nom>`) retélécharge chaque plugin branché dont une version plus récente comprend ton AIOS, et seulement ceux-là, sans attendre le socle : il lit les tags du dépôt sur GitHub et prend le plus récent dont le `PLUGIN.md` comprend le contrat de `systeme/contrat.json`. Ce que dit `garder` passe dans la nouvelle version. La version remplacée reste dans l'historique Git de la sauvegarde.
  - **Le contrat** : `systeme/contrat.json` donne un numéro aux formats qu'un plugin lit ou écrit (en-têtes, tableaux de `systeme/`, `systeme/bureau/`, `outbox/`) et aux scripts qu'il appelle (`valider.py --fiche`, `projet.py`, `commentaires.py`, `routines.py regler`, `index.py`). Quand l'un d'eux change d'une façon qu'un plugin doit connaître, le socle augmente ce numéro ; un plugin qui ne le comprend pas ne l'abîme pas : l'interface montre une page d'explication et n'écrit rien. Un plugin écrit dans un fichier de l'AIOS par un script du socle, pas à la main.
  - **Comment on le débranche** : « débranche le plugin <nom> » ; l'agent suit « Débrancher », qui défait le branchement, range ce que le plugin a créé dans `archives/`, puis le plugin lui-même (`plugins.py ranger <nom>` : `plugins/<nom>/` part dans `archives/plugins/<nom>/`). Rien ne se supprime.
  - **S'il a une page** : `plugins/<nom>/web/`, servie par l'interface à `/plugins/<nom>/` ; s'il a des actions, `plugins/<nom>/routes.js`, servi à `/local/<nom>/…`, qui reçoit de l'interface ses lectures sûres du workspace (`outils` : les fichiers et leurs en-têtes, un chemin vérifié, Git, la lecture d'une fiche projet) ; une ligne dans le menu de l'interface avec `menu:` (et `icone:`) dans l'en-tête de son `PLUGIN.md` (le guide : `plugins/interface/PLUGIN.md`). Il demande alors le plugin interface (`requiert`). Le réglage `"accueil"` de `systeme/interface/os-config.json` peut nommer le plugin : `/` ouvre alors sa page, et l'accueil de SM4RT reste sur `/index.html`. Exemple : le pont.
  - La skill `installation` propose les plugins du catalogue et pose les questions de ceux qu'on branche. `plugins.py liste` dit ce qui est branché, et en quelle version. La page à vignettes de l'interface lira le même catalogue.
  - **L'interface, avant le 2026-12-18**, arrivait avec le socle dans `interface/`. `plugins.py maj` reprend la mise à jour qui la retire : il règle les conflits de `interface/`, met tes réglages dans `systeme/interface/os-config.json`, passe ce qu'elle écrivait en marchant (données, jetons Google) dans `plugins/interface/`, range dans `archives/interface/` ce que tu y avais changé, puis te dit de finir la fusion (`git commit --no-edit`) et de la relancer.
  - **Avant le 2026-12-17**, les plugins arrivaient avec le socle, endormis. La mise à jour qui les retire est reprise par `plugins.py maj` : un plugin qui était branché (le journal, un lien de skill, l'accueil de l'interface, ou un fichier que son branchement crée, les `signes` du catalogue) est retéléchargé dans la version du catalogue ; sinon, son ancien dossier part dans `archives/plugins/<nom>/`.

## En-tête

Gabarit : `systeme/gabarits/fiche.md`. Les domaines, les champs, les types et leurs statuts ne se règlent que dans `systeme/metadonnees.md`. `systeme/scripts/index.py` répercute les domaines dans la carte d'`AGENTS.md` (l'interface les lit elle-même) ; `systeme/scripts/verifier.py` signale un en-tête qui s'en écarte.

Le socle fournit une base qui marche sans rien changer. Les domaines et les types d'un workspace (contenu, vidéo, proposition…) vont dans la section « Ce workspace » de `systeme/metadonnees.md` : la skill `installation` les propose depuis son catalogue.

## Nommage

- Minuscules, tirets, sans espaces ni accents.
- Daté : `<slug>-AA-MM.md`, le titre d'abord, puis l'année et le mois de `cree`. Durable : `<slug>.md`. Le point du jour garde le nom de son jour (`systeme/bureau/points/AAAA-MM-JJ.md`).
- Pas de dossier par type : le type est dans l'en-tête. Seul le domaine est un dossier ; un objet de plusieurs fichiers a le sien, et ses sous-objets y vivent.
- Pas de dossier fourre-tout (`notes/`, `misc/`, `tmp/`). Un nouveau dossier se justifie par deux « oui » sur trois : concept nouveau, usage répété le mois suivant, place pour une future skill.

## Mettre à jour AGENTS.md

| Section | Qui la remplit | Quand elle change |
|---|---|---|
| Qui (nom de l'agent, rôle, ton, qui est l'utilisateur) | la skill `installation`, depuis le profil ou l'entretien | seulement à la demande de l'utilisateur |
| Carte des domaines | `systeme/scripts/index.py`, depuis `systeme/metadonnees.md` | à chaque lancement du script ; on ne l'écrit jamais à la main |
| Projets actifs | `systeme/scripts/index.py`, depuis l'en-tête des fichiers de `projets/` | à chaque lancement du script ; on ne l'écrit jamais à la main |
| Règles, comment tu travailles | l'agent, après accord | quand une règle manque ou qu'une correction revient ; une ligne, au bon endroit, et le pourquoi dans `journal/regles.md` |

- Jamais de réécriture complète sans demande.
- Au-delà de 150 lignes écrites à la main (la carte et les projets actifs, générés, ne comptent pas), le détail part dans un routeur ou dans `systeme/`.
- Le `CLAUDE.md` global de la machine reste vide : tout vit dans le workspace, donc tout reste portable.

## Plafonds

| Fichier | Plafond |
|---|---|
| `AGENTS.md` | 150 lignes, sans la carte ni les projets actifs (générés) |
| `routers/<domaine>.md` | 50 lignes : les routes et les fichiers durables ; un fichier ponctuel (un post, un short) n'y entre pas, `_index.md` le liste |
| `memory/MEMORY.md` | 100 lignes |
| `_index.md` | 100 lignes |
| `SKILL.md` | 80 lignes. De 81 à 120 : une alerte. Au-delà de 120 : il devient un index qui renvoie vers `references/` |
| `systeme/bureau/points/` | 7 jours, puis `archives/bureau/` |
| Un fichier du dépôt | 50 Mo. Au-delà : une alerte, et la sauvegarde de nuit s'arrête (GitHub refuse un fichier de plus de 100 Mo) |

Une skill reprise telle quelle d'un auteur extérieur peut être dispensée du plafond et de la famille : une ligne dans le tableau « Skill dispensée » de la section « Ce workspace » de `systeme/metadonnees.md`.
