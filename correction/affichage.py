from typing import Callable, List
from rich.panel import Panel
from rich.text import Text
from rich.live import Live
from rich.console import Console
import readchar


SPECIAL_KEYS = {
    readchar.key.UP: "UP",
    readchar.key.DOWN: "DOWN",
    readchar.key.LEFT: "LEFT",
    readchar.key.RIGHT: "RIGHT",
    readchar.key.ENTER: "ENTER",
    readchar.key.BACKSPACE: "BACKSPACE",
    readchar.key.TAB: "TAB",
    readchar.key.ESC: "ESC",
    readchar.key.SPACE: "SPACE",
    readchar.key.DELETE: "DELETE",
}


def format_key(k: str) -> str:
    if k in SPECIAL_KEYS:
        return SPECIAL_KEYS[k]
    if k.isprintable():
        return k
    # Fallback for unmapped control keys (e.g., Ctrl+C -> '\x03')
    return repr(k)


CANCEL_KEYS = (readchar.key.CTRL_C, readchar.key.ESC,
               "\x1b", "\x1b\x1b", "\x03", "\x1b\x03")


class Affichage:

	console = Console()

	@classmethod
	def clear_console(cls):
		cls.console.file.write("\033[3J")
		cls.console.file.flush()
		cls.console.clear()

	@classmethod
	def display_vue(cls, vue: Callable, max_index=1):
		if max_index <= 0:
			max_index = 1
		index_actuel = 0
		cls.clear_console()
		with Live(vue(index_actuel), console=cls.console, refresh_per_second=20, transient=True) as live:
			while True:
				touche = readchar.readkey()
				if touche == readchar.key.UP:
					index_actuel = (index_actuel - 1) % max_index
					live.update(vue(index_actuel))
				elif touche == readchar.key.DOWN:
					index_actuel = (index_actuel + 1) % max_index
					live.update(vue(index_actuel))
				elif touche == readchar.key.ENTER:
					return index_actuel
				elif touche in CANCEL_KEYS:
					return None

	@classmethod
	def demander_input(cls, prompt: str) -> str:
		cls.clear_console()
		return cls.console.input(prompt)

	BOX_HEIGHT = 20

	@classmethod
	def show_error(cls, error: str):
		texte = Text(error, style="bold red")
		return Panel(
			texte,
			title="[bold]Erreur[/bold]",
			border_style="red",
			height=cls.BOX_HEIGHT,
			expand=True,
			padding=(1, 2),
		)

	@classmethod
	def create_info_box(cls, titre: str, info: str, box_color: str, text_color: str) -> Panel:
		texte = info.copy() if isinstance(info, Text) else Text(info, style=text_color, justify="center")
		texte.justify = "center"
		return Panel(
			texte,
			title=f"[bold {box_color}]✦ {titre} ✦[/]",
			title_align="center",
			border_style=box_color,
			height=cls.BOX_HEIGHT,
			expand=True,
			padding=(1, 2),
		)

	@classmethod
	def create_select_box(cls, titre: str, items: List, index: int, box_color: str, text_color: str, hover_color: str) -> Panel:
		texte = Text(justify="center")
		visible_count = max(1, cls.BOX_HEIGHT - 5)
		max_start = max(0, len(items) - visible_count)
		start = max(0, min(index - visible_count // 2, max_start))
		end = min(len(items), start + visible_count)

		for i in range(start, end):
			item = items[i]
			fin = "\n" if i < end - 1 else ""
			if i == index:
				texte.append("❯ ", style="bold yellow")
				if isinstance(item, Text):
					texte.append_text(item)
				else:
					texte.append(str(item), style=text_color)
				texte.append(" ❮", style="bold yellow")
			else:
				if isinstance(item, Text):
					texte.append("   ")
					texte.append_text(item)
					texte.append("   ")
				else:
					texte.append(f"  {item}  ", style=text_color)
			texte.append(fin)
		if not items:
			texte.append("Aucun élément", style=text_color)

		if items:
			subtitle = f"[dim]↑/↓ naviguer • {start + 1}-{end}/{len(items)} • ⏎ valider[/dim]"
		else:
			subtitle = "[dim]Liste vide • ⏎ valider[/dim]"

		return Panel(
			texte,
			title=f"[bold {box_color}]✦ {titre} ✦[/]",
			title_align="center",
			subtitle=subtitle,
			subtitle_align="center",
			border_style=box_color,
			height=cls.BOX_HEIGHT,
			expand=True,
			padding=(1, 2),
		)
