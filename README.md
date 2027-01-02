# AIOS v2

Un workspace agentique portable : les mêmes fichiers servent Claude Code, Codex et Gemini CLI.
Seule la commande qui lance l'agent change.

Pour comprendre ce qu'est AIOS, comment il marche et pourquoi il est fait ainsi : [AIOS v2, expliqué](docs/presentation.md).

## Installer en une phrase

Dans Claude Code (ou un autre agent qui a accès à tes fichiers), donne l'adresse du socle et ton profil :

> Installe-moi l'AIOS : https://github.com/thomrichard/aios-socle. Mon profil est ici : <chemin du fichier>. Installe-le dans <dossier>.

L'agent fait tout : il récupère le socle, dépose ton profil dans `inbox/` et lance l'installation. Sans profil, il te pose les questions.

### Pour l'agent qui installe

1. Clone le socle dans le dossier choisi par l'utilisateur (par défaut `~/aios`).
2. Renomme le distant `origin` en `socle` : on ne pousse jamais dans le socle, et c'est de là que viendront ses mises à jour. Puis `git config merge.directoryRenames true` : un dossier que le socle déplace emmène tes fichiers avec lui.
3. Copie le profil de l'utilisateur dans `inbox/`, s'il en a donné un.
4. Lis `skills/installation/SKILL.md` et suis-le.

## Ce que tu touches

Deux dossiers, deux portes :

- `inbox/` : tu y déposes tout (fichiers, liens, notes, dictées). Elle est vidée chaque nuit à 2 h : chaque élément reçoit ses métadonnées et se range tout seul.
- `outbox/` : tu y récupères les fichiers à joindre ou à envoyer (un PDF, une image, une page). Une fois validé, chacun rejoint sa fiche dans son domaine : `outbox/` ne garde que ce qui n'est pas encore utilisé. Ce qui ne sert plus passe dans `outbox/poubelle/` : tu la parcours et tu la vides quand tu veux.

Et une vue, le bureau : l'écran Bureau de l'interface, ou ton agent quand tu lui demandes « qu'y a-t-il sur mon bureau ? ». Il montre ce qui n'est pas encore fini (`en-cours` comme `a-valider`), tes projets en cours, les questions qui attendent ta réponse et le point du jour. Ses fichiers de service vivent dans `systeme/bureau/`.

Le reste est rangé pour l'IA. Tu n'as jamais besoin de l'ouvrir.

## L'interface

SM4RT, l'interface tirée de l'Agentic OS v2 de Jay E | RoboNuggets (licence MIT), est un plugin : le Bureau, tes projets, l'Outbox, un éditeur de fichiers, les routines, les skills et le second cerveau en 3D. Ton AIOS marche sans elle ; l'installation te la propose. Il faut Node.js 18 ou plus. Dis à l'agent « branche le plugin interface », ou :

1. `python3 systeme/scripts/plugins.py telecharger interface` la pose dans `plugins/interface/`.
2. `node plugins/interface/refresh/run.mjs` construit la carte du workspace.
3. `python3 systeme/scripts/interface.py installer` la garde allumée en permanence : elle démarre avec ta session et redémarre seule. Ouvre `http://localhost:50000`. Un autre AIOS tourne déjà sur ta machine ? Ajoute `--prefixe com.sm4rt.nouveau` (le même que pour tes routines) : l'interface prend un port libre et l'adresse s'affiche.

Ses réglages à toi vivent dans `systeme/interface/os-config.json`. Ses nouvelles versions arrivent sans le socle : `python3 systeme/scripts/plugins.py maj interface`. Le reste (agenda, e-mails, stats) se branche avec ses guides, dans `plugins/interface/`.

## Les plugins

Le socle garde le cœur. Le reste se branche au choix : chaque plugin vit dans son propre dépôt GitHub, listé dans `plugins/catalogue.json`, et ne se télécharge que quand tu le branches. Il suffit de dire à l'agent « branche le plugin <nom> » : il le pose dans `plugins/<nom>/` (`python3 systeme/scripts/plugins.py telecharger <nom>`), puis suit son `PLUGIN.md`. « Débranche le plugin <nom> » le range dans `archives/`. L'installation te les propose.

