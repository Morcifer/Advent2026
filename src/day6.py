import logging
import math
from collections import defaultdict

from src.utilities import load_data

logger = logging.getLogger(__name__)


DAY = 6

ParsedType = tuple[str, list[str]]


def parser(s: list[str]) -> ParsedType:
    connection = s[0].split("-")
    return connection[0], connection[1].split(",")


def assemble_puzzle(data: list[ParsedType]) -> list[list[str]]:
    connected = defaultdict(list)
    for from_light, to_lights in data:
        for to_light in to_lights:
            connected[from_light].append(to_light)
            connected[to_light].append(from_light)

    corners = []
    edges = []

    for from_light, to_lights in connected.items():
        if len(to_lights) == 2:
            corners.append(from_light)
        elif len(to_lights) == 3:
            edges.append(from_light)

    # Assuming a fully connected graph (which it seems to be), we need to find the light with a min distance of A/2
    # to lights that only have 3 light... oh, it's like a puzzle! Find a corner, then work your way row by row...
    size = int(math.sqrt(len(connected)))
    puzzle = [[0 for _ in range(size)] for _ in range(size)]
    placed = set()
    first_in_row = [0 for _ in range(size)]

    corner = next(piece for piece, neighbours in connected.items() if len(neighbours) == 2)
    puzzle[0][0] = corner
    first_in_row[0] = corner

    placed.add(corner)

    for row in range(0, size):
        first = first_in_row[row]
        neighbours = [piece for piece in connected[first] if piece not in placed]
        next_row_edge = min(
            neighbours,
            key=lambda piece: len(connected[piece]),
        )

        # Tackle the one for the next row, assuming there is a next row
        if row != size - 1:
            puzzle[row + 1][0] = next_row_edge
            first_in_row[row + 1] = next_row_edge
            placed.add(next_row_edge)

        next_piece = next(neighbour for neighbour in neighbours if neighbour not in placed)

        for column in range(1, size):
            puzzle[row][column] = next_piece
            placed.add(next_piece)

            if column == size - 1:
                # We're done with this row
                continue

            neighbours = [piece for piece in connected[next_piece] if piece not in placed]
            # The next piece is always the one with a connection in the row on top,
            # unless there's no row on top.
            if row == 0:
                next_piece = min(
                    neighbours,
                    key=lambda piece: len(
                        [other_neighbour for other_neighbour in connected[piece] if other_neighbour not in placed]),
                )
            else:
                next_piece = next(
                    neighbour for neighbour in neighbours if puzzle[row - 1][column + 1] in connected[neighbour]
                )

    return puzzle

def do_magic(data: list[ParsedType]) -> int:  # pylint: disable=unused-argument
    puzzle = assemble_puzzle(data)
    size = len(puzzle)

    return puzzle[(size - 1) // 2][(size - 1) // 2]


def rotate(puzzle: list[list[str]]) -> list[list[str]]:
    return list(zip(*puzzle[::-1]))

def mirror_right_left(puzzle: list[list[str]]) -> list[list[str]]:
    return list([list(reversed(row)) for row in puzzle])

def mirror_up_down(puzzle: list[list[str]]) -> list[list[str]]:
    return list(reversed(puzzle))

def find(puzzle: list[list[str]], piece: str) -> tuple[int, int]:
    for row in range(len(puzzle)):
        for column in range(len(puzzle)):
            if puzzle[row][column] == piece:
                return column, row

    return -1, -1

def do_other_magic(
    data: list[ParsedType],
    known_coordinates: dict[str, tuple[int, int]],
    target_id: str,
) -> str:
    puzzle = assemble_puzzle(data)

    for _ in range(4):
        puzzle = rotate(puzzle)

        for _ in range(2):
            puzzle = mirror_right_left(puzzle)

            for _ in range(2):
                puzzle = mirror_up_down(puzzle)

                coordinates_1 = find(puzzle, "1")
                coordinates_2 = find(puzzle, "2")
                coordinates_3 = find(puzzle, "3")

                if coordinates_2[0] - coordinates_1[0] != known_coordinates["2"][0] - known_coordinates["1"][0]:
                    continue

                if coordinates_2[1] - coordinates_1[1] != known_coordinates["2"][1] - known_coordinates["1"][1]:
                    continue

                if coordinates_3[0] - coordinates_1[0] != known_coordinates["3"][0] - known_coordinates["1"][0]:
                    continue

                if coordinates_3[1] - coordinates_1[1] != known_coordinates["3"][1] - known_coordinates["1"][1]:
                    continue

                target_coordinates = find(puzzle, target_id)
                x = target_coordinates[0] - coordinates_1[0] + known_coordinates["1"][0]
                y = target_coordinates[1] - coordinates_1[1] + known_coordinates["1"][1]

                return f"{x},{y}"

    return "ERROR"


def part_1(is_test: bool) -> int:
    data = load_data(DAY, parser, "data", is_test=is_test)
    return do_magic(data)


def part_2(is_test: bool) -> int:
    data = load_data(DAY, parser, "data", is_test=is_test)
    known_coordinates_test = {
        "1": (11, 20),
        "2": (10, 22),
        "3": (12, 20),
    }
    known_coordinates_real = {
        "1": (47, 30),
        "2": (29, 59),
        "3": (56, 35),
    }

    return do_other_magic(
        data,
        known_coordinates_test if is_test else known_coordinates_real,
        "7" if is_test else "2026",
    )
