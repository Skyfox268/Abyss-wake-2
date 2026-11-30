from typing import List
from jeu.items.item import Item
from jeu.entities.character import Character
from jeu.entities.entity import Entity
from jeu.ui.affichage import Affichage
from jeu.ui.vue import VueSelectionEquipe


class Player:
    def __init__(self, name: str, score: int, team: List["Character"] = None, inventory: List["Item"] = None):
        self.name = name
        self.score = score
        self.team = team if team is not None else []
        self.inventory = inventory if inventory is not None else []

    def __str__(self):
        return f"Player: {self.name}, Score: {self.score}, Team: {[character.name for character in self.team]}, Inventory: {[item.name for item in self.inventory]}"

    def create_team(self, characters: List["Character"]) -> None:
        self.team = characters

    def pick_character(self, character: "Character") -> None:
        if len(self.team) < 3:
            self.team.append(character)
        else:
            raise ValueError("Team is full. Cannot pick more characters.")

    def is_team_alive(self) -> bool:
        return any(character.is_alive() for character in self.team)

    def check_inventory(self) -> List[str]:
        return [item.name for item in self.inventory]

    def use_item(self, item: Item, target: Entity) -> None:
        if item in self.inventory:
            removed_item = item.use(target)
            self.inventory.remove(item)
            if removed_item is not None:
                self.inventory.append(removed_item)
        else:
            raise ValueError(f"{item.name} n'est pas présent dans l'inventaire du joueur {self.name}.")

    def choisir_equipe(self, personnages: List["Character"]) -> None:
        while len(self.team) < 3 and personnages:
            choix = Affichage.display_vue(
                VueSelectionEquipe(self.team, personnages),
                max_index=len(personnages),
            )
            if choix is not None:
                self.pick_character(personnages.pop(choix))
