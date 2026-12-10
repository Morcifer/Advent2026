import logging
import math
from collections import deque
from enum import Enum, auto
from queue import PriorityQueue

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


def find_single_robot_distance(region: ParsedType, robot_coordinates: tuple[int, int]) -> int:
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
            return steps

        visited.add(robot_coordinates)

        if coordinates_value == "#":
            continue

        # The coordinate_values is "."
        for neighbour in [direction.get_neighbor((robot_coordinates)) for direction in Direction.get_directions()]:
            queue.append((neighbour, steps + 1))

    raise ValueError("We should have managed to find shelter by now!")

def find_instructions(region: ParsedType) -> tuple[list[tuple[int, int]], dict[tuple[int, int], int]]:
    robots: list[tuple[int, int]] = []
    all_to_shelter: dict[tuple[int, int], int] = {}

    for row_index, row in enumerate(region):
        for column_index, char in enumerate(row):
            if char == "@":
                robots.append((row_index, column_index))

            if char != "#":
                all_to_shelter[(row_index, column_index)] = -1

    for coordinates in all_to_shelter.keys():
        all_to_shelter[coordinates] = find_single_robot_distance(region, coordinates)

    return robots, all_to_shelter


class Node:
    def __init__(self, state: tuple[tuple[int, int]], steps: int, heuristic: int):
        self.state = state  # Current state
        self.g_score = steps  # Cost from start node to this node
        self.h_score = heuristic  # Heuristic estimate of cost to goal

    # Compare nodes based on total cost (cost + heuristic)
    def __lt__(self, other):
        return self.f_score < other.f_score

    @property
    def f_score(self):
        return self.g_score + self.h_score

def find_other_instructions(region: ParsedType) -> int:
    robot_coordinates, distances_to_shelter = find_instructions(region)
    queue = PriorityQueue()  # list[coordinates] (ordered by id), instruction length, last direction
    visited = set()  # tuples of robot coordinates
    g_score = dict()

    new_node = Node(
        state=tuple(robot_coordinates),
        steps=0,
        heuristic=max(distances_to_shelter[robot] for robot in robot_coordinates)
    )

    queue.put((new_node.f_score, new_node))

    while queue.qsize() > 0:
        value, node = queue.get()
        robot_coordinates = node.state
        steps = node.g_score

        if robot_coordinates in visited:
            continue

        if all(get_value_from_region(region, coordinates) == "S" for coordinates in robot_coordinates):
            return steps

        visited.add(robot_coordinates)
        g_score[robot_coordinates] = steps

        # The coordinate_values is "."
        for direction in Direction.get_directions():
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
                new_node = Node(
                    state=tuple(new_robot_coordinates),
                    steps=steps + 1,
                    heuristic=max(distances_to_shelter[robot] for robot in new_robot_coordinates)
                )

                tentative_g_score = steps + 1
                if tentative_g_score < g_score.get(new_robot_coordinates, float("inf")):
                    g_score[new_robot_coordinates] = tentative_g_score
                    queue.put((new_node.f_score, new_node))

    raise ValueError("I didn't manage to find a solution, I'm sad")


def do_magic(data: list[ParsedType]) -> int:  # pylint: disable=unused-argument
    results = []
    for region in data:
        robots, distances_to_shelter = find_instructions(region)
        results.append(sum(distances_to_shelter[robot] for robot in robots))

    return math.prod(results)


def do_other_magic(data: list[ParsedType]) -> int:  # pylint: disable=unused-argument
    return math.prod([find_other_instructions(region) for region in data])


def part_1(is_test: bool) -> int:
    data = load_data(DAY, parser, "data", is_test=is_test, cluster_at_empty_line=True)
    return do_magic(data)


def part_2(is_test: bool) -> int:
    data = load_data(DAY, parser, "data", is_test=is_test, cluster_at_empty_line=True)
    return do_other_magic(data)
