from collections import Counter
from itertools import pairwise


CHARS = {char: idx for idx, char in enumerate("roygbv")}


def part_1(text, example: bool = False):
    return sum(
        (CHARS[b] - CHARS[a]) % len(CHARS) or len(CHARS)
        for a, b in pairwise(f"r{text.strip()}")
    )


def part_2(text, example: bool = False):
    counter = Counter(f"r{text.strip()}")
    return sum(val - 1 for val in counter.values()) * len(CHARS) + sum(
        (CHARS[b] - CHARS[a]) % len(CHARS)
        for a, b in pairwise(
            sorted(counter, key=lambda val: CHARS[val] or len(CHARS), reverse=True)
        )
    )
