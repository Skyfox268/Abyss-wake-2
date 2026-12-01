CREATE TABLE IF NOT EXISTS "Monstres" (
	"id" INTEGER NOT NULL,
	"name" TEXT,
	"hp" INTEGER,
	"defense" INTEGER,
	"attack" INTEGER,
	PRIMARY KEY("id")
);

CREATE TABLE IF NOT EXISTS "Vagues" (
	"id" INTEGER NOT NULL,
	"start_number" INTEGER,
	"end_number" INTEGER,
	PRIMARY KEY("id")
);

CREATE TABLE IF NOT EXISTS "Monstres_Vagues" (
	"id" INTEGER NOT NULL,
	"id_monstre" INTEGER,
	"id_vague" INTEGER,
	PRIMARY KEY("id"),
	FOREIGN KEY ("id_monstre") REFERENCES "Monstres"("id")
	ON UPDATE NO ACTION ON DELETE NO ACTION,
	FOREIGN KEY ("id_vague") REFERENCES "Vagues"("id")
	ON UPDATE NO ACTION ON DELETE NO ACTION
);

CREATE TABLE IF NOT EXISTS "characters" (
	"id" INTEGER NOT NULL,
	"name" TEXT,
	"hp" INTEGER,
	"defense" INTEGER,
	"attack" INTEGER,
	PRIMARY KEY("id")
);

CREATE TABLE IF NOT EXISTS "Items" (
	"id" INTEGER NOT NULL,
	"name" TEXT,
	"item_type" TEXT,
	"id_rarity" INTEGER,
	"consumable" BOOLEAN,
	PRIMARY KEY("id"),
	FOREIGN KEY ("id_rarity") REFERENCES "rarities"("id")
	ON UPDATE NO ACTION ON DELETE NO ACTION
);

CREATE TABLE IF NOT EXISTS "Item_Effect" (
	"id" INTEGER NOT NULL,
	"id_item" INTEGER,
	"id_effect" INTEGER,
	PRIMARY KEY("id"),
	FOREIGN KEY ("id_item") REFERENCES "Items"("id")
	ON UPDATE NO ACTION ON DELETE NO ACTION,
	FOREIGN KEY ("id_effect") REFERENCES "Effect"("id")
	ON UPDATE NO ACTION ON DELETE NO ACTION
);

CREATE TABLE IF NOT EXISTS "Effect" (
	"id" INTEGER NOT NULL,
	"hp" INTEGER,
	"defense" INTEGER,
	"attack" INTEGER,
	PRIMARY KEY("id")
);

CREATE TABLE IF NOT EXISTS "Difficulty" (
	"id" INTEGER NOT NULL,
	"lap" INTEGER,
	"health_multiplier" NUMERIC,
	"attack_multiplier" NUMERIC,
	"defense_multiplier" NUMERIC,
	"item_multiplier" NUMERIC,
	PRIMARY KEY("id")
);

CREATE TABLE IF NOT EXISTS "rarities" (
	"id" INTEGER NOT NULL,
	"name" TEXT,
	"drop_rate" NUMERIC,
	PRIMARY KEY("id")
);

CREATE TABLE IF NOT EXISTS "saves" (
	"id" INTEGER NOT NULL,
	"id_player" INTEGER,
	"score" INTEGER,
	"vague_actuelle" INTEGER,
	PRIMARY KEY("id"),
	FOREIGN KEY ("id_player") REFERENCES "players"("id")
	ON UPDATE NO ACTION ON DELETE NO ACTION
);

CREATE TABLE IF NOT EXISTS "scores" (
	"id" INTEGER NOT NULL,
	"id_player" INTEGER,
	"score " INTEGER,
	PRIMARY KEY("id"),
	FOREIGN KEY ("id_player") REFERENCES "players"("id")
	ON UPDATE NO ACTION ON DELETE NO ACTION
);

