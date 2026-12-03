import logging

from src.utilities import load_data

logger = logging.getLogger(__name__)


DAY = 3

ParsedType = str


def parser(s: list[str]) -> ParsedType:
    return s[0]


def do_magic(data: list[ParsedType], diagonal_allowed: bool) -> int:  # pylint: disable=unused-argument
    trees = set()

    for row_index, row in enumerate(data):
        for col_index, col in enumerate(row):
            if col == "#":
                trees.add((row_index, col_index))

    square_counts = 0

    for row_index in range(len(data)):
        for col_index in range(len(data[0])):
            if (row_index, col_index) not in trees:
                continue

            for size in range(1, len(data)):
                dxs = range(size) if diagonal_allowed else [size]

                for dx in dxs:
                    dy = size - dx

                    if (row_index + dx, col_index + dy) not in trees:
                        continue

                    if (row_index + dy, col_index - dx) not in trees:
                        continue

                    if (row_index + dx + dy, col_index + dy - dx) not in trees:
                        continue

                    square_counts += 1

    return square_counts


def part_1(is_test: bool) -> int:
    data = load_data(DAY, None, "data", is_test=is_test)
    return do_magic(data, diagonal_allowed=False)


def part_2(is_test: bool) -> int:
    data = load_data(DAY, None, "data", is_test=is_test)
    return do_magic(data, diagonal_allowed=True)
