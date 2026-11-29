from typing import Dict, List

class Entity:
    def __init__(self, name: str, hp: int, max_hp: int, defense: int, attack: int):
        self.name = name
        self.hp = hp
        self.max_hp = max_hp
        self.defense = defense
        self.attack_stat = attack

    def __str__(self):
        return f"{self.name} (HP: {self.hp}/{self.max_hp}, Defense: {self.defense}, Attack: {self.attack_stat})"

    def is_alive(self) -> bool:
        return self.hp > 0

    def take_damage(self, damage: int) -> int:
        actual_damage = max(damage - self.defense, 1)
        actual_damage = min(actual_damage, self.hp)  
        self.hp -= actual_damage
        return actual_damage

    def heal(self, amount: int) -> int:
        actual_heal = min(amount, self.max_hp - self.hp)
        self.hp += actual_heal
        return actual_heal
    
    def attack(self, target: 'Entity') -> int:
        damage_dealt = target.take_damage(self.attack_stat)
        return damage_dealt

    def play_turn(self, target: 'Entity') -> Dict[str, int]:
        damage_dealt = self.attack(target)
        return {
            "attacker": self.name,
            "target": target.name,
            "damage_dealt": damage_dealt
        }

    def team_is_alive(self, team: List['Entity']) -> bool:
        return any(member.is_alive() for member in team)
    



