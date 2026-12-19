# AIOS v2, expliqué

> Pour qui : une personne qui ne code pas, et qui veut comprendre ce qu'est AIOS avant de l'installer ou de le présenter.
> Le mode d'emploi technique est dans le [README](../README.md). Le pourquoi de chaque choix est dans le [journal de conception](decisions.md).

## En une phrase

AIOS est un dossier de fichiers bien rangé, que ton agent IA (Claude Code, Codex ou Gemini CLI) sait lire, tenir à jour et ranger tout seul, même la nuit.

## Le problème qu'il règle

Quand on travaille avec une IA, trois choses se perdent :

- **Le contexte.** À chaque discussion, il faut réexpliquer qui on est, ce qu'on fait, ce qu'on vise.
- **Le rangement.** Les notes, les dictées, les PDF et les liens s'empilent quelque part, et personne ne les range.
- **La suite.** Ce que l'IA produit reste dans une conversation, puis disparaît.

AIOS règle les trois avec une idée simple : tout vit dans des fichiers texte, rangés selon des règles que l'IA connaît. Ce qu'elle sait de toi, elle le relit dans un fichier. Ce qu'elle produit, elle le range à sa place. Et ce qui arrive en vrac, elle le trie chaque nuit.

## Les principes

### 1. Un seul fichier de règles, pour tous les agents

`AGENTS.md` dit à l'agent qui tu es, ce que tu vises, comment tu travailles et où chercher. C'est le seul qui fait foi. `CLAUDE.md` ne fait que l'importer, et Gemini CLI est réglé pour le lire.

*Exemple : tu passes de Claude Code à Gemini CLI. Tu ne changes rien dans tes fichiers : seule la commande qui lance l'agent change.*

### 2. Un réglage, un seul endroit

Les domaines de ton activité, les sortes de fichiers que tu produis et leurs étapes se règlent dans un seul fichier : `systeme/metadonnees.md`. On change une ligne, puis un script recopie le changement partout où il sert.

*Exemple : tu ajoutes le domaine « contenu » dans ce fichier. La carte des domaines d'`AGENTS.md`, que tous les agents lisent, et l'interface SM4RT suivent d'elles-mêmes. Tu n'écris jamais ces copies à la main.*

### 3. Ranger, c'est donner les bonnes informations : la place s'en déduit

Chaque fichier texte commence par un petit en-tête : ce qu'il est (son **type**), la partie de ton activité où il vit (son **domaine**), où il en est (son **statut**), un résumé d'une ligne, sa date de naissance. Avec ces informations, sa place est connue d'avance.

*Exemple : un compte rendu de réunion du domaine « clients », daté du 23 octobre, va toujours dans `domaines/clients/<nom>-26-10.md`. Personne n'a à choisir sa place : elle découle de l'en-tête.*

### 4. Ce qui bouge est une information, pas un dossier

Le statut d'un fichier change au fil de sa vie. Il est écrit dans l'en-tête, jamais dans le nom d'un dossier. Un fichier garde donc sa place toute sa vie. Le type non plus n'est pas un dossier : il est dans l'en-tête. Seul le domaine est un dossier.

*Exemple : une vidéo passe de `sujet` à `en-cours`, puis à `a-valider`, puis à `publie`. On change un mot dans son en-tête ; le fichier ne bouge pas, et aucun lien vers lui ne casse.*

### 5. Un mot a un seul sens

Un mot est soit un type, soit un statut, jamais les deux.

*Exemple : « idée » servait à la fois de sorte de fichier et de première étape d'un contenu. Le premier statut d'un contenu s'appelle donc `sujet`.*

### 6. Un champ n'existe que si quelque chose s'en sert

On n'ajoute pas d'information « au cas où ». Le champ `cree` (la date de naissance) existe parce que le rangement s'en sert pour nommer un fichier daté.

### 7. Le jugement à l'IA, le mécanique au script

Choisir le type ou le domaine d'un document demande du jugement : c'est le travail de l'IA. Déplacer un fichier au bon endroit est mécanique : c'est le travail d'un petit script, sans IA, qui ne se trompe pas et ne coûte rien.

### 8. Dans le doute, l'IA demande au lieu de deviner

La nuit, l'agent travaille seul. Quand il hésite, il ne devine pas : il met l'élément de côté et note sa question, avec sa proposition. Tu réponds dans la journée, quand tu veux.

### 9. Le socle est neutre et portable

Le « socle » est la partie commune à tous les AIOS : règles, scripts, skills de base. Il ne contient rien de personnel. Ta personnalisation va dans des endroits précis (ton profil dans `AGENTS.md`, tes domaines dans la section « Ce workspace » de `systeme/metadonnees.md`, ta mémoire, tes projets). Tu peux donc récupérer les mises à jour du socle sans perdre ce qui est à toi.

## Au quotidien : deux portes et un bureau

Tu n'as que deux dossiers à connaître, et une vue. Tout le reste est rangé pour l'IA.

- **`inbox/`, la porte d'entrée.** Tu y déposes tout, en vrac : un fichier, une dictée, un lien, une note. Le fichier `inbox/capture.md` sert aux idées rapides : une par ligne.
- **`outbox/`, la porte de sortie.** Tu y récupères les fichiers à joindre ou à envoyer : un PDF, une image, une page. Une fois validé, chacun rejoint sa fiche dans son domaine : `outbox/` ne garde que ce qui n'est pas encore utilisé.
- **Le bureau, une vue.** Ce n'est pas un dossier : c'est l'écran Bureau de l'interface, ou ton agent quand tu lui demandes « qu'y a-t-il sur mon bureau ? ». Il montre tout ce qui n'est pas encore fini, tes projets en cours, les questions qui attendent ta réponse et le point du jour. Validée, une fiche le quitte ; elle, ne bouge pas. Ses fichiers de service vivent dans `systeme/bureau/`.

Chaque nuit à 2 h, le rangement vide l'inbox, range chaque élément à sa place et pose le point du jour sur ton bureau.

