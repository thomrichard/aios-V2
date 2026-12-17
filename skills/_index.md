# skills · index

<!-- Généré par systeme/scripts/index.py : ne pas modifier à la main. -->

Chaque skill vit dans `skills/<nom>/SKILL.md` : le dossier porte son nom.

| Skill | Ce qu'elle fait | Fichier |
|---|---|---|
| align | Avant une tâche floue ou coûteuse, pose d'un coup quelques questions numérotées à choix (a, b, c) pour viser juste du premier coup ; 3 par défaut, 5 au plus. | [align/SKILL.md](align/SKILL.md) |
| bilan | Clôt une session et écrit son bilan à valider : fait l'inventaire (décisions, livrables, ce qui n'existe que dans le chat, sujets ouverts), écrit tout à sa place (journal, fiches, projets, mémoire), fait de chaque sujet ouvert une tâche à reprendre, vérifie que rien ne traîne (Git, process lancés), puis écrit le bilan dans la partie « Historique » de la fiche du projet, où seuls les 3 derniers restent. | [bilan/SKILL.md](bilan/SKILL.md) |
| burst | Produit d'un coup N variantes vraiment différentes d'un livrable (texte, titre, visuel, page), 3 par défaut, chacune sur un axe annoncé (angle, ton, structure, longueur, style), pour choisir la plus proche de la cible et repartir d'elle. | [burst/SKILL.md](burst/SKILL.md) |
| calibrate | En fin de session, relit la discussion, repère les corrections, les préférences et ce qui a manqué, puis propose au plus 7 changements précis (skills, règles d'AGENTS.md, mémoire, réglages) ; l'utilisateur choisit lesquels appliquer. | [calibrate/SKILL.md](calibrate/SKILL.md) |
| classer | Range un élément en lui donnant les bonnes métadonnées (type, domaine, statut, résumé, projet) ; sa place s'en déduit, et systeme/scripts/ranger.py l'y déplace. | [classer/SKILL.md](classer/SKILL.md) |
| devil | Joue l'avocat du diable sur un choix, un plan ou un livrable avant de s'engager : N objections sérieuses (3 par défaut), de la plus grave à la moins grave, chacune avec ce qui la lèverait, puis un verdict. | [devil/SKILL.md](devil/SKILL.md) |
| fermer | Clôt une session sans bilan : fait l'inventaire, écrit tout à sa place, fait de chaque sujet ouvert une tâche à reprendre et vérifie que rien ne traîne, comme bilan, mais n'écrit aucun bilan : rien ne s'ajoute à l'historique du projet. | [fermer/SKILL.md](fermer/SKILL.md) |
| fiche | Écrit une fiche à partir de ce que l'utilisateur donne (texte brut, dictée, note, lien), ou pour décrire un fichier qui ne peut pas porter d'en-tête (PDF, vidéo, son), puis la passe à classer pour la ranger. | [fiche/SKILL.md](fiche/SKILL.md) |
| grill-me | Interviewe l'utilisateur en profondeur sur un plan, un design ou une idée, ou lui pose une liste de questions imposées (installation), en enregistrant chaque réponse dans une fiche de capture. | [grill-me/SKILL.md](grill-me/SKILL.md) |
| humanizer | Repère dans un texte les tics d'écriture qui sentent l'IA (formules creuses, structures répétées, ponctuation et mise en forme de machine) et le réécrit pour qu'il sonne comme son auteur, ou se contente de les nommer. | [humanizer/SKILL.md](humanizer/SKILL.md) |
| idees | Gère les idées « un jour, peut-être », ces envies à creuser un jour, sans engagement. | [idees/SKILL.md](idees/SKILL.md) |
| installation | Installe et personnalise l'AIOS. | [installation/SKILL.md](installation/SKILL.md) |
| migration | Reprend un ancien AIOS dans celui-ci, installé à côté. | [migration/SKILL.md](migration/SKILL.md) |
| note | Met de côté un retour sur une skill, sans couper le travail en cours, dans skills/<nom>/feedback.md ; les retours s'appliquent quand l'utilisateur le demande, ou à la prochaine calibrate. | [note/SKILL.md](note/SKILL.md) |
| personalise | Vérifie qu'une ressource externe (skill, outil, article, repo, prompt, process) est saine et colle au workspace avant de l'installer, puis propose comment l'adapter : où elle vit, quoi renommer, quoi retirer, quoi ajouter, prérequis, validations à demander. | [personalise/SKILL.md](personalise/SKILL.md) |
| rangement | Le rangement de nuit (2 h du matin) : archive les vieux points du jour du bureau, vide l'inbox avec fiche et classer, met de côté ce qui demande une réponse dans systeme/bureau/questions.md, puis écrit le point du jour. | [rangement/SKILL.md](rangement/SKILL.md) |
| reprendre | Remet une session à niveau sur un projet ou un sujet déjà commencé : retrouve sa fiche, ses décisions, son dernier point de reprise et ses tâches ouvertes, puis donne en quelques lignes où on en est et la prochaine action. | [reprendre/SKILL.md](reprendre/SKILL.md) |
| search-connectors | Cherche comment brancher une application à l'AIOS, dans l'ordre de systeme/connexions.md (outil officiel, CLI, API, MCP de la communauté), compare les options, recommande la plus légère qui couvre le besoin, puis propose de l'installer et de l'inscrire après une vraie lecture. | [search-connectors/SKILL.md](search-connectors/SKILL.md) |
| surprise-me | Pour une création visuelle (page HTML, slide, composant, visuel) qui sort « propre mais banale » : change complètement d'approche, impose au moins trois techniques avancées, puis fait une boucle capture, critique, amélioration avant de montrer le résultat. | [surprise-me/SKILL.md](surprise-me/SKILL.md) |
