CHARS = set("roygbv")


class Mismatch(Exception):
    pass


def solve(line):
    chars = set()
    positions = []
    cursor = 0

    for char in line.strip("?"):
        if char == "\n":
            continue

        if char in CHARS:
            chars.add(char)
            positions.append((char, cursor))

        cursor += 1

    if len(chars) <= 1:
        return 1

    for length in range(len(chars), cursor + 1):
        values = {}
        try:
            for char, position in positions:
                value = position % length
                if value in values and values[value] != char:
                    raise Mismatch()

                values[value] = char

        except Mismatch:
            continue

        else:
            return length

    raise ValueError(line)


def part_1(text, example: bool = False):
    return sum(solve(line) for line in text.strip().splitlines())


def part_2(text, example: bool = False):
    return solve(text)
