import re
from collections import defaultdict, deque
from itertools import combinations

import networkx as nx
from pycli.src.grid import Vector2D


is_at = re.compile(r"(\w+) is at (-?\d+),(-?\d+)")
is_from = re.compile(r"(\w+) is ((?:-|\+)\d+),((?:-|\+)\d+) from (\w+)")
is_between = re.compile(r"(\w+) is between (\w+) and (\w+)")


def part_1(text, example: bool = False):
    instructions = text.splitlines()
    G = nx.DiGraph()
    positions = {}
    operations = {}
    for instruction in instructions:
        if "at" in instruction:
            node, x, y = is_at.match(instruction).groups()
            positions[node] = Vector2D(int(x), int(y))
            G.add_node(node, position=positions[node])

        elif "from" in instruction:
            target, x, y, source = is_from.match(instruction).groups()
            vec = Vector2D(int(x), int(y))
            G.add_edge(source, target, vec=vec)
            operations[target] = ("add", vec, source)
        elif "between" in instruction:
            target, s1, s2 = is_between.match(instruction).groups()
            G.add_edge(s1, target)
            G.add_edge(s2, target)
            operations[target] = ("half", s1, s2)

    SHOVEL = "SHOVEL"

    ordered = list(nx.dfs_postorder_nodes(G.reverse(copy=False), SHOVEL))
    subgraph = G.subgraph(ordered)

    # slower, more explicit
    # ordered = list(nx.topological_sort(G.subgraph(nx.ancestors(G, SHOVEL) | {SHOVEL})))
    for node in ordered:
        if node in positions:
            continue
        op, a, b = operations[node]
        if op == "add":
            positions[node] = a + positions[b]
        else:
            positions[node] = (positions[a] + positions[b]) // 2

    x, y = positions[SHOVEL]
    return f"{x},{y}"


def parse(instructions):
    from_positions = []
    translations = []
    in_between = []
    G = nx.Graph()
    for instruction in instructions:
        if "at" in instruction:
            node, x, y = is_at.match(instruction).groups()
            vec = Vector2D(int(x), int(y))
            from_positions.append([node, vec])

        elif "from" in instruction:
            target, x, y, source = is_from.match(instruction).groups()
            vec = Vector2D(int(x), int(y))
            G.add_edge(source, target)
            translations.append([target, source, vec])

        elif "between" in instruction:
            target, s1, s2 = is_between.match(instruction).groups()
            values = (target, *sorted([s1, s2]))
            in_between.append(list(values))
            G.add_edge(s2, target)
            G.add_edge(s1, target)

    subgraph = next(sub for sub in nx.connected_components(G) if "X" in sub)
    G = G.subgraph(subgraph)

    nodes = set(G)

    return [
        [t for t in ops if t[0] in nodes]
        for ops in (from_positions, translations, in_between)
    ]


# def remove_duplicates(positions, translations, in_between):
#     by_pair = {}
#     K = nx.Graph()
#     for group in in_between:
#         if any(
#             (pair := frozenset(_pair)) in by_pair for _pair in combinations(group, 2)
#         ):
#             existing = by_pair[frozenset(pair)]
#             diff = set(group) ^ set(existing)
#             if len(diff) == 2:
#                 K.add_edge(*diff)
#         else:
#             for pair in combinations(group, 2):
#                 by_pair[frozenset(pair)] = group

#     duplicates = list(nx.connected_components(K))
#     replacement_by_node = {
#         replaced: replacement
#         for replacement, *other in duplicates
#         for replaced in other
#     }

#     return [
#         list(
#             {
#                 tuple(replacement_by_node.get(item, item) for item in operation)
#                 for operation in ops
#             }
#         )
#         for ops in (positions, translations, in_between)
#     ]


