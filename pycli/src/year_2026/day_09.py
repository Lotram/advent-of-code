from collections.abc import Iterator

from pycli.src.grid import DIRECTIONS, EAST, NORTH, SOUTH, WEST, Grid, Vector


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

DIRECTIONS_BY_CHAR = {char: directions for directions, char in RESULT_BY_PAIR.items()}


class Mainboard:
    def __init__(self, text):
        self.grid = Grid.from_text(text)
        self.fill(set(self.grid.find_all(".")))

    def score(self):
        return sum(
            DURATIONS[value] * (1 + position.row + 1000 * position.col)
            for position, value in self.grid.flat_iter()
            if value in DURATIONS
        )

    def possible_chars(self, position: Vector, values: dict[Vector, str]) -> list[str]:
        neighbours = {
            direction: self.get_val(values, position + direction)
            for direction in DIRECTIONS
        }
        required = {d for d, value in neighbours.items() if value in ALLOWED_CHARS[d]}
        unknown = {d for d, value in neighbours.items() if value == "."}
        return [
            char
            for directions, char in RESULT_BY_PAIR.items()
            if required <= directions <= required | unknown
        ]

    def fill(self, candidates):
        new_positions = set()
        for position in candidates:
            chars = self.possible_chars(position, {})
            if len(chars) == 1:
                self.grid[position] = chars[0]
                new_positions.add(position)

        if new_positions:
            new_candidates = {
                position + direction
                for position in new_positions
                for direction in DIRECTIONS
                if self.grid.get(position + direction) == "."
            }
            self.fill(new_candidates)

    def get_val(self, values, position):
        return values.get(position, self.grid.get(position, "#"))

    def find_end_of_chain(self, position: Vector, coming_from: Vector):
        char = self.grid[position]
        chars = {position}
        while char != ".":
            direction = set(DIRECTIONS_BY_CHAR[char] - {coming_from}).pop()
            position += direction
            chars.add(position)
            char = self.grid[position]
            coming_from = -direction

        return position, coming_from, chars

    def find_chain(self, position):
        char = self.grid[position]
        directions = DIRECTIONS_BY_CHAR[char]
        (*a, chars_1), (*b, chars_2) = [
            self.find_end_of_chain(position, direction) for direction in directions
        ]
        chars = chars_1 | chars_2
        return tuple(a), tuple(b), chars

    def find_chains(self):
        positions = {key for key, val in self.grid.flat_iter() if val not in {"#", "."}}
        other_end = {}
        while positions:
            position = positions.pop()
            a, b, chars = self.find_chain(position)
            positions -= chars
            other_end[a] = b
            other_end[b] = a

        self.other_end = other_end

    def find_group(self, position: Vector) -> set[Vector]:
        group = {position}
        to_visit = [position]
        while to_visit:
            for neighbour, value in self.grid.neighbours(to_visit.pop()):
                if value == "." and neighbour not in group:
                    group.add(neighbour)
                    to_visit.append(neighbour)

        return group

    def find_groups(self) -> list[set[Vector]]:
        positions = set(self.grid.find_iter("."))
        groups = []
        while positions:
            position = positions.pop()
            group = self.find_group(position)
            positions -= group
            groups.append(group)

        return groups

    def closes_loop(
        self, start: Vector, values: dict[Vector, str], to_find: int
    ) -> bool:
        position = start
        length = 1
        direction = next(iter(DIRECTIONS_BY_CHAR[values[start]]))
        while True:
            if (position, direction) in self.other_end:
                (position, coming_from) = self.other_end[(position, direction)]

            else:
                position += direction
                coming_from = -direction

            if position == start:
                return length < to_find

            if position not in values:
                return False
            length += 1
            (direction,) = DIRECTIONS_BY_CHAR[values[position]] - {coming_from}

    def group_candidates(self, group: set[Vector]) -> Iterator[dict[Vector, str]]:
        to_find = len(self.grid.find_all("."))

        def backtrack(
            values: dict[Vector, str], remaining: list[Vector]
        ) -> Iterator[dict[Vector, str]]:
            if not remaining:
                yield values
                return

            position, *next_positions = remaining
            for char in self.possible_chars(position, values):
                new_values = {**values, position: char}
                if not self.closes_loop(position, new_values, to_find):
                    yield from backtrack(new_values, next_positions)

        # In reading order, the neighbours above and on the left are already filled
        yield from backtrack({}, sorted(group))


def part_1(text, example: bool = False):
    return Mainboard(text).score()


def part_2(text, example: bool = False):
    mainboard = Mainboard(text)

    while mainboard.grid.find_all("."):
        mainboard.find_chains()
        groups = mainboard.find_groups()

        for group in sorted(groups, key=len):
            candidates = list(mainboard.group_candidates(group))
            if len(candidates) == 1:
                for position, char in candidates[0].items():
                    mainboard.grid[position] = char

    mainboard.grid.print()
    return mainboard.score()
