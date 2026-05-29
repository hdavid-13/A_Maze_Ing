import time
import os
from enum import Enum
from typing import Optional
from .maze import Maze


class WallColor(Enum):
    BLUE = "\033[94m"
    CYAN = "\033[96m"
    GREEN = "\033[92m"
    RED = "\033[91m"
    YELLOW = "\033[93m"
    WHITE = "\033[97m"
    RESET = "\033[0m"


class MazeDisplay:

    def __init__(
            self,
            maze: Maze,
            path: Optional[list],
            wall_color: WallColor = WallColor.GREEN):

        self.maze = maze
        self.height = maze.height
        self.width = maze.width
        self.path = path or []
        self._set_wall_color(wall_color)

    def _set_wall_color(self, color: WallColor) -> None:
        """add color to all the walls"""
        c = color.value
        r = WallColor.RESET.value

        self.H = f"{c}─{r}"
        self.V = f"{c}│{r}"
        self.CR = f"{c}┼{r}"
        self.TL = f"{c}┌{r}"
        self.TR = f"{c}┐{r}"
        self.BL = f"{c}└{r}"
        self.BR = f"{c}┘{r}"
        self.TT = f"{c}┬{r}"
        self.TB = f"{c}┴{r}"
        self.TG = f"{c}├{r}"
        self.TD = f"{c}┤{r}"

    def change_color(self, color: WallColor) -> None:
        self._set_wall_color(color)

    def _top_line(self) -> str:
        line = self.TL
        for x in range(self.width):
            cell = self.maze.get_cell(x, 0)
            line += self.H * 3
            if x < self.width - 1:
                line += self.TT if cell.orientation["E"] else self.H
        line += self.TR
        return line

    def _inner_line(self, y: int, current_path: Optional[list]) -> str:
        line = self.V
        for x in range(self.width):
            cell = self.maze.get_cell(x, y)
            pos = (x, y)

            if cell.entry:
                line += " ⚽"
            elif cell.exit:
                line += " 🥅"
            elif cell.locked:
                line += "\033[46m   \033[0m"
            elif current_path and pos in current_path:
                line += "\033[1;93m ● \033[0m"
            else:
                line += "   "

            if x < self.width - 1:
                line += self.V if cell.orientation["E"] else " "
            else:
                line += self.V
        return line

    def _middle_line(self, y: int) -> str:
        line = ""
        for x in range(self.width):
            cell = self.maze.get_cell(x, y)
            if x == 0:
                if y < self.height - 1:
                    line += self.TG if cell.orientation["S"] else self.V
                else:
                    line += self.BL

            line += self.H * 3 if cell.orientation["S"] else " " * 3

            if x < self.width - 1:
                has_south_left = self.maze.get_cell(x, y).orientation["S"]
                has_south_right = self.maze.get_cell(x + 1, y).orientation["S"]
                has_east_top = self.maze.get_cell(x, y).orientation["E"]
                has_east_bot = self.maze.get_cell(x, y + 1).orientation["E"]

                CHARS = {
                    (True, True, True, True): self.CR,
                    (True, False, True, True): self.TD,
                    (False, True, True, True): self.TG,
                    (True, True, True, False): self.TB,
                    (True, True, False, True): self.TT,
                    (True, False, True, False): self.BR,
                    (True, True, False, False): self.H,
                    (False, False, True, True): self.V,
                    (True, False, False, True): self.TR,
                    (False, True, False, True): self.TL,
                    (False, True, True, False): self.BL,
                }

                key = (
                    has_south_left,
                    has_south_right,
                    has_east_top,
                    has_east_bot,
                )
                line += CHARS.get(key, " ")
            else:
                if y < self.height - 1:
                    line += (
                        self.TD
                        if self.maze.get_cell(x, y).orientation["S"]
                        else self.V
                    )
                else:
                    line += self.BR
        return line

    def _bottom_line(self) -> str:
        line = self.BL
        for x in range(self.width):
            cell = self.maze.get_cell(x, self.height - 1)
            line += self.H * 3
            if x < self.width - 1:
                line += self.TB if cell.orientation["E"] else self.H
        line += self.BR
        return line

    def render_maze(self) -> None:
        """Affiche le labyrinthe sans le chemin"""
        print(self._top_line())
        for y in range(self.height):
            print(self._inner_line(y, None))
            if not y == self.height - 1:
                print(self._middle_line(y))
        print(self._bottom_line())

    def animate_path(self) -> None:
        """Affiche le chemin point par point avec une animation fluide."""
        print("\nAnimation du chemin :")

        os.system("clear")
        self.render_maze()  # Affiche TOUT le labyrinthe (bordures incluses)
        time.sleep(0.1)

        # Position initiale du curseur (pour revenir en haut du labyrinthe)
        print("\033[H", end="")  # \033[H déplace le curseur en haut à gauche

        for i in range(1, len(self.path) + 1):
            current_path = self.path[:i]

            # Réaffiche TOUT le labyrinthe (bordures + lignes internes)
            print("\033[H", end="")  # Retour en haut
            print(self._top_line())  # Bordure du haut
            for y in range(self.height):
                print(self._inner_line(y, current_path))
                if y < self.height - 1:
                    print(self._middle_line(y))
            print(self._bottom_line())  # Bordure du bas

            # Affiche les infos en bas (sans sauter de ligne)
            print(
                f"\nStep {i}/{len(self.path)} - Position: {self.path[i-1]}\n",
                end="",
                flush=True,
            )
            time.sleep(0.1)

        print("\n    🎉 GOAL ! 🎉\n\n\n", end="", flush=True)
