from typing import List
from jeu.entities.character import Character
from jeu.entities.enemy import Enemy
from jeu.player import Player
from jeu.ui.affichage import Affichage
from jeu.db.db_init import VagueList, DifficultyList, ItemListDict, RarityList
from jeu.items.consumable import Consumable
from jeu.items.equipable import Equipable
from jeu.ui.vue import (
    OPTIONS_TOUR,
    VueTourJoueur,
    VueChoixCible,
    VueInventaire,
    VueSelectionCibleObjet,
    VueInfoTour,
)


class Vague:
    def __init__(self, vague_actuel: int, ennemis: List["Enemy"]):
        self.vague_actuel = vague_actuel
        self.ennemis = ennemis


    def creer_objets(self, drop_names: List[str]):
        taux = {rarity["name"]: rarity["drop_rate"] for rarity in RarityList}
        items_by_name = {item["name"]: item for item in ItemListDict}
        dropable_items = []
        for name in drop_names:
            item_data = items_by_name.get(name)
            if not item_data:
                continue
            cls = Consumable if item_data["consumable"] else Equipable
            dropable_items.append(
                cls(
                    name=item_data["name"],
                    rarity=item_data["rarity"],
                    item_type=item_data["item_type"],
                    drop_rate=taux.get(item_data["rarity"], 0),
                    stats = item_data["effect"],
                ))
            return dropable_items

    def pick_enemies(self) -> None:
        diff = self.get_difficulty()
        palier = ((self.vague_actuel - 1) % 30) +1

        enemy_palier = VagueList[-1]["monsters"]
        for vague in VagueList:
            if vague["start_number"] <= palier <= vague["end_number"]:
                enemy_palier = vague["monsters"]
                break

        self.ennemis = [
            Enemy(
                name=enemy_data["name"],
                hp = int(enemy_data["hp"] * diff["health_multiplier"]),
                max_hp = int(enemy_data["hp"] * diff["health_multiplier"]),
                attack = int(enemy_data["attack"] * diff["attack_multiplier"]),
                defense = int(enemy_data["defense"] * diff["defense_multiplier"]),
                dropable= self.creer_objets(enemy_data["dropable"]),
            )
            for enemy_data in enemy_palier
        ]

    def action_attaquer(self, player: Player, character: Character) -> List[str]:
        cible_choisie = Affichage.display_vue(
            VueChoixCible(player.team, character, self.ennemis),
            max_index=len(self.ennemis),
        )
        if cible_choisie is None:
            return ["Aucune cible choisie."]

        target_enemy = self.ennemis[cible_choisie]
        damage_dealt = character.attack(target_enemy)
        message = [f"{character.name} attaque {target_enemy.name} et inflige {damage_dealt} points de dégâts."]

        if not target_enemy.is_alive():
            message.append(f"{target_enemy.name} est mort.")
            self.ennemis.remove(target_enemy)
            loot = target_enemy.drop_loot()
            if loot:
                player.inventory.extend(loot)
                message.append(f"{target_enemy.name} a laissé tomber : {', '.join(item.name for item in loot)}.")
            else:
                message.append(f"{target_enemy.name} n'a rien laissé tomber.")
        return message

    def action_utiliser_objet(self, player: Player, character: Character) -> List[str]:
        if not player.inventory:
            Affichage.display_vue(VueInventaire([], player.team), max_index=1)
            return ["L'inventaire est vide."]

        item_choisie = Affichage.display_vue(
            VueInventaire(player.inventory, player.team),
            max_index=len(player.inventory),
        )
        if item_choisie is None:
            return ["Aucun objet choisi."]

        objet = player.inventory[item_choisie]
        cible_choisie = Affichage.display_vue(
            VueSelectionCibleObjet(objet, player.team),
            max_index=len(player.team),
        )
        if cible_choisie is None:
            return ["Aucune cible choisie."]

        target_character = player.team[cible_choisie]
        player.use_item(objet, target_character)
        return [f"{character.name} utilise {objet.name} sur {target_character.name}."]

    def tour_equipe(self, player: Player) -> tuple[List[str], bool]:
        events = []
        for character in player.team:
            if not character.is_alive() or not self.ennemis:
                continue

            action_choisie = Affichage.display_vue(
                VueTourJoueur(player.team, character, self.ennemis),
                max_index=len(OPTIONS_TOUR),
            )
            if action_choisie == 0:
                events.extend(self.action_attaquer(player, character))
            elif action_choisie == 1:
                events.extend(self.action_utiliser_objet(player, character))
            elif action_choisie == 2:
                events.append(f"{character.name} passe son tour.")
            elif action_choisie == 3 or action_choisie is None:
                return events, False
        return events, True

    def tour_ennemis(self, player: Player) -> List[str]:
        events = []
        for enemy in self.ennemis:
            if not enemy.is_alive():
                continue

            target_character = next((character for character in player.team if character.is_alive()), None)
            if target_character:
                damage_dealt = enemy.attack(target_character)
                events.append(f"{enemy.name} attaque {target_character.name} et inflige {damage_dealt} points de dégâts.")
                if not target_character.is_alive():
                    events.append(f"{target_character.name} est mort.")
        return events

    def play_vague(self, player: Player):
        while self.ennemis and player.is_team_alive():
            events_equipe, doit_continuer = self.tour_equipe(player)
            if not doit_continuer:
                return False
    
            events = events_equipe + self.tour_ennemis(player)
            if events:
                Affichage.display_vue(
                    VueInfoTour(player.team, "\n".join(events), self.ennemis),
                    max_index=1,
                )
        return True

    def get_difficulty(self) -> dict:
        lap = min((self.vague_actuel -1) // 10 + 1, len(DifficultyList))
        for difficulty in DifficultyList:
            if difficulty["lap"] == lap:
                return difficulty
        return DifficultyList[-1]


