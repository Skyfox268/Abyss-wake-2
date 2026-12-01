from typing import Dict, List
from jeu.player import Player
from jeu.db.db_init import *
from pymongo import MongoClient
from jeu.vague import Vague
from jeu.ui.affichage import Affichage
from jeu.ui.vue import VueLeaderboard, VueChargerSauvegarde
from jeu.entities.enemy import Enemy

class Game:
    def __init__(self, player: Player):
        self.player = player
        self.mongo_client = MongoClient()
        self.vague = Vague(
            1,
            [
                Enemy(
                    name=enemy.name,
                    hp=enemy.hp,
                    max_hp=enemy.hp,
                    attack=enemy.attack,
                    defense=enemy.defense,
                    dropable=[],
                )
                for enemy in EnemyList[:2]
            ],
        )

    def save_game(self):
        stats_game = {
            "player_name": self.player.name,
            "score": self.player.score,
            "current_vague": self.vague.vague_actuel,
            "equipe": [
                {
                    "name": member.name,
                    "hp": member.hp,
                    "max_hp": member.max_hp,
                    "attack": member.attack_stat,
                    "defense": member.defense,
                    "equipement": [item.name for item in member.equipement],
                }
                for member in self.player.team
            ],
            "monsters": [
                {"name": enemy.name, "hp": enemy.hp}
                for enemy in self.vague.ennemis
                if enemy.is_alive()
            ],
            "inventaire": [item.name for item in self.player.inventory],
        }

        self.mongo_client["game_db"]["saves"].replace_one(
            
            {"player_name": self.player.name},
            stats_game,
            upsert=True,
        )

    def load_game(self):
        save_data = SaveDB.find_all(self.mongo_client)

        choix = Affichage.display_vue(
            VueChargerSauvegarde(save_data), len(save_data))
        self.player = save_data[choix]
        self.vague = save_data[choix].vague


    def launch_game(self):
        while self.player.is_team_alive():
            self.vague.pick_enemies()
            doit_continuer = self.vague.play_vague(self.player)

            if not doit_continuer:
                self.save_game()
                return

            if self.player.is_team_alive():
                self.player.score += 10
                self.vague.vague_actuel += 1

    def show_leaderboard(self):
        try:
            docs = self.mongo_client["game_db"]["scores"].find().sort("score", -1).limit(3)
            scores = [(ScoreDB(player_name=doc["player_name"], score=doc["score"])) for doc in docs]
        except Exception:
            scores = []
        Affichage.display_vue(VueLeaderboard(scores), max_index=1)

    def exit_game(self):
        self.save_game(SaveDB)
        print("La partie a été sauvegardée avec succès.")
        exit()