```mermaid
flowchart LR
    Toi([Toi]) -- "dépose : fichiers, dictées, liens, idées" --> Inbox[inbox/]
    Veille([Routines de capture]) -- "ce qu'elles trouvent dehors" --> Inbox
    Inbox --> Nuit{{Rangement de nuit, 2 h}}
    Nuit -- "range à sa place" --> Domaines[domaines/, savoir/, projets/…]
    Nuit -- "écrit" --> Bureau[bureau/]
    Bureau -- "point du jour, questions" --> Toi
    Domaines -. "un livrable à valider s'y affiche" .-> Outbox[outbox/]
    Outbox -- "ce qui part" --> Toi
```

Deux règles tiennent ces dossiers propres :

- **Une fiche naît à sa place et n'en bouge plus.** Un livrable reste dans son domaine ; il apparaît sur le bureau tant qu'il n'a pas son statut de fin. Seul le fichier à joindre (le PDF, l'image) t'attend dans `outbox/`, sous le nom de sa fiche, puis la rejoint quand tu valides. *Exemple : une proposition commerciale à relire vit dans `domaines/clients/proposition-x-26-12.md` ; son PDF attend dans `outbox/proposition-x-26-12.pdf`, et rejoint la fiche une fois envoyé.*
- **La nuit, aucune question.** Ce qui demande une réponse attend sur le bureau, dans `systeme/bureau/questions.md`. En début de session, l'agent te dit combien il y en a et propose d'y répondre.

### Le chemin d'un élément, de l'inbox à sa place

Le rangement est découpé en trois métiers :

- `fiche` **crée** : elle écrit une fiche propre à partir d'un texte brut, d'une dictée, d'un lien ou d'un fichier qui ne peut pas porter d'en-tête (un PDF, une vidéo).
- `classer` **choisit les informations** : le type, le domaine, le statut, le résumé, le projet.
- `ranger.py` **déplace** : un script, sans IA, qui met le fichier à la place que donne son en-tête.

La routine `rangement` enchaîne les trois, chaque nuit.

```mermaid
flowchart TD
    A[Un élément dans inbox/] --> B{Qu'est-ce que c'est ?}
    B -- "texte brut, dictée, lien, PDF, vidéo, son" --> F["fiche : écrit une fiche<br/>(l'original est archivé, ou suit sa fiche)"]
    B -- "document déjà écrit" --> C
    B -- "image" --> I["rangée dans le dossier qui s'en sert,<br/>avec sa ligne dans _images.md"]
    F --> C["classer : choisit type, domaine,<br/>statut, résumé, projet"]
    C --> D{Sûr de lui ?}
    D -- non --> Q["une question dans systeme/bureau/questions.md ;<br/>l'élément attend dans l'inbox"]
    D -- oui --> R["ranger.py : déplace le fichier<br/>à la place que donne son en-tête"]
    R --> P[Sa place, pour toute sa vie]
    R -- "vidéo ou son" --> L["dossier des fichiers lourds,<br/>hors du dépôt ; la fiche garde son chemin"]
```

Trois cas particuliers :

- **Un fichier qui ne peut pas porter d'en-tête** (un PDF, un lien, une vidéo) reçoit une fiche compagnon, à son nom, qui le résume et lui sert d'index. *Exemple : `contrat-x.md` décrit `contrat-x.pdf`, et les deux vivent côte à côte.*
- **Une image** n'a pas d'en-tête : elle a sa ligne dans le fichier `_images.md` de son dossier (ce qu'elle montre, d'où elle vient, à quoi elle sert).
- **Les vidéos et les sons** sont trop lourds pour le dépôt. Ils vont dans un dossier à part, par exemple un dossier Google Drive synchronisé, réglé une fois dans `.env` (ligne `FICHIERS_LOURDS`). Leur fiche, elle, reste dans le workspace et garde leur chemin.

### Retrouver un fichier : les index et les vues

Un fichier est rangé dans son domaine, et son type n'est écrit que dans son en-tête : aucun dossier `videos/` ou `idees/`. Alors comment voir toutes tes idées, ou tout ce qui sert un projet ? Avec les **vues**. Le script `index.py` les génère depuis les en-têtes, dans le dossier `vues/` :

- **une vue par type** (`vues/<type>.md`) : tous les fichiers de ce type, tous domaines confondus. Les vivants viennent d'abord, dans l'ordre de leurs statuts, puis ceux qui sont finis. Chaque ligne donne le domaine, le résumé, le statut, la date de la dernière retouche, et les champs propres au type qui sont remplis. *Exemple : `vues/idee.md` montre toutes tes idées, de `notee` à `abandonnee`, avec leur colonne « Ressortir ».*
- **une vue par projet** (`vues/projet-<slug>.md`) : tous les fichiers qui portent ce projet dans leur en-tête, où qu'ils soient rangés. *Exemple : la vidéo et le tableau d'un même lancement, rangés dans deux domaines, apparaissent sur une seule page.*
- **la liste des vues** (`vues/_index.md`).

Une vue sans fichier disparaît, et le vérificateur signale une vue pas à jour. Chaque dossier garde aussi son `_index.md`, qui a désormais une colonne Type.

L'agent les trouve sans skill de recherche : le nom d'une vue est celui du type, et une ligne d'`AGENTS.md` (« Où chercher ») y mène. Deux sauts suffisent : `AGENTS.md`, puis la vue.

### La preuve : une vraie nuit

La vraie routine de nuit a tourné sur un faux AIOS : deux domaines, six éléments dans l'inbox. En une minute :

- la dictée d'un appel est devenue un compte rendu dans le domaine `clients`, et l'original a été archivé ;
- un document sans en-tête est devenu un concept ;
- une ligne de capture est devenue un sujet de newsletter ;
- le vieux point du jour a été archivé, et les routeurs mis à jour ;
- trois éléments ont été mis de côté, sans rien deviner : un PDF illisible, une vidéo sans contexte, une idée qu'aucun domaine ne couvrait ;
- le point du jour a même rappelé l'échéance de la proposition.

