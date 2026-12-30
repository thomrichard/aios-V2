---
name: installation
description: Installe et personnalise l'AIOS. Reprend le profil déposé dans inbox/ s'il existe, pose avec grill-me les questions imposées qui restent, remplit AGENTS.md (identité, domaines), crée les routeurs, propose les plugins (les OKR, par exemple), puis vérifie le workspace. À lancer une fois après le clonage, ou pour refaire la personnalisation. Déclencheurs : « installe l'AIOS », « installation », « personnalise mon AIOS ».
metadata:
  famille: systeme
---
# installation

## Avant tout
1. Lis `README.md` et `AGENTS.md`.
2. Vérifie les liens `.claude/skills` et `.agents/skills` : ce doivent être des dossiers. S'ils manquent, ou si ce sont de simples fichiers texte (Git les dépose ainsi sous Windows), lance `sh systeme/scripts/liens.sh`.
   Sous Windows, `python3` s'appelle souvent `python` ou `py` : prends celui qui répond, pour tous les scripts.
3. Si `.env` manque, copie `.env.example` en `.env`.
4. Si le distant `origin` est encore le socle (l'adresse du `README.md`), renomme-le `socle` : on ne pousse jamais dans le socle. Puis `git config merge.directoryRenames true` : un dossier que le socle déplace emmène les fichiers de l'utilisateur.
5. Le profil : celui que l'utilisateur t'a donné (un chemin, une pièce jointe), que tu copies dans `inbox/` ; sinon un fichier de `inbox/` dont l'en-tête dit `type: profil` (gabarit : `references/profil.md`).

## Avec un profil
- Reprends chaque réponse là où elle fait foi (`references/questions.md`, colonne « Où l'écrire »). Montre ce que tu vas écrire, bloc par bloc, et fais valider.
- Lance `grill-me` seulement sur les questions sans réponse ou « À définir », avec la liste imposée.
- La section facultative « Règles déjà fixées » (« Décisions déjà prises » dans un ancien profil) va dans `journal/regles.md`.

## Où vont certaines réponses
- **Ce qu'il ne doit jamais écrire (Q4) et ne jamais faire (Q11)** : un souvenir `feedback_` chacun dans `memory/`, que la section Qui d'`AGENTS.md` fait relire avant d'écrire. Une règle de travail (« Règles déjà fixées ») va dans `journal/regles.md`. Une même consigne ne s'écrit qu'à un endroit : si elle dit comment écrire ou parler, la mémoire ; si elle dit comment travailler, les règles.
- **Les outils (Q9)** : une ligne chacun dans la partie « À brancher » de `systeme/connexions.md`. Le tableau, lui, ne prend qu'un outil branché et testé.
- **Une routine voulue (Q10)** : sa ligne dans `systeme/routines.md`, état `à construire`. Si sa skill n'existe pas encore, mets `—` dans les colonnes Skill et Commande (le nom de la routine vient alors de la colonne Routine), et propose de créer la skill plus tard.

## Sans profil
- Lance `grill-me` avec la liste imposée `references/questions.md` : chaque bloc devient une branche.
- À la fin de chaque bloc, écris les réponses confirmées là où elles font foi.
- En fin de session, `grill-me` remplit aussi le gabarit du profil, gardé dans `journal/entretiens/` : il permet de réinstaller.

## Après les réponses
1. Pour chaque domaine : sa ligne et ses types (avec leurs statuts) dans la section « Ce workspace » de `systeme/metadonnees.md`, un routeur (gabarit `systeme/gabarits/routeur.md`) et un dossier `domaines/<domaine>/`. N'écris pas la carte d'`AGENTS.md` : `index.py` la recopie. Le domaine `operations` existe déjà.
   Ajoute aussi, pour tout le monde, le type `idee` et le champ `ressortir` (`references/catalogue.md`, « Pour tout le monde : les idées »), sauf refus.
2. Un fichier par projet en cours (gabarit `systeme/gabarits/projet.md`) ; `index.py` l'ajoute aux projets actifs d'`AGENTS.md`.
   Un projet mis de côté exprès prend le statut `en-pause` (`bloque`, c'est quand quelque chose l'empêche d'avancer) ; sa date de reprise va dans `prochaine_etape` : « En pause jusqu'au <date>. À la reprise : <…> ».
   Sans échéance, retire la ligne `echeance` : un champ date ne prend jamais « À définir ».
3. Le profil part dans `archives/inbox/AAAA-MM/`, le mois d'aujourd'hui.
4. `.env` et Git, sans lire `.env` (`grep '^AGENT=' .env` suffit pour vérifier une ligne) :
   - la ligne `AGENT=<claude, codex ou gemini>` (Q8) : ajoute-la si elle manque, corrige-la si elle diffère ;
   - si l'utilisateur a donné un dossier pour ses vidéos, ses sons ou ses photos RAW (Q12), ajoute `FICHIERS_LOURDS=<chemin>` à la fin : `verifier.py` contrôle que le dossier existe et que l'IA peut y écrire ;
   - active le contrôle avant chaque commit : `git config core.hooksPath systeme/hooks` ;
   - s'il a donné un dépôt privé (Q13), ajoute-le comme distant : `git remote add prive <adresse>`, puis vérifie que l'ordinateur peut y écrire : `git ls-remote prive` doit répondre sans erreur (un dépôt vide ne liste rien, c'est normal). Sinon, guide-le pas à pas avec `references/github.md`. S'il n'a pas encore de dépôt, propose de le créer maintenant ou plus tard (la leçon « Ta sauvegarde ») ; plus tard, passe : la sauvegarde de nuit gardera quand même l'historique sur sa machine. La routine « Sauvegarde de nuit » y poussera une fois en place ; sa première nuit crée la branche `main` sur un dépôt vide.
5. Note le passage dans `journal/log.md` : `- AAAA-MM-JJ · processus installation | <le nom de l'agent, les domaines>`. Puis lance `systeme/scripts/index.py`, puis `systeme/scripts/verifier.py`, jusqu'à « Tout est en ordre ».
6. Rappelle de laisser vide le `CLAUDE.md` global de la machine.
7. L'interface, un plugin proposé avec « oui » par défaut : dis en une ligne ce qu'elle apporte (le Bureau, l'Outbox, tes fichiers et tes routines dans le navigateur), puis, après son oui (ou s'il ne dit rien), si `node --version` donne 18 ou plus, suis « Brancher » du plugin : `python3 systeme/scripts/plugins.py telecharger interface`, `node plugins/interface/refresh/run.mjs`, puis propose `python3 systeme/scripts/interface.py installer` pour la garder allumée (Mac, Linux et Windows) ; sans Node 18, dis comment l'installer, et que l'AIOS marche sans elle. Si le système réserve le port 50000 (Windows, avec Hyper-V, WSL ou Docker), ou s'il sert déjà l'interface d'un autre AIOS, l'interface prend un port libre : donne l'adresse que le script affiche. Si un autre AIOS tourne déjà sur cette machine, le script refuse de remplacer son service : relance-le avec `--prefixe` et le même début de nom que pour les routines (`--prefixe com.sm4rt.nouveau`).
8. Les routines : montre-les (`python3 systeme/scripts/routines.py etat`) et propose d'allumer celles qui entretiennent l'AIOS la nuit : `python3 systeme/scripts/routines.py installer rangement validation-de-nuit points-ouverts alerte-des-routines sauvegarde-de-nuit` (la sauvegarde aussi sans dépôt privé : elle enregistre alors sur la machine seulement, dis-le). Sur un serveur (Q10), remplace `sauvegarde-de-nuit` par `synchro-serveur`, propose un `CMD_CLAUDE` sans demande de permission et le jeton longue durée (`.env.example`), et dis-lui que rien n'y part sans son « valide » (`systeme/routines.md`, « Sur un serveur »). L'alerte des routines prévient le matin quand l'une d'elles a échoué ou n'a pas tourné. Allume-les après son oui seulement. Dis-lui qu'un ordinateur éteint ou endormi les lance à son réveil. Sous Windows, elles vont dans le Planificateur de tâches (`python` à la place de `python3`, et Git pour Windows pour la sauvegarde) ; c'est neuf : demande-lui de dire le lendemain si elles ont tourné (`routines.py etat`, l'écran Routines).
9. Les plugins : pour chaque autre plugin de `plugins/catalogue.json` (l'interface est à l'étape 7), dis en une ligne ce qu'il apporte (sa `description`) et son poids, et propose de le brancher. Rien ne se télécharge sans son oui. Après son oui, lance `python3 systeme/scripts/plugins.py telecharger <nom>`, puis suis la partie « Brancher » de `plugins/<nom>/PLUGIN.md`, questions comprises (reprends les réponses du profil, partie « Plugins »).
10. Enregistre l'installation dans Git, sur la machine, sans rien envoyer : `bash systeme/scripts/synchro.sh enregistrer "Installation"`. Sans ce premier enregistrement, il n'y a aucun retour en arrière possible.
11. Termine par un résumé : ce qui est rempli, ce qui reste « À définir », les plugins branchés et les routines en place, et comment mettre à jour (« mets à jour mon AIOS »).
12. Si le profil était un ancien AIOS (son `CLAUDE.md`, son dossier), propose de reprendre le reste avec la skill `migration` : règles, mémoire, projets, skills, fichiers. Ne la lance qu'après son oui.

## Garde-fous
- Propose avant de demander : pour les domaines et les types, une suggestion expliquée en mots simples, à garder, renommer ou retirer. Les types partent de ce que la personne dit produire (Q5), pas du nom du domaine (`references/catalogue.md`).
- Si une section est déjà remplie, montre-la et demande s'il faut la garder.
- Une réponse « je ne sais pas » s'écrit « À définir » ; elle reviendra dans le point du jour.
- N'invente rien : ni le genre de la personne (le prénom ne le dit pas ; tourne la phrase autrement ou demande), ni une date précise quand elle dit « fin février » (garde ses mots, sans `echeance`).
- Ne demande jamais une clé d'API dans le chat : indique de la coller dans `.env`.
- N'écris rien de personnel hors de `AGENTS.md` (Qui), `memory/`, `routers/`, `projets/`, `domaines/`, `journal/`, la section « Ce workspace » de `systeme/metadonnees.md`, les lignes de routines de `systeme/routines.md` (Q10) et la partie « À brancher » de `systeme/connexions.md` (Q9).
- Ne branche aucun outil pendant l'installation : note-le seulement. Les routines ne s'allument qu'à l'étape 8, après son oui.

## Journal des changements
- 2026-10-22 · création, l'entretien passe par grill-me · questions imposées pour remplir AGENTS.md, une seule façon de poser des questions
- 2026-10-22 · reprise d'un profil déposé dans inbox/ · préparer avant un atelier, installer ensuite
- 2026-10-22 · profil donné avec l'adresse du socle, distant renommé `socle` · installer en une phrase ; étape interface, le kit de Jay branché sur le workspace
- 2026-10-23 · domaines et types proposés depuis un catalogue, écrits dans `systeme/metadonnees.md` · tout est paramétrable, sans partir de zéro
- 2026-10-23 · la carte d'`AGENTS.md` n'est plus écrite à la main · un domaine se règle à un seul endroit, et tous les agents suivent
- 2026-10-23 · Q14, le dossier des fichiers lourds · vidéos et sons hors du dépôt, rangés par `ranger.py`
- 2026-10-24 · Q15, le dépôt privé (distant `prive`) · la sauvegarde de nuit y pousse le travail du jour
- 2026-10-24 · le type `idee` et le champ `ressortir` pour tout le monde · les envies « un jour, peut-être » ont leur place dès l'installation
- 2026-10-27 · règles et décisions · une décision vit dans la fiche de son projet, une règle dans journal/regles.md
- 2026-11-09 · les cibles de l'année s'écrivent dans okr.md, index.py les recopie dans AGENTS.md · une seule source pour les chiffres, toujours sous les yeux de l'agent
- 2026-11-13 · Smarty, nom proposé par défaut pour l'agent (Q1) · un nom prêt pour qui n'en a pas en tête
- 2026-11-13 · à la fin, propose d'allumer les routines de nuit avec routines.py · un AIOS neuf qui s'entretient seul dès le premier soir
- 2026-11-14 · l'alerte des routines s'allume avec les routines de nuit · une sauvegarde bloquée sept nuits de suite n'avait été vue par personne
- 2026-11-24 · à la fin, propose `migration` quand le profil vient d'un ancien AIOS · l'installation n'en reprend que le profil
- 2026-11-30 · les OKR sortent du socle (plus de Q5 ni de Q6, les questions passent de 15 à 13) · l'AIOS sert aussi pour du perso, et la méthode OKR ne plaît pas à tout le monde ; elle reviendra en module
- 2026-11-30 · étape 9, les plugins : la skill propose et pose leurs questions ; depuis le 2026-12-17, depuis `plugins/catalogue.json`, téléchargés seulement après le oui ; depuis le 2026-12-18, l'interface en est un, proposée à l'étape 7 avec « oui » par défaut · les OKR reviennent en plugin, au choix ; rien ne se télécharge chez qui ne branche pas
- 2026-11-30 · Windows : liens des skills en jonctions, interface gardée allumée, `python` à la place de `python3` · des membres du Club sont sous Windows ; les routines suivent le 2026-12-17, dans le Planificateur de tâches
- 2026-11-30 · les 14 points de l'essai sur un AIOS fictif : types tirés de ce que la personne produit, statut `en-pause` pour un projet, `.env` réglé avant la vérification, une place pour les outils à brancher et pour une routine sans skill, interdits en mémoire seulement · une installation sans personne pour répondre butait sur ces trous
- 2026-12-17 · la routine Points ouverts s'allume avec celles de nuit ; le lien avec GitHub se vérifie à l'étape 4, guidé par `references/github.md` ; la sauvegarde crée la branche sur un dépôt vide · un essai d'installation : le bureau restait sans points ouverts, rien n'expliquait comment connecter l'ordinateur à GitHub, et la première sauvegarde échouait sur un dépôt neuf
- 2026-12-17 · le journal s'écrit avant index.py et verifier.py ; sans dépôt, le créer maintenant ou plus tard · un essai d'installation : le vérificateur alertait après la dernière ligne du journal, et l'installation imposait GitHub alors que la leçon le renvoie à plus tard
- 2026-12-30 · l'installation finit par un enregistrement Git sur la machine, la sauvegarde de nuit se propose aussi sans dépôt privé, ni genre ni date inventés · un essai comme un inconnu : la première mise à jour du socle s'arrêtait sur un travail jamais enregistré
