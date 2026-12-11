from typing import List
from rich.panel import Panel
from rich.columns import Columns
from rich.layout import Layout
from typing import Callable
from affichage import Affichage
from rich.text import Text


OPTIONS_TOUR = ["Attaquer", "Utiliser un objet", "Passer", "Sauvegarder et quitter"]
OPTIONS_ECRAN_TITRE = ["Nouvelle Partie",
                       "Charger Partie", "Leaderboard", "Quitter"]
OPTIONS_GAME_OVER = ["Retour à l'écran titre", "Quitter"]
CATEGORIES_INVENTAIRE  = {
	"Equipements": {"armure", "accessoire"},
	"Armes": {"arme"},
	"Soins": {"consommable"},
}
ORDRE_RARETE = {
	"légendaire": 0,
	"épique": 1,
	"rare": 2,
	"commune": 3,
}
COULEURS_RARETE = {
    "commune": "white",
    "rare": "cyan",
    "épique": "magenta",
    "légendaire": "yellow",
}

def create_columns(cols) -> Layout:
	layout = Layout()

	# Ratios selon le nombre de colonnes (1, 2 ou 3)
	ratios = {1: [1], 2: [1, 1], 3: [2, 3, 2]}[len(cols)]

	layout.split_row(
		*[Layout(name=f"col{i}", ratio=r) for i, r in enumerate(ratios)]
	)
	# Assigner les colonnes aux différentes sections
	for i, col in enumerate(cols):
		layout[f"col{i}"].update(col)

	return layout

def filtrer_et_trier_inventaire(inventaire: List, categorie: str) -> List:
	types_autorises = CATEGORIES_INVENTAIRE.get(categorie)
	if types_autorises is None:
		items = list(inventaire)
	else:
		items = [item for item in inventaire if item.item_type in types_autorises]
	return sorted(
		items,
		key=lambda item: (ORDRE_RARETE.get(item.rarity, 99), item.name)
	)

def formater_item_colore(item) -> Text:
	couleur = COULEURS_RARETE.get(item.rarity, "white")
	return Text(item.name, style=couleur)

def details_objet(objet) -> Text:
	couleur = COULEURS_RARETE.get(objet.rarity, "white")
	texte = Text()
	texte.append(f"{objet.name}\n", style=f"bold {couleur}")
	texte.append(f"Type : {objet.item_type}\n")
	texte.append("Rareté : ")
	texte.append(f"{objet.rarity}\n", style=f"bold {couleur}")
	for stat, valeur in objet.stats.items():
		texte.append(f"{stat} : {valeur:+d}\n")
	return texte

def details_sauvegarde(sauvegarde) -> str:
	lignes = [f"Joueur : {sauvegarde.player_name}", f"Score : {sauvegarde.score}",
	          f"Vague : {sauvegarde.vague_actuelle}"]
	lignes += ["", "Équipe"]
	lignes += [f"{perso.name} - PV {perso.hp}" for perso in sauvegarde.equipe]
	lignes += ["", "Monstres"]
	lignes += [f"{monstre.name} - PV {monstre.hp}" for monstre in sauvegarde.monsters]
	lignes += ["", "Inventaire"]
	lignes += [objet.name for objet in sauvegarde.inventaire] or ["Vide"]
	return "\n".join(lignes)

def VueCategorieInventaire(inventaire: List) -> Callable:
	noms_categories = list(CATEGORIES_INVENTAIRE.keys())
	options = [
		f"{cat} ({len(filtrer_et_trier_inventaire(inventaire, cat))})"
		for cat in noms_categories
	]

	def inner_VueCategorieInventaire(index: int):
		return Affichage.create_select_box(
			titre="Catégories d'inventaire",
			items=options,
			index=index,
			box_color="blue",
			text_color="white",
			hover_color="yellow",
		)

	return inner_VueCategorieInventaire

def VueInventaire(inventaire: List, team: List, titre: str = "Inventaire") -> Callable:
	def create_details_info(index: int) -> Text | str:
		if not inventaire:
			return "Inventaire vide"
		return details_objet(inventaire[index])

	def inner_VueInventaire(index: int):
		selected_box = Affichage.create_select_box(
			titre=titre,
			items=[formater_item_colore(item) for item in inventaire],
			index=index,
			box_color="blue",
			text_color="white",
			hover_color="yellow"
		)

		details = Affichage.create_info_box(
			titre="Détails",
			info=create_details_info(index),
			box_color="magenta",
			text_color="white"

		)
		Team = Affichage.create_info_box(
			titre="Équipe",
			info=format_entities(team),
			box_color="green",
			text_color="white"
		)

		return create_columns([
			selected_box,
			details,
			Team
		])

	return inner_VueInventaire


