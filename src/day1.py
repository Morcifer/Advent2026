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

    if largest:
        rule_of_three = counter.most_common(3)
    else:
        rule_of_three = counter.most_common()[-3:]

    ids = [key for key, value in rule_of_three]
    return math.prod(ids)


def part_1(is_test: bool) -> int:
    data = load_data(DAY, parser, "data", is_test=is_test)
    return do_magic(data, True)


def part_2(is_test: bool) -> int:
    data = load_data(DAY, parser, "data", is_test=is_test)
    return do_magic(data, False)
