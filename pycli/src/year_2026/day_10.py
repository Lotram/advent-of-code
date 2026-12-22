import math
from functools import partial
from itertools import combinations

from pycli.src.dijkstra import a_star, dijkstra
from pycli.src.grid import DIRECTIONS, Grid


def parse(text):
    regions = text.split("\n\n")
    all_subgrids = []
    for region in regions:
        grid = Grid.from_text(region).transpose()
        subgrids = []
        first_row = 0
        for idx, row in enumerate(list(grid.rows)[1:], 1):
            if all(row == "#"):
                subgrids.append(Grid(grid[first_row : idx + 1]).transpose())
                first_row = idx

        all_subgrids.append(subgrids)
    return all_subgrids


def get_grid_neighbours(node, grid):
    return [(n, 1) for n, val in grid.neighbours(node) if val != "#"]


def solve(all_subgrids):

    return math.prod(
        sum(
            dijkstra(
                grid.find("@"),
                grid.find("S").__eq__,
                partial(get_grid_neighbours, grid=grid),
            )[0]
            for grid in grids
        )
        for grids in all_subgrids
    )


def part_1(text, example: bool = False):
    all_subgrids = parse(text)

    result = solve(all_subgrids)
    return result


def get_neighbours(node, grids):
    for direction in DIRECTIONS:
        new_positions = tuple(
            (
                position + direction
                if grids[idx][position + direction] != "#"
                else position
            )
            for idx, position in enumerate(node)
        )
        if node != new_positions:
            yield (new_positions, 1)


# own solution
def part_2(text, example: bool = False):
    all_subgrids = parse(text)

    result = 1

    for grids in all_subgrids:
        result *= max(
            dijkstra(
                tuple(grid.find("@") for grid in _grids),
                tuple(grid.find("S") for grid in _grids).__eq__,
                partial(get_neighbours, grids=_grids),
            )[0]
            # get the max value for any group of 4 robots, as the 12-robot example cannot
            # work otherwise
            for _grids in combinations(grids, min(4, len(grids)))
        )

    return result


########################## AI assisted solution to find the right A* heuristic ##########################


def part_2(text, example: bool = False):
    all_subgrids = parse(text)

    def heuristic(node, distances):
        return max(
            robot_distances[position]
            for robot_distances, position in zip(distances, node)
        )

    result = 1

    for grids in all_subgrids:
        distances = [
            dijkstra(
                grid.find("S"),
                lambda _: False,
                partial(get_grid_neighbours, grid=grid),
                return_all=True,
            )
            for grid in grids
        ]
        result *= a_star(
            tuple(grid.find("@") for grid in grids),
            tuple(grid.find("S") for grid in grids).__eq__,
            partial(get_neighbours, grids=grids),
            heuristic=partial(heuristic, distances=distances),
        )[0]

    return result
