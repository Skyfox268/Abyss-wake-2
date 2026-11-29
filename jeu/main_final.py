from jeu.ui.affichage import Affichage
from jeu.ui.vue import (
    OPTIONS_ECRAN_TITRE,
    OPTIONS_GAME_OVER,
    VueEcranTitre,
    VueGameOver,
    VueQuitter,
)
from jeu.player import Player
from jeu.game import Game
from jeu.entities.character import Character
from jeu.db.db_init import CharacterList


def main():
    while True:
        choix = Affichage.display_vue(VueEcranTitre(), len(OPTIONS_ECRAN_TITRE))

        if choix == 0:
            player_name = Affichage.demander_input("Entrez le nom du joueur : ")
            player = Player(player_name, 0)
            personnages = [
                Character(
                    name=character["name"],
                    hp=character["hp"],
                    max_hp=character["hp"],
                    attack=character["attack"],
                    defense=character["defense"],
                    equipement=[],
                )
                for character in CharacterList
            ]

            player.choisir_equipe(personnages)
            game = Game(player)
            game.launch_game()

            if not player.is_team_alive():
                Affichage.display_vue(VueGameOver(), len(OPTIONS_GAME_OVER))
                break

        elif choix == 1:
            game = Game(None)
            game.load_game()

        elif choix == 2:
            game = Game(None)
            game.show_leaderboard()

        elif choix == 3:
            Affichage.display_vue(VueQuitter(), 1)
            break


if __name__ == "__main__":
    main()
