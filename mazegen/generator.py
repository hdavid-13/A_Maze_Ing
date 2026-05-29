from .maze import Maze
from .display_maze import MazeDisplay
from .resolver import create_dict, bfs, resolver
from .logo import get_logo_cells
import sys
from pydantic import (
    BaseModel,
    PositiveInt,
    model_validator,
    ValidationError,
    field_validator,
)
from typing import ClassVar, Any, Optional


class MazeGenerator(BaseModel):

    WIDTH: PositiveInt
    HEIGHT: PositiveInt
    ENTRY: tuple[int, int]
    EXIT: tuple[int, int]
    OUTPUT_FILE: str = "maze.txt"
    PERFECT: bool = True
    SEED: Optional[int] = None

    model_config = {"extra": "forbid"}

    @field_validator("ENTRY", "EXIT", mode="before")
    @classmethod
    def valider_coordonnees(cls, valeur: Any) -> tuple[int, int]:
        """
        Accept :
          - string "0,0"
          - tuple (0, 0)
        Return : tuple[int, int]
        """

        if isinstance(valeur, tuple):
            if len(valeur) != 2:
                raise ValueError("Tuple must have 2 values (x, y)")
            return (int(valeur[0]), int(valeur[1]))

        if isinstance(valeur, str):
            parties = valeur.strip().split(",")

            if len(parties) != 2:
                raise ValueError(
                    f"Invalid format '{valeur}' → expected : 'x,y' (ex: '0,0')"
                )

            try:
                x = int(parties[0].strip())
                y = int(parties[1].strip())
            except ValueError:
                raise ValueError(
                    f"Coordodinate must be integer, received : '{valeur}'")

            return (x, y)

        raise ValueError(f"Not suppoted type: {type(valeur)} str or tuple")

    @model_validator(mode="after")
    def coords_in_bounds(self) -> "MazeGenerator":
        """
        Check if ENTRY and EXIT are in the maze and not in the logo
        """
        ex, ey = self.ENTRY
        xx, xy = self.EXIT

        if (
            ex >= self.WIDTH
            or xx >= self.WIDTH
            or ey >= self.HEIGHT
            or xy >= self.HEIGHT
        ):
            raise ValueError("ENTRY or EXIT can't be outside")

        if self.WIDTH >= 10 and self.HEIGHT >= 10:
            locked_cells = get_logo_cells(self.WIDTH, self.HEIGHT)
            if (ex, ey) in locked_cells:
                raise ValueError(f"ENTRY {self.ENTRY} is on the logo")
            if (xx, xy) in locked_cells:
                raise ValueError(f"EXIT {self.EXIT} is on the logo")

        if self.ENTRY == self.EXIT:
            raise ValueError("ENTRY cannot be equal to EXIT")

        return self

    ERROR_MESSAGES: ClassVar[dict[str, str]] = {
        "int_parsing": "Must be an integer",
        "float_parsing": "Must be a float",
        "bool_parsing": "Must be a bool",
        "greater_than": "strictly more than {gt}",
        "greater_than_equal": "strictly more or equal to {ge}",
        "less_than_equal": "Must be inferior or equal to {le}",
        "missing": "Missed this field",
        "extra_forbidden": "Field unknown",
    }

    @classmethod
    def format_error(cls, error: Any) -> str:
        error_type: str = error["type"]
        loc: tuple[str, ...] = error["loc"]
        ctx: dict[str, Any] = error.get("ctx", {})

        if not loc:
            msg: str = error["msg"].replace("Value error, ", "")
            return f"  {msg}"

        field: str = loc[0]
        message: str = cls.ERROR_MESSAGES.get(error_type, error["msg"])

        for key, val in ctx.items():
            message = message.replace(f"{{{key}}}", str(val))

        return f"  Champ '{field}' : {message}"

    @staticmethod
    def receive_config(file: str) -> Optional["MazeGenerator"]:
        data: dict[str, Any] = {}
        try:
            with open(file, "r") as content:
                for line in content:
                    line = line.strip()
                    if not line or "=" not in line or line[0] == "#":
                        continue
                    key, value = line.split("=", 1)
                    data[key.strip()] = value.strip()
        except FileNotFoundError:
            print(f"Error: file '{file}' not found")
            sys.exit(1)

        try:
            config = MazeGenerator(**data)
            return config
        except ValidationError as e:
            errors = e.errors()
            print((f"{len(errors)} error(s) in the config file:\n"))
            for error in errors:
                print(MazeGenerator.format_error(error))
            return None

    @staticmethod
    def check_args() -> None:
        if len(sys.argv) != 2:
            print("Usage: python a_maze_ing.py config.txt")
            sys.exit(1)

    @staticmethod
    def take_config() -> Optional["MazeGenerator"]:
        MazeGenerator.check_args()
        config = MazeGenerator.receive_config(sys.argv[1])
        return config

    def run(self, seed: Optional[Any]) -> dict[str, Any]:
        metadata: dict[str, Any] = {}
        maze = Maze(
            self.HEIGHT,
            self.WIDTH,
            self.ENTRY,
            self.EXIT,
            self.PERFECT)

        if self.PERFECT:
            maze.create_perfect_maze(seed)
            metadata["maze"] = maze.grid
        else:
            maze.create_perfect_maze(seed)
            maze.create_imperfect_maze(seed)
            metadata["maze"] = maze.grid

        tree = create_dict(maze)
        path = bfs(tree, maze.start, maze.end)
        shortest = resolver(path, maze)
        metadata["path"] = shortest
        metadata["display"] = MazeDisplay(maze, shortest)
        metadata["output_file"] = self.OUTPUT_FILE
        metadata["entry"] = self.ENTRY
        metadata["exit"] = self.EXIT
        metadata["logo"] = maze.logo
        return metadata
