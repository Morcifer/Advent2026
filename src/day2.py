import logging
from collections import Counter

from src.utilities import load_data

logger = logging.getLogger(__name__)


DAY = 2

RAINBOW = "roygbv"
RAINBOW_INDEXES = {color: index for index, color in enumerate(RAINBOW)}

ParsedType = list[str]


def parser(s: list[str]) -> ParsedType:
    return list(s[0])


def do_magic(data: ParsedType) -> int:  # pylint: disable=unused-argument
    distance = 0
    current_index = 0

    for waypoint in data:
        new_index = RAINBOW_INDEXES[waypoint]

        if new_index <= current_index:
            distance += 6 - current_index + new_index
        else:
            distance += new_index - current_index

        current_index = new_index
    return distance


def part_1(is_test: bool) -> int:
    data = load_data(DAY, parser, "data", is_test=is_test)
    return do_magic(data[0])


def part_2(is_test: bool) -> int:
    data = load_data(DAY, parser, "data", is_test=is_test)

    counter = Counter(data[0])
    repeats_distance = 6 * (sum(counter.values()) - len(counter))

    sorted_non_repeats = sorted(
        list(counter.keys()),
        key=lambda w: (RAINBOW_INDEXES[w] == 0, RAINBOW_INDEXES[w]),
        reverse=True,
    )

    return do_magic(sorted_non_repeats) + repeats_distance
