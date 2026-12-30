# Journal de conception d'AIOS v2

Les choix qui ont façonné le socle, et leur pourquoi. Une entrée par décision : la date, la décision, pourquoi, ce qu'on a écarté. Ajout seul : une décision qui change s'écrit dans une nouvelle entrée, qui renvoie à l'ancienne.

À ne pas confondre avec `journal/regles.md` (l'ancien `journal/decisions.md`) et la partie « Décisions » de chaque projet, qui servent à l'utilisateur d'un AIOS installé pour noter ses propres règles et décisions. Les entrées ci-dessous gardent les chemins de leur date.

## 2026-10-22 · Un socle neutre et portable

- **Décision.** Les mêmes fichiers servent Claude Code, Codex et Gemini CLI. Seul `AGENTS.md` fait foi ; `CLAUDE.md` l'importe, `.gemini/settings.json` le désigne à Gemini CLI. Le socle ne contient rien de personnel.
- **Pourquoi.** Changer d'agent ne doit rien coûter : seule la commande de lancement change. Un socle neutre se partage, et chacun peut récupérer ses mises à jour sans perdre ce qui est à lui.
- **Écarté.** Un fichier de règles par agent, qu'il faudrait tenir d'accord à la main. Un `CLAUDE.md` global sur la machine : tout vit dans le workspace.

## 2026-10-22 · Une installation en une phrase, à partir d'un profil préparé avec grill-me

- **Décision.** Avant un atelier, chacun prépare son profil en répondant aux questions imposées avec `grill-me`. Le jour venu, il donne à son agent l'adresse du socle et ce profil, en une phrase. L'installation ne pose que les questions restées sans réponse.
- **Pourquoi.** Le temps d'atelier sert à installer et à comprendre, pas à répondre à un questionnaire. Une seule façon de poser des questions (`grill-me`), qu'on prépare ou qu'on installe.
- **Écarté.** Un questionnaire complet pendant l'installation ; un formulaire à part de `grill-me`.

## 2026-10-22 · L'interface SM4RT, tirée de l'Agentic OS v2 de Jay E | RoboNuggets

- **Décision.** Reprendre le kit de Jay (licence MIT), le traduire en français, le renommer SM4RT et le brancher sur le workspace. Ses domaines, ses routines et ses applications sont générés depuis les réglages. Chaque changement au kit est noté dans `interface/MODIFS.md`.
- **Pourquoi.** Une interface éprouvée plutôt qu'une à écrire. Des fichiers générés, pour qu'elle ne diverge jamais du workspace. La liste des changements permet de reprendre une nouvelle version du kit.
- **Écarté.** Écrire une interface de zéro ; tenir ses fichiers de configuration à la main.

## 2026-10-23 · Un réglage, un seul endroit

- **Décision.** `systeme/metadonnees.md` porte les domaines, les champs d'en-tête, les types, leurs statuts, leurs statuts de fin et leur chemin. On change une ligne ; `index.py` répercute dans `AGENTS.md` (carte des domaines, projets actifs) et dans l'interface. Les domaines restent visibles dans `AGENTS.md`, lu à chaque échange, mais cette carte est générée.
- **Pourquoi.** Régler une fois, et que tous les agents suivent. Avant, les clés et les valeurs étaient éparpillées (doctrine, gabarit), et le gabarit du socle listait même des domaines personnels.
- **Écarté.** Écrire la carte des domaines à la main dans `AGENTS.md`. Retirer les domaines d'`AGENTS.md` : l'agent doit les avoir sous les yeux à chaque échange.

## 2026-10-23 · Base, catalogue, sur mesure

- **Décision.** Le socle marche sans rien régler. L'installation explique les mots (domaine, type, statut) avec un exemple, puis propose des domaines et des types tirés d'un catalogue ; la personne garde, renomme ou retire. Ce qui est à elle va dans la section « Ce workspace » de `systeme/metadonnees.md`, où le socle n'écrit jamais.
- **Pourquoi.** « Tout paramétrable » fait peur au départ. On choisit plus facilement qu'on ne part de zéro, et chacun repart avec son AIOS.
- **Écarté.** Une page blanche à remplir ; une liste imposée de domaines.

## 2026-10-23 · Ce qui bouge est un champ ; ce qui ne bouge pas peut être un dossier

- **Décision.** Le statut est un champ de l'en-tête, jamais un dossier. Un objet garde sa place toute sa vie.
- **Pourquoi.** Un fichier qui change de dossier à chaque étape casse les liens qui pointent vers lui.
- **Écarté.** Des dossiers par étape (`en-cours/`, `publie/`…).

## 2026-10-23 · Un mot est soit un type, soit un statut

- **Décision.** Un même mot ne peut pas servir aux deux. `idee` était les deux : le premier statut d'un contenu devient `sujet`. Le vérificateur signale un mot à la fois type et statut.
- **Pourquoi.** Un mot à deux sens trompe l'agent quand il classe.
- **Écarté.** Garder `idee` comme statut de départ des contenus.

## 2026-10-23 · Projets : actif, bloque, clos, abandonne

- **Décision.** Quatre statuts pour un projet. Pour un projet bloqué, la prochaine étape dit ce qui le débloque. La colonne « Fin » de chaque type dit quels statuts terminent une vie : un projet reste dans les projets actifs d'`AGENTS.md` tant qu'il n'en a pas un.
- **Pourquoi.** Abandonné n'est pas terminé, et ça compte au bilan. La colonne « Fin » garde la liste des projets actifs juste, même si on renomme ses statuts.
- **Écarté.** Un seul statut de fin ; une liste des projets actifs écrite à la main.

## 2026-10-23 · `cree`, la date de naissance

- **Décision.** Chaque en-tête porte `cree`. Un champ n'entre dans l'en-tête que si quelque chose le lit.
- **Pourquoi.** Le rangement s'en sert pour nommer un fichier daté (`<date>` dans la colonne « Chemin »).
- **Écarté.** Des champs ajoutés « au cas où », que rien ne lit.

## 2026-10-23 · Ranger, c'est mettre les bonnes métadonnées : la place s'en déduit

- **Décision.** Chaque type a une colonne « Chemin » dans `systeme/metadonnees.md`. Le travail est découpé : `fiche` crée, `classer` choisit les métadonnées, `ranger.py` déplace (sans IA), `rangement` est la routine de nuit qui enchaîne.
- **Pourquoi.** La même logique sert l'inbox, un fichier mal rangé, une fiche qu'on vient d'écrire. Le jugement va à l'IA, le mécanique au script.
- **Écarté.** Une seule grosse skill qui crée, juge et déplace ; laisser l'IA choisir le dossier à chaque fois.

## 2026-10-23 · L'outbox est une vitrine

- **Décision.** Un livrable reste dans son domaine ; il s'affiche dans `outbox/index.html` grâce à son statut `a-valider`. Dans `outbox/` ne vivent que le point du jour, les questions en attente et la page générée.
- **Pourquoi.** Un objet, un endroit : un livrable déplacé vers l'outbox puis remis dans son domaine change de place deux fois.
- **Écarté.** Déposer les livrables dans `outbox/`.

## 2026-10-23 · La nuit, aucune question

- **Décision.** Le rangement de nuit ne devine jamais. Ce qui demande une réponse attend dans `outbox/questions.md`, avec une proposition ; l'agent le signale en début de session, et l'on y répond quand on veut (« réponds aux questions du rangement »).
- **Pourquoi.** Personne n'est là pour répondre à 2 h, et un classement deviné est pire qu'un élément qui attend.
- **Écarté.** Classer au mieux et laisser corriger après.

## 2026-10-23 · Les fichiers lourds sortent du dépôt

- **Décision.** Vidéos et sons vont dans un dossier hors du dépôt (`FICHIERS_LOURDS` dans `.env`), par exemple un dossier Google Drive synchronisé ; leur fiche garde leur chemin (champ `fichier`). Côté droits : sur sa machine, c'est un dossier local, rien à régler ; depuis le cloud, c'est le connecteur Google Drive.
- **Pourquoi.** Un dépôt Git n'est pas fait pour des fichiers de plusieurs centaines de mégaoctets.
- **Écarté.** Garder les vidéos dans le dépôt.

## 2026-10-23 · Une fiche compagnon pour ce qui ne peut pas porter d'en-tête

- **Décision.** Un PDF, un lien ou une vidéo a une fiche à son nom qui le résume et lui sert d'index ; le fichier vit à côté d'elle. Une image a sa ligne dans le `_images.md` de son dossier.
- **Pourquoi.** L'agent trouve tout par les en-têtes et les index : un fichier sans en-tête lui serait invisible.
- **Écarté.** Laisser ces fichiers sans description.

## 2026-10-23 · Pas de dossier par type, et le titre d'abord

- **Décision.** Le type d'un fichier est dans son en-tête, jamais dans un dossier : seul le domaine reste un dossier, plus le dossier d'un objet de plusieurs fichiers. Un fichier daté s'appelle `<titre>-AA-MM.md` : le titre, puis l'année et le mois de `cree`. Le point du jour garde le nom de son jour. Précise « Ce qui bouge est un champ ; ce qui ne bouge pas peut être un dossier » : le type ne bouge pas, mais il n'est pas un dossier.
- **Pourquoi.** On classe par les métadonnées : un dossier par type répète l'en-tête, et l'agent trouve tout par les en-têtes et les index. Le domaine reste un dossier, parce qu'il ne bouge presque jamais et que les routeurs, les index et l'interface s'appuient dessus. Un nom commence par ce qu'on cherche.
- **Écarté.** Des dossiers par type (`videos/`, `livrables/`, `comptes-rendus/`) ; tout à plat, sans dossier de domaine ; la date complète en tête du nom (`AAAA-MM-JJ-<titre>.md`).

## 2026-10-23 · L'agent s'ajuste avec calibrate et note

- **Décision.** Deux skills. `calibrate`, reprise de celle de Jay E | RoboNuggets (licence MIT, copiée dans `skills/calibrate/LICENSE`), traduite et adaptée : en fin de session, l'agent relit la discussion et propose au plus 7 changements numérotés (skills, `AGENTS.md`, mémoire, réglages) ; l'utilisateur choisit, l'agent applique. Elle a un calibrage léger (3 propositions), reprend les retours de `note`, ne tourne jamais dans une routine, et dans un AIOS installé ne modifie pas une skill du socle. `note` met un retour sur une skill de côté dans `skills/<nom>/feedback.md`, sans couper le travail ; il s'applique à froid, à la demande ou à la prochaine `calibrate`, puis il est coché, jamais supprimé.
- **Pourquoi.** Qu'une correction ne revienne pas : c'est le mécanisme par lequel l'agent s'ajuste à son utilisateur. Le socle citait déjà ces deux skills sans qu'elles existent. Ne pas toucher aux skills du socle garde ses mises à jour possibles.
- **Écarté.** Corriger une skill en plein travail ; appliquer un retour sans l'accord de l'utilisateur ; écrire une `calibrate` de zéro plutôt que reprendre celle de Jay.

## 2026-10-23 · align et devil, et une skill par usage

- **Décision.** Deux skills, réécrites d'après les vidéos de Jay E | RoboNuggets (ses fichiers ne sont pas publics). `align` : avant une tâche floue, l'agent pose d'un coup quelques questions à choix (a, b, c), sa recommandation en premier ; on répond en une ligne (« 1a, 2c, 3b ») ; exactement 3 sans nombre donné, 5 au plus, aucune trace écrite. `devil` : N objections sérieuses sur un choix (3 par défaut), de la plus grave à la moins grave, chacune avec ce qui la fonde et ce qui la lèverait, vérifiées dans le workspace, puis un verdict. `align` ne double pas `grill-me` : une skill par usage. `grill-me` explore et décide (une question à la fois, une fiche écrite, 15 à 45 minutes) ; `align` vise juste avant d'exécuter (toutes les questions d'un coup, sans trace, 30 secondes) ; `devil` contredit avant de s'engager. Au-delà de 5 questions, ou pour décider, `align` renvoie à `grill-me`.
- **Pourquoi.** Un brief flou coûte des allers-retours ; un modèle a tendance à dire oui. Thomas a challengé le doublon avec `grill-me` : les deux n'ont ni le même rythme, ni la même durée, ni la même trace.
- **Écarté.** Faire d'`align` une variante courte de `grill-me` ; une seule skill de questions pour tous les usages.

## 2026-10-23 · close : clôturer une session sans rien perdre

- **Décision.** Une skill `close`, reprise de la skill close de Thomas (classroom « Faire vivre ton AIOS »), adaptée à AIOS v2. Cinq temps : l'inventaire en quatre (décisions avec leur pourquoi, livrables, ce qui n'existe que dans le chat, sujets ouverts), montré avant d'écrire ; chaque élément à sa place (`journal/decisions.md` ; `fiche` puis `classer`, ou `inbox/capture.md` dans le doute ; `projets/<slug>.md` ; `journal/log.md` ; `memory/`) ; chaque sujet ouvert devient une tâche à reprendre (dans son projet, dans un projet proposé, ou en ligne de capture que le rangement de nuit range) ; rien ne traîne (livrable promis, process lancés, `git status` avec un commit proposé et jamais de push sans accord, index et vérificateur) ; le récap (fait, écrit où, en attente, point de reprise exact), avec `calibrate` proposée s'il y a eu des corrections. Une session longue laisse un bilan dans `journal/clotures/<sujet>-AA-MM.md` (nouveau type de base `cloture`). Partage des rôles : `close` garde le contenu ; `calibrate` fait apprendre l'agent (règles, skills).
- **Pourquoi.** Que le chat puisse disparaître sans rien perdre. On perd rarement la décision ; on perd le chemin : les options écartées, et pourquoi.
- **Écarté.** Laisser `close` modifier les règles ou les skills : c'est le travail de `calibrate`. Pousser sans accord en fin de session.

## 2026-10-23 · Le tutoiement par défaut

- **Décision.** Le socle tutoie l'utilisateur par défaut (`AGENTS.md`, section Qui), et la question 4 de l'installation propose de choisir « tu ou vous ».
- **Pourquoi.** Dans l'essai réel de `close`, l'agent vouvoyait Thomas, parce que le socle ne disait rien : le ton changeait d'une session à l'autre. Thomas préfère le tutoiement, qui est aussi la norme dans tout le Club SMART, le public principal du kit.
- **Écarté.** Laisser la question ouverte : l'agent choisit au hasard, et ça varie. Vouvoyer par défaut : en décalage avec le Club. Le choix reste possible à l'installation.

## 2026-10-23 · search-connectors : brancher un outil par la voie la plus légère

- **Décision.** Une skill `search-connectors`, réécrite d'après Jay E | RoboNuggets (son fichier n'est pas public). Pour brancher une application, l'agent part du besoin et de ce qui est déjà branché, cherche dans l'ordre de `systeme/connexions.md` (outil officiel, CLI, API, MCP de la communauté), compare dans un tableau (couverture, entretien, risques) et recommande la voie la plus légère. Il n'installe qu'avec un oui, les clés dans `.env`, puis il teste par une vraie lecture et inscrit la connexion.
- **Pourquoi.** Une connexion se choisit sur des sources lues, pas de mémoire, et se tient à un seul endroit. Brancher, c'est toucher un système externe : il faut l'accord.
- **Écarté.** Brancher le premier MCP trouvé ; installer sans accord ; demander une clé dans le chat.