CREATE TABLE IF NOT EXISTS "monstres_dropable" (
	"id" INTEGER NOT NULL,
	"id_item" INTEGER,
	"id_monstre" INTEGER,
	PRIMARY KEY("id"),
	FOREIGN KEY ("id_monstre") REFERENCES "Monstres"("id")
	ON UPDATE NO ACTION ON DELETE NO ACTION,
	FOREIGN KEY ("id_item") REFERENCES "Items"("id")
	ON UPDATE NO ACTION ON DELETE NO ACTION
);

CREATE TABLE IF NOT EXISTS "players" (
	"id" INTEGER NOT NULL,
	"name" TEXT,
	PRIMARY KEY("id")
);

CREATE TABLE IF NOT EXISTS "save_characters" (
	"id" INTEGER NOT NULL,
	"id_save" INTEGER,
	"id_character" INTEGER,
	"hp" INTEGER,
	PRIMARY KEY("id"),
	FOREIGN KEY ("id_save") REFERENCES "saves"("id")
	ON UPDATE NO ACTION ON DELETE NO ACTION,
	FOREIGN KEY ("id_character") REFERENCES "characters"("id")
	ON UPDATE NO ACTION ON DELETE NO ACTION
);

CREATE TABLE IF NOT EXISTS "save_character_equipements" (
	"id" INTEGER NOT NULL,
	"id_save_character" INTEGER,
	"id_item" INTEGER,
	PRIMARY KEY("id"),
	FOREIGN KEY ("id_save_character") REFERENCES "save_characters"("id")
	ON UPDATE NO ACTION ON DELETE NO ACTION,
	FOREIGN KEY ("id_item") REFERENCES "Items"("id")
	ON UPDATE NO ACTION ON DELETE NO ACTION
);

CREATE TABLE IF NOT EXISTS "save_monsters" (
	"id" INTEGER NOT NULL,
	"id_save" INTEGER,
	"id_monster" INTEGER,
	"hp" INTEGER,
	PRIMARY KEY("id"),
	FOREIGN KEY ("id_save") REFERENCES "saves"("id")
	ON UPDATE NO ACTION ON DELETE NO ACTION,
	FOREIGN KEY ("id_monster") REFERENCES "Monstres"("id")
	ON UPDATE NO ACTION ON DELETE NO ACTION
);

CREATE TABLE IF NOT EXISTS "save_inventaire" (
	"id" INTEGER NOT NULL,
	"id_save" INTEGER,
	"id_item" INTEGER,
	"quantity" INTEGER,
	PRIMARY KEY("id"),
	FOREIGN KEY ("id_save") REFERENCES "saves"("id")
	ON UPDATE NO ACTION ON DELETE NO ACTION,
	FOREIGN KEY ("id_item") REFERENCES "Items"("id")
	ON UPDATE NO ACTION ON DELETE NO ACTION
);

-- Donnees initiales du jeu
INSERT OR IGNORE INTO "rarities" ("id", "name", "drop_rate") VALUES
	(1, 'commune', 0.70),
	(2, 'rare', 0.25),
	(3, 'épique', 0.04),
	(4, 'légendaire', 0.01);

INSERT OR IGNORE INTO "characters" ("id", "name", "hp", "defense", "attack") VALUES
	(1, 'Guerrier', 100, 10, 15),
	(2, 'Mage', 80, 5, 20),
	(3, 'Archer', 90, 7, 18),
	(4, 'Voleur', 85, 8, 22),
	(5, 'Paladin', 110, 12, 14),
	(6, 'Sorcier', 70, 3, 25),
	(7, 'Chevalier', 120, 15, 17),
	(8, 'Moine', 95, 9, 19),
	(9, 'Berserker', 105, 6, 23),
	(10, 'Chasseur', 100, 11, 16),
	(11, 'Druide', 90, 8, 18),
	(12, 'Nécromancien', 75, 4, 24),
	(13, 'Barde', 85, 6, 15),
	(14, 'Samouraï', 100, 10, 21),
	(15, 'Templier', 115, 14, 16);

