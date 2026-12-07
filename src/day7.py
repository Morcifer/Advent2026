import logging
from enum import Enum, auto
from functools import lru_cache

from src.utilities import load_data

logger = logging.getLogger(__name__)


DAY = 7


class Reference(Enum):
    AT = auto()
    FROM = auto()
    BETWEEN = auto()

Coordinate = tuple[int, int]
ParsedType = tuple[str, Reference, Coordinate | str | None, str | None]


def parser(s: list[str]) -> ParsedType:
    location = s[0]

    match s[2]:
        case "at":
            coordinates = s[3].split(",")
            return location, Reference.AT, (int(coordinates[0]), int(coordinates[1])), None
        case "between":
            return location, Reference.BETWEEN, s[-3], s[-1]
        case _:  # from
            delta = s[2].split(",")
            return location, Reference.FROM, (int(delta[0]), int(delta[1])), s[-1]


def do_magic(data: list[ParsedType], target: str) -> int:  # pylint: disable=unused-argument
    references = {r[0]: r[1:] for r in data}

    @lru_cache
    def find_location(location: str) -> Coordinate:
        reference = references[location]
        match reference[0]:
            case Reference.AT:
                return reference[1]
            case Reference.BETWEEN:
                location_1 = find_location(reference[1])
                location_2 = find_location(reference[2])
                return (location_1[0] + location_2[0]) // 2, (location_1[1] + location_2[1]) // 2
            case Reference.FROM:
                location = find_location(reference[2])
                delta = reference[1]
                return location[0] + delta[0], location[1] + delta[1]

    coordinates = find_location(target)

    return f"{coordinates[0]},{coordinates[1]}"


def part_1(is_test: bool) -> int:
    data = load_data(DAY, parser, "data", is_test=is_test)
    return do_magic(data, "SHOVEL")


def part_2(is_test: bool) -> int:
    data = load_data(DAY, parser, "data", is_test=is_test)
    return do_magic(data, "X")
