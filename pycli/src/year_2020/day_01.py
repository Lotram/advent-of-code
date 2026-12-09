from itertools import combinations
from math import prod


def solve(text, n):
    numbers = list(map(int, text.splitlines()))
    for _tuple in combinations(numbers, n):
        if sum(_tuple) == 2020:
            return prod(_tuple)

    raise RuntimeError("no match found")


def part_1(text, example: bool = False):
    return solve(text, 2)


def part_2(text, example: bool = False):
    return solve(text, 3)
