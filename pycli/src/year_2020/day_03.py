from math import prod

from pycli.src.grid import Grid, Vector


def count(grid, vector):
    position = Vector(0, 0)
    result = 0
    while position.row < grid.row_size:
        result += grid[position] == "#"
        position += vector
        position = Vector(position.row, position.col % grid.col_size)

    return result


def part_1(text, example: bool = False):
    grid = Grid.from_text(text)
    return count(grid, Vector(1, 3))


def part_2(text, example: bool = False):
    grid = Grid.from_text(text)
    return prod(
        count(grid, vector)
        for vector in [
            Vector(1, 1),
            Vector(1, 3),
            Vector(1, 5),
            Vector(1, 7),
            Vector(2, 1),
        ]
    )
