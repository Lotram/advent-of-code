from itertools import repeat

import numpy as np
from networkx import Graph
from pycli.src.dijkstra import dijkstra


def build_graph(text):
    edges = []

    for line in text.splitlines():
        start, ends = line.split("-")
        for end in ends.split(","):
            edges.append((start, end))

    graph = Graph(edges)
    return graph, lambda val: zip(graph.neighbors(val), repeat(1))


def part_1(text, example: bool = False):
    graph, get_neighbour_func = build_graph(text)
    starts = [node for node in graph.nodes if graph.degree(node) == 2]
    size = len(graph) ** 0.5 - 1
    candidates = set(graph.nodes)
    while len(candidates) > 1:
        start = starts.pop()
        result = dijkstra(
            start,
            # we could stop when we've seen all nodes at distance >= size
            lambda current: False,
            get_neighbour_func,
            True,
        )
        candidates &= {node for node, distance in result.items() if distance == size}
    return candidates.pop()


def part_2(text, example: bool = False):

    graph, get_neighbour_func = build_graph(text)
    size = len(graph) ** 0.5 - 1

    starts = [node for node in graph.nodes if graph.degree(node) == 2]
    P = starts.pop()
    Q = starts.pop()
    distance = dijkstra(P, Q.__eq__, get_neighbour_func)[0]
    if distance == 2 * size:
        Q = starts.pop()

    # find the distance to 2 consecutive corners, then deduce coordinates in the basis
    # defined by those corners
    def get_coordinates(node):
        d_P = dijkstra(P, node.__eq__, get_neighbour_func)[0]
        d_Q = dijkstra(Q, node.__eq__, get_neighbour_func)[0] - size

        return np.array([int((d_P - d_Q) / 2), int((d_P + d_Q) / 2)])

    # given coordinates in a basis B with a given origin (P here),
    # and 3 coordinates in other basis C
    # we must find the coordinates of another point in C
    # coordinates in basis B
    X1 = get_coordinates("1")
    X2 = get_coordinates("2")
    X3 = get_coordinates("3")

    # coordinates in basis C
    Y1 = np.array([11, 20]) if example else np.array([47, 30])
    Y2 = np.array([10, 22]) if example else np.array([29, 59])
    Y3 = np.array([12, 20]) if example else np.array([56, 35])

    DB = np.column_stack((X2 - X1, X3 - X1))  # diff matrix in B
    DC = np.column_stack((Y2 - Y1, Y3 - Y1))  # diff matrix in C

    M = DC @ np.linalg.inv(DB)

    # translation
    t = Y1 - M @ X1

    X_2026 = get_coordinates("2026")
    x, y = map(int, M @ X_2026 + t)
    return f"{x},{y}"
