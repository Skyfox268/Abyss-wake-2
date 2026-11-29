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
        save_data = SaveDB(
            player_name=self.player.name,
            score=self.player.score,
            equipe=[
                CharacterSaveDB(
                    name=character.name,
                    hp=character.hp,
                    equipement=character.equipement,
                )
            for character in self.player.team],
            monsters=[
                MonsterSaveDB(
                    name=enemy.name,
                    hp=enemy.hp
                )
                for enemy in self.vague.ennemis
            ],
            inventaire=self.player.inventory,
        )

        return save_data

    def load_game(self, player_name: str= ""):
        saves = []
        Affichage.display_vue(VueChargerSauvegarde(saves), max_index= len(saves) or 1)


    def launch_game(self):
        while self.player.is_team_alive():
            self.vague.pick_enemies()
            self.vague.play_vague(self.player)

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



