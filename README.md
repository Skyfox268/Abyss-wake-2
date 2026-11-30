# Jeu RPG — Tour par Tour

Jeu de rôle en ligne de commande développé en Python avec MongoDB.

## Prérequis

- Python 3.11+
- MongoDB démarré localement

```bash
pip install rich readchar pymongo
```

## Lancement

```bash
# 1. Initialiser la base de données (première fois uniquement)
python -m jeu.db.db_init

# 2. Lancer le jeu
python -m jeu.main_final
```

## Contrôles

| Touche | Action |
|--------|--------|
| `↑` / `↓` | Naviguer |
| `Entrée` | Valider |
| `Échap` | Annuler |

## Structure

```
Jeu_BDD/
├── jeu/
│   ├── main_final.py       # Point d'entrée
│   ├── game.py             # Logique globale (save, load, leaderboard)
│   ├── player.py           # Joueur (équipe, inventaire)
│   ├── vague.py            # Vagues et tours de combat
│   ├── models.py           # Modèles de données (SaveDB, ScoreDB…)
│   ├── entities/
│   │   ├── entity.py       # Classe de base (HP, attaque, défense)
│   │   ├── character.py    # Personnage jouable
│   │   └── enemy.py        # Ennemi (drop de loot)
│   ├── items/
│   │   ├── item.py         # Classe de base Item
│   │   ├── consumable.py   # Potion, élixir…
│   │   └── equipable.py    # Arme, armure, accessoire
│   ├── ui/
│   │   ├── affichage.py    # Moteur d'affichage (Rich + clavier)
│   │   └── vue.py          # Toutes les vues (menus, combat…)
│   └── db/
│       └── db_init.py      # Initialisation MongoDB
└── README.md
```

## Fonctionnalités

- Choisir une équipe de 3 personnages
- Combat au tour par tour contre des vagues d'ennemis
- Inventaire et équipement récupérés sur les ennemis
- Sauvegarde et chargement de partie
- Leaderboard des scores
