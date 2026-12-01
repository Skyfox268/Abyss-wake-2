# Jeu RPG — Tour par tour

Jeu de rôle en ligne de commande développé en Python. Le code du jeu utilise actuellement MongoDB. Le schéma SQLite décrit dans [`init.sql`](./init.sql) est une base relationnelle distincte et n'est pas encore utilisé par le jeu.

## Prérequis

- Python 3.11+
- MongoDB démarré localement pour lancer le jeu
- `sqlite3.exe` fourni à la racine pour initialiser la base SQLite

Installer les dépendances Python :

```powershell
python -m pip install rich readchar pymongo
```

## Base de données SQLite

Depuis la racine du projet, créer ou initialiser `Jeu_BDD.db` avec son schéma et ses données de départ :

```powershell
.\sqlite3.exe .\Jeu_BDD.db ".read .\init.sql"
```

Le script peut être relancé sans dupliquer les données initiales. Pour afficher les tables :

```powershell
.\sqlite3.exe .\Jeu_BDD.db ".tables"
```

### Structure relationnelle

- **Contenu du jeu** : `characters`, `Monstres`, `Vagues`, `Monstres_Vagues`, `Items`, `rarities`, `Effect`, `Item_Effect`, `monstres_dropable`, `Difficulty`.
- **Joueurs et progression** : `players`, `scores`, `saves`, `save_characters`, `save_character_equipements`, `save_monsters`, `save_inventaire`.

Les tables de liaison associent les monstres aux vagues, les objets à leurs effets et aux monstres qui peuvent les faire tomber. Les sauvegardes relient un joueur à son équipe, aux monstres rencontrés et à son inventaire. Le diagramme est disponible dans [`new_bdd_sqlite.md`](./new_bdd_sqlite.md).

## Lancer le jeu

Le jeu utilise actuellement MongoDB, indépendamment de la base SQLite ci-dessus :

```powershell
# Initialiser les données MongoDB (première utilisation)
python -m jeu.db.db_init

# Lancer le jeu
python -m jeu.main_final
```

## Contrôles

| Touche | Action |
|--------|--------|
| `↑` / `↓` | Naviguer |
| `Entrée` | Valider |
| `Échap` | Annuler |

## Structure du projet

```text
Jeu_BDD/
├── init.sql                # Schéma et données initiales SQLite
├── new_bdd_sqlite.md       # Diagramme du modèle relationnel
├── sqlite3.exe             # Client SQLite
├── jeu/
│   ├── main_final.py       # Point d'entrée du jeu
│   ├── game.py             # Logique globale (sauvegarde, chargement, scores)
│   ├── player.py           # Joueur (équipe, inventaire)
│   ├── vague.py            # Vagues et tours de combat
│   ├── models.py           # Modèles de données
│   ├── entities/           # Personnages et ennemis
│   ├── items/              # Objets, consommables et équipements
│   ├── ui/                 # Affichage et vues
│   └── db/
│       └── db_init.py      # Initialisation MongoDB
└── README.md
```

## Fonctionnalités

- Choisir une équipe de 3 personnages
- Combattre des vagues d'ennemis au tour par tour
- Récupérer des objets et équiper les personnages
- Sauvegarder et charger une partie
- Consulter le classement des scores
