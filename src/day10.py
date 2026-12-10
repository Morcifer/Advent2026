import logging
import math
from collections import deque
from enum import Enum, auto
from unittest import case

from black.trans import defaultdict

from day9 import Direction
from src.utilities import load_data

logger = logging.getLogger(__name__)


DAY = 10

ParsedType = list[str]


def parser(s: list[list[str]]) -> ParsedType:
    return [s[0] for s in s if s[0] != ""]


class Direction(Enum):
    UP = auto()
    DOWN = auto()
    LEFT = auto()
    RIGHT = auto()

    @classmethod
    def get_directions(cls)-> list[Direction]:
        return [
            Direction.UP,
            Direction.DOWN,
            Direction.LEFT,
            Direction.RIGHT,
        ]

    def get_neighbor(self, coordinate: tuple[int, int]) -> tuple[int, int]:
        match self:
            case Direction.UP:
                return (coordinate[0] - 1, coordinate[1])
            case Direction.DOWN:
                return (coordinate[0] + 1, coordinate[1])
            case Direction.LEFT:
                return (coordinate[0], coordinate[1] - 1)
            case Direction.RIGHT:
                return (coordinate[0], coordinate[1] + 1)

    def opposite(self) -> Direction:
        match self:
            case Direction.UP:
                return Direction.DOWN
            case Direction.DOWN:
                return Direction.UP
            case Direction.LEFT:
                return Direction.RIGHT
            case Direction.RIGHT:
                return Direction.LEFT


def get_value_from_region(region: list[str], coordinates: tuple[int, int]) -> str | None:
    if coordinates[0] < 0 or coordinates[0] >= len(region):
        return None

    if coordinates[1] < 0 or coordinates[1] >= len(region[0]):
        return None

    return region[coordinates[0]][coordinates[1]]


def find_instructions(region: ParsedType) -> int:
    robots = {}
    robot_result = {}

    for row_index, row in enumerate(region):
        for column_index, char in enumerate(row):
            if char == "@":
                robots[len(robots)] = (row_index, column_index)

    for robot_id, robot_coordinates in robots.items():
        queue = deque()  # coordinates, instruction length
        visited = set()

        queue.append((robot_coordinates, 0))

        while len(queue) > 0:
            robot_coordinates, steps = queue.popleft()

            coordinates_value = get_value_from_region(region, robot_coordinates)

            if coordinates_value is None:
                raise ValueError("We shouldn't be able to get off the map")

            if robot_coordinates in visited:
                continue

            if coordinates_value == "S":
                robot_result[robot_id] = steps
                break

            visited.add(robot_coordinates)

            if coordinates_value == "#":
                continue

            # The coordinate_values is "."
            for neighbour in [direction.get_neighbor((robot_coordinates)) for direction in Direction.get_directions()]:
                queue.append((neighbour, steps + 1))

    return sum(robot_result.values())


def find_other_instructions(region: ParsedType) -> int:
    print("Solving region")
    robot_coordinates = []

    for row_index, row in enumerate(region):
        for column_index, char in enumerate(row):
            if char == "@":
                robot_coordinates.append((row_index, column_index))

    queue = deque()  # list[coordinates] ordered by id, instruction length, last direction
    visited = set()  # tuples of robot coordinates

    queue.append((tuple(robot_coordinates), 0, None))

    max_steps = 0

    while len(queue) > 0:
        robot_coordinates, steps, last_direction = queue.popleft()

        if steps > max_steps:
            print(f"Up to {steps} steps now, queue is of length {len(queue)}")
            max_steps = steps

        if robot_coordinates in visited:
            continue

        if all(get_value_from_region(region, coordinates) == "S" for coordinates in robot_coordinates):
            return steps

        visited.add(robot_coordinates)

        # The coordinate_values is "."
        for direction in Direction.get_directions():
            if direction.opposite() == last_direction:
                continue

            new_robot_coordinates = []

            for coordinates in robot_coordinates:
                new_coordinates = direction.get_neighbor(coordinates)
                new_value = get_value_from_region(region, new_coordinates)
                if new_value == "#":
                    new_robot_coordinates.append(coordinates)
                else:
                    new_robot_coordinates.append(new_coordinates)

            new_robot_coordinates = tuple(new_robot_coordinates)

            if new_robot_coordinates != robot_coordinates:
                queue.append((new_robot_coordinates, steps + 1, direction))

    raise ValueError("I didn't manage to find a solution, I'm sad")


def do_magic(data: list[ParsedType]) -> int:  # pylint: disable=unused-argument
    return math.prod(find_instructions(region) for region in data)


def do_other_magic(data: list[ParsedType]) -> int:  # pylint: disable=unused-argument
    return math.prod(find_other_instructions(region) for region in data)


def part_1(is_test: bool) -> int:
    data = load_data(DAY, parser, "data", is_test=is_test, cluster_at_empty_line=True)
    return do_magic(data)


def part_2(is_test: bool) -> int:
    data = load_data(DAY, parser, "data", is_test=is_test, cluster_at_empty_line=True)
    return do_other_magic(data)