INSERT OR IGNORE INTO "Monstres" ("id", "name", "hp", "defense", "attack") VALUES
	(1, 'Goblin', 50, 5, 10),
	(2, 'Orc', 120, 8, 20),
	(3, 'Dragon', 300, 20, 35),
	(4, 'Zombie', 70, 6, 12),
	(5, 'Troll', 200, 15, 25),
	(6, 'Spectre', 100, 10, 18),
	(7, 'Golem', 250, 25, 30),
	(8, 'Vampire', 150, 12, 22),
	(9, 'Loup-Garou', 180, 18, 28),
	(10, 'Squelette', 90, 7, 15),
	(11, 'Araignée géante', 80, 6, 14),
	(12, 'Minotaure', 220, 16, 27),
	(13, 'Liche', 200, 14, 32),
	(14, 'Hydre', 280, 19, 33),
	(15, 'Gargouille', 160, 22, 20);

INSERT OR IGNORE INTO "Vagues" ("id", "start_number", "end_number") VALUES
	(1, 1, 5),
	(2, 6, 10),
	(3, 11, 15),
	(4, 16, 20),
	(5, 21, 25),
	(6, 26, 30);

INSERT OR IGNORE INTO "Monstres_Vagues" ("id", "id_monstre", "id_vague") VALUES
	(1, 1, 1), (2, 2, 1),
	(3, 4, 2), (4, 10, 2),
	(5, 5, 3), (6, 6, 3),
	(7, 7, 4), (8, 8, 4),
	(9, 9, 5),
	(10, 3, 6);

INSERT OR IGNORE INTO "Items" ("id", "name", "item_type", "id_rarity", "consumable") VALUES
	(1, 'Potion de soin', 'consommable', 1, 1),
	(2, 'Épée en fer rouillée', 'arme', 1, 0),
	(3, 'Bouclier en bois', 'armure', 1, 0),
	(4, 'Anneau magique', 'accessoire', 2, 0),
	(5, 'Bouclier en acier', 'armure', 2, 0),
	(6, 'Arc long', 'arme', 2, 0),
	(7, 'Dague empoisonnée', 'arme', 3, 0),
	(8, 'Bouclier en mithril', 'armure', 3, 0),
	(9, 'Excalibur', 'arme', 4, 0),
	(10, 'Cape d''invisibilité', 'armure', 3, 0),
	(11, 'Bottes de vitesse', 'armure', 2, 0),
	(12, 'Lame Vorpaline', 'arme', 4, 0),
	(13, 'Grande potion de soin', 'consommable', 2, 1),
	(14, 'Élixir de force', 'consommable', 2, 1),
	(15, 'Hache de guerre', 'arme', 2, 0),
	(16, 'Casque en fer', 'armure', 1, 0),
	(17, 'Amulette du dragon', 'accessoire', 3, 0),
	(18, 'Bâton de l''archimage', 'arme', 4, 0);

INSERT OR IGNORE INTO "Effect" ("id", "hp", "defense", "attack") VALUES
	(1, 50, 0, 0),
	(2, 0, 0, 5),
	(3, 0, 3, 0),
	(4, 0, 5, 10),
	(5, 0, 10, 0),
	(6, 0, 0, 12),
	(7, 0, 0, 20),
	(8, 0, 20, 0),
	(9, 0, -50, 150),
	(10, 0, 20, 0),
	(11, 0, 5, 5),
	(12, 0, -500, 200),
	(13, 150, 0, 0),
	(14, 0, 0, 10),
	(15, 0, 0, 15),
	(16, 0, 4, 0),
	(17, 0, 15, 15),
	(18, 50, 0, 120);