def VueSelectionCibleObjet(objet, team: List) -> Callable:
	def inner_VueSelectionCibleObjet(index: int):

		selected_box = Affichage.create_select_box(
			titre=f"Choisir une cible pour {objet}",
			items=[format_entity_summary(member) for member in team],
			index=index,
			box_color="blue",
			text_color="white",
			hover_color="yellow"
		)
		details = Affichage.create_info_box(
			titre="Détails de l'objet",
			info=details_objet(objet),
			box_color="magenta",
			text_color="white"
		)

		return create_columns([
			selected_box,
			details
		])

	return inner_VueSelectionCibleObjet


def VueTourJoueur(team: List, perso, ennemis: List) -> Callable:

	def inner_VueTourJoueur(index: int):
		selected_box = Affichage.create_info_box(
			titre=f"Tour du personnage : {perso.name}",
			info=format_entities(team),
			box_color="blue",
			text_color="white",
		)

		details = Affichage.create_select_box(
			titre="Choix d'action",
			items=OPTIONS_TOUR,
			index=index,
			box_color="magenta",
			text_color="white",
			hover_color="yellow"
		)

		ennemis_box = Affichage.create_info_box(
			titre="Ennemis",
			info=format_entities(ennemis),
			box_color="red",
			text_color="white"
		)

		return create_columns([
			selected_box,
			details,
			ennemis_box
		])

	return inner_VueTourJoueur


def VueChoixCible(team: List, perso, ennemis: List) -> Callable:
	def inner_VueChoixCible(index: int):

		PersoBox = Affichage.create_info_box(
			titre="Personnage Attaquant",
			info=format_entity(perso),
			box_color="magenta",
			text_color="white"
		)

		selected_box = Affichage.create_select_box(
			titre=f"Choisir une cible pour {perso.name}",
			items=[format_entity_summary(enemy) for enemy in ennemis],
			index=index,
			box_color="blue",
			text_color="white",
			hover_color="yellow"
		)

		details = Affichage.create_info_box(
			titre="Projection des degats pour la cible",
			info=str(perso.ProjectDamage(ennemis[index])),
			box_color="magenta",
			text_color="white"
		)

		return create_columns([
			PersoBox,
			details,
			selected_box
		])

	return inner_VueChoixCible


def VueInfoTour(team: List, event: str, ennemis: List) -> Callable:
    def inner_VueInfoTour(index: int):
        team_box = Affichage.create_info_box(
            titre="Équipe",
            info=format_entities(team),
            box_color="blue",
            text_color="white"
        )

        event_box = Affichage.create_info_box(
            titre="Événement",
            info=event,
            box_color="magenta",
            text_color="white"
        )

        ennemis_box = Affichage.create_info_box(
            titre="Ennemis",
            info=format_entities(ennemis),
            box_color="red",
            text_color="white"
        )

        return create_columns([
            team_box,
            event_box,
            ennemis_box
        ])

    return inner_VueInfoTour


def VueSelectionEquipe(team: List, listSelection: List) -> Callable:
    def inner_VueSelectionEquipe(index: int):
        team_box = Affichage.create_info_box(
            titre="Équipe",
            info=format_entities(team),
            box_color="blue",
            text_color="white"
        )

        selection_box = Affichage.create_select_box(
            titre="Sélection de l'équipe",
            items=[format_entity_summary(member) for member in listSelection],
            index=index,
            box_color="magenta",
            text_color="white",
            hover_color="yellow"
        )

        return create_columns([
            team_box,
            selection_box
        ])

    return inner_VueSelectionEquipe


def VueEcranTitre() -> Callable:

	def inner_VueEcranTitre(index: int):
		return Affichage.create_select_box(
			titre="Écran Titre",
			items=OPTIONS_ECRAN_TITRE,
			index=index,
			box_color="cyan",
			text_color="white",
			hover_color="yellow"
		)

	return inner_VueEcranTitre


def VueLeaderboard(scores: List) -> Callable:
	def inner_VueLeaderboard(index: int):
		if scores:
			info = "\n".join(
				f"{rang}. {score.player_name} - {score.score}"
				for rang, score in enumerate(scores, start=1)
			)
		else:
			info = "Aucun score enregistré"

		return Affichage.create_info_box(
			titre="Leaderboard",
			info=info,
			box_color="yellow",
			text_color="white"
		)

	return inner_VueLeaderboard


