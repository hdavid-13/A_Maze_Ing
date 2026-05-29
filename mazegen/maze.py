import random
from .logo import get_logo_cells
from typing import Optional, Any


class Maze:
    def __init__(
        self,
        height: int,
        width: int,
        start: tuple[int, int],
        end: tuple[int, int],
        perfect: bool,
    ):
        self.width = width
        self.height = height
        self.start = start
        self.end = end
        self.perfect = perfect
        self.zone_counter = 0
        self.grid = self._create_grid()
        if width >= 10 and height >= 10:
            self.logo = True
            self.make_logo()
        else:
            self.logo = False

    class Cell:
        def __init__(self, position: tuple):
            self.orientation = {"N": True, "E": True, "S": True, "W": True}
            self.position = position
            self.visited = False
            self.locked = False
            self.entry = False
            self.exit = False
            self.zone = 0

    def make_logo(self) -> None:
        for x, y in get_logo_cells(self.width, self.height):
            self.grid[y][x].locked = True

    def make_doors(self) -> None:
        self.get_cell(*self.start).entry = True
        self.get_cell(*self.end).exit = True

    def _create_grid(self) -> list[list]:
        return [
            [self._create_cell((x, y)) for x in range(self.width)]
            for y in range(self.height)
        ]

    def _create_cell(self, position: tuple) -> Cell:
        cell = self.Cell(position)
        cell.zone = self.zone_counter
        self.zone_counter += 1
        return cell

    def get_cell(self, x: int, y: int) -> Any:
        return self.grid[y][x]

    # calcule centre du labyrinthe
    def find_center(self) -> tuple[int, int]:
        center_h: int = self.height // 2
        center_w: int = self.width // 2
        return (center_h, center_w)

    # fusionne les zones entre elle, pour creer le labyrinthe
    def merge(self, x: int, y: int, dir: str) -> bool:

        oposite: dict[str, str] = {"N": "S", "S": "N", "W": "E", "E": "W"}

        if dir == "N":
            if y <= 0:
                return False
            else:
                nx, ny = x, y - 1
        elif dir == "S":
            if y >= self.height - 1:
                return False
            else:
                nx, ny = x, y + 1
        elif dir == "W":
            if x <= 0:
                return False
            else:
                nx, ny = x - 1, y
        elif dir == "E":
            if x >= self.width - 1:
                return False
            else:
                nx, ny = x + 1, y

        actual = self.get_cell(x, y)
        neighbor = self.get_cell(nx, ny)
        if actual.locked or neighbor.locked:
            return False
        else:
            # je compare les zone de ma cellules et de sa voisine
            if actual.zone != neighbor.zone:
                # place la valeur de la zone de la voisine dans la variable
                zone = neighbor.zone
                # casse les murs
                actual.orientation[dir] = False
                neighbor.orientation[oposite[dir]] = False
                # boucle sur chaque cellules
                # si je trouve une cellule avec la meme zone que la voisine
                # je change la zone
                for row in self.grid:
                    for cell in row:
                        if cell.zone == zone:
                            cell.zone = actual.zone
                return True
            else:
                return False

    # mets les zones dans un set pour savoir
    # qund est ce que je n ai plus qu une zone
    def remaining_zones(self) -> set[int]:
        zone: set[int] = set()
        for row in self.grid:
            for cell in row:
                if not cell.locked:
                    zone.add(cell.zone)
        return zone

    def create_perfect_maze(self, seed: Optional[int]) -> Any:
        dirs: list[str] = ["N", "S", "E", "W"]
        remaining = self.remaining_zones()

        if seed:
            random.seed(seed)
        while len(remaining) > 1:
            x: int = random.randint(0, self.width - 1)
            y: int = random.randint(0, self.height - 1)
            d: str = random.choice(dirs)
            if self.merge(x, y, d):
                remaining = self.remaining_zones()

        self.make_doors()
        return self.grid

    def i_merge(self, x: int, y: int, dir: str) -> bool:

        oposite: dict[str, str] = {"N": "S", "S": "N", "W": "E", "E": "W"}

        if dir == "N":
            if y <= 0:
                return False
            else:
                nx: int = x
                ny: int = y - 1
        elif dir == "S":
            if y >= self.height - 1:
                return False
            else:
                nx, ny = x, y + 1
        elif dir == "W":
            if x <= 0:
                return False
            else:
                nx, ny = x - 1, y
        elif dir == "E":
            if x >= self.width - 1:
                return False
            else:
                nx, ny = x + 1, y

        actual = self.get_cell(x, y)
        neighbor = self.get_cell(nx, ny)
        if actual.locked or neighbor.locked:
            return False
        else:
            if (
                actual.orientation[dir] is True
                and neighbor.orientation[oposite[dir]] is True
            ):
                actual.orientation[dir] = False
                neighbor.orientation[oposite[dir]] = False
                return True
            else:
                return False

    def create_imperfect_maze(self, seed: Optional[int]) -> None:
        cell: int = self.height * self.width
        breaking: float = cell * 0.05
        dir = ["N", "S", "W", "E"]

        count: int = 0
        if seed:
            random.seed(seed)
        while count < breaking:
            i: int = random.randint(0, self.height - 1)
            j: int = random.randint(0, self.width - 1)
            d: str = random.choice(dir)
            if self.i_merge(i, j, d):
                count += 1
