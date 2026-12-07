import logging
from enum import Enum, auto
from functools import lru_cache

import z3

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


def do_magic(data: list[ParsedType], target: str) -> str:  # pylint: disable=unused-argument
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


def do_other_magic(data: list[ParsedType], target: str) -> str:
    solver = z3.Solver()

    variables_x = {}
    variables_y = {}

    for reference in data:
        for location in [reference[0], reference[2], reference[3]]:
            if location is not None and location not in variables_x:
                variables_x[location] = z3.Real(f"{location}_x")
                variables_y[location] = z3.Real(f"{location}_y")

    for reference in data:
        location = reference[0]
        rest = reference[1:]
        match rest[0]:
            case Reference.AT:
                coordinates = rest[1]
                solver.add(variables_x[location] == coordinates[0])
                solver.add(variables_y[location] == coordinates[1])
            case Reference.BETWEEN:
                location_1 = rest[1]
                location_2 = rest[2]
                solver.add(variables_x[location_1] + variables_x[location_2] == 2 * variables_x[location])
                solver.add(variables_y[location_1] + variables_y[location_2] == 2 * variables_y[location])
            case Reference.FROM:
                delta = rest[1]
                other_location = rest[2]

                solver.add(variables_x[other_location] + delta[0] == variables_x[location])
                solver.add(variables_y[other_location] + delta[1] == variables_y[location])

    solver.check()
    model = solver.model()
    return f"{model[variables_x[target]]},{model[variables_y[target]]}"

def part_1(is_test: bool) -> int:
    data = load_data(DAY, parser, "data", is_test=is_test)
    return do_magic(data, "SHOVEL")


def part_2(is_test: bool) -> int:
    data = load_data(DAY, parser, "data", is_test=is_test)
    return do_other_magic(data, "X")
