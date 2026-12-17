# Connecter l'ordinateur à GitHub

Pour la sauvegarde de nuit (Q13). Guide la personne une étape à la fois, et attends qu'elle dise « c'est fait » avant la suivante. Elle se connecte elle-même : ne lui demande jamais de mot de passe, de code ou de jeton dans le chat.

1. **Un compte GitHub.** S'il n'en a pas : https://github.com/signup. C'est gratuit.
2. **Un dépôt privé, vide.** Sur https://github.com/new : un nom (par exemple `mon-aios`), « Private », et rien d'autre de coché (ni README, ni .gitignore, ni licence). Il copie l'adresse qui s'affiche, celle qui finit par `.git` (en `https://`).
3. **L'outil GitHub sur l'ordinateur.** Vérifie avec `gh --version`. S'il manque :
   - Mac : le paquet d'installation (« Download for macOS ») sur https://cli.github.com, ou `brew install gh` si Homebrew est déjà là ;
   - Windows : `winget install --id GitHub.cli`, puis rouvrir le terminal ;
   - Linux ou serveur : https://github.com/cli/cli#installation.
4. **La connexion.** Il lance lui-même `gh auth login` dans son terminal et répond : GitHub.com, HTTPS, « Login with a web browser ». Le navigateur s'ouvre, il colle le code affiché, il valide. Sur un serveur sans navigateur, il ouvre l'adresse donnée depuis son ordinateur.
5. **Git passe par cette connexion.** Lance `gh auth setup-git`, puis `gh auth status` : il doit dire « Logged in ».
6. **Le dépôt devient le distant `prive`** : `git remote add prive <adresse>`, puis `git ls-remote prive`. Sans erreur, c'est branché ; un dépôt vide ne liste rien, c'est normal.

La première sauvegarde de nuit crée la branche `main` sur le dépôt vide. Pour vérifier tout de suite, sans attendre la nuit : `bash systeme/scripts/synchro.sh envoyer "Première sauvegarde"`, puis rafraîchir la page du dépôt sur GitHub.

Si ça bloque :
- « Repository not found » : l'adresse est fausse, ou le compte connecté n'est pas celui du dépôt (`gh auth status` dit lequel).
- « Authentication failed » ou une demande de mot de passe : refaire les étapes 4 et 5.
