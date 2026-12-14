import math


def solve(seed, p_start, p_length):

    def decompose(i):
        i -= len(seed)
        N = math.ceil(((1 + 8 * i) ** 0.5 - 1) / 2)  # solution of i = N * (N + 1) / 2
        return N, (N * (N + 1)) // 2 - i

    def get_char(n):
        if n <= len(seed):
            return seed[n - 1]
        N, r = decompose(n)
        return get_char(N + r)

    return "".join(get_char(n) for n in range(p_start, p_start + p_length))


def part_1(text, example: bool = False):
    seed, *password = [line.split(": ")[1] for line in text.splitlines()]
    p_start, p_length = map(int, password)
    return solve(seed, p_start, p_length)


def part_2(text, example: bool = False):
    seed, *password = [line.split(": ")[1] for line in text.splitlines()]
    p_start, p_length = map(int, password)
    return solve(seed, p_start + 100_000_000_000_000, p_length)
