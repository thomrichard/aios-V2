# Plugin pont · questions d'installation

Posées par la skill `installation` (ou par `grill-me`, pour préparer un profil) quand l'utilisateur veut ce plugin, une à la fois, avec une réponse proposée à confirmer ou corriger.

| # | Bloc | Question | Où l'écrire |
|---|---|---|---|
| pont-1 | Interface | Le pont devient-il ton accueil (l'adresse de l'interface ouvre le pont), ou le gardes-tu à part, sur `/plugins/pont/` ? Et s'il est l'accueil, arrive-t-on sur ses murs, ou sur la Galaxie dans le pont ? Proposé : il devient l'accueil, sur ses murs. | `interface/os-config.json`, `"accueil": "pont"` (sur la Galaxie : `"pont#accueil"`) (ou rien, s'il reste à part) |
