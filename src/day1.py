import logging
import math

from collections import Counter

from src.utilities import load_data

logger = logging.getLogger(__name__)


DAY = 1

ParsedType = tuple[int]


def parser(s: list[str]) -> ParsedType:
    return int(s[0])


def do_magic(data: list[ParsedType], largest: bool) -> int:
    counter = Counter(data)
    sorted_counter = sorted(counter.items(), key=lambda i: i[1], reverse=largest)
    return sorted_counter[0][0] * sorted_counter[1][0] * sorted_counter[2][0]


def part_1(is_test: bool) -> int:
    data = load_data(DAY, parser, "data", is_test=is_test)
    return do_magic(data, True)


def part_2(is_test: bool) -> int:
    data = load_data(DAY, parser, "data", is_test=is_test)
    return do_magic(data, False)
