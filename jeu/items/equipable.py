from typing import Dict, List
from jeu.items.item import Item

class Equipable(Item):
    def __init__(self, name: str, drop_rate: int, rarity: str, item_type: str, stats: Dict[str, int]):
        super().__init__(name, drop_rate, rarity, item_type, stats)

        self.item_type = item_type

    def is_equipable(self, item_type: str) -> bool:
        if item_type not in ["consumable"]:
            return True
        return False

    def use(self, entity) -> None:
        return entity.equip_item(self)