## 2026-10-23 · reprendre, l'autre moitié de close

- **Décision.** Une skill `reprendre`, réécrite d'après la skill `onboard` de Jay E | RoboNuggets, renommée par Thomas. Elle remet une session à niveau sur un projet ou un sujet : où on en est, ce qui est décidé, ce qui reste ouvert, la prochaine action. Elle n'écrit rien. `close` écrit le point de reprise ; `reprendre` le relit.
- **Pourquoi.** Une nouvelle session, ou une session lancée en parallèle, se met à niveau sans tout réexpliquer. Le projet (`projets/<slug>.md`) sert de dossier partagé entre les sessions.
- **Écarté.** Reprendre `coordinate` et `onboard` de Jay : `close` et `reprendre` les remplacent, puisque le fichier du projet fait déjà le lien entre les sessions.

## 2026-10-23 · burst : plusieurs variantes pour choisir

- **Décision.** Une skill `burst`, réécrite d'après Jay E | RoboNuggets : N variantes vraiment différentes d'un livrable (3 par défaut, 5 au plus), chacune sur un axe annoncé, pour choisir et repartir de la plus proche.
- **Pourquoi.** On arrive plus vite à la cible en choisissant parmi plusieurs options qu'en corrigeant une seule version.
- **Écarté.** Des quasi-doublons ; corriger une seule version de proche en proche.