INSERT OR IGNORE INTO "Item_Effect" ("id", "id_item", "id_effect") VALUES
	(1, 1, 1), (2, 2, 2), (3, 3, 3), (4, 4, 4), (5, 5, 5), (6, 6, 6),
	(7, 7, 7), (8, 8, 8), (9, 9, 9), (10, 10, 10), (11, 11, 11),
	(12, 12, 12), (13, 13, 13), (14, 14, 14), (15, 15, 15),
	(16, 16, 16), (17, 17, 17), (18, 18, 18);

INSERT OR IGNORE INTO "monstres_dropable" ("id", "id_item", "id_monstre") VALUES
	(1, 1, 1), (2, 2, 1),
	(3, 2, 2), (4, 3, 2),
	(5, 3, 3), (6, 9, 3), (7, 12, 3),
	(8, 1, 4), (9, 3, 4),
	(10, 2, 5), (11, 5, 5),
	(12, 4, 6), (13, 10, 6),
	(14, 5, 7), (15, 8, 7),
	(16, 6, 8), (17, 7, 8),
	(18, 7, 9), (19, 11, 9),
	(20, 1, 10), (21, 2, 10),
	(22, 1, 11), (23, 16, 11),
	(24, 15, 12), (25, 13, 12),
	(26, 14, 13), (27, 18, 13),
	(28, 17, 14), (29, 9, 14),
	(30, 5, 15), (31, 16, 15);

INSERT OR IGNORE INTO "Difficulty"
	("id", "lap", "health_multiplier", "attack_multiplier", "defense_multiplier", "item_multiplier") VALUES
	(1, 1, 1.0, 1.0, 1.0, 1.0),
	(2, 2, 1.2, 1.1, 1.1, 1.0),
	(3, 3, 1.5, 1.3, 1.2, 1.0),
	(4, 4, 1.8, 1.5, 1.35, 1.1),
	(5, 5, 2.2, 1.8, 1.5, 1.2),
	(6, 6, 2.7, 2.1, 1.7, 1.3),
	(7, 7, 3.3, 2.5, 1.9, 1.4),
	(8, 8, 4.0, 3.0, 2.2, 1.5),
	(9, 9, 5.0, 3.6, 2.5, 1.6),
	(10, 10, 6.0, 4.2, 2.8, 1.8);

INSERT OR IGNORE INTO "players" ("id", "name") VALUES
	(1, 'Player1'), (2, 'Player2'), (3, 'Player3');

INSERT OR IGNORE INTO "scores" ("id", "id_player", "score ") VALUES
	(1, 1, 100), (2, 2, 200), (3, 3, 150);

INSERT OR IGNORE INTO "saves" ("id", "id_player", "score", "vague_actuelle") VALUES
	(1, 1, 100, 1), (2, 2, 200, 1), (3, 3, 150, 1);

INSERT OR IGNORE INTO "save_characters" ("id", "id_save", "id_character", "hp") VALUES
	(1, 1, 1, 100), (2, 1, 2, 80), (3, 1, 3, 90),
	(4, 2, 5, 110), (5, 2, 6, 60), (6, 2, 4, 85),
	(7, 3, 7, 120), (8, 3, 11, 90);

INSERT OR IGNORE INTO "save_character_equipements" ("id", "id_save_character", "id_item") VALUES
	(1, 1, 2), (2, 1, 3), (3, 2, 4), (4, 3, 6),
	(5, 4, 5), (6, 5, 17), (7, 6, 7),
	(8, 7, 8), (9, 7, 16), (10, 8, 11);

INSERT OR IGNORE INTO "save_monsters" ("id", "id_save", "id_monster", "hp") VALUES
	(1, 1, 1, 50), (2, 1, 2, 120),
	(3, 2, 5, 150), (4, 2, 6, 100),
	(5, 3, 4, 70), (6, 3, 10, 45);

INSERT OR IGNORE INTO "save_inventaire" ("id", "id_save", "id_item", "quantity") VALUES
	(1, 1, 1, 2), (2, 2, 13, 1), (3, 2, 14, 1), (4, 3, 1, 1);