def remove_duplicates(positions, translations, in_between):
    by_pair = {}
    duplicate_graph = nx.Graph()

    for group in in_between:
        for pair in combinations(group, 2):
            key = frozenset(pair)

            if key not in by_pair:
                by_pair[key] = group
                continue

            existing = by_pair[key]
            different = set(group) ^ set(existing)

            if len(different) == 2:
                duplicate_graph.add_edge(*different)

    replacement_by_node = {}

    for component in nx.connected_components(duplicate_graph):
        replacement, *duplicates = sorted(component)
        replacement_by_node.update(dict.fromkeys(duplicates, replacement))

    return [
        [
            tuple(replacement_by_node.get(item, item) for item in operation)
            for operation in operations
        ]
        for operations in (positions, translations, in_between)
    ]


"""
here:
* if we know M
* A->C = B->D
* M is between A and B
* N is between C and D
Then M->N = A->C so we can deduce N
A - | - M - | - B
|               |
|               |
v               v
C - | - N - | - D
"""


def infer_midpoint_translations(operations):
    translations_by_vector = defaultdict(set)
    midpoints_by_endpoints = defaultdict(set)
    for kind, *op in operations:
        if kind == "t":
            target, source, vec = op
            translations_by_vector[vec].add((source, target))
            translations_by_vector[-vec].add((target, source))
        elif kind == "b":
            midpoint, a, b = op
            midpoints_by_endpoints[frozenset((a, b))].add(midpoint)

    inferred = set()
    result = []

    for vec, translations in translations_by_vector.items():
        if len(translations) == 1:
            continue

        assert len(translations) == 2

        (a, c), (b, d) = translations
        sources = midpoints_by_endpoints.get(frozenset((a, b)), ())
        targets = midpoints_by_endpoints.get(frozenset((c, d)), ())
        for m in sources:
            for n in targets:
                if m == n:
                    continue
                if (m, n) in translations or (m, n, vec) in inferred:
                    continue
                result.append(["t", n, m, vec])
                inferred.add((m, n, vec))
                inferred.add((n, m, -vec))
    return result


def part_2(text, example: bool = False):
    instructions = text.splitlines()
    from_positions, translations, in_between = remove_duplicates(*parse(instructions))

    by_node = dict(from_positions)
    by_position = {v: k for k, v in by_node.items()}

    operations = deque(
        [*[["t", *t] for t in translations], *[["b", *t] for t in in_between]]
    )
    new_operations = infer_midpoint_translations(operations)
    operations.extendleft(new_operations)

    def apply_translation(translation):
        target, source, vec = translation
        if source in by_node:
            position = vec + by_node[source]
            return True, (target, position)

        elif target in by_node:
            position = by_node[target] - vec
            return True, (source, position)

        return False, ()

    def apply_in_between(operation):
        target, s1, s2 = operation
        values = {target, s1, s2}
        match len(values - by_node.keys()):
            case 2 | 3:
                return False, ()
            case 1:
                to_compute = (values - by_node.keys()).pop()
                if to_compute == target:
                    return True, (target, (by_node[s1] + by_node[s2]) // 2)

                elif to_compute == s1:
                    return True, (s1, by_node[target] * 2 - by_node[s2])

                else:
                    return True, (s2, by_node[target] * 2 - by_node[s1])

            case 0:
                return True, ()

    i = 0
    while operations:
        t, *op = operations.popleft()
        apply = apply_translation if t == "t" else apply_in_between
        resolved, change = apply(op)

        if resolved:
            if not change:
                continue
            node, position = change
            if position in by_position and by_position[position] != node:
                operations = deque(
                    [
                        tuple(
                            [
                                by_position[position] if item == node else item
                                for item in op
                            ]
                        )
                        for op in operations
                    ]
                )
                by_node[node] = position
            else:
                by_node[node] = position
                by_position[position] = node
        else:
            operations.append([t, *op])

        if "X" in by_node:
            print(i)
            x, y = by_node["X"]
            return f"{x},{y}"

        i += 1
