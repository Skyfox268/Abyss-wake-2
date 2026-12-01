```Mermaid

erDiagram
	rarities ||--o{ Items : references
	monstres_dropable }o--|| Monstres : references
	monstres_dropable }o--|| Items : references
	Monstres_Vagues }o--|| Monstres : references
	Monstres_Vagues }o--|| Vagues : references
	Item_Effect }o--|| Items : references
	Item_Effect }o--|| Effect : references
	scores }o--|| players : references
	saves }o--|| players : references
	save_characters }o--|| saves : references
	save_characters }o--|| characters : references
	save_character_equipements }o--|| save_characters : references
	save_character_equipements }o--|| Items : references
	save_monsters }o--|| saves : references
	save_monsters }o--|| Monstres : references
	save_inventaire }o--|| saves : references
	save_inventaire }o--|| Items : references

	Monstres {
		INTEGER id
		TEXT(65535) name
		INTEGER hp
		INTEGER defense
		INTEGER attack
	}

	Vagues {
		INTEGER id
		INTEGER start_number
		INTEGER end_number
	}

	Monstres_Vagues {
		INTEGER id
		INTEGER id_monstre
		INTEGER id_vague
	}

	characters {
		INTEGER id
		TEXT(65535) name
		INTEGER hp
		INTEGER defense
		INTEGER attack
	}

	Items {
		INTEGER id
		TEXT(65535) name
		TEXT(65535) item_type
		INTEGER id_rarity
		BOOLEAN consumable
	}

	Item_Effect {
		INTEGER id
		INTEGER id_item
		INTEGER id_effect
	}

	Effect {
		INTEGER id
		INTEGER hp
		INTEGER defense
		INTEGER attack
	}

	Difficulty {
		INTEGER id
		INTEGER lap
		NUMERIC health_multiplier
		NUMERIC attack_multiplier
		NUMERIC defense_multiplier
		NUMERIC item_multiplier
	}

	rarities {
		INTEGER id
		TEXT(65535) name
		NUMERIC drop_rate
	}

	saves {
		INTEGER id
		INTEGER id_player
		INTEGER score
		INTEGER vague_actuelle
	}

	scores {
		INTEGER id
		INTEGER id_player
		INTEGER score 
	}

	monstres_dropable {
		INTEGER id
		INTEGER id_item
		INTEGER id_monstre
	}

	players {
		INTEGER id
		TEXT(65535) name
	}

	save_characters {
		INTEGER id
		INTEGER id_save
		INTEGER id_character
		INTEGER hp
	}

	save_character_equipements {
		INTEGER id
		INTEGER id_save_character
		INTEGER id_item
	}

	save_monsters {
		INTEGER id
		INTEGER id_save
		INTEGER id_monster
		INTEGER hp
	}

	save_inventaire {
		INTEGER id
		INTEGER id_save
		INTEGER id_item
		INTEGER quantity
	}