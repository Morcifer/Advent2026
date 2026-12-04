import logging

from src.utilities import load_data, flatten

logger = logging.getLogger(__name__)


DAY = 4

ParsedType = str


def parser(s: list[str]) -> ParsedType:
    return s[0]


def do_magic_once(data: ParsedType) -> int:
    for size in range(1, len(data) + 1):
        option = ["?"] * size
        success = True  # Amusingly enough, this setup is faster than one without

        for letter_index, letter in enumerate(data):
            if letter == "?":
                continue

            pattern_letter = option[letter_index % size]

            if pattern_letter == letter:
                continue

            if pattern_letter == "?":
                option[letter_index % size] = letter
                continue

            success = False
            break

        if success:
            return size

    raise ValueError("No magic happened, you must have messed up the spell!")


def do_magic(data: list[ParsedType]) -> int:  # pylint: disable=unused-argument
    return sum(map(do_magic_once, data))


def part_1(is_test: bool) -> int:
    data = load_data(DAY, parser, "data", is_test=is_test)
    return do_magic(data)


def part_2(is_test: bool) -> int:
    data = load_data(DAY, parser, "data", is_test=is_test)
    return do_magic(["".join(data)])