## L'installation

### 1. Préparer son profil, avec grill-me

Avant un atelier, chacun prépare son profil. La skill `grill-me` pose une liste de treize questions imposées, une à la fois, avec à chaque fois une réponse proposée à confirmer ou corriger. Les blocs : identité (le nom et le rôle de ton agent, qui tu es, comment il doit te parler : tu ou vous, le tutoiement par défaut), domaines et revenus, projets en cours, outils, routines, mémoire, fichiers lourds, et sauvegarde (l'adresse de ton dépôt privé, s'il y en a un : l'installation l'ajoute comme distant `prive`). Viennent ensuite les plugins voulus, avec leurs propres questions : le plugin `okr` demande tes trois cibles de l'année et tes objectifs du trimestre.

Chaque réponse est notée au fur et à mesure dans une fiche. Une question sans réponse s'écrit « À définir » : elle reviendra plus tard dans le point du jour. À la fin, on obtient un profil rempli. Sans dépôt sous la main, on peut donner les trois fichiers de `skills/installation/references/` à n'importe quel Claude.

### 2. Installer en une phrase

On donne à son agent l'adresse du socle et son profil :

> Installe-moi l'AIOS : https://github.com/thomrichard/aios-V2. Mon profil est ici : <chemin du fichier>. Installe-le dans <dossier>.

L'agent récupère le socle, dépose le profil dans l'inbox et lance l'installation. Il reprend chaque réponse, la montre bloc par bloc pour validation, puis ne pose que les questions restées sans réponse. Il remplit `AGENTS.md`, crée un routeur par domaine (une fiche courte qui dit où vit quoi dans ce domaine), vérifie le workspace, et termine par un résumé de ce qui reste « À définir ».

### 3. Le catalogue propose, tu choisis

« Tout est réglable » peut faire peur au départ. Alors l'installation ne part pas d'une page blanche :

1. elle explique trois mots, avec un exemple :
   - **domaine** : une grande partie de ton activité, qui dure (par exemple « contenu ») ;
   - **type** : la sorte de fichier que tu y produis (une vidéo, une newsletter, une proposition) ;
   - **statut** : où en est un fichier dans sa vie (une vidéo passe de `sujet` à `en-cours`, à `a-valider`, puis à `publie`) ;
2. elle propose des domaines et des types tirés d'un catalogue (contenu, clients, produits, communauté, perso…), choisis d'après ton métier ;
3. tu gardes, tu renommes ou tu retires.