- `projets` ([aios-plugin-projets](https://github.com/thomrichard/aios-plugin-projets)) : la liste de tes projets dans SM4RT (un clic ouvre la fiche), et « Tes projets » sur le Bureau. Tes projets eux-mêmes (les fiches de `projets/`) restent dans le socle.
- `okr` ([aios-plugin-okr](https://github.com/thomrichard/aios-plugin-okr)) : tes trois cibles de l'année, sous les yeux de l'agent, et tes OKR du trimestre, avec la skill `okr-grill`.
- `pont` ([aios-plugin-pont](https://github.com/thomrichard/aios-plugin-pont)) : la navigation de SM4RT autour d'un cockpit 3D, qui peut devenir ton accueil.

## Mettre à jour

Dis à ton agent « mets à jour mon AIOS », ou lance :

```bash
bash systeme/scripts/synchro.sh maj
```

La commande enregistre d'abord ton travail sur ta machine, fusionne la nouvelle version du socle avec tes réglages, met à jour les plugins branchés, refait les index, puis vérifie. Si toi et le socle avez changé la même ligne, elle ne touche à rien et nomme le fichier : ton agent règle ça avec toi.

**Ton AIOS date d'avant le 30 décembre 2026 ?** Cette commande n'existe pas encore chez toi. Une seule fois, dans le dossier de ton AIOS :

```bash
git fetch socle main && git checkout socle/main -- systeme/scripts/synchro.sh && bash systeme/scripts/synchro.sh maj
```

## Comment l'IA s'y retrouve

1. `AGENTS.md` est la seule source : règles, carte des domaines, projets actifs. `CLAUDE.md` ne fait que l'importer ; `.gemini/settings.json` le désigne à Gemini CLI. La carte, elle, est recopiée depuis `systeme/metadonnees.md`, où se règlent les domaines : changer un domaine là-bas met à jour tous les agents. Les projets actifs sont recopiés depuis l'en-tête des fichiers de `projets/`.
2. Chaque domaine a un routeur court dans `routers/`.
3. Chaque dossier a un `_index.md`, généré depuis l'en-tête de chaque fichier ; chaque dossier d'images a son `_images.md`. Les vues de `vues/` traversent les domaines : une par type (toutes les idées, toutes les vidéos), une par projet (tous ses fichiers, où qu'ils soient). Les champs, les types et les statuts permis dans un en-tête sont dans `systeme/metadonnees.md`, et nulle part ailleurs.
4. La mémoire vit dans `memory/`, une ligne par souvenir dans `memory/MEMORY.md`.
5. Les skills existent une seule fois, dans `skills/` ; `.claude/skills` et `.agents/skills` sont des liens.
6. Chaque process (une suite de skills, avec ce qu'on décide à chaque étape) a son fichier dans `processus/`.

## Le parcours

1. **Préparer son profil.** Avec la skill `grill-me` et la liste `skills/installation/references/questions.md`, on répond aux questions imposées. On obtient un profil, sur le gabarit `skills/installation/references/profil.md`. C'est l'étape à faire avant un atelier ; sans dépôt sous la main, on peut donner ces trois fichiers à n'importe quel Claude.
2. **Installer en une phrase.** On donne à son agent l'adresse du socle et son profil (voir plus haut). L'installation reprend le profil, ne pose que les questions restantes, et range chaque réponse à sa place.
3. **Reprendre un ancien AIOS.** Tu as déjà un AIOS rangé autrement : installe celui-ci à côté, avec l'ancien `CLAUDE.md` comme profil, puis écris « reprends mon ancien AIOS : <dossier> ». La skill `migration` rend un inventaire, puis reprend ce qui sert, une couche à la fois : règles, mémoire, projets, skills, fichiers. L'ancien dossier n'est jamais modifié.

## L'installation à la main

Sous Windows, tape les commandes dans Git Bash (installé avec Git, et utilisé par Claude Code), avec `python` ou `py` à la place de `python3`.

1. Clone le dépôt, renomme le distant `origin` en `socle`, et ouvre le dossier dans ton agent.
2. Vérifie les liens vers `skills/` : `.claude/skills` et `.agents/skills` doivent être des dossiers. S'ils manquent, ou si ce sont de simples fichiers texte (Git les dépose ainsi sous Windows) : `sh systeme/scripts/liens.sh`. Sous Windows, il crée des jonctions, sans droits d'administrateur.
3. Copie `.env.example` en `.env` et choisis ton agent : `AGENT=claude`, `codex` ou `gemini`. Si tu gardes des vidéos, des sons ou des photos RAW, règle `FICHIERS_LOURDS` sur un dossier hors du dépôt (un dossier Google Drive synchronisé, par exemple).
4. Active le contrôle avant chaque commit : `git config core.hooksPath systeme/hooks`
   Si tu as un dépôt privé pour ta copie, ajoute-le : `git remote add prive <adresse>`. La routine « Sauvegarde de nuit » y pousse chaque nuit ; sans dépôt, elle garde l'historique de ton travail sur ta machine.
5. Dépose ton profil dans `inbox/` si tu en as un, puis lance la skill `installation` (« installe l'AIOS »). Sans profil, elle pose toutes les questions.
6. Laisse vide le `CLAUDE.md` global de ta machine : tout vit dans le workspace.
7. Branche le planificateur sur `systeme/scripts/lancer.py` (voir `systeme/routines.md`).

## Les scripts

| Script | Rôle |
|---|---|
| `systeme/scripts/index.py` | Génère les `_index.md` et les vues de `vues/` (une par type, une par projet) depuis les en-têtes, `outbox/index.html`, et dans `AGENTS.md` la carte des domaines (depuis `systeme/metadonnees.md`) et les projets actifs (depuis `projets/`) |
| `systeme/scripts/projet.py` | Clôt un projet (`clore <slug>`) ou le remet en cours (`rouvrir <slug>`), et dit ses tâches encore ouvertes |
| `systeme/scripts/commentaires.py` | Liste les commentaires laissés sur les fiches ; `regler <id>` retire celui qui est traité |
| `systeme/scripts/verifier.py` | Contrôle la source unique, les liens vers `skills/`, les index d'images, la mémoire, les en-têtes (d'après `systeme/metadonnees.md`) et les plafonds de taille |
| `systeme/scripts/ranger.py <fichier>` | Range un fichier à la place que lui donne son en-tête (colonne « Chemin » de `systeme/metadonnees.md`) ; envoie vidéos, sons et photos RAW dans le dossier des fichiers lourds |
| `systeme/scripts/lancer.py <skill>` | Lance une skill sans discussion, avec l'agent de `.env` et le modèle de `systeme/modeles.md` |
| `systeme/scripts/synchro.sh` | `maj` met à jour le socle et les plugins ; `enregistrer` garde ton travail dans Git, sur ta machine ; `envoyer` l'envoie aussi vers ton dépôt privé (la sauvegarde de nuit) |
| `systeme/scripts/liens.sh` | Crée `.claude/skills` et `.agents/skills` |
| `systeme/scripts/kit.py` | Lit un compte Kit (newsletter) par l'API v4, en lecture seule : `tester`, `point` (abonnés, croissance, derniers envois), `lire <chemin>` ; clé `KIT_API_KEY` dans `.env` |
| `systeme/scripts/interface.py installer` | Garde l'interface allumée en permanence (macOS, Linux) ; `etat`, `retirer` |

Les scripts n'utilisent que Python 3, sans dépendance.

## À vérifier selon les versions

- Claude Code lit-il `AGENTS.md` sans import ? L'import `@AGENTS.md` marche dans tous les cas.
- Le support des skills (`SKILL.md`) dans Gemini CLI.
- L'emplacement des skills pour Codex (`.agents/skills`).

## Licence

MIT : voir `LICENSE`. Le plugin interface garde la licence MIT de son auteur, Jay E | RoboNuggets.
