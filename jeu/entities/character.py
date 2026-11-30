from typing import Dict, List
from jeu.entities.entity import Entity
from jeu.items.item import Item

class Character(Entity):
    def __init__(self, name: str, hp: int, max_hp: int, defense: int, attack: int, equipement: List["Item"]= None):
        super().__init__(name, hp, max_hp, defense, attack)
        self.equipement = equipement if equipement is not None else []
    
    def equip_item(self, item: "Item"):
        removed_item = None
        if not self.is_slot_avaible(item.item_type):
            equipped_item = self.get_equipement(item.item_type)
            if equipped_item is None:
                raise ValueError(f"Aucun objet équipé dans le slot {item.item_type}.")
            self.unequip_item(equipped_item)
            removed_item = equipped_item
        self.equipement.append(item)
        return removed_item

    def unequip_item(self, item: "Item"):
        if item in self.equipement:
            self.equipement.remove(item)

    def is_slot_avaible(self, slot_name: str) -> bool:
        for slot in self.equipement:
            if slot.item_type == slot_name:
                return False
        return True

    def get_equipement(self, slot_name: str) -> List["Item"]:
        for item in self.equipement:
            if item.item_type == slot_name:
                return item
        return None

    def project_damage(self, target: 'Entity') -> int:
        projected_damage = max(self.attack_stat - target.defense, 1)
        return projected_damage

    def play_turn(self, target: 'Entity') -> Dict[str, int]:
        damage_dealt = self.attack(target)
        return {
            "attacker": self.name,
            "target": target.name,
            "damage_dealt": damage_dealt
        }

    def is_alive(self) -> bool:
        return self.hp > 0