Le socle marche déjà sans rien régler : il fournit le domaine `operations` (pilotage, admin, l'AIOS lui-même) et des types de base (projet, livrable, compte rendu, concept, source…). Le catalogue ajoute ce qui te ressemble. Une seule chose est proposée à tout le monde : les idées « un jour, peut-être » (voir plus bas), qu'on peut refuser. Chacun repart avec son AIOS.

## Une journée de travail avec l'agent

Quelques skills courtes suivent le fil d'une journée. Aucune n'est obligatoire : chacune se lance quand elle sert, par son nom (« reprendre », « align »…).

```mermaid
flowchart LR
    R[reprendre<br/>où on en était] --> A[align<br/>viser juste]
    A --> B[burst<br/>plusieurs versions]
    B --> D[devil<br/>les objections]
    D --> H[humanizer<br/>la voix de l'auteur]
    H --> C[bilan ou fermer<br/>rien ne se perd]
    C --> K[calibrate<br/>l'agent apprend]
    C -. "le point de reprise" .-> R
```

| Skill | Quand | Ce qu'elle fait | Trace écrite |
|---|---|---|---|
| `reprendre` | en ouvrant une session sur un sujet déjà commencé | redonne le point : où on en est, décidé, ouvert, prochaine action | non, elle lit |
| `align` | juste avant une tâche floue ou coûteuse | quelques questions à choix, toutes d'un coup | non |
| `burst` | quand on veut choisir plutôt que corriger | plusieurs variantes vraiment différentes d'un livrable | la version retenue |
| `surprise-me` | quand une création visuelle sort « propre mais banale » | une autre direction, poussée loin, relue sur capture avant d'être montrée | la version retenue |
| `devil` | avant de s'engager sur un choix ou un livrable | des objections sérieuses, puis un verdict | non |
| `humanizer` | avant de publier un texte écrit avec l'IA | retire les tics d'écriture « IA », garde la voix de l'auteur | le texte, si tu le demandes |
| `idees` | quand une envie « un jour, peut-être » passe | la note sans question, la fait ressortir au bon moment, la lance en projet | oui, une fiche `idee` |
| `bilan` | en fin de session, quand elle mérite d'être relue | range tout ce qui compte, écrit le point de reprise et un bilan à valider, qui attend dans l'Outbox | oui |
| `fermer` | en fin de session ordinaire | range tout ce qui compte, écrit le point de reprise, sans bilan | oui |
| `calibrate` | en fin de session, après des corrections | propose de faire apprendre l'agent | oui, après ton choix |

### reprendre : se remettre à niveau en une minute

Une nouvelle session ne sait rien de la veille. Tu dis « reprends le site web ». L'agent cherche le sujet (les projets actifs, le routeur du domaine, le journal, les bilans de clôture), lit l'essentiel, puis te donne le point en quelques lignes : où on en est, ce qui est décidé (et ce qu'on a écarté), ce qui reste ouvert, et une seule prochaine action. Il n'écrit rien : il lit.

C'est l'autre moitié de `bilan` et de `fermer` : elles écrivent le point de reprise, `reprendre` le relit. Le fichier du projet (`projets/<slug>.md`) sert de dossier partagé entre les sessions, même lancées en parallèle.

### align : viser juste du premier coup

Un brief flou fait tâtonner l'agent. Avec `align`, il pose d'abord quelques questions numérotées, chacune avec deux à quatre réponses (a, b, c), sa recommandation en premier. Trois questions par défaut, le nombre demandé sinon, cinq au plus. Il ne demande jamais ce qu'il peut lire dans le workspace.

*Exemple : « écris un post LinkedIn sur l'atelier ». L'agent demande : 1. Pour qui ? 2. Quel but ? 3. Quelle longueur ? Tu réponds en une ligne, « 1a, 2c, 3b », il redit la cible en une phrase, puis il écrit.*

S'il faut plus de cinq questions, ou s'il s'agit de décider plutôt que d'exécuter, `align` renvoie à `grill-me`.

### burst : choisir plutôt que corriger

Corriger une seule version, c'est lent. Avec `burst`, l'agent produit d'un coup plusieurs variantes complètes (trois par défaut, cinq au plus), chacune sur un axe annoncé : l'angle, le ton, la structure, la longueur, le style. Tu choisis : « B », « A avec la fin de C », ou « burst sur B » pour varier encore à partir d'elle. Pas de quasi-doublons : deux variantes trop proches, et l'une est remplacée. Un visuel ou une page s'affiche côte à côte, dans une seule page.

### surprise-me : sortir du « propre mais banal »

Le premier jet d'un modèle est le plus probable : propre, et déjà vu partout. Pour une création visuelle (une page, une slide, un visuel), `surprise-me` en sort. L'agent écrit en une ligne ce qu'il aurait fait par défaut, puis annonce une tout autre direction. Il impose au moins trois techniques avancées (une animation au défilement, une typographie très contrastée, une mise en page asymétrique…). Puis il se relit : il capture le rendu sur ordinateur et sur mobile, le critique, le corrige, et recommence, deux à quatre fois, avant de te montrer quoi que ce soit. Ta charte reste : tes couleurs et tes polices ne bougent pas, c'est la forme qui ose. Sans moyen de capture, il critique à partir du code, et il dit clairement qu'il n'a pas vu le rendu.

*Un essai réel : une page d'annonce pour l'atelier « Construis ton AIOS ». Sans autorisation de capture, l'agent l'a dit franchement plutôt que de faire semblant. Avec l'autorisation, la boucle a trouvé un défaut grave, invisible à la lecture du code : tout le bas de la page restait masqué. Elle l'a réparé, puis elle a corrigé la taille du titre et la mise en page sur mobile. Montrer seulement ce qu'on a vu change le résultat.*

`burst` et `surprise-me` se complètent : `burst` donne plusieurs directions à comparer ; `surprise-me` pousse une seule direction beaucoup plus loin, en se relisant.

### devil : l'avocat du diable

Un modèle a tendance à dire oui. `devil` cherche sérieusement ce qui cloche : trois objections par défaut, de la plus grave à la moins grave. Chacune dit ce qui la fonde et ce qui la lèverait. L'agent vérifie dans le workspace au lieu de supposer, puis donne son verdict : on y va, on y va après avoir levé telle objection, ou on revoit le choix. S'il y a moins d'objections sérieuses que demandé, il le dit au lieu d'en inventer.

*Exemple, un essai réel : brancher un MCP communautaire pour Airtable, tenu par un seul mainteneur. `devil` a donné trois objections fondées sur `systeme/connexions.md` (l'ordre de préférence des connexions) et sur la règle des clés, puis un verdict.*

### humanizer : que le texte sonne comme son auteur

Un texte écrit avec l'IA garde des tics qui le rendent plat : la triade « simple, rapide et efficace », le « ce n'est pas X, c'est Y », la question rhétorique en accroche, les mots gonflés. `humanizer` les repère, à l'aide d'une liste d'une quarantaine de motifs en français (`skills/humanizer/references/motifs.md`), et réécrit le texte : même sens, mêmes faits, à peu près la même longueur. Ta charte d'écriture, si elle est dans ta mémoire, passe avant tout. Il a quatre modes selon le support : script (lu à voix haute), newsletter, post, page. « humanizer liste » nomme seulement les tics, sans toucher au texte.

Le but n'est pas de tromper un détecteur : c'est que le texte sonne comme toi, et qu'il dise les choses plus clairement. Il n'invente ni fait ni anecdote pour « faire humain ».

### Et grill-me ?

`align` ne double pas `grill-me`. Chacune a son usage :

| Skill | Pour | Comment | Combien de temps | Trace écrite |
|---|---|---|---|---|
| `grill-me` | explorer une idée, décider, préparer un gros projet | une question à la fois, avec une réponse proposée | 15 à 45 minutes | oui, une fiche d'entretien |
| `align` | viser juste avant d'exécuter | quelques questions à choix, toutes d'un coup | 30 secondes | non |
| `devil` | contredire avant de s'engager | des objections sérieuses, puis un verdict | quelques minutes | non |

`reprendre`, `align`, `burst`, `surprise-me`, `devil` et `humanizer` sont réécrites d'après ce que Jay E | RoboNuggets montre de ses skills en vidéo : ses fichiers ne sont pas publics. `reprendre` s'appelle `onboard` chez lui.

## La fin de session : bilan ou fermer, puis calibrate

Une discussion avec l'agent finit toujours par disparaître. On perd rarement la décision ; on perd le chemin : les options écartées, et pourquoi. `bilan` et `fermer` règlent ça : après elles, le chat peut disparaître sans rien perdre. Tu dis « bilan » quand la session mérite d'être relue : elle laisse un bilan à valider. Tu dis « fermer » pour une session ordinaire : tout est rangé, rien n'est à valider.

`bilan` travaille en cinq temps ; `fermer` fait les quatre premiers :

1. **L'inventaire.** L'agent relit la session et trie en quatre : les décisions (avec leur pourquoi), les livrables, ce qui n'existe que dans le chat (un texte proposé, une analyse), les sujets ouverts. Il te montre cet inventaire avant d'écrire quoi que ce soit.
2. **Chaque chose à sa place.** Une décision de projet va dans la partie « Décisions » de la fiche du projet ; une règle, qui vaut pour tout le workspace, va dans `journal/regles.md`. Les deux gardent ce qu'on a écarté. Ce qui n'existe que dans le chat devient une fiche, rangée par `classer` ; dans le doute, une ligne dans `inbox/capture.md`. Un projet touché est mis à jour. Une préférence durable devient un souvenir. Chaque chantier laisse sa ligne dans `journal/log.md`.
3. **Chaque sujet ouvert devient une tâche à reprendre** : dans son projet, dans un nouveau projet qu'il propose, ou en ligne de capture que le rangement de nuit rangera.
4. **Rien ne traîne.** Un livrable promis mais jamais écrit est écrit. Un programme lancé est arrêté ou signalé. Des changements non enregistrés dans Git sont signalés, avec un commit proposé ; jamais d'envoi en ligne sans ton accord. 
5. **Le bilan, puis le récap.** Le bilan s'ajoute en tête de la partie « Historique » de la fiche du projet : ce qui est fait, où c'est écrit, ce qui n'est pas engagé, et la phrase pour reprendre. Seuls les 3 derniers restent dans la fiche ; les autres partent dans `archives/historique/`. Tu le valides dans le chat. Puis l'agent lance le vérificateur, et donne le récap en quelques lignes : ce qui est fait, où c'est écrit, ce qui attend, et la phrase exacte pour reprendre chaque sujet. C'est ce point de reprise que `reprendre` relira à la session suivante. Si tu l'as corrigé pendant la session, il propose `calibrate`.

*Règle ou décision ? Une règle vaut pour tout le workspace et dure ; une décision vaut pour un projet et vit avec lui. Exemple : « rien ne part en ligne sans relecture » serait une règle : une ligne courte dans `AGENTS.md`, et son pourquoi dans `journal/regles.md`. « Le site sera fait avec Astro » est une décision du projet site web, notée dans sa fiche. Ainsi, la fiche d'un projet réunit tout ce qui le concerne.*


Le travail se partage : `bilan` et `fermer` gardent le **contenu** de la session ; `calibrate` (plus bas) fait **apprendre l'agent** (ses règles, ses skills). Elles ne touchent jamais aux règles ni aux skills.

*Un essai réel, en deux temps : une session de travail sur un projet de site web, puis « close » (aujourd'hui « bilan »). Le choix d'Astro a été noté, avec son pourquoi et les options écartées. Le projet a été mis à jour, et la liste des projets actifs d'`AGENTS.md` a suivi. L'accroche rédigée dans le chat a été gardée. La préférence « phrases courtes » est devenue un souvenir. Un commit a été proposé, pas fait. Le récap a donné une phrase de reprise par sujet.*

`bilan` est reprise de la skill close de Thomas (classroom « Faire vivre ton AIOS »), adaptée à AIOS v2.

## Comment l'AIOS s'améliore

Le but : une correction donnée une fois ne revient pas. L'agent s'ajuste à toi, session après session. Trois outils s'en chargent, et rien ne change sans ton accord.

- **« Retiens ».** Une préférence ou un fait qui doit durer devient un souvenir dans `memory/`, avec sa ligne dans `memory/MEMORY.md`. *Exemple : « retiens que je tutoie mes clients ».*
- **`note` : mettre un retour de côté.** Tu remarques qu'une skill pourrait mieux faire, mais tu es en plein travail. Tu dis « note pour classer : … ». L'agent écrit une ligne dans `skills/classer/feedback.md`, puis reprend là où vous en étiez. Il ne touche pas à la skill. Plus tard, à froid, tu dis « applique les retours de classer » : il propose les changements, tu choisis, il les applique. Chaque retour traité est coché, jamais effacé.
- **`calibrate` : le point de fin de session.** L'agent relit la discussion. Il cherche tes corrections (« non, pas ça »), tes préférences, les étapes oubliées, ce qui est revenu plusieurs fois. Il reprend aussi les retours mis de côté avec `note`. Puis il propose au plus sept changements numérotés, chacun avec son pourquoi : une skill, une ligne d'`AGENTS.md`, un souvenir, un réglage. Tu choisis (« 1 et 3 », « tout sauf 2 »), il applique et vérifie. Pour une session courte, « calibre léger » ne propose que trois changements, les corrections répétées.

*Exemple : pendant le rangement, tu corriges deux fois la même chose. En fin de session, `calibrate` te propose d'ajouter la règle à la skill `classer`. Tu dis oui, et la correction ne reviendra plus.*

Deux limites :

- `calibrate` ne tourne jamais dans une routine : il faut que tu sois là pour choisir.
- Dans un AIOS installé, l'agent ne modifie pas une skill du socle, pour que les mises à jour du socle restent possibles. Le retour reste dans son `feedback.md`, marqué « pour le socle », et un souvenir donne l'effet tout de suite.

`calibrate` est reprise de la skill de Jay E | RoboNuggets (licence MIT), traduite et adaptée à l'AIOS. `note` a été construite pour aller avec. Un essai réel a marché avec le petit modèle : « Note pour classer : … », puis « Applique les retours de classer ».

## Ce qui tourne tout seul

### Les routines

Une routine est une tâche lancée à heure fixe par un planificateur (cron sur un serveur, launchd sur Mac, Hermes…). Le script `systeme/scripts/lancer.py` lance la skill avec l'agent choisi dans `.env` et le modèle prévu pour elle.

Sur Mac, une routine de nuit ne part que si le Mac est éveillé ; sinon, elle part au réveil. L'interface, toujours allumée, s'en charge : `interface.py installer` la lance sous `caffeinate -s`, qui garde le Mac éveillé tant qu'il est sur secteur. Sur batterie, il peut dormir.

Il y en a deux sortes :

- **avec IA** : un prompt qui appelle une skill, quand il y a quelque chose à juger. *Exemple : le rangement de nuit.*
- **directe** : une simple commande, sans IA, quand il n'y a rien à juger. *Exemple : mettre à jour les fiches de ses vidéos YouTube deux fois par semaine.*

Une routine **active** te remet quelque chose à lire (le point du jour). Une routine **passive** ne remonte dans le point du jour que ce qui mérite ton attention. Les passives tournent à 1 h, pour que le point du jour de 2 h reprenne leurs résultats. Chaque routine a un plafond.

*Exemple : le rangement de nuit range au plus 20 éléments par nuit. Au-delà, il range les plus anciens d'abord et laisse le reste à la nuit suivante. Personne ne surveille la nuit : une veille qui dépose 300 fichiers, ou une boucle, ne doit pas tout consommer. Et le quota de ton abonnement sert aussi le matin.*

La **sauvegarde de nuit** est une routine directe, sans IA, qui tourne à 3 h, après le rangement. Elle enregistre dans Git le travail du jour et l'envoie vers `prive`, ton dépôt privé, jamais vers `socle`. La mettre en place vaut accord pour cet envoi.

La liste est dans `systeme/routines.md`. Aujourd'hui, la skill du rangement de nuit existe ; elle reste à brancher sur le planificateur de chacun. La sauvegarde de nuit est prête dans ce tableau, à brancher de la même façon. La veille, l'audit mensuel et les fiches YouTube y figurent comme exemples, encore à construire.

### L'interface SM4RT

`interface/` contient SM4RT, une page locale tirée de l'Agentic OS v2 de Jay E | RoboNuggets (licence MIT), traduite en français et branchée sur le workspace. Elle s'ouvre à l'adresse `http://localhost:50000` et peut rester allumée en permanence.

On y trouve une page d'accueil, un « second cerveau » qui montre tout le workspace en 3D, et des vues Routines et Applications. Rien ne s'y écrit à la main : ses domaines, ses routines et ses applications sont recopiés depuis les réglages du workspace. Les changements faits au kit d'origine sont listés dans `interface/MODIFS.md`.

#### L'onglet Fichiers : lire et retoucher un fichier

L'onglet « Fichiers » est un éditeur des fichiers du workspace. On l'ouvre aussi seul, à l'adresse `http://localhost:50000/fichiers/`.

- **À gauche**, tous les fichiers, rangés par dossier, les domaines d'abord. Une recherche cherche dans le nom, le titre et le résumé, puis dans le texte, sans tenir compte des accents. Quatre filtres lisent l'en-tête : type, statut, domaine, projet. *Exemple : le filtre statut sur `a-valider`.*
- **À droite**, le fichier : en aperçu mis en forme (l'en-tête s'affiche comme une carte), en Markdown coloré, ou les deux côte à côte, qui défilent ensemble. On coche une tâche directement dans l'aperçu. Dans un fichier en lecture seule, un double clic place le curseur sur la bonne ligne du Markdown.
- **On écrit directement dans l'aperçu**, sans connaître la syntaxe. Une barre en haut donne : Texte, T1, T2, T3, gras, italique, lien, liste, liste numérotée, tâche, citation, et « Markdown ↗ », qui montre le passage dans le texte brut. Les habitudes du Markdown marchent aussi en tapant : « # », « ## », « ### », « - », « 1. », « > » ou « [] », puis espace. Entrée sur une tâche en crée une nouvelle ; Tab décale une liste ; ⌘ K fait un lien ; un texte collé arrive sans mise en forme. Un clic sur un lien place le curseur ; ⌘ clic ou Ctrl clic l'ouvre. L'en-tête, lui, reste une carte : il se modifie dans le Markdown. *Seuls les passages touchés sont réécrits en Markdown ; le reste du fichier revient au caractère près. Un mot changé ne réécrit pas tout le fichier.*
- **Enregistrer** (le bouton, ou ⌘ S, ou Ctrl S) met la date du jour dans le champ `maj` et relance `index.py` : les index et les vues suivent tout de suite.
- **Les garde-fous.** L'éditeur n'ouvre rien hors du workspace, rien de caché, rien dans `interface/`, rien qui ressemble à un secret. Les fichiers générés (`_index.md`, `vues/`, `outbox/index.html`) et ceux qui ne sont pas en UTF-8 sont en lecture seule. Si un agent ou une routine change le fichier pendant que tu l'as ouvert, il se recharge seul quand tu n'as rien modifié ; sinon, l'enregistrement te demande quelle version garder.

Dans le second cerveau, le bouton « Modifier » de la visionneuse ouvre le fichier dans cet onglet. L'éditeur ne crée, ne renomme et ne supprime aucun fichier : ranger reste le travail de `classer` et du rangement de nuit.

#### L'onglet Projets : un projet à l'usage

L'onglet « Projets » montre chaque projet de `projets/`. On l'ouvre aussi seul, à l'adresse `http://localhost:50000/projets/`. À gauche, la liste des projets, les vivants d'abord. À droite, le projet choisi, en deux vues du même fichier :

- **Atelier**, pour travailler. En haut, quatre tuiles : l'avancement, l'échéance, les tâches, les livrables à valider. Puis la frise des jalons : ceux qui ont une date sur la ligne du temps, les autres à part, qu'on date d'un clic. Puis trois colonnes : ce qui entre (les sources, l'inbox, les fichiers du projet), ce qui se fait (la prochaine étape, les tâches, les décisions), ce qui sort (les livrables, avec leur état et un aperçu).
- **Fiche**, pour relire. Les parties du fichier, avec ce qui a changé depuis ta dernière lecture surligné. Ton navigateur garde le texte tel que tu l'as lu, et le compare au texte actuel : tes propres gestes ne s'allument pas, et ça marche même sans Git. À côté, le fil du projet : son historique dans Git et ses lignes du journal, avec un trait « Tu t'es arrêté ici ». Le trait avance quand tu quittes le projet, ou avec « Tout est lu ».

Chaque geste réécrit une seule ligne de la fiche, avec les mêmes garde-fous que l'onglet Fichiers : cocher une tâche, dater ou avancer un jalon, noter une décision, changer l'état d'un livrable, ajouter une source ou un livrable, changer le statut, l'échéance ou la prochaine étape.

La fiche d'un projet a donc de nouvelles parties :

- **Jalons** : les grandes étapes, par exemple `- [ ] Tournage · 40 % · 2026-12-01`. Le pourcentage et la date sont facultatifs : un jalon peut attendre sa date. `[x]` quand il est atteint. Un jalon peut avoir ses tâches, écrites en retrait dessous :

  ```
  - [ ] Tournage · 2026-12-01
    - [x] Écrire le script
    - [ ] Réserver le studio
  ```

  Son avancement se calcule alors avec elles (ici, 50 %), et le pourcentage écrit à la main ne sert plus. Ces tâches restent de simples cases à cocher, sans statut. Elles s'affichent dans l'Atelier, avec le nom de leur jalon, dans la Fiche, sous « Jalon · Tournage », et dans la petite fenêtre qui s'ouvre d'un clic sur le jalon, où l'on en coche et en ajoute.
- **Livrables** : ce que le projet produit, par exemple `- [Le devis](../domaines/clients/devis.md) · à valider` (le chemin part de `projets/`, où vit la fiche). Un livrable est un fichier, qui reste rangé dans son domaine, ou un lien, comme une vidéo en ligne. Ses états : à venir, en cours, à valider, livré.
- **Sources** : ce qui nourrit le projet.

L'apparence se règle dans l'onglet : nuit, jour ou auto, et quatre couleurs (turquoise, braise, glacier, violet). Tout le style tient dans quelques variables, en haut de `interface/assets/theme.css`, partagé par les onglets Projets et Skills : pour habiller son AIOS, on change ces valeurs, et le reste suit.

#### L'onglet Skills : le catalogue et l'entretien

L'onglet « Skills » (aussi seul, à l'adresse `http://localhost:50000/competences/`) remplace la vue Skills du kit d'origine. Il a deux vues reliées.

- **Le catalogue.** Une carte par skill, avec une recherche (touche `/`) et deux filtres : par famille, et par origine (celles du socle, celles qui sont à toi). À côté, la fiche de la skill choisie : sa description, ses déclencheurs, ses étapes, où elle sert (les process, les routines), son journal des changements, ses retours en attente, et son usage sur 30 jours (une barre par jour, les tokens par lancement, la dernière fois). On y note aussi un retour : la page l'écrit au bout de `skills/<nom>/feedback.md`, comme `note`. C'est la seule chose que la page écrit.
- **L'entretien.** Un bouton du catalogue y mène, avec le nombre de choses à voir. Quatre tuiles : à améliorer, à surveiller, au repos, modifiées cette semaine.
  - **À améliorer** : les skills qui ont des retours en attente. « Appliquer les retours » copie la phrase à donner à l'agent (« applique les retours de classer »).
  - **À surveiller** : une skill qui coûte au moins cinq fois plus que la médiane par lancement ; une skill très utilisée qui ne sert plus cette semaine ; un `SKILL.md` presque à son plafond de 60 lignes ; une famille absente ou inconnue. « Ça va » la met de côté.
  - **Au repos** : rien depuis 30 jours. « Garder », ou, pour une skill à toi, « Archiver », qui copie la demande pour l'agent.
  - **Ce qui a changé** : les journaux des changements des skills, mis bout à bout.

Sans usage mesuré, la page le dit, sans rien estimer.

**Les familles.** Une famille regroupe les skills qui servent à la même chose. Le socle en a cinq : Décider (`align`, `burst`, `devil`, `grill-me`), Ranger (`classer`, `fiche`, `idees`, `rangement`), Sessions (`bilan`, `fermer`, `reprendre`, `calibrate`, `note`), Créer (`humanizer`, `surprise-me`) et Système (`installation`, `personalise`, `search-connectors`). La liste se règle dans `systeme/metadonnees.md`, et chaque skill écrit la sienne dans l'en-tête de son `SKILL.md`. Le vérificateur signale une skill sans famille, ou avec une famille inconnue.

#### Le widget e-mails : un tri qui apprend

Le widget e-mails de l'accueil résume les dernières 24 heures de la boîte Gmail : un total, les messages qui ont besoin de toi, et une répartition (partenariats, coaching, perso, autre). Il lit la boîte avec la CLI `gws`, et rien ne s'allume tant que `"email": { "enabled": true }` n'est pas mis dans `systeme/interface/os-config.json`. Le détail du branchement est dans `plugins/interface/WIRING.md`.

Ce qui le rend utile, c'est qu'il apprend. Trois niveaux, dans cet ordre :

1. **Le carnet** (`systeme/mail-apprentissage.md`, créé au premier clic) : des règles que tu as données, sur une adresse exacte, un domaine ou un mot de l'objet. Une règle du carnet gagne toujours.
2. **Les mots-clés** de `os-config.json` (`partnerHints`, `leadHints`) : ils classent ce que le carnet ne connaît pas.
3. **Le doute.** Ce que rien ne classe devient une question, au lieu d'être rangé au hasard. Les envois automatiques (newsletters, no-reply) sont ignorés, pour ne pas te harceler.

Les doutes s'affichent dans le widget, sous les messages signalés : un bandeau « À classer » montre l'e-mail, et quatre boutons (partenariat, coaching, perso, autre) répondent d'un clic, pour cette adresse ou tout le domaine. Le clic écrit une ligne dans le carnet, et la question ne revient plus. Quand un mot revient souvent dans les réponses, l'agent propose de l'ajouter aux mots-clés. *Exemple : tu réponds « coaching » pour `devis`. Le carnet retient la règle, et tous les prochains « devis » sont classés seuls.*

C'est le principe 8 (« dans le doute, l'IA demande ») appliqué à un widget. Les doutes du moment sont aussi dans `plugins/interface/snapshots/mail-doutes.json`. Ce même carnet marche pour tout tri qui demande du jugement : seul le carnet change, pas le code.

## Ce qui se règle, et où

| Je veux régler… | Où | Ce qui suit tout seul |
|---|---|---|
| Qui je suis, mon agent, le ton | `AGENTS.md` (section Qui) | tous les agents, à chaque échange |
| Mes domaines, mes types, leurs statuts, leur place, les champs d'en-tête | `systeme/metadonnees.md`, ou l'onglet Réglages de l'interface | la carte d'`AGENTS.md`, l'interface, le vérificateur, le rangement |
| Mes projets | un fichier par projet dans `projets/` | la liste des projets actifs d'`AGENTS.md` |
| Mes routines (horaire, type, plafond, état) | `systeme/routines.md`, ou l'onglet Routines de l'interface | l'interface (onglet Routines) ; le planificateur, une fois la routine réinstallée |
| Le modèle d'IA de chaque skill | `systeme/modeles.md` | `lancer.py` |
| Mes outils branchés | `systeme/connexions.md` | l'interface (vue Applications) |
| Les familles de skills | `systeme/metadonnees.md` (« Familles de skills ») ; chaque skill écrit la sienne dans son `SKILL.md` | l'onglet Skills (filtre), le vérificateur |
| L'agent qui lance les routines, le dossier des fichiers lourds | `.env` | `lancer.py`, `ranger.py` |
| Une préférence, une correction à retenir | `memory/` | l'agent, quand il en a besoin |

Voici comment un réglage se propage :

```mermaid
flowchart LR
    M["systeme/metadonnees.md<br/>(on change une ligne)"] --> S[[index.py]]
    S --> A["AGENTS.md<br/>carte des domaines, projets actifs"]
    S --> U["Interface SM4RT<br/>départements"]
    S --> VU["vues/ et _index.md<br/>depuis les en-têtes"]
    A --> C[Claude Code]
    A --> O[Codex]
    A --> G[Gemini CLI]
    M --> V[[verifier.py]]
    V -- "signale ce qui s'en écarte" --> W["fichiers à mettre à jour,<br/>routeur manquant…"]
```

Le vérificateur (`verifier.py`) est le garde-fou : il signale un en-tête qui ne suit pas les réglages, un fichier qui n'est pas à sa place, un domaine sans routeur, une carte modifiée à la main. Ce sont des alertes : elles ne bloquent rien.

### Brancher un outil : search-connectors

Pour brancher une application (Notion, un agenda, une messagerie…), tu dis « comment brancher Notion ». L'agent part du besoin (lire ou écrire quoi, et à quelle fréquence) et de ce qui est déjà branché. Il cherche ensuite dans l'ordre de `systeme/connexions.md` : l'outil officiel de l'éditeur, une CLI de la communauté, l'API, puis un MCP de la communauté. Il compare les options dans un tableau (ce qu'elles couvrent, leur entretien, leurs risques) et recommande la plus légère qui fait le travail. Il n'installe rien sans ton oui ; les clés vont dans `.env`, jamais dans le chat. Puis il teste par une vraie lecture et inscrit la connexion dans `systeme/connexions.md`.

*Exemple, un essai réel : pour Notion, l'agent a vu que le connecteur claude.ai était déjà branché, trouvé le MCP officiel de Notion, classé cinq options, puis attendu le oui.*

`search-connectors` est réécrite d'après ce que Jay E | RoboNuggets montre de la sienne : son fichier n'est pas public.

*Un exemple de connexion par l'API : `systeme/scripts/kit.py` lit un compte Kit (la newsletter) en lecture seule, avec la clé `KIT_API_KEY` dans `.env`. « kit.py point » donne les abonnés, leur croissance et les stats des derniers envois.*

## Les idées « un jour, peut-être »

Une idée, c'est une envie à creuser un jour, sans engagement. Elle ne doit ni se perdre, ni encombrer les projets. La skill `idees` s'en occupe.

- **Noter, sans question.** L'agent fait d'abord un test en trois questions :
  1. ça nourrit quelque chose qui existe déjà (un contenu, un projet, une offre) ? → ce n'est pas une idée : un sujet ou une tâche, là-bas ;
  2. je veux m'y mettre maintenant, avec une prochaine étape ? → c'est un projet ;
  3. sinon → c'est une idée.

  Il écrit alors une fiche de type `idee`, au statut `notee`, dans le domaine qui colle (`perso` pour ce qui n'est pas le travail). Le champ `ressortir` dit dans quel contexte la rappeler : pas une date, une situation (« quand je prépare le prochain atelier »). Noter doit rester instantané : aucune autre question.
- **Creuser.** « Creuse cette idée » : un `grill-me` court, cinq questions au plus, dont les réponses vont dans la fiche de l'idée. Statut `en-reflexion`.
- **Faire ressortir.** Quand un projet, un contenu ou une réflexion d'offre démarre, l'agent lit `vues/idee.md`. Si une idée colle à sa colonne « Ressortir », il le dit en une ligne. Le point du jour, lui, ne rappelle jamais les idées.
- **Trier.** « Tri des idées » : les idées notées il y a plus de trois mois, en un seul lot. Pour chacune, tu gardes, tu abandonnes (avec le pourquoi en une ligne) ou tu lances.
- **Lancer.** Statut `lancee` : l'agent crée le projet, et l'idée porte le nom du projet dans son en-tête. Elle apparaît donc dans la vue du projet, sans changer de place.

Une idée ne se supprime jamais : abandonnée, elle garde son pourquoi. Toutes les idées, tous domaines confondus, sont dans `vues/idee.md`.

L'installation ajoute le type `idee` et le champ `ressortir` à chaque AIOS, sauf si tu les refuses.

*Un essai réel, avec un vrai agent : une idée sur la télé a été notée et rangée dans `perso`. Un faux ami, « la page de vente cette semaine », a été reconnu comme un projet, avec une seule question. Le tri et le lancement ont marché.*

Au départ, c'était le sur mesure de Thomas, dans son propre AIOS. Il l'a versé au socle, parce que tout le monde a des idées « un jour, peut-être ».

## Ce qui est prévu ensuite

Ce qui suit n'est pas encore fait.

- **Les routines encore à construire** : la veille, l'audit mensuel, les fiches YouTube, et le branchement du rangement et de la sauvegarde de nuit sur un planificateur.
