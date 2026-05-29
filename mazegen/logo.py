LOGO = ["X   XXX", "X     X", "XXX XXX", "  X X  ", "  X XXX"]


def get_logo_cells(width: int, height: int) -> set[tuple[int, int]]:
    logo_w = len(LOGO[0])
    logo_h = len(LOGO)
    start_x = (width - logo_w) // 2
    start_y = (height - logo_h) // 2

    cells = set()
    for y, row in enumerate(LOGO):
        for x, cell in enumerate(row):
            if cell == "X":
                cells.add((start_x + x, start_y + y))
    return cells
