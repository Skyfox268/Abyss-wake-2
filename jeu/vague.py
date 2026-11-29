from typing import List
from jeu.entities.character import Character
from jeu.entities.enemy import Enemy
from jeu.player import Player
from jeu.ui.affichage import Affichage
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

        def pick_enemies(self, enemy: "Enemy") -> None:
            self.ennemis.append(enemy)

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
            return message

        def action_utiliser_objet(self, player: Player, character: Character) -> List[str]:
            if not player.inventaire:
                Affichage.display_vue(VueInventaire([], player.team), max_index=1)
                return ["L'inventaire est vide."]

            item_choisie = Affichage.display_vue(
                VueInventaire(player.inventaire, player.team),
                max_index=len(player.inventaire),
            )
            if item_choisie is None:
                return ["Aucun objet choisi."]

            objet = player.inventaire[item_choisie]
            cible_choisie = Affichage.display_vue(
                VueSelectionCibleObjet(objet, player.team),
                max_index=len(player.team),
            )
            if cible_choisie is None:
                return ["Aucune cible choisie."]

            target_character = player.team[cible_choisie]
            player.use_item(objet, target_character)
            return [f"{character.name} utilise {objet.name} sur {target_character.name}."]

        def tour_equipe(self, player: Player) -> List[str]:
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
                else:
                    events.append(f"{character.name} passe son tour.")
            return events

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
                events = self.tour_equipe(player) + self.tour_ennemis(player)
                if events:
                    Affichage.display_vue(
                        VueInfoTour(player.team, "\n".join(events), self.ennemis),
                        max_index=1,
                    )

        def get_difficulty(self, difficulty: int) -> None:
            for difficulty in DifficultyDB:
                if difficulty["lab"] == vague_actuel//10:
                    return difficulty


