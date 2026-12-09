def parse(button):
    button = button.strip("[]")
    if button == "bksp":
        return lambda val: val // 10
    if button == "oct":
        return lambda val: int(oct(val)[2:])

    match list(button):
        case [x]:
            func = lambda val: val * 10 + int(x)
        case ["*", x]:
            func = lambda val: val * int(x)
        case ["/", x]:
            func = lambda val: val // int(x)
        case [x, "-", ">", y]:
            func = lambda val: int(str(val).replace(x, y))
        case _:
            raise ValueError(button)
    return func


def part_1(text, example: bool = False):
    buttons = {button: parse(button) for button in text.split()}

    def apply(button, value):
        return buttons[button](value)

    values = {0}
    for _ in range(3):
        values = {apply(button, value) for value in values for button in buttons}
    return sum(values)


def part_2(text, example: bool = False):
    buttons = {button: parse(button) for button in text.split()}

    def apply(button, value):
        result = buttons[button](value)
        return result if result < 10_000 else value

    values = {0}
    all_values = set()
    while values:
        values = {apply(button, value) for value in values for button in buttons}
        values -= all_values
        all_values |= values

    return sum(all_values)
