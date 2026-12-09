import math
from collections import Counter
from operator import itemgetter


def part_1(text, example: bool = False):
    return math.prod(val for val, _ in Counter(map(int, text.split())).most_common(3))


def part_2(text, example: bool = False):
    elements = sorted(Counter(map(int, text.split())).items(), key=itemgetter(1))
    return math.prod(val for val, _ in elements[:3])