def VueGameOver() -> Callable:

	def inner_VueGameOver(index: int):
		return Affichage.create_select_box(
			titre="Game Over",
			items=OPTIONS_GAME_OVER,
			index=index,
			box_color="red",
			text_color="white",
			hover_color="yellow"
		)

	return inner_VueGameOver


def VueChargerSauvegarde(sauvegardes: List) -> Callable:
	def create_details_info(index: int) -> str:
		if not sauvegardes:
			return "Aucune sauvegarde disponible"
		return details_sauvegarde(sauvegardes[index])

	def inner_VueChargerSauvegarde(index: int):
		selected_box = Affichage.create_select_box(
			titre="Charger une sauvegarde",
			items=[
				f"Sauvegarde {i + 1} - {save.player_name} - Score: {save.score} - Vague: {save.vague_actuelle}"
				for i, save in enumerate(sauvegardes)
			],
			index=index,
			box_color="blue",
			text_color="white",
			hover_color="yellow"
		)

		details = Affichage.create_info_box(
			titre="Détails",
			info=create_details_info(index),
			box_color="magenta",
			text_color="white"
		)

		return create_columns([
			selected_box,
			details
		])

	return inner_VueChargerSauvegarde


def VueQuitter() -> Callable:
	def inner_VueQuitter(index: int) -> Panel:
		return Affichage.create_info_box(
			titre="Quitter",
			info="Quitter le jeu",
			box_color="red",
			text_color="white"
		)

	return inner_VueQuitter

def VueActionObjet(objet) -> Callable:
	options = ["Utiliser / Equiper", "Supprimer de l'inventaire"]

	def inner_VueActionObjet(index: int):
		menu = Affichage.create_select_box(
			titre=f"Action pour {objet.name}",
			items=options,
			index=index,
			box_color="blue",
			text_color="white",
			hover_color="yellow"
		)
		details = Affichage.create_info_box(
			titre="Détails de l'objet",
			info=details_objet(objet),
			box_color="magenta",
			text_color="white"
		)
		return create_columns([menu, details])
	return inner_VueActionObjet

def VueInventairePlein(nouvel_objet, inventaire: List) -> Callable:
	#Index 0 refuser le nouvel objet, index 1 a n = remplacer l'objet correspondant dans l'inventaire
	options = [Text(f"Laisser {nouvel_objet.name}", style="bold red")] + [
		formater_item_colore(item) for item in inventaire
	]

	def inner_VueInventairePlein(index: int):
		select_box = Affichage.create_select_box(
			titre="Inventaire plein ! Remplacer un objet de l'inventaire ?",
			items=options,
			index=index,
			box_color="blue",
			text_color="white",
			hover_color="yellow"
		)
		objet_affiche = nouvel_objet if index == 0 else inventaire[index - 1]
		titre_details = "Nouvel objet" if index == 0 else "Objet à remplacer"
		details = Affichage.create_info_box(
			titre=titre_details,
			info=details_objet(objet_affiche),
			box_color="magenta",
			text_color="white"
		)
		return create_columns([select_box, details])
	return inner_VueInventairePlein

def format_entity(entity) -> Text:
	text = Text(justify="center")
	text.append(f"{entity.name}\n", style="bold")
	text.append(" • PV ")
	text.append(f"{entity.hp}/{entity.max_hp}",
	            style="bold green" if entity.IsAlive() else "bold red")
	text.append(" • ATK ")
	text.append(str(entity.attack), style="bold red")
	text.append(" • DEF ")
	text.append(str(entity.defense), style="bold cyan")

	if hasattr(entity, "equipement"):
		noms = ", ".join(item.name for item in entity.equipement) or "Aucun"
		text.append("\n • Équipement : ", style="bold magenta")
		text.append(noms)

	if hasattr(entity, "dropables"):
		noms = ", ".join(item.name for item in entity.dropables) or "Aucun"
		text.append("\n • Butin : ", style="bold yellow")
		text.append(noms)

	return text

def format_entity_summary(entity) -> Text:
	text = Text()
	text.append(entity.name, style="bold")
	text.append(" • PV ")
	text.append(f"{entity.hp}/{entity.max_hp}",
	            style="bold green" if entity.IsAlive() else "bold red")
	text.append(" • ATK ")
	text.append(str(entity.attack), style="bold red")
	text.append(" • DEF ")
	text.append(str(entity.defense), style="bold cyan")
	return text

def format_entities(entities) -> Text:
	text = Text(justify="center")
	for i, entity in enumerate(entities):
		if i:
			text.append("\n")
		text.append_text(format_entity(entity))
	return text