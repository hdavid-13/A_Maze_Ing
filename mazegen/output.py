def binary_to_hexa(binaries: list[list]) -> str:
    output = ""
    for row in binaries:
        for cell in row:
            decimal_value = int(cell, 2)
            output += format(decimal_value, "X")
        output += "\n"
    return output


def seed(metadata: dict) -> list:
    binaries: list = []
    for i, row in enumerate(metadata["maze"]):
        binaries.append([])
        for cell in row:
            c = cell.orientation
            cell_value = (
                int(c["N"] << 0)
                | int(c["E"] << 1)
                | int(c["S"] << 2)
                | int(c["W"] << 3)
            )
            binaries[i].append(format(cell_value, "04b"))

    return binaries


def path(metadata: dict) -> str:
    ex, ey = metadata["entry"]
    xx, xy = metadata["exit"]
    return f"{ex},{ey} \n{xx},{xy}"


def output(metadata: dict) -> None:

    if metadata:
        path(metadata)
        ln = len(metadata["path"])
        direction: str = ""
        for i in range(ln - 1):
            current = metadata["path"][i]
            next: tuple[int, int] = metadata["path"][i + 1]
            if next[0] == current[0] - 1:
                direction += "W"
            elif next[0] == current[0] + 1:
                direction += "E"
            elif next[1] == current[1] - 1:
                direction += "N"
            elif next[1] == current[1] + 1:
                direction += "S"

        doors = path(metadata)
        ln = len(metadata["output_file"])
        if ln == 0:
            file_name = "maze.txt"
        else:
            file_name = metadata["output_file"]

        try:
            file = open(file_name, "w")
            file.write(f"{binary_to_hexa(seed(metadata))}\n")
            file.write(f"{doors}\n")
            file.write(direction)
            file.close()
        except Exception as e:
            print(e)
