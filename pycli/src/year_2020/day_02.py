import re


PATTERN = re.compile(r"(?P<min>\d+)-(?P<max>\d+) (?P<letter>\w): (?P<string>\w+)")


def part_1(text, example: bool = False):
    result = 0
    for match in map(PATTERN.search, text.splitlines()):
        min_, max_, letter, string = match.groups()
        if int(min_) <= string.count(letter) <= int(max_):
            result += 1

    return result


def part_2(text, example: bool = False):
    result = 0
    for match in map(PATTERN.search, text.splitlines()):
        min_, max_, letter, string = match.groups()
        if (string[int(min_) - 1] == letter) ^ (string[int(max_) - 1] == letter):
            result += 1

    return result
