import logging

from src.utilities import load_data

logger = logging.getLogger(__name__)


DAY = 3

ParsedType = str


def parser(s: list[str]) -> ParsedType:
    return s[0]


def do_magic(data: list[ParsedType]) -> int:  # pylint: disable=unused-argument
    trees = set()

    for row_index, row in enumerate(data):
        for col_index, col in enumerate(row):
            if col == "#":
                trees.add((row_index, col_index))

    square_counts = 0
    for size in range(1, len(data)):
        for row_index in range(len(data)):
            for col_index in range(len(data[0])):
                corners = [
                    (row_index, col_index),
                    (row_index, col_index + size),
                    (row_index + size, col_index),
                    (row_index + size, col_index + size),
                ]

                if all(corner in trees for corner in corners):
                    square_counts += 1

    return square_counts


def do_other_magic_and_clean_up_later(data: list[ParsedType]) -> int:  # pylint: disable=unused-argument
    trees = set()

    for row_index, row in enumerate(data):
        for col_index, col in enumerate(row):
            if col == "#":
                trees.add((row_index, col_index))

    square_counts = 0

    for size in range(1, len(data)):
        print(f"Handling size {size}")
        for dx in range(size):
            dy = size - dx

            for row_index in range(len(data)):
                for col_index in range(len(data[0])):
                    corners = [
                        (row_index, col_index),
                        (row_index + dx, col_index + dy),
                        (row_index + dy, col_index - dx),
                        (row_index + dx + dy, col_index + dy - dx),
                    ]

                    if len(trees.intersection(corners)) == 4:
                        square_counts += 1

    return square_counts


def part_1(is_test: bool) -> int:
    data = load_data(DAY, None, "data", is_test=is_test)
    return do_magic(data)


def part_2(is_test: bool) -> int:
    data = load_data(DAY, None, "data", is_test=is_test)
    return do_other_magic_and_clean_up_later(data)