## 2026-10-23 · humanizer : que le texte sonne comme son auteur

- **Décision.** Une skill `humanizer`, réécrite d'après Jay E | RoboNuggets, pour le français : elle retire les tics d'écriture « IA » (`references/motifs.md`, une quarantaine de motifs) en gardant la voix de l'auteur, avec des modes script, newsletter, post et page.
- **Pourquoi.** Le but n'est pas de tromper un détecteur : c'est que le texte sonne comme son auteur, et qu'il dise les choses plus clairement.
- **Écarté.** Viser un détecteur d'IA ; inventer des faits ou des anecdotes pour « faire humain ».

## 2026-10-23 · surprise-me : ne montrer que ce qu'on a vu

- **Décision.** Une skill `surprise-me`, réécrite d'après Jay E | RoboNuggets (son fichier n'est pas public). Pour une création visuelle « propre mais banale », l'agent annonce une autre direction, impose au moins trois techniques avancées, et fait une boucle capture, critique, amélioration (2 à 4 tours, ordinateur et mobile) avant de montrer le résultat. La charte de l'utilisateur reste ; la forme ose. Sans moyen de capture, l'agent critique à partir du code et le dit. Sa place : `burst` donne plusieurs directions à comparer ; `surprise-me` pousse une direction beaucoup plus loin, en se relisant.
- **Pourquoi.** Le premier jet d'un modèle est le plus probable, donc déjà vu. L'essai réel l'a montré : la boucle a trouvé un défaut grave, invisible à la lecture du code (tout le bas de la page restait masqué), et l'a réparé. Montrer seulement ce qu'on a vu change le résultat.
- **Écarté.** Montrer un rendu jamais regardé ; faire semblant d'avoir vu le rendu sans capture ; sortir de la charte pour oser.

## 2026-10-24 · Les vues : un index par type et par projet

