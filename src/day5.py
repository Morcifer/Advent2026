import logging
from collections import deque
from enum import Enum, auto

from src.utilities import load_data

logger = logging.getLogger(__name__)


DAY = 5


class Button(Enum):
    APPEND = auto(),
    MULTIPLY = auto(),
    DIVIDE = auto(),
    REPLACE = auto(),
    OCT = auto(),
    BACKSPACE = auto(),


ParsedType = tuple[Button, tuple[int, int], int | None]


def parser(s: list[str]) -> ParsedType:
    buttons = []
    for button_string in s:
        button_string = button_string.strip("[]")
        if button_string == "oct":
            buttons.append((Button.OCT, None)),
        elif button_string == "bksp":
            buttons.append((Button.BACKSPACE, None)),
        elif "*" in button_string:
            buttons.append((Button.MULTIPLY, int(button_string[1:])))
        elif "/" in button_string:
            buttons.append((Button.DIVIDE, int(button_string[1:])))
        elif "->" in button_string:
            values = button_string.split("->")
            buttons.append((Button.REPLACE, (int(values[0]), int(values[-1]))))
        else:
            buttons.append((Button.APPEND, int(button_string)))

    return buttons


def apply_button(number: int, button: ParsedType) -> int:
    button, digit = button
    match button:
        case Button.APPEND:
            new_number = number * 10 + digit
        case Button.MULTIPLY:
            new_number = number * digit
        case Button.DIVIDE:
            new_number = number // digit
        case Button.REPLACE:
            new_number = int(str(number).replace(str(digit[0]), str(digit[1])))
        case Button.OCT:
            new_number = int(str(oct(number)[2:]))
        case Button.BACKSPACE:
            new_number = number // 10
        case _:
            raise ValueError("You did something wrong.")

    if new_number > 9999:
        return number

    return new_number


def do_magic(data: list[ParsedType], press_limit: float) -> int:  # pylint: disable=unused-argument
    data = data[0]

    queue = deque()
    queue.append((0, press_limit))

    visited = set()

    while len(queue) > 0:
        (number, remaining) = queue.popleft()

        if (number, remaining) in visited:
            continue

        visited.add((number, remaining))

        if remaining == 0:
            continue

        for button in data:
            new_number = apply_button(number, button)
            queue.append((new_number, remaining - 1))

    possible_values = set([value for value, remaining in visited])

    return sum(possible_values)


def part_1(is_test: bool) -> int:
    data = load_data(DAY, parser, "data", is_test=is_test)
    return do_magic(data, 3)


def part_2(is_test: bool) -> int:
    data = load_data(DAY, parser, "data", is_test=is_test)
    return do_magic(data, float("inf"))
