from .maze import Maze
from collections import deque


def create_dict(maze: Maze) -> dict:
    tree: dict = {}
    dir: list[str] = ["N", "S", "E", "W"]
    key = []
    for line in maze.grid:
        for cell in line:
            possible_path: list[Maze.Cell] = []
            key.append(cell)
            for d in dir:
                if cell.orientation[d] is False:
                    if d == "N":
                        x, y = cell.position
                        next = maze.get_cell(x, y - 1)
                    elif d == "S":
                        x, y = cell.position
                        next = maze.get_cell(x, y + 1)
                    elif d == "E":
                        x, y = cell.position
                        next = maze.get_cell(x + 1, y)
                    elif d == "W":
                        x, y = cell.position
                        next = maze.get_cell(x - 1, y)
                    possible_path.append(next.position)
            tree.update({cell.position: possible_path})
    return tree


def bfs(tree: dict, start: tuple, end: tuple) -> dict:
    visited = []
    resolution_zone = {}
    queue = deque([(start, 0)])

    while queue:
        node, level = queue.popleft()
        resolution_zone.update({node: level})

        if node not in visited:
            visited.append(node)

            for neighbor in tree[node]:
                if neighbor is end:
                    break
                if neighbor not in visited:
                    resolution_zone.update({neighbor: level})
                    queue.append((neighbor, level + 1))
    return dict(reversed(resolution_zone.items()))


def resolver(pa: dict, maze: Maze) -> list:
    x, y = maze.end
    current = maze.get_cell(x, y)

    path = [current.position]
    directions = ["N", "S", "E", "W"]

    while pa[(x, y)] != 0:
        for d in directions:
            if not current.orientation[d]:

                if d == "N":
                    nx, ny = x, y - 1
                elif d == "S":
                    nx, ny = x, y + 1
                elif d == "E":
                    nx, ny = x + 1, y
                elif d == "W":
                    nx, ny = x - 1, y

                if (nx, ny) in pa and pa[(nx, ny)] == pa[(x, y)] - 1:
                    x, y = nx, ny
                    current = maze.get_cell(x, y)
                    path.append(current.position)
                    break

    path.reverse()
    return path
