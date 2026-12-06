"""Couche d'accès aux données MongoDB (DTO + requêtes).

Les classes de ce fichier représentent les documents stockés en base.
Les classes de jeu (game_classes.py) sont construites à partir de ces DTO.
"""
from dataclasses import dataclass
from typing import Dict, List, Any, Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from game_classes import Enemy, Equipable, Consumable, Item


@dataclass
class CharacterDB:
    name: str
    hp: int
    defense: int
    attack: int

    def __dict__(self):
        return {
            "name": self.name,
            "hp": self.hp,
            "defense": self.defense,
            "attack": self.attack
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "CharacterDB":
        return cls(
            name=data["name"],
            hp=data["hp"],
            defense=data["defense"],
            attack=data["attack"]
        )

    @classmethod
    def find_by_name(cls, db, name: str) -> Optional["CharacterDB"]:
        row = db.execute(
            "SELECT name, hp, defense, attack FROM characters WHERE name = ?", (name,),
            ).fetchone()
        
        return cls.from_dict(dict(row)) if row else None


    @classmethod
    def find_all(cls, db) -> List["CharacterDB"]:
        row = db.execute(
            "SELECT name, hp, defense, attack FROM characters ORDER BY id"
        ).fetchall()
        return [cls.from_dict(dict(r)) for r in row]

@dataclass
class MonsterDB:
    name: str
    hp: int
    defense: int
    attack: int
    dropable: List["Item"]

    def __dict__(self):
        return {
            "name": self.name,
            "hp": self.hp,
            "defense": self.defense,
            "attack": self.attack,
            "dropable": [item.name for item in self.dropable]
        }

    @classmethod
    def from_dict(cls, data: Dict, dropable: List["Item"]) -> "MonsterDB":
        return cls(
            name=data["name"],
            hp=data["hp"],
            defense=data["defense"],
            attack=data["attack"],
            dropable=dropable,
        )

    @classmethod
    #remplace ce que faisait anciennement from_dict, car on a besoin de récupérer les items dropables depuis la base
    def _from_row(cls, db, row) -> "MonsterDB":
        drop_rows = db.execute(
            """
            SELECT Items.name
            FROM monstres_dropable
            JOIN Items ON Items.id = monstres_dropable.id_item
            WHERE monstres_dropable.id_monstre = ?
            """,
            (row["id"],)
        ).fetchall()

        drops = [Item.get_from_name(db, drop["name"]) for drop in drop_rows]
        return cls.from_dict(dict(row), drops)

    @classmethod
    def find_all(cls, db) -> List["MonsterDB"]:
        rows = db.execute(
            "SELECT id, name, hp, attack, defense FROM Monstres ORDER BY id"
        ).fetchall()
        return [cls._from_row(db, row) for row in rows]
    


    @classmethod
    def find_by_name(cls, db, name: str) -> Optional["MonsterDB"]:
        row = db.execute(
            "SELECT id, name, hp, defense, attack FROM Monstres WHERE name = ?", (name,),
        ).fetchone()
        return cls._from_row(db, row) if row else None


    def to_enemy(self, db, difficulty: "Difficulty") -> "Enemy":
        """Construit un ennemi de jeu avec les multiplicateurs du lap appliqués."""
        from game_classes import Enemy

        hp = int(self.hp * difficulty.health_multiplier)
        return Enemy(
            name=self.name,
            hp=hp,
            max_hp=hp,
            attack=int(self.attack * difficulty.attack_multiplier),
            defense=int(self.defense * difficulty.defense_multiplier),
            dropables=[item.to_game_item(db, difficulty.item_multiplier) for item in self.dropable]
        )

@dataclass
class ScoreDB:
    player_name: str
    score: int

    def __dict__(self):
        return {
            "player_name": self.player_name,
            "score": self.score
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ScoreDB":
        return cls(player_name=data["player_name"], score=data["score"])

    @classmethod
    def get_leaderboard(cls, db, limit: int = 5) -> List["ScoreDB"]:
        rows = db.execute(
            """
            SELECT player_name, score
            FROM (
                SELECT players.name AS player_name,
                       saves.score AS score
                FROM saves
                JOIN players ON players.id = saves.id_player

                UNION ALL

                SELECT players.name AS player_name,
                       scores."score " AS score
                FROM scores
                JOIN players ON players.id = scores.id_player
            ) AS runs
            ORDER BY score DESC
            LIMIT ?
            """,
            (limit,)
        ).fetchall()
        return [cls.from_dict(dict(row)) for row in rows]


    def save(self, db) -> None:
        with db:
            player = db.execute(
                "SELECT id FROM players WHERE name = ?", (self.player_name,),
            ).fetchone()
            if player is None:
                player_id = db.execute(
                    "INSERT INTO players (name) VALUES (?)", (self.player_name,),
                ).lastrowid
            else:
                player_id = player["id"]
            db.execute(
                "INSERT INTO scores (id_player, \"score \") VALUES (?, ?)",
                (player_id, self.score),
            )
        

@dataclass
class CharacterSaveDB:
    name: str
    hp: int
    equipement: List["Item"]

    def __dict__(self):
        return {
            "name": self.name,
            "hp": self.hp,
            "equipement": [item.name for item in self.equipement]
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any], equipement: List["Item"]) -> "CharacterSaveDB":
        return cls(
            name=data["name"],
            hp=data["hp"],
            equipement=equipement,
        )


@dataclass
class MonsterSaveDB:
    name: str
    hp: int

    def __dict__(self):
        return {
            "name": self.name,
            "hp": self.hp
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "MonsterSaveDB":
        return cls(name=data["name"], hp=data["hp"])


@dataclass
class SaveDB:
    player_name: str
    score: int
    equipe: List[CharacterSaveDB]
    monsters: List[MonsterSaveDB]
    inventaire: List["Item"]
    vague_actuelle: int = 1

    def __dict__(self):
        return {
            "player_name": self.player_name,
            "score": self.score,
            "vague_actuelle": self.vague_actuelle,
            "equipe": [char.__dict__() for char in self.equipe],
            "monsters": [mon.__dict__() for mon in self.monsters],
            "inventaire": [item.name for item in self.inventaire]
        }

    @classmethod
    def from_dict(cls, db, row) -> "SaveDB":
        save_id = row["id"]
        equipe = []
        for char in db.execute(
            """SELECT sc.id, c.name, sc.hp FROM save_characters sc
                JOIN characters c ON c.id = sc.id_character
                WHERE sc.id_save = ?""",
            (save_id,)
        ):
            items = db.execute(
                """SELECT i.name FROM save_character_equipements e
                    JOIN items i ON i.id = e.id_item
                    WHERE e.id_save_character = ?""",
                (char["id"],)
            ).fetchall()
            equipe.append(CharacterSaveDB(
                char["name"], char["hp"],
                [Item.get_from_name(db, item["name"]) for item in items]
            ))
        monsters = [
            MonsterSaveDB(mon["name"], mon["hp"])
            for mon in db.execute(
                """SELECT m.name, sm.hp FROM save_monsters sm
                    JOIN monstres m ON m.id = sm.id_monster
                    WHERE sm.id_save = ?""",
                (save_id,)
            )
        ]
        inventory_row = db.execute(
            """SELECT i.name, si.quantity FROM save_inventaire si
                JOIN items i ON i.id = si.id_item
                WHERE si.id_save = ?""",
            (save_id,)
        ).fetchall()
        inventaire = [
            Item.get_from_name(db, item["name"])
            for item in inventory_row for _ in range(item["quantity"])
        ]
        return cls(row["player_name"], row["score"], equipe, monsters, inventaire, row["vague_actuelle"])

    @classmethod
    def find_all(cls, db) -> List["SaveDB"]:
        rows = db.execute(
            "SELECT s.id, p.name AS player_name, s.score, s.vague_actuelle FROM saves s JOIN players p ON p.id = s.id_player ORDER BY p.name, s.id DESC",
        ).fetchall()
        return [cls.from_dict(db, row) for row in rows]

    @classmethod
    def find_by_player(cls, db, player_name: str) -> Optional["SaveDB"]:
        row = db.execute(
            "SELECT s.id, p.name AS player_name, s.score, s.vague_actuelle FROM saves s JOIN players p ON p.id = s.id_player WHERE p.name = ?",
            (player_name,)
        ).fetchone()
        return cls.from_dict(db, row) if row else None

    @classmethod
    def delete(cls, db, player_name: str) -> None:
        with db:
            player = db.execute(
                "SELECT id FROM players WHERE name = ?", (player_name,),
            ).fetchone()
            if player is None:
                return

            saves = db.execute(
                "SELECT id FROM saves WHERE id_player = ?", (player["id"],),
            ).fetchall()
            for save in saves:
                cls._clear_save_data(db, save["id"])

            db.execute(
                "DELETE FROM saves WHERE id_player = ?", (player["id"],),
            )

    def save(self, db) -> None:
        with db:
            player_id = self._get_or_create_player(db)
            save_id = self._create_save(db, player_id)
            self._clear_save_data(db, save_id)
            self._save_team(db, save_id)
            self._save_monsters(db, save_id)
            self._save_inventory(db, save_id)

    def _get_or_create_player(self, db) -> int:
        row = db.execute(
            "SELECT id FROM players WHERE name = ?", (self.player_name,),
        ).fetchone()

        if row:
            return row["id"]

        cursor = db.execute(
            "INSERT INTO players (name) VALUES (?)", (self.player_name,),
        )
        return cursor.lastrowid

    def _create_save(self, db, player_id: int) -> int:
        cursor = db.execute(
            "INSERT INTO saves (id_player, score, vague_actuelle) VALUES (?, ?, ?)",
            (player_id, self.score, self.vague_actuelle),
        )
        return cursor.lastrowid

    @staticmethod
    def _clear_save_data(db, save_id: int) -> None:
        db.execute(
            """
            DELETE FROM save_character_equipements WHERE id_save_character IN (
                SELECT id FROM save_characters WHERE id_save = ?)
            """,
            (save_id,)
        )
        db.execute("DELETE FROM save_characters WHERE id_save = ?", (save_id,))
        db.execute("DELETE FROM save_monsters WHERE id_save = ?", (save_id,))
        db.execute("DELETE FROM save_inventaire WHERE id_save = ?", (save_id,))

    def _save_team(self, db, save_id: int) -> None:
        for character in self.equipe:
            row = db.execute(
                "SELECT id FROM characters WHERE name = ?", (character.name,),
            ).fetchone()
            if row is None:
                raise ValueError(f"Personnage '{character.name}' n'existe pas dans la base")
            cursor = db.execute(
                """
                INSERT INTO save_characters (id_save, id_character, hp)
                VALUES (?, ?, ?)
                """,
                (save_id, row["id"], character.hp)
            )
            save_character_id = cursor.lastrowid
            for item in character.equipement:
                item_row = db.execute(
                    "SELECT id FROM Items WHERE name = ?", (item.name,),
                ).fetchone()
                if item_row is None:
                    raise ValueError(f"Item '{item.name}' n'existe pas dans la base")
                db.execute(
                    """
                    INSERT INTO save_character_equipements (id_save_character, id_item)
                    VALUES (?, ?)
                    """,
                    (save_character_id, item_row["id"])
                )


    def _save_monsters(self, db, save_id: int) -> None: 
        for monster in self.monsters:
            name = monster.name
            row  = db.execute(
                "SELECT id FROM Monstres WHERE name = ?", (name,),
            ).fetchone()
            if row is None:
                parts = name.split(" ", 1)
                if len(parts) == 2 and parts[1].isdigit():
                    row = db.execute(
                        "SELECT id FROM Monstres WHERE name = ?", (parts[0],),
                    ).fetchone()
            if row is None:
                raise ValueError(f"Monstre '{name}' n'existe pas dans la base")
            db.execute(
                """
                INSERT INTO save_monsters (id_save, id_monster, hp)
                VALUES (?, ?, ?)
                """,
                (save_id, row["id"], monster.hp)
            )

    def _save_inventory(self, db, save_id: int) -> None:
        quantities = {}
        for item in self.inventaire:
            quantities[item.name] = quantities.get(item.name, 0) + 1

        for name, quantity in quantities.items():
            row = db.execute(
                "SELECT id FROM Items WHERE name = ?", (name,),
            ).fetchone()
            if row is None:
                raise ValueError(f"Item '{name}' n'existe pas dans la base")
            db.execute(
                """
                INSERT INTO save_inventaire (id_save, id_item, quantity)
                VALUES (?, ?, ?)
                """,
                (save_id, row["id"], quantity)
            )

@dataclass
class Item:
    name: str
    item_type: str
    rarity: str
    effect: Dict[str, int]
    consumable: bool

    def __dict__(self):
        return {
            "name": self.name,
            "item_type": self.item_type,
            "rarity": self.rarity,
            "effect": self.effect,
            "consumable": self.consumable
        }

    @classmethod
    def from_row(cls, row) -> "Item":
        effect = {
            stat: row[f"effect_{stat}"]
            for stat in ["hp", "attack", "defense"]
            if row[f"effect_{stat}"] not in (None, 0)
        }

        return cls(
            name=row["name"],
            item_type=row["item_type"],
            rarity=row["rarity"],
            effect=effect,
            consumable=bool(row["consumable"])
        )

    @classmethod
    def get_drop_rate(cls, db, rarity: str) -> float:
        row = db.execute(
            "SELECT drop_rate FROM rarities WHERE name = ?", (rarity,)
        ).fetchone()
        if row is None:
            raise ValueError(f"Rareté '{rarity}' n'existe pas")
        return row["drop_rate"]

    @classmethod
    def get_from_name(cls, db, name: str) -> "Item":
        row = db.execute(
            """
            SELECT Items.name,
                   Items.item_type,
                   Items.consumable,
                   rarities.name AS rarity,
                   Effect.hp AS effect_hp,
                   Effect.attack AS effect_attack,
                   Effect.defense AS effect_defense
            FROM Items
            JOIN rarities ON rarities.id = Items.id_rarity
            LEFT JOIN Item_Effect ON Item_Effect.id_item = Items.id
            LEFT JOIN Effect ON Effect.id = Item_Effect.id_effect
            WHERE Items.name = ?
            """,
            (name,)
        ).fetchone()
        if row is None:
            raise ValueError(f"Item '{name}' n'existe pas")
        return cls.from_row(row)


    def to_game_item(self, db, item_multiplier: float = 1.0) -> "Equipable | Consumable":
        from game_classes import Consumable, Equipable

        item_class = Consumable if self.consumable else Equipable
        drop_rate = min(1.0, Item.get_drop_rate(
            db, self.rarity) * item_multiplier)
        return item_class(
            name=self.name,
            item_type=self.item_type,
            stats=dict(self.effect),
            drop_rate=drop_rate,
            rarity=self.rarity
        )


@dataclass
class VagueDB:
    start_number: int
    end_number: int
    monsters: List[MonsterDB]

    def __dict__(self):
        return {
            "start_number": self.start_number,
            "end_number": self.end_number,
            "monsters": [mon.__dict__() for mon in self.monsters]
        }

    @classmethod
    def find_wave_number(cls, db, vague_actuelle: int) -> int:
        """Ramène le numéro de vague dans [1, max_wave] (les vagues bouclent à chaque lap)."""
        max_wave = cls._get_max_wave(db)
        return (vague_actuelle - 1) % max_wave + 1

    @classmethod
    def get_lap(cls, db, vague_actuelle: int) -> int:
        return (vague_actuelle - 1) // cls._get_max_wave(db) + 1

    @classmethod
    def get_wave(cls, db, vague_bornee: int) -> Dict[str, Any]:
        row = db.execute(
            """
            SELECT id, start_number, end_number
            FROM vagues
            WHERE start_number <= ? AND end_number >= ?
            """,
            (vague_bornee, vague_bornee)
        ).fetchone()
        if row is None:
            raise ValueError(f"Aucune vague ne contient le numéro {vague_bornee}")
        return dict(row)

    @classmethod
    def get_enemies(cls, db, vague_bornee: int, lap: int) -> List["Enemy"]:
        wave = cls.get_wave(db, vague_bornee)
        rows = db.execute(
            """
            SELECT Monstres.id,
                    Monstres.name,
                    Monstres.hp,
                    Monstres.attack,
                    Monstres.defense
            FROM Monstres_Vagues
            JOIN Monstres
                ON Monstres.id = Monstres_Vagues.id_monstre
            WHERE Monstres_Vagues.id_vague = ?
            ORDER BY Monstres.id
            """,
            (wave["id"],)
        ).fetchall()
        if not rows:
            raise ValueError(f"Aucun monstre défini pour la vague {vague_bornee}")
        difficulty = Difficulty.get_difficulty(db, lap)
        monsters = [MonsterDB._from_row(db, row) for row in rows]
        return [monster.to_enemy(db, difficulty) for monster in monsters]

    @classmethod
    def _get_max_wave(cls, db) -> int:
        row = db.execute(
            "SELECT MAX(end_number) AS max_wave FROM Vagues"
        ).fetchone()
        if row["max_wave"] is None:
            raise ValueError("Aucune vague définie dans la base")
        return row["max_wave"]


@dataclass
class Difficulty:
    lap: int
    health_multiplier: float
    attack_multiplier: float
    defense_multiplier: float
    item_multiplier: float

    def __dict__(self):
        return {
            "lap": self.lap,
            "health_multiplier": self.health_multiplier,
            "attack_multiplier": self.attack_multiplier,
            "defense_multiplier": self.defense_multiplier,
            "item_multiplier": self.item_multiplier
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Difficulty":
        return cls(
            lap=data["lap"],
            health_multiplier=data["health_multiplier"],
            attack_multiplier=data["attack_multiplier"],
            defense_multiplier=data["defense_multiplier"],
            item_multiplier=data["item_multiplier"]
        )

    @classmethod
    def get_difficulty(cls, db, lap: int) -> "Difficulty":
        row = db.execute(
            "SELECT * FROM Difficulty WHERE lap = ?", (lap,),
        ).fetchone()
        if row is None:
            raise ValueError(f"Difficulté pour le lap {lap} n'existe pas")
        return cls.from_dict(dict(row))


@dataclass
class Rarity:
    name: str
    drop_rate: float

    def __dict__(self):
        return {
            "name": self.name,
            "drop_rate": self.drop_rate
        }
