from itertools import combinations


def part_1(text, example: bool = False):
    lines = text.strip().splitlines()
    size = len(lines)
    trees_by_line = [
        {idx for idx, char in enumerate(line) if char == "#"} for line in lines
    ]
    return sum(
        (b - a < size - line_idx) and {a, b} <= trees_by_line[line_idx + b - a]
        for line_idx in range(size)
        for a, b in combinations(sorted(trees_by_line[line_idx]), 2)
    )


def part_2(text, example: bool = False):
    lines = text.strip().splitlines()
    size = len(lines)
    trees_by_line = [
        {idx for idx, char in enumerate(line) if char == "#"} for line in lines
    ]
    result = 0
    for x_a, trees in enumerate(trees_by_line):
        for y_a in trees:
            for x_b in range(x_a, size):
                for y_b in trees_by_line[x_b]:
                    if y_b <= y_a:
                        continue
                    x_c = x_a + y_b - y_a
                    y_c = y_a + x_a - x_b
                    x_d = x_b + y_b - y_a
                    y_d = y_b + x_a - x_b
                    if (x_c < size and y_c in trees_by_line[x_c]) and (
                        x_d < size and y_d in trees_by_line[x_d]
                    ):
                        result += 1

    return result
