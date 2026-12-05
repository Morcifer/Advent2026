import logging
from enum import Enum, auto

from src.utilities import load_data

logger = logging.getLogger(__name__)


DAY = 5


class Button(Enum):
    APPEND = auto(),
    MULTIPLY = auto(),
    DIVIDE = auto(),
    REPALCE = auto(),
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
            buttons.append((Button.REPALCE, (int(values[0]), int(values[-1]))))
        else:
            buttons.append((Button.APPEND, int(button_string)))

    return buttons


def apply_button(number: int, button: ParsedType) -> int:
    button, digit = button
    match button:
        case Button.APPEND:
            return number * 10 + digit
        case Button.MULTIPLY:
            return number * digit
        case Button.DIVIDE:
            return int(number // digit)
        case Button.REPALCE:
            return int(str(number).replace(str(digit[0]), str(digit[1])))
        case Button.OCT:
            return int(str(oct(number)[2:]))
        case Button.BACKSPACE:
            return number // 10


def do_magic(data: list[ParsedType]) -> int:  # pylint: disable=unused-argument
    data = data[0]

    possible_values = set()
    for possible_button_1 in data:
        number_1 = apply_button(0, possible_button_1)
        if number_1 in possible_values:
            continue

        possible_values.add(number_1)

        for possible_button_2 in data:
            number_2 = apply_button(number_1, possible_button_2)
            if number_2 in possible_values:
                continue

            possible_values.add(number_2)

            for possible_button_3 in data:
                number_3 = apply_button(number_2, possible_button_3)
                if number_3 in possible_values:
                    continue

                possible_values.add(number_3)

    print(possible_values)
    return sum(possible_values)


def part_1(is_test: bool) -> int:
    data = load_data(DAY, parser, "data", is_test=is_test)
    return do_magic(data)


def part_2(is_test: bool) -> int:
    data = load_data(DAY, parser, "data", is_test=is_test)
    return do_magic(data)
