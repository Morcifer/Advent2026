import logging
from collections import deque
from enum import Enum, StrEnum, auto

from src.utilities import load_data

logger = logging.getLogger(__name__)


DAY = 9


class Direction(Enum):
    UP = auto()
    DOWN = auto()
    LEFT = auto()
    RIGHT = auto()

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


class TileType(StrEnum):
    OBSTRUCTION = "#"
    DAMAGED = "."
    VERTICAL = "|"
    HORIZONTAL = "-"
    TOP_LEFT = "F"
    TOP_RIGHT = "7"
    BOTTOM_LEFT = "L"
    BOTTOM_RIGHT = "J"
    OUT_OF_BOUNDS = " "

    @classmethod
    def all_types(cls):
        return [
            cls.VERTICAL,
            cls.HORIZONTAL,
            cls.TOP_LEFT,
            cls.TOP_RIGHT,
            cls.BOTTOM_LEFT,
            cls.BOTTOM_RIGHT,
        ]

    def get_directions(self) -> list[Direction]:
        match self:
            case self.OBSTRUCTION:
                return []
            case self.DAMAGED:
                return [Direction.UP, Direction.DOWN, Direction.LEFT, Direction.RIGHT]
            case self.VERTICAL:
                return [Direction.UP, Direction.DOWN]
            case self.HORIZONTAL:
                return [Direction.LEFT, Direction.RIGHT]
            case self.TOP_LEFT:
                return [Direction.DOWN, Direction.RIGHT]
            case self.TOP_RIGHT:
                return [Direction.DOWN, Direction.LEFT]
            case self.BOTTOM_LEFT:
                return [Direction.UP, Direction.RIGHT]
            case self.BOTTOM_RIGHT:
                return [Direction.UP, Direction.LEFT]



    def connected_top(self) -> bool:
        return self in (TileType.VERTICAL, TileType.BOTTOM_LEFT, TileType.BOTTOM_RIGHT)

    def connected_bottom(self) -> bool:
        return self in (TileType.VERTICAL, TileType.TOP_LEFT, TileType.TOP_RIGHT)

    def connected_left(self) -> bool:
        return self in (TileType.HORIZONTAL, TileType.TOP_RIGHT, TileType.BOTTOM_RIGHT)

    def connected_right(self) -> bool:
        return self in (TileType.HORIZONTAL, TileType.TOP_LEFT, TileType.BOTTOM_LEFT)

    def not_connected_top(self) -> bool:
        return self in (TileType.OUT_OF_BOUNDS, TileType.OBSTRUCTION, TileType.HORIZONTAL, TileType.TOP_LEFT, TileType.TOP_RIGHT)

    def not_connected_bottom(self) -> bool:
        return self in (TileType.OUT_OF_BOUNDS, TileType.OBSTRUCTION, TileType.HORIZONTAL, TileType.BOTTOM_LEFT, TileType.BOTTOM_RIGHT)

    def not_connected_left(self) -> bool:
        return self in (TileType.OUT_OF_BOUNDS, TileType.OBSTRUCTION, TileType.VERTICAL, TileType.TOP_LEFT, TileType.BOTTOM_LEFT)

    def not_connected_right(self) -> bool:
        return self in (TileType.OUT_OF_BOUNDS, TileType.OBSTRUCTION, TileType.VERTICAL, TileType.TOP_RIGHT, TileType.BOTTOM_RIGHT)

    def cost(self, position: Coordinates) -> int:
        position_factor = 1 + position[0] + 1000 * position[1]
        match self:
            case self.DAMAGED:
                return 0 * position_factor
            case self.VERTICAL:
                return 2 * position_factor
            case self.HORIZONTAL:
                return 3 * position_factor
            case self.TOP_LEFT:
                return 5 * position_factor
            case self.TOP_RIGHT:
                return 7 * position_factor
            case self.BOTTOM_LEFT:
                return 11 * position_factor
            case self.BOTTOM_RIGHT:
                return 13 * position_factor
            case self.OBSTRUCTION:
                return 0
            case _:
                raise ValueError("What is this? Where am I?")

ParsedType = list[TileType]
Coordinates = tuple[int, int]  # row, column


def parser(s: list[str]) -> ParsedType:
    return [TileType(v) for v in s[0]]


def draw_map(data: list[ParsedType]):
    for row in data:
        print("".join([v for v in row]))
    print()

def get_map_time(data: list[ParsedType]) -> int:
    time = 0
    for row_index, row in enumerate(data):
        for column_index, tile in enumerate(row):
            time += tile.cost((row_index, column_index))
    return time

def get_value_from_map(data: list[ParsedType], position: Coordinates) -> TileType:
    size = len(data)

    if position[0] < 0 or position[0] >= size:
        return TileType.OUT_OF_BOUNDS

    if position[1] < 0 or position[1] >= size:
        return TileType.OUT_OF_BOUNDS

    return data[position[0]][position[1]]

