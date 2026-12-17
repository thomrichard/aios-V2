# Les questions imposées de l'installation

Pose-les une à la fois, dans cet ordre, avec `grill-me`.

Deux façons de s'en servir :
- **Avant l'installation** (par exemple pour préparer un atelier) : les réponses remplissent le gabarit `profil.md`, qu'on dépose ensuite dans `inbox/`.
- **Pendant l'installation** : seulement les questions restées sans réponse, et chaque réponse s'écrit là où elle fait foi.

Après la Q13, les plugins : pour chacun de `plugins/catalogue.json`, dis en une ligne ce qu'il apporte et demande s'il le veut. Si oui, pose aussi ses questions : `questions.md` de son dépôt (`https://github.com/<depot>/blob/main/questions.md`) avant l'installation, `plugins/<nom>/questions.md` une fois téléchargé. Note les réponses dans la partie « Plugins » du profil.

Pour la Q5, explique d'abord les mots domaine, type et statut, puis propose des domaines d'après la réponse à la Q3, et leurs types d'après ce que la personne y produit (`catalogue.md`).

| # | Bloc | Question | Où l'écrire |
|---|---|---|---|
| 1 | Identité | Comment s'appelle ton agent ? Propose Smarty, le nom par défaut : il le garde ou en choisit un autre. | `AGENTS.md`, section Qui |
| 2 | Identité | Quel rôle lui donnes-tu (par exemple « chef de cabinet », « bras droit ») ? | `AGENTS.md`, section Qui |
| 3 | Identité | Qui es-tu, en une phrase : ton métier et tes activités ? | `AGENTS.md`, section Qui |
| 4 | Identité | Comment veux-tu qu'il te parle : langue, tutoiement ou vouvoiement (tutoiement par défaut), ton, longueur, et ce qu'il ne doit jamais écrire ? | `AGENTS.md`, section Qui ; les interdits en souvenirs `feedback_` dans `memory/` (pas dans `journal/regles.md`) |
| 5 | Domaines | Quels sont tes grands domaines d'activité (entre trois et sept), que couvre chacun, et qu'y produis-tu ? | `systeme/metadonnees.md`, section « Ce workspace » (les domaines et leurs types) ; un routeur par domaine dans `routers/` |
| 6 | Domaines | D'où viennent tes revenus, et quel domaine produit chacun ? | `domaines/operations/revenus.md` |
| 7 | Projets | As-tu des projets en cours, avec une fin ? Pour chacun : le domaine et la prochaine étape. | `projets/<slug>.md` (les projets actifs d'`AGENTS.md` suivent) |
| 8 | Outils | Quel agent lance tes routines : Claude Code, Codex ou Gemini CLI ? | `.env`, ligne `AGENT` |
| 9 | Outils | Quels outils utilises-tu chaque semaine (messagerie, agenda, vidéo, communauté…) ? | `systeme/connexions.md`, partie « À brancher » (le tableau ne prend qu'un outil branché et testé) |
| 10 | Routines | Où tournera le rangement de nuit (serveur, ordinateur toujours allumé, Hermes), à quelle heure, et quelles autres routines veux-tu ? | `systeme/routines.md`, une ligne par routine (sans skill encore : `—` en Skill et en Commande) |
| 11 | Mémoire | Que doit-il toujours savoir sur toi, ou ne jamais faire ? | `memory/`, souvenirs `user_` et `feedback_`, et leur ligne dans `memory/MEMORY.md` |
| 12 | Fichiers lourds | Gardes-tu des vidéos, des sons ou des photos RAW ? Si oui, dans quel dossier hors du dépôt (un dossier Google Drive synchronisé, par exemple) ? | `.env`, ligne `FICHIERS_LOURDS` |
| 13 | Sauvegarde | As-tu un dépôt privé (GitHub, par exemple) pour sauvegarder ton AIOS chaque nuit ? Si oui, son adresse. Si non, propose de le créer ensemble, maintenant ou plus tard (`references/github.md`). | le distant Git `prive` ; `systeme/routines.md`, ligne « Sauvegarde de nuit » |