- **Décision.** `index.py` génère des vues depuis les en-têtes, dans `vues/` : `vues/<type>.md` (tous les fichiers d'un type, tous domaines confondus, les vivants d'abord dans l'ordre de leurs statuts, avec les champs réglés qu'ils remplissent, comme `ressortir` pour une idée) ; `vues/projet-<slug>.md` (tous les fichiers qui portent `projet: <slug>`, où qu'ils soient) ; `vues/_index.md`, la liste des vues (`projet` et `processus` renvoient à leur index). Une vue sans fichier disparaît, et `index.py --check` signale une vue périmée. Les `_index.md` des dossiers gagnent une colonne Type. `AGENTS.md` y mène par une ligne de « Où chercher ».
- **Pourquoi.** Depuis la règle 8 (pas de dossier par type), aucun dossier ne dit plus le type d'un fichier. Pour voir toutes les idées, ou tous les fichiers d'un projet rangés dans plusieurs domaines, il fallait un `grep`.
- **Écarté.** Une skill de recherche : le nom de la vue est celui du type, donc une route dans « Où chercher » suffit (deux sauts). Revenir aux dossiers par type. Des vues réglées dans un tableau (filtre, regroupement, colonnes) : rien ne les demande pour l'instant, et le cas `a-valider` est déjà dans `outbox/index.html`. On y reviendra si un besoin revient que les vues automatiques ne couvrent pas.

## 2026-10-24 · Un plafond pour le rangement, et la sauvegarde de nuit

- **Décision.** Le rangement de nuit a un plafond par défaut : 20 éléments par nuit ; au-delà, il range les plus anciens d'abord et laisse le reste à la nuit suivante. Une nouvelle routine directe, sans IA, « Sauvegarde de nuit », tourne à 3 h, après le rangement : elle committe le travail du jour et le pousse vers le distant `prive`, le dépôt privé de l'utilisateur, jamais vers `socle`. La mettre en place vaut accord pour ce push. L'installation a une 15e question : l'adresse du dépôt privé, ajoutée comme distant `prive`.
- **Pourquoi.** Personne ne surveille la nuit : une veille qui dépose 300 fichiers, ou une boucle, ne doit pas tout consommer, et le quota de l'abonnement sert aussi le matin. La sauvegarde va vers `prive`, parce qu'on ne pousse jamais dans le socle.
- **Écarté.** Un rangement sans plafond ; pousser vers `socle` ; demander l'accord à chaque push de nuit, alors que personne n'est là pour répondre.

## 2026-10-24 · Le plafond d'AGENTS.md compte le texte écrit

- **Décision.** `verifier.py` ne compte plus les blocs générés d'`AGENTS.md` (la carte des domaines et les projets actifs) dans son plafond de 150 lignes.
- **Pourquoi.** Ces blocs grossissent seuls : un domaine ou un projet de plus, et l'alerte tombait sans qu'aucune règle ait été écrite. Le plafond sert à garder court ce qu'on écrit à la main.
- **Écarté.** Relever le plafond : l'alerte serait revenue avec les projets. Raccourcir les sections de l'utilisateur pour faire de la place.

## 2026-10-24 · Les idées « un jour, peut-être » entrent dans le socle

- **Décision.** Les idées passent du sur mesure de Thomas au socle. Une skill `idees` : noter sans question, après le test en trois questions (un sujet, un projet ou une idée) ; creuser (`grill-me` court, dans la fiche, statut `en-reflexion`) ; faire ressortir (`vues/idee.md`, colonne Ressortir, quand un sujet proche démarre) ; trier (les `notee` de plus de 3 mois, en un lot) ; lancer (statut `lancee`, projet créé, et `projet: <slug>` sur l'idée). L'installation ajoute le type `idee` et le champ `ressortir` dans « Ce workspace » pour tout le monde, sauf refus. `AGENTS.md` a une section « Idées » de deux lignes.
- **Pourquoi.** Thomas juge que le système concerne tout le monde.
- **Écarté.** Le garder comme sur mesure propre à l'AIOS de Thomas. Le mettre dans la base de `systeme/metadonnees.md` : il passe par « Ce workspace », pour qu'on puisse le refuser.

## 2026-10-24 · L'onglet Fichiers : un éditeur dans l'interface

- **Décision.** L'interface SM4RT a un septième onglet, « Fichiers » : la liste des fichiers du workspace (par dossier, les domaines d'abord), une recherche, quatre filtres sur l'en-tête (type, statut, domaine, projet), et le fichier en aperçu, en Markdown, ou les deux côte à côte. Quatre choix :
  1. l'éditeur vit dans l'interface existante (un onglet du second cerveau), avec le même style ;
  2. on édite le Markdown brut, à côté d'un aperçu mis en forme ;
  3. l'enregistrement est explicite : il met `maj` à jour et relance `index.py` ; jamais d'écrasement silencieux d'une version modifiée par un agent ou une routine ;
  4. pas de création, de renommage ni de suppression de fichier dans cette première version.
- **Pourquoi.** Le Markdown reste la source : rien ne se perd (l'en-tête, les tableaux). L'enregistrement relance l'index, pour que les index et les vues suivent. Ranger reste le travail de `classer` et du rangement.
- **Écarté.** Un outil à part ; un éditeur « tel écran tel résultat » ; l'enregistrement automatique ; créer, renommer ou supprimer depuis l'éditeur.

## 2026-10-24 · L'Aperçu de l'onglet Fichiers devient modifiable

- **Décision.** Dans l'onglet Fichiers, on écrit directement dans l'aperçu mis en forme, sur la page entière, à la demande de Thomas : une barre de mise en forme, et les habitudes du Markdown en tapant. L'en-tête reste une carte non modifiable dans l'aperçu. Garde-fou : chaque bloc garde son texte d'origine, et seuls les blocs touchés sont réécrits en Markdown, à la façon du workspace. Précise le choix 2 de l'entrée « L'onglet Fichiers » : le Markdown reste la source.
- **Pourquoi.** Écrire sans connaître la syntaxe. Le garde-fou évite qu'un mot changé réécrive tout le fichier : Git ne voit que le passage.
- **Écarté.** L'édition bloc par bloc, avec une barre qui apparaît sur chaque bloc : même résultat dans le fichier, moins naturel à l'usage. Une simple barre de boutons au-dessus du Markdown.

## 2026-10-24 · L'interface garde le Mac éveillé la nuit

- **Décision.** Sur Mac, `interface.py installer` lance l'interface sous `caffeinate -s` : tant qu'elle tourne, le Mac ne se met pas en veille s'il est sur secteur. `etat` dit si c'est en place.
- **Pourquoi.** Un Mac en veille ne lance pas les routines de nuit : le rangement de 2 h est parti à 10 h 26, au réveil. L'interface est déjà toujours allumée et relancée par launchd : c'est le bon endroit, sans un service de plus. Thomas le faisait déjà avec l'ancien hub de son premier AIOS.
- **Écarté.** `pmset repeat wake` (réveil programmé) : il demande le mot de passe administrateur et touche un réglage du système. Un service à part, rien que pour `caffeinate`. Garder le Mac éveillé sur batterie : ça viderait la batterie.

## 2026-10-25 · Le widget e-mails apprend dans un carnet

- **Décision.** Le widget e-mails de l'interface classe chaque message en trois temps : les règles du carnet `domaines/operations/mail-apprentissage.md` (expéditeur, domaine ou mot de l'objet), puis les mots-clés de `os-config.json`, puis le doute. Un message que rien ne classe (hors envois automatiques) est écrit dans `interface/snapshots/mail-doutes.json` ; l'agent le demande à l'utilisateur, et la réponse devient une ligne du carnet. Quand un mot revient souvent, l'agent propose de l'ajouter aux mots-clés. Le carnet est un fichier du workspace, de type `tableau`.
- **Pourquoi.** Les mots-clés seuls se trompent et ne s'améliorent pas : 16 messages sur 38 tombaient dans « autre ». Un carnet en Markdown se lit, se corrige à la main dans l'onglet Fichiers et s'ajoute à Git, contrairement à un modèle opaque. C'est le principe « dans le doute, l'IA demande » appliqué à un widget.
- **Écarté.** Deviner en silence (le tri ne progresse jamais). Une base de données ou un modèle entraîné (illisible, pas corrigeable à la main). Un serveur qui écrit lui-même dans le workspace : il écrit seulement dans `snapshots/`, et c'est l'agent qui tient le carnet. Poser la question sur tous les messages, newsletters comprises : trop de bruit.
- **Reste à faire.** Faire passer les doutes dans `outbox/questions.md` par le rangement de 2 h (changement de la skill `rangement`, à décider).

## 2026-10-25 · Les doutes e-mail se règlent dans le widget

- **Décision.** Le widget e-mails affiche un bandeau « À classer » avec le premier doute et quatre boutons (partenariat, coaching, perso, autre), pour l'adresse ou pour tout le domaine. Un clic appelle `POST /api/email-learn`, qui ajoute la règle au carnet `mail-apprentissage.md`. Précise l'entrée « Le widget e-mails apprend dans un carnet » : le serveur écrit maintenant dans le carnet, mais seulement par cette route, avec des valeurs contrôlées (type et catégorie d'une liste, pas de `|` ni de saut de ligne).
- **Pourquoi.** Thomas veut voir et trancher les questions là où il voit ses e-mails, sans passer par un fichier technique.
- **Écarté.** Mettre les doutes dans `outbox/questions.md` par le rangement de 2 h : plus lent, et les questions sont éloignées du widget.


## 2026-10-27 · Règles et décisions

- **Décision.** Deux sortes de décisions. Une décision vaut pour un projet : elle vit dans la fiche du projet, partie « Décisions » (nouvelle partie du gabarit projet). Une règle vaut pour tout le workspace et dure : elle va dans `journal/regles.md`, l'ancien `journal/decisions.md`, renommé. La phrase à retenir : « une règle vaut pour tout le workspace et dure ; une décision vaut pour un projet et vit avec lui ». `AGENTS.md`, la doctrine, les skills `close`, `reprendre`, `calibrate`, `devil` et `installation` suivent ; le profil d'installation a maintenant « Règles déjà fixées ».
- **Pourquoi.** Une décision de projet n'appartient qu'au projet, et la synthèse d'un projet doit tout réunir au même endroit ; une règle appartient à l'ensemble.
- **Écarté.** Un seul journal où chaque décision porte le nom de son projet. Les noms « Principes » (trop solennel pour les petits réglages) et « Choix de fonctionnement / Décisions de projet » (trop longs).

## 2026-10-28 · L'onglet Projets, et une fiche projet plus riche

- **Décision.** L'interface a un onglet « Projets » : chaque projet de `projets/` en deux vues du même fichier. Atelier : quatre tuiles (avancement, échéance, tâches, livrables à valider), la frise des jalons, puis ce qui entre, ce qui se fait, ce qui sort. Fiche : les parties du fichier, ce qui a changé depuis la dernière lecture (gardée dans le navigateur), et le fil du projet (Git et `journal/log.md`). Chaque geste réécrit une ligne du `.md`, avec les garde-fous de l'éditeur. Le gabarit projet gagne « Jalons » (`- [ ] <jalon> · <avancement> % · AAAA-MM-JJ`, pourcentage et date facultatifs), « Livrables » (`- [<nom>](<chemin ou lien>) · <état>` : à venir, en cours, à valider, livré) et « Sources » ; « Fichiers » disparaît du gabarit, et l'onglet la lit encore comme des sources. L'apparence (nuit, jour ou auto, quatre couleurs) se règle dans l'onglet, et tout le style tient dans les variables en haut de `interface/projets/projets.css`. Polices Space Grotesk et JetBrains Mono (SIL OFL 1.1, licences jointes).
- **Pourquoi.** Voir les projets à l'usage, avec deux vues, pour choisir ensuite. Des jalons qui peuvent attendre leur date, avec un pourcentage d'avancement. Des livrables qui sont des fichiers ou des liens (une vidéo, plus tard l'outil de montage). Une interface neutre, qu'on habille en changeant quelques variables.
- **Écarté.** Une troisième vue, le « briefing » (ce qui attend une décision d'abord) ; deux pistes de style, la claire et « verre et lumière », au profit de la piste « nuit » (fond sombre, un accent lumineux) ; un menu de gauche dans l'onglet, remplacé par la liste des projets, puisque le second cerveau a déjà ses onglets. Le choix entre Atelier et Fiche reste à faire à l'usage.

## 2026-10-28 · Les tâches d'un jalon, et « nouveau » comparé au texte lu

- **Décision.** Une tâche écrite en retrait sous un jalon (`  - [ ] <tâche>`) lui appartient : l'avancement du jalon se calcule avec elles, et le pourcentage écrit à la main ne sert plus pour ce jalon. Elles restent de simples cases à cocher, sans statut, et s'affichent dans l'Atelier, dans la Fiche (sous « Jalon · <nom> ») et dans la fenêtre du jalon, où l'on en coche et en ajoute. Dans la Fiche, « ce qui a changé depuis ta dernière lecture » compare désormais le texte gardé par le navigateur au texte actuel, et plus Git ; le fil du projet vient toujours de Git et de `journal/log.md`. Complète l'entrée « L'onglet Projets, et une fiche projet plus riche ».
- **Pourquoi.** Thomas demandait si la frise impliquait des statuts de tâche : non, la frise vit des jalons. Relier les tâches à leur jalon évite de recompter à la main, sans ajouter de statut. Comparer au texte lu évite que tes propres gestes s'allument, et marche sans Git.
- **Écarté.** Des statuts de tâche (à faire, en cours, bloquée, faite), façon Kanban : gardés pour plus tard.

## 2026-10-28 · L'onglet Skills, et les familles de skills

- **Décision.** Les skills ont une famille. La liste se règle dans `systeme/metadonnees.md`, section « Familles de skills » (Famille, Nom, Ce qu'elle regroupe) : Décider, Ranger, Sessions, Créer, Système, plus un tableau vide dans « Ce workspace ». Chaque skill écrit la sienne dans l'en-tête de son `SKILL.md`, sous `metadata:` (`  famille: <famille>`). `verifier.py` signale, en alerte, une skill sans famille ou avec une famille inconnue, dès qu'au moins une famille est réglée. L'onglet Skills remplace la vue Skills du kit, en deux vues reliées : le Catalogue (cartes, filtres par famille et par origine, recherche, fiche avec usage sur 30 jours ; on y note un retour, la seule écriture de la page) et l'Entretien (à améliorer, à surveiller, au repos, ce qui a changé). `refresh/usage.mjs` garde les lancements de chaque skill par jour. Le thème (variables, nuit et jour, quatre couleurs) quitte `interface/projets/projets.css` pour `interface/assets/theme.css` et `interface/assets/apparence.js`, partagés par les onglets Projets et Skills : l'entrée « L'onglet Projets, et une fiche projet plus riche » garde le chemin de sa date.
- **Pourquoi.** Pour `metadata:` : c'est le champ prévu par le standard Agent Skills ; un champ inconnu au premier niveau de l'en-tête peut être refusé par d'autres outils.
- **Écarté.** Une ligne `famille:` au premier niveau de l'en-tête. Estimer l'usage quand il n'est pas mesuré : la page le dit, sans rien estimer.

## 2026-10-30 · L'Outbox à l'instant T, bilan et fermer

- **Décision.** L'Outbox ne montre plus que ce qui attend une validation : chaque fichier en `a-valider` (le bilan d'une session, un livrable, un compte-rendu), une ligne chacun, sans son contenu, avec « Montrer dans le Finder » sur le fichier lui-même (le PDF, l'image, la vidéo qu'une fiche décrit). « Valider » donne le statut de fin du type (`clos`) ; le fichier ne bouge pas. La skill `close` devient `bilan`, qui écrit toujours un bilan en `a-valider` dans `journal/clotures/` ; `fermer` clôt une session ordinaire sans bilan, donc sans rien à valider. Le type `cloture` a les statuts `a-valider, clos`. Une routine directe, la validation de nuit (`systeme/scripts/valider.py`), valide seule ce qui attend depuis plus de 3 jours.
- **Pourquoi.** Thomas voyait 464 fichiers « à ranger » : l'Outbox d'avant listait sur 7 jours tout ce que l'IA ou Git avait touché, y compris ses `git pull` du socle et les fichiers que les apps réécrivent seules. Pour lui, l'Outbox est un instant T : ce qu'il doit regarder, et un fichier généré qu'il retrouve en un clic dans le Finder. Valider le compte rendu de chaque discussion ne sert à rien ; seul un bilan voulu mérite d'attendre.
- **Écarté.** Garder le journal de 7 jours en le filtrant (le socle, les apps) : toujours trop de bruit. Valider une discussion entière par `/close` lu dans les journaux de session : l'Outbox n'a plus besoin des discussions. Un dossier `outbox/a-valider/` d'alias dans le Finder : proposé, pas retenu pour l'instant.

## 2026-11-01 · L'onglet Réglages

- **Décision.** Une page Réglages, d'après la maquette A (des onglets) : Affichage, Domaines, Types et statuts, Champs, Familles de skills. Le socle se lit et ne change pas ; ce qui est dans « Ce workspace » de `systeme/metadonnees.md` se crée, se renomme, se modifie et se supprime. Supprimer demande confirmation et dit où vont les fichiers qui s'en servent. « Enregistrer » réécrit aussi les en-têtes, les skills et les dossiers touchés, avec un commit Git avant et un après. « Réglages », en bas du menu, y mène ; l'Apparence y devient l'onglet Affichage.
- **Pourquoi.** Thomas veut régler ses statuts, ses domaines et ses types sans ouvrir le fichier, et voir l'effet d'un changement avant de l'écrire. Renommer ou supprimer un statut touche des fichiers : la page le dit et ne laisse aucun fichier sans destination.
- **Écarté.** La maquette B, une page avec tous les réglages (AGENTS.md, routines, modèles, `.env`, interface) : gardée pour plus tard. Modifier le socle depuis la page : il reste neutre pour tout le monde.

## 2026-11-01 · L'onglet Routines

- **Décision.** Une page Routines en deux vues. « Santé et coût » (la maquette B) : ce qui a tourné, ce qui a planté, ce que ça coûte, et une fiche par routine où l'on règle son cron, son état, son plafond et le niveau de son modèle. « Planning » (la maquette P3 bis) : ce qui va tourner, par jour, par semaine en créneaux de 3 h, ou par mois. `lancer.py` laisse une ligne par passage dans `journal/routines.jsonl` (avec, pour claude, les tokens et le coût), et un état `en pause` lui fait sauter la routine.
- **Pourquoi.** Thomas veut savoir d'un coup d'œil si ses routines tournent, lesquelles ont planté, combien elles coûtent, et ce qui l'attend : seulement le futur, sur un jour, une semaine ou un mois. Rien ne gardait la trace d'un passage : sans journal, pas de santé ni de coût.
- **Écarté.** L'agenda des 7 derniers jours et des 7 prochains (A) et l'atelier par routine (C) ; les plannings P1 et P2. Lire les journaux de session de Claude Code pour retrouver les passages : un journal écrit par `lancer.py` marche avec tous les agents et les routines directes. Réinstaller la routine dans le planificateur depuis la page : c'est toucher le système, l'agent le fait à la demande.

## 2026-11-14 · Des routines qui disent la vérité

- **Décision.** La sauvegarde de nuit enchaîne ses commandes avec `&&` : un commit bloqué par le vérificateur sort en échec, et rien ne part. Une routine directe, `alerte.py`, lit `journal/routines.jsonl` chaque matin et signale une routine « en place » qui a échoué ou qui n'a pas tourné. Une routine directe qui lance une skill ne laisse qu'un passage dans le journal. Les serveurs qu'on laisse tourner s'inscrivent dans un tableau à part, « Services toujours allumés ». Les archives déposées dans l'inbox ne partent pas sur GitHub.
- **Pourquoi.** Dans un workspace réel, une image sans sa ligne dans `_images.md` a bloqué le commit sept nuits de suite. La commande s'enchaînait avec des `;` : seul le code du `git push` comptait, il ne poussait rien, et le journal affichait un succès chaque nuit. Rien ne prévenait non plus quand une routine échouait. Un installeur de 489 Mo déposé dans l'inbox aurait ensuite fait refuser l'envoi par GitHub.
- **Écarté.** Laisser le vérificateur hors de la sauvegarde : la question reste ouverte, à trancher avec les garde-fous de taille. Une alerte par e-mail : une notification et une ligne dans le point du jour suffisent, sans rien brancher.

## 2026-11-14 · Un objet peut contenir des sous-objets

- **Décision.** Un objet qui a plusieurs fichiers garde son dossier, et ce dossier peut contenir des sous-objets, chacun dans un dossier à son nom avec sa fiche. Seule la fiche de l'objet du haut a une place réglée ; le vérificateur ne signale plus ce qui vit dessous. Quand un fichier n'est pas à sa place, son message dit si le dossier manque de sa fiche, et `classer` cherche d'abord un doublon. Un routeur donne les routes et les fichiers durables, pas les fichiers ponctuels.
- **Pourquoi.** Un domaine de plusieurs centaines de fichiers ne tient pas à plat. Des sous-dossiers étaient apparus par besoin, et le vérificateur répétait chaque jour les mêmes alertes sans que personne ne tranche : une alerte qui revient sans décision devient du bruit.
- **Écarté.** Tout remettre à la racine du domaine avec `ranger.py`. Un sous-dossier par thème sans fiche : la place d'un fichier ne se déduirait plus de son en-tête.

## 2026-11-14 · Un cœur court, le reste en plugins

- **Décision.** Le socle garde le cœur : les fiches et leurs en-têtes, les deux portes, les projets, la mémoire, les routines et leur alerte, les skills système, les connexions, les réglages et l'interface qui les montre. Tout le reste est un plugin, qui apporte son code, ses données, ses routines et ses skills. L'interface les lancera depuis une page à vignettes, une par plugin. Un plugin est personnel ou partagé. Une nouvelle fonction naît en plugin ; ce qui existe migre quand on y touche. La règle est dans `systeme/doctrine.md` (« Le cœur et les plugins ») et dans `AGENTS.md` (règle 12).
- **Pourquoi.** Dans un workspace réel, chaque fonction ajoutée au cœur (une veille, un outil vidéo, un assistant vocal, des tableaux de bord) y a laissé ses données, ses serveurs et ses skills : un dépôt de 755 Mo en trois semaines, une dizaine de serveurs allumés, des dizaines de skills dans la même liste, et un socle de plus en plus dur à garder neutre. Un membre doit pouvoir installer un cœur qui tient debout seul, puis brancher ce qui lui sert.
- **Écarté.** Tout migrer d'un coup : le principe s'applique d'abord à ce qui naît. Écrire dès maintenant le contrat d'un plugin (où il vit, comment il se déclare) : il s'écrira avec le premier plugin partagé, sur un cas réel.

## 2026-11-14 · Ce qui arrête la sauvegarde, et ce qui ne l'arrête plus

- **Décision.** La sauvegarde de nuit passe même quand le vérificateur a une erreur de rangement : elle committe sans le contrôle d'avant commit, et l'erreur remonte dans le point du jour. Seul un fichier de plus de 50 Mo l'arrête (`verifier.py --sauvegarde`). Le vérificateur signale ce fichier par une alerte, et la doctrine dit où vivent les données de collecte : hors du dépôt, avec l'outil qui les produit. Le point du jour donne le nombre de projets actifs, sans plafond. `systeme/scripts/essais.py` rejoue ces pannes dans une copie jetable du workspace.
- **Pourquoi.** Un travail mal rangé vaut mieux qu'un travail pas sauvegardé : une image sans sa ligne dans `_images.md` ne doit pas coûter sept nuits de sauvegarde. Un fichier trop gros, lui, ferait refuser l'envoi par GitHub chaque nuit : autant s'arrêter avant, et le dire. Pour les projets, c'est à l'utilisateur de juger combien il en mène de front ; le socle se contente de montrer le chiffre.
- **Écarté.** Garder le blocage sur toute erreur, maintenant qu'une alerte prévient le matin. Un plafond de projets actifs, même réglable. Une alerte sur la taille totale du dépôt : l'alerte par fichier suffit pour commencer. Des essais lancés par GitHub à chaque PR : un script à lancer à la main, d'abord.

## 2026-11-14 · Moins de choses à relire

- **Décision.** L'Outbox ne montre que les livrables qui doivent sortir : un fichier en `a-valider` sans champ `source:`. Ce qu'une routine produit seule va dans le point du jour, et ce qu'on écrit en session naît dans son statut de fin. La validation de nuit marque ce qu'elle valide « nuit, non lu ». Le point du jour tient en deux parties, « Ce qui t'attend » (5 lignes au plus) et « Pour info », sans case « Lu ». Une question du rangement sans réponse depuis 14 jours s'applique seule, si sa proposition se défait. `points_ouverts.py` regroupe chaque nuit ce qui reste ouvert, et une alerte du vérificateur présente depuis 3 jours y devient une question à trancher.
- **Pourquoi.** Le temps de relecture de l'utilisateur est le goulot, et chaque routine l'aggrave. Dans un workspace réel : la case « Lu » n'avait été cochée sur aucun des 22 points du jour ; 18 fichiers s'étaient validés seuls en cinq nuits, donc « validé » ne voulait pas dire « lu » ; des questions attendaient depuis dix jours ; les mêmes alertes revenaient chaque matin sans décision.
- **Écarté.** Supprimer la validation de nuit : sans elle, l'Outbox ne se vide jamais. Appliquer seule toute question après 14 jours : jamais ce qui supprime, installe, envoie ou dépense. Un rappel des commentaires de fiche restés sans suite : jugé inutile pour l'instant.

## 2026-11-23 · Le bureau, à côté de l'outbox

- **Décision.** L'outbox ne garde que ce qui part : les livrables en `a-valider`, la trace de ce qui est validé (`outbox/ranges.md`) et la page `outbox/index.html`, qui ne liste plus les points du jour. Ce qui est en cours, à regarder aujourd'hui, va dans `bureau/` : le point du jour (`bureau/points/`), les questions du rangement (`bureau/questions.md`), les points ouverts (`bureau/points-ouverts.md`) et les commentaires laissés sur les fiches (`bureau/commentaires.json`). Les vieux points du jour vont dans `archives/bureau/`. Le rangement de nuit ne touche plus à `outbox/`. Les projets ne sont pas sur le bureau : ils restent dans `projets/`, un niveau au-dessus.
- **Pourquoi.** Le mot « outbox » désignait à la fois un dossier, un onglet, un statut et un tableau de bord : on ne savait plus ce qu'il voulait dire. Séparer ce qui part de ce qui est en cours rend chaque mot net.
- **Écarté.** Un onglet Bureau dans l'interface : il viendra plus tard. Mettre les projets sur le bureau.
- **Pour un workspace déjà installé.** La mise à jour déplace les points du jour et `questions.md`. Déplace toi-même `outbox/points-ouverts.md` et `outbox/commentaires.json` dans `bureau/` s'ils existent, et les vieux points de `archives/outbox/` dans `archives/bureau/`.

## 2026-11-24 · Reprendre un ancien AIOS

- **Décision.** Une skill système `migration` reprend un ancien AIOS dans un workspace installé à côté. Elle lit l'ancien dossier sans y écrire, écrit un inventaire (`journal/entretiens/migration-AA-MM.md` : une ligne par élément, avec « reprendre », « adapter » ou « laisser »), puis applique après accord, une couche à la fois : règles, mémoire, projets et domaines, skills, fichiers. Elle porte une table de correspondance pour la structure IPCRA (celle de la skill `aios-bootstrap`) ; pour une autre structure, elle écrit sa correspondance et la fait valider. `installation` la propose à la fin quand le profil vient d'un ancien AIOS.
- **Pourquoi.** Beaucoup d'utilisateurs ont déjà un AIOS rangé autrement. L'installation n'en reprenait que le profil : les règles, la mémoire et les skills restaient dans l'ancien, et l'utilisateur gardait deux systèmes.
- **Écarté.** Convertir l'ancien dossier sur place : on écrase, sans retour arrière. Tout verser dans `inbox/` : le rangement de nuit traite 20 éléments par nuit. Reprendre les clés, les connecteurs et les routines : l'utilisateur les rebranche lui-même, la skill en donne la liste. Un nouveau type pour l'inventaire : `entretien` suffit.

## 2026-11-30 · Projets : un statut `en-pause`

- **Décision.** Un projet a cinq statuts : actif, bloque, en-pause, clos, abandonne. `en-pause`, c'est un projet mis de côté exprès ; sa date de reprise va dans la prochaine étape. Il reste dans les projets actifs d'`AGENTS.md`, et l'onglet Projets le montre en gris. La skill `installation` tire aussi les types de ce que la personne produit, et non plus du nom du domaine.
- **Pourquoi.** Un essai d'installation sur un AIOS fictif mettait une pause voulue en `bloque` : une pause n'est pas un blocage, et chacun a des projets en pause. Le même essai donnait le type `proposition` à une coach qui n'en écrit pas, et rien pour ses bilans.
- **Écarté.** Laisser chacun ajouter le statut dans l'onglet Réglages : il ne modifie pas un type du socle, et l'installation passe avant qu'on le connaisse. Garder le catalogue par domaine en demandant « il te manque un type ? ».

## 2026-11-30 · Les OKR sortent du socle

- **Décision.** Plus de fichier `okr.md`, plus de type `okr`, plus de section Objectifs dans `AGENTS.md`, plus de questions 5 et 6 à l'installation (les questions passent de 15 à 13). Les OKR reviendront en module. `index.py` recopie encore les cibles si un `domaines/operations/okr.md` existe : un AIOS qui les a déjà les garde.
- **Pourquoi.** L'AIOS sert aussi pour du perso, et la méthode OKR ne plaît pas à tout le monde.
- **Écarté.** Garder les trois cibles de l'année dans le cœur, comme filtre de l'agent, et ne sortir que le trimestre.

## 2026-11-30 · Le contrat des plugins, et les OKR en premier plugin

- **Décision.** Un plugin partagé vit dans `plugins/<nom>/`, dans le socle, et dort tant qu'on ne le branche pas. Il se déclare dans `PLUGIN.md` (ce qu'il ajoute, « Brancher », « Débrancher ») ; l'agent suit ces étapes comme une skill. Ses skills se relient par un lien `skills/<skill>` ; ses types vont dans « Ce workspace » ; débrancher range ses fichiers dans `archives/`. L'installation propose les plugins et pose leurs questions. Le premier : `plugins/okr/`, qui remet ce que la sortie des OKR avait retiré (le fichier, le type et sa vue, la section Objectifs d'`AGENTS.md`, les 2 questions), plus la skill `okr-grill`.
- **Pourquoi.** Les OKR ne plaisent pas à tout le monde, mais ceux qui s'en servent doivent pouvoir les garder. Un AIOS qui a déjà un `okr.md` se branche sans rien perdre : chaque étape vérifie d'abord ce qui existe.
- **Écarté.** Un script `plugins.py` (brancher, débrancher, état), comme `routines.py` : il viendra avec deux ou trois plugins. Un dépôt par plugin : un deuxième clone pour chaque membre, pour un seul plugin.

## 2026-11-30 · Windows : l'interface reste allumée, les skills sont visibles

- **Décision.** `interface.py installer` prend Windows en charge : une garde (Python sans fenêtre) démarre à l'ouverture de session par la clé « Run » de l'utilisateur, lance l'interface et la relance 30 s après un arrêt. Si le système réserve le port 50000 (Hyper-V, WSL ou Docker), l'installation passe sur une paire de ports libres et l'écrit dans `os-config.json`. `liens.sh` remplace, sous Windows, les fichiers texte que Git dépose à la place des liens par des jonctions, et dit à Git de les ignorer. Essayé sur une machine Windows de GitHub, liens désactivés comme chez un membre.
- **Pourquoi.** Beaucoup de membres du Club sont sous Windows. Sans jonction, Claude Code n'y voit aucune skill ; sans garde, l'interface s'arrête avec la fenêtre qui l'a lancée ; avec le port 50000 réservé, elle ne démarre jamais.
- **Écarté.** Le Planificateur de tâches : une tâche « à l'ouverture de session » demande souvent les droits d'administrateur. Un raccourci dans le dossier Démarrage, qui passe par VBScript ou PowerShell. Changer le port par défaut pour tout le monde : les adresses déjà notées (favoris, serveur) casseraient.

## 2026-12-17 · Un dépôt par plugin, téléchargé seulement quand on le branche

- **Décision.** Chaque plugin partagé sort du socle pour son propre dépôt GitHub public (`thomrichard/aios-plugin-okr`, `thomrichard/aios-plugin-pont`), une version par tag. Le socle ne garde que `plugins/catalogue.json` (nom, titre, ce qu'il fait, poids, dépôt, dernière version) et `systeme/scripts/plugins.py` : `telecharger` pose l'archive de la version dans `plugins/<nom>/` avec son `VERSION`, `maj` retélécharge après `git pull socle main` les seuls plugins branchés dont la version a avancé, `ranger` range un plugin débranché dans `archives/plugins/`. Un membre qui avait okr ou pont de l'ancien socle : branché, il est retéléchargé dans la version du catalogue (okr 1.0.0 ; pont 1.0.1, qui reprend la PR 115 fusionnée le même jour) ; sinon, son dossier part dans les archives.
- **Pourquoi.** On ne télécharge rien sur l'ordinateur de quelqu'un s'il ne l'active pas. Les fichiers posés sont des fichiers normaux, sans dépôt Git imbriqué : la sauvegarde privée les prend avec le reste.
- **Écarté.** Les sous-modules Git : un piège pour qui ne développe pas. Le téléchargement partiel du socle : fragile aux mises à jour. Le catalogue en Markdown : le JSON se lit aussi bien par l'agent et directement par l'interface, pour la future page à vignettes.

## 2026-12-17 · Deux portes, et le bureau devient une vue

- **Décision.** L'utilisateur n'a que deux dossiers : `inbox/` (il dépose) et `outbox/` (il récupère les fichiers à joindre ou à envoyer : PDF, image, page). Le bureau n'est pas un dossier mais une vue : l'écran Bureau, ou l'agent à qui l'on demande « qu'y a-t-il sur mon bureau ? » ; il montre tout ce qui n'a pas son statut de fin (`en-cours` comme `a-valider`), les projets en cours, les questions et le point du jour. Chaque fiche naît à sa place finale et ne bouge plus ; validée, elle quitte le bureau. Le fichier qu'elle faisait attendre dans `outbox/` (champ `fichier: outbox/<nom>`) la rejoint dans son dossier, et le champ suit (bouton « Valider » ou `valider.py` la nuit). Les fichiers de service du bureau sortent de la racine, vers `systeme/bureau/` : `points/`, `questions.md`, `points-ouverts.md`, `commentaires.json`.
- **Pourquoi.** Le socle, une installation réelle et la leçon de présentation disaient trois choses différentes, et 54 fichiers traînaient dans un `outbox/` faute de retour. Un dossier `bureau/` à la racine laissait croire qu'on y range quelque chose.
- **Écarté.** Séparer `en-cours` (le bureau) et `a-valider` (l'Outbox). Un fichier qui ne passe jamais par `outbox/`. Un fichier qui reste dans `outbox/` après validation.
- **Pour un workspace déjà installé.** Récupère la mise à jour avec `git -c merge.directoryRenames=true pull socle main` : les fichiers que tu avais dans `bureau/` (points du jour, points ouverts, commentaires) suivent le dossier dans `systeme/bureau/`, sans conflit. Sans cette option, Git s'arrête sur des conflits « file location » : les fichiers sont déjà à la bonne place, enregistre la fusion (`git add -A && git commit`). Puis `python3 systeme/scripts/index.py` déplace ce qui resterait dans `bureau/`, sans rien écraser ; `verifier.py` signale un fichier présent des deux côtés. Enfin `python3 systeme/scripts/valider.py --ramener --essai` liste les fichiers d'`outbox/` dont la fiche est déjà validée ; sans `--essai`, il les range à côté d'elle. `git config merge.directoryRenames true` évite l'option aux prochaines mises à jour.

## 2026-12-30 · Mettre à jour en une commande, et garder l'historique sans GitHub

- **Décision.** `synchro.sh maj` met à jour le socle et les plugins : il enregistre d'abord le travail en cours, fusionne, refait les fichiers générés et vérifie ; un conflit ne change rien et nomme les fichiers. `synchro.sh enregistrer` garde le travail dans Git sur la machine ; l'installation finit par là. Sans dépôt privé, la sauvegarde de nuit enregistre sur la machine, et ce n'est plus un échec. Sans nom ni e-mail dans Git, le script signe « AIOS ».
- **Pourquoi.** Un essai du README à la première nuit : `git pull socle main` s'arrêtait chez qui n'avait jamais rien enregistré (tous ceux qui n'ont pas de dépôt privé), puis, une fois le travail enregistré, faute de réglage de fusion.
- **Écarté.** Régler `pull.rebase` à l'installation : ça ne répare ni le travail pas enregistré, ni les AIOS déjà installés.

## 2026-12-30 · Une poubelle dans l'outbox

- **Décision.** La validation de nuit vide `outbox/` de ce qui ne sert plus. Un fichier dont la fiche est close la rejoint, même si elle en a plusieurs ou ne le cite que dans son texte ; les liens et la ligne d'`_images.md` suivent. Un double exact, ou un fichier qu'aucune fiche ne cite depuis plus de 7 jours, passe dans `outbox/poubelle/`. L'utilisateur la parcourt et la vide ; aucun script n'y supprime rien.
- **Pourquoi.** Dans une installation réelle, 24 fichiers restaient dans `outbox/`, certains depuis six semaines : seul le premier fichier du champ `fichier` revenait, et rien ne signalait les autres.
- **Écarté.** Supprimer tout seul. Une question par fichier : trop de questions pour des restes.

## 2026-12-30 · Clore un projet, une action du socle

- **Décision.** `systeme/scripts/projet.py clore <slug>` clôt un projet, `rouvrir` le remet en cours : le statut et `maj` changent, rien d'autre, et le script dit les tâches encore ouvertes. Règle générale : une action sur les fiches vit dans le socle ; l'interface et les plugins lancent la même commande.
- **Pourquoi.** Fermer un projet demandait d'écrire `statut: clos` à la main dans l'en-tête. Et une action écrite dans un écran disparaît avec lui, ou se réécrit autrement dans le suivant.
- **Écarté.** Le bouton seul, écrit dans l'interface : l'agent et les autres plugins ne l'auraient pas eu.

## 2026-12-30 · Les commentaires sont annoncés en début de session

- **Décision.** `systeme/scripts/commentaires.py` liste les commentaires laissés sur les fiches, et `regler <id>` retire celui qui est traité. L'agent dit en début de session combien attendent et propose de les traiter. Remplace, sur ce point, le « jugé inutile » de la relecture de nuit.
- **Pourquoi.** Un commentaire laissé dans l'interface attendait sans que personne ne le lise, sauf à le copier soi-même dans la discussion : l'un d'eux est resté 51 jours.
- **Écarté.** Les traiter la nuit, sans l'utilisateur : une consigne courte demande souvent une précision.

## 2026-12-30 · Les scripts vérifiés sur un vrai Windows et un vrai Ubuntu

- **Décision.** Chaque script du socle écrit en UTF-8, partout (`systeme/scripts/console.py`). Sous Windows, les réponses du Planificateur de tâches se lisent dans le codage de la console, et la sauvegarde prend le premier Python qui marche vraiment, pas le premier trouvé. Git garde les mêmes fins de ligne sur toutes les machines (`.gitattributes`).
- **Pourquoi.** Sur une vraie machine Windows, un « → » dans un message arrêtait le script quand un agent le lisait. Dans un dossier avec un accent (« Émilie »), l'AIOS ne reconnaissait plus ses propres routines : impossible de les installer ou de les retirer. Ubuntu passait déjà.
- **Écarté.** Demander à chacun de régler `PYTHONUTF8` : personne ne le ferait.