def do_magic(data: list[ParsedType]) -> int:  # pylint: disable=unused-argument
    # draw_map(data)
    size = len(data)

    options = dict()
    to_explore = deque()

    for row_index, row in enumerate(data):
        for column_index, tile in enumerate(row):
            coordinates = (row_index, column_index)

            if tile == TileType.DAMAGED:
                options[coordinates] = TileType.all_types()

    for row_index, row in enumerate(data):
        for column_index, tile in enumerate(row):
            coordinates = (row_index, column_index)
            if tile == TileType.DAMAGED:
                these_options = options[coordinates]
                if row_index == 0:
                    to_explore.append(coordinates)
                    these_options = [option for option in these_options if not option.connected_top()]
                elif row_index == size - 1:
                    to_explore.append(coordinates)
                    these_options = [option for option in these_options if not option.connected_bottom()]

                if column_index == 0:
                    to_explore.append(coordinates)
                    these_options = [option for option in these_options if not option.connected_left()]
                elif column_index == size - 1:
                    to_explore.append(coordinates)
                    these_options = [option for option in these_options if not option.connected_right()]

                options[coordinates] = these_options

            update_options(coordinates, data, options, tile, to_explore)

    while len(to_explore) > 0 and any(len(options[c]) == 1 for c in to_explore):
        # draw_map(data)

        coordinates = to_explore.popleft()
        these_options = options[coordinates]

        if len(these_options) == 1:
            new_tile = these_options[0]
            data[coordinates[0]][coordinates[1]] = new_tile
            update_options(coordinates, data, options, new_tile, to_explore)
        else:
            to_explore.append(coordinates)

    draw_map(data)
    return get_map_time(data)


def update_options(
    coordinates: tuple[int, int],
    data: list[list[TileType]],
    options: dict[Coordinates, list[TileType]],
    tile: TileType,
    to_explore: deque[Coordinates],
):
    if tile.connected_bottom():
        neighbour = Direction.DOWN.get_neighbor(coordinates)
        if get_value_from_map(data, neighbour) == TileType.DAMAGED:
            before = len(options[neighbour])
            options[neighbour] = [option for option in options[neighbour] if option.connected_top()]
            after = len(options[neighbour])

            if before != after:
                to_explore.append(neighbour)

    if tile.connected_top():
        neighbour = Direction.UP.get_neighbor(coordinates)
        if get_value_from_map(data, neighbour) == TileType.DAMAGED:
            before = len(options[neighbour])
            options[neighbour] = [option for option in options[neighbour] if option.connected_bottom()]
            after = len(options[neighbour])

            if before != after:
                to_explore.append(neighbour)

    if tile.connected_right():
        neighbour = Direction.RIGHT.get_neighbor(coordinates)
        if get_value_from_map(data, neighbour) == TileType.DAMAGED:
            before = len(options[neighbour])
            options[neighbour] = [option for option in options[neighbour] if option.connected_left()]
            after = len(options[neighbour])

            if before != after:
                to_explore.append(neighbour)

    if tile.connected_left():
        neighbour = Direction.LEFT.get_neighbor(coordinates)
        if get_value_from_map(data, neighbour) == TileType.DAMAGED:
            before = len(options[neighbour])
            options[neighbour] = [option for option in options[neighbour] if option.connected_right()]
            after = len(options[neighbour])

            if before != after:
                to_explore.append(neighbour)

    if tile.not_connected_bottom():
        neighbour = Direction.DOWN.get_neighbor(coordinates)
        if get_value_from_map(data, neighbour) == TileType.DAMAGED:
            before = len(options[neighbour])
            options[neighbour] = [option for option in options[neighbour] if not option.connected_top()]
            after = len(options[neighbour])

            if before != after:
                to_explore.append(neighbour)

    if tile.not_connected_top():
        neighbour = Direction.UP.get_neighbor(coordinates)
        if get_value_from_map(data, neighbour) == TileType.DAMAGED:
            before = len(options[neighbour])
            options[neighbour] = [option for option in options[neighbour] if not option.connected_bottom()]
            after = len(options[neighbour])

            if before != after:
                to_explore.append(neighbour)

    if tile.not_connected_right():
        neighbour = Direction.RIGHT.get_neighbor(coordinates)
        if get_value_from_map(data, neighbour) == TileType.DAMAGED:
            before = len(options[neighbour])
            options[neighbour] = [option for option in options[neighbour] if not option.connected_left()]
            after = len(options[neighbour])

            if before != after:
                to_explore.append(neighbour)

    if tile.not_connected_left():
        neighbour = Direction.LEFT.get_neighbor(coordinates)
        if get_value_from_map(data, neighbour) == TileType.DAMAGED:
            before = len(options[neighbour])
            options[neighbour] = [option for option in options[neighbour] if not option.connected_right()]
            after = len(options[neighbour])

            if before != after:
                to_explore.append(neighbour)


def part_1(is_test: bool) -> int:
    data = load_data(DAY, parser, "data", is_test=is_test)
    return do_magic(data)


def part_2(is_test: bool) -> int:
    data = load_data(DAY, parser, "data", is_test=is_test)
    return do_magic(data)
