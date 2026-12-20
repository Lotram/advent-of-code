from pycli.src.grid import DIRECTIONS, EAST, NORTH, SOUTH, WEST, Grid


DURATIONS = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}

ALLOWED_CHARS = {
    NORTH: {"|", "F", "7"},
    SOUTH: {"|", "J", "L"},
    EAST: {"-", "7", "J"},
    WEST: {"-", "F", "L"},
}


RESULT_BY_PAIR = {
    frozenset((NORTH, SOUTH)): "|",
    frozenset((NORTH, EAST)): "L",
    frozenset((NORTH, WEST)): "J",
    frozenset((WEST, EAST)): "-",
    frozenset((WEST, SOUTH)): "7",
    frozenset((EAST, SOUTH)): "F",
}


def score(grid):
    return sum(
        DURATIONS[value] * (1 + position.row + 1000 * position.col)
        for position, value in grid.flat_iter()
        if value in DURATIONS
    )


def guess(grid, position):
    values = {
        direction: grid.get(direction + position, "#") for direction in DIRECTIONS
    }

    opens = {
        direction
        for direction, allowed in ALLOWED_CHARS.items()
        if values[direction] in allowed
    }
    if len(opens) > 2:
        raise ValueError(position)

    if len(opens) == 2:
        return RESULT_BY_PAIR[frozenset(opens)]

    opens |= {
        direction
        for direction, allowed in ALLOWED_CHARS.items()
        if values[direction] == "."
    }

    if len(opens) < 2:
        raise ValueError(position)

    if len(opens) == 2:
        return RESULT_BY_PAIR[frozenset(opens)]

    return None


def fill(grid, candidates):
    new_positions = set()
    for position in candidates:
        if value := guess(grid, position):
            grid[position] = value
            new_positions.add(position)

    if new_positions:
        new_candidates = {
            position + direction
            for position in new_positions
            for direction in DIRECTIONS
            if grid.get(position + direction) == "."
        }
        fill(grid, new_candidates)


def part_1(text, example: bool = False):

    grid = Grid.from_text(text)
    fill(grid, set(grid.find_all(".")))
    return score(grid)


def part_2(text, example: bool = False):
    result = None
    return result
