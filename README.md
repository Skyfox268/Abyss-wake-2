# Abyss Wake 2

Jeu de rôle au tour par tour en ligne de commande, développé en Python. Formez une équipe, affrontez des vagues de monstres, récupérez de l'équipement et tentez d'obtenir le meilleur score.

## Version a lancer

Le projet a évolué de MongoDB vers SQLite : l'implémentation SQL a été migrée dans `correction/`. L'ancienne structure basée sur MongoDB est conservée dans `jeu/`. Les instructions ci-dessous concernent la version SQLite.

- `correction/` : version SQL (SQLite) à lancer.
- `jeu/` : ancienne structure du projet basée sur MongoDB.
- `correction/correction2B.py` : ancienne version monolithique.

Ne lancez pas les scripts `db_init.py` des implémentations MongoDB pour préparer la version SQLite. Ils initialisent des collections MongoDB et peuvent supprimer des données existantes dans ces collections.

## Fonctionnalites

- Créer une partie avec un nom de joueur unique.
- Composer une équipe de personnages et combattre au tour par tour.
- Progresser à travers des vagues dont la difficulté augmente.
- Attaquer, passer son tour ou utiliser des objets.
- Récupérer des objets selon leur rareté et les équiper.
- Sauvegarder une partie et la reprendre depuis le menu de chargement.
- Consulter le classement disponible dans le jeu.

## Prerequis

- Python 3 installé.
- Windows PowerShell (les commandes ci-dessous sont ecrites pour Windows).
- Les dependances Python `rich`, `readchar` et `pymongo`.
- Aucun serveur MongoDB n'est requis pour lancer la version SQLite.

`pymongo` est actuellement importé par le point d'entrée SQLite, même si cette version n'ouvre pas de connexion MongoDB.

## Installation

Depuis la racine du dépôt, créez un environnement virtuel et installez les dépendances :

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install rich readchar pymongo
```

Si PowerShell bloque l'activation de l'environnement virtuel, vous pouvez installer les dépendances avec la commande Python directement :

```powershell
python -m pip install rich readchar pymongo
```

## Base de données

La version SQLite utilise le fichier `Jeu_BDD.db` à la racine du dépôt. Il contient les données du jeu ainsi que les joueurs, les sauvegardes et les scores. Conservez ce fichier si vous souhaitez garder la progression.

Le fichier `init.sql` contient le schéma et les données initiales. Le client `sqlite3.exe` fourni dans le dépôt permet de les initialiser ou de vérifier les tables depuis la racine :

```powershell
.\sqlite3.exe .\Jeu_BDD.db ".read .\init.sql"
.\sqlite3.exe .\Jeu_BDD.db ".tables"
```

Le script SQL crée les tables manquantes et ajoute les données initiales sans effacer les données déjà présentes.

Le schéma relationnel regroupe les tables de contenu du jeu (personnages, monstres, vagues, objets et effets) ainsi que les tables de joueurs, scores et sauvegardes. Sa documentation est disponible dans [shematisation_bdd/new_bdd_sqlite.md](./shematisation_bdd/new_bdd_sqlite.md).

## Lancer le jeu

Lancez la commande depuis la racine du dépôt afin que le jeu trouve `Jeu_BDD.db` :

```powershell
python .\correction\main.py
```

Le menu propose une nouvelle partie, le chargement d'une partie existante, le classement et la sortie.

## Commandes

| Touche | Action |
| --- | --- |
| `↑` / `↓` | Naviguer dans les menus |
| `Entrée` | Valider une option |
| `Échap` ou `Ctrl+C` | Annuler ou revenir en arrière dans les menus |
| Saisie clavier | Entrer le nom du joueur |

Pendant un combat, les options sont sélectionnées dans le menu : attaquer, utiliser un objet, passer son tour, ou sauvegarder et quitter.

## Sauvegardes et classement

- Un nouveau joueur doit choisir un nom qui n'est pas déjà utilisé.
- Une sauvegarde conserve notamment le score, la vague, l'équipe, les monstres et l'inventaire.
- Un joueur peut avoir plusieurs sauvegardes ; choisissez celle a reprendre dans le menu de chargement.
- Le fichier SQLite contient les donnees persistantes : faites-en une copie de sauvegarde avant toute manipulation manuelle.

**Limitation actuelle du classement :** le menu du classement lit les scores associés aux sauvegardes. Lorsqu'une équipe est vaincue, la sauvegarde de la partie est supprimée et le score final est enregistré dans la table `scores`, mais cette table n'est pas celle lue par le classement actuel.

## Organisation du depot

```text
Jeu_BDD/
├── README.md
├── Jeu_BDD.db                 # Base SQLite utilisée par la version à lancer
├── init.sql                   # Schéma et données initiales SQLite
├── sqlite3.exe                # Client SQLite fourni
├── correction/
│   ├── main.py                # Point d'entrée de la version SQLite
│   ├── game_classes.py        # Entités, combat, vagues et orchestration
│   ├── model.py               # Modèles et accès aux données SQLite
│   ├── affichage.py           # Navigation clavier et composants Rich
│   ├── vues.py                # Vues des menus et du jeu
│   ├── db_init.py             # Initialiseur MongoDB historique
│   └── correction2B.py        # Ancienne version monolithique
├── jeu/                       # Autre implementation MongoDB
└── shematisation_bdd/
    ├── new_bdd_sqlite.md      # Documentation du schéma relationnel
    ├── shematisation_bdd.excalidraw
    ├── shematisation_finale.excalidraw
    └── uml.md
```
