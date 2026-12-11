import logging
from collections import deque
from copy import deepcopy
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

    def get_new_direction(self, direction: Direction) -> Direction | None:
        # if direction == Direction.UP and self.not_connected_bottom():
        #     return None
        # if direction == Direction.DOWN and self.not_connected_top():
        #     return None
        # if direction == Direction.LEFT and self.not_connected_right():
        #     return None
        # if direction == Direction.RIGHT and self.not_connected_left():
        #     return None

        directions = self.get_directions()
        opposite = direction.opposite()
        if opposite not in directions:
            return None

        directions.remove(opposite)
        assert len(directions) == 1, "How did you manage to remove an opposite that wasn't there?"

        return directions[0]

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

def find_loop_length(data: list[ParsedType], starting_point: Coordinates) -> int:
    start_tile = get_value_from_map(data, starting_point)
    if start_tile in (TileType.OUT_OF_BOUNDS, TileType.DAMAGED, TileType.OBSTRUCTION):
        return 0

    max_length = len(data) * len(data[0])

    # Leave through one of the directions.
    heading = start_tile.get_directions()[0]
    current = heading.get_neighbor(starting_point)
    length = 1

    while current != starting_point:
        if length > max_length:  # How this?
            return 0

        tile = get_value_from_map(data, current)
        if tile in (TileType.OUT_OF_BOUNDS, TileType.DAMAGED, TileType.OBSTRUCTION):
            return 0

        heading = tile.get_new_direction(heading)
        if heading is None:  # The previous pipe points here, but it can't connect to it
            return 0

        current = heading.get_neighbor(current)
        length += 1

    # We're right back where we started, I think I know this tree. Or _do_ I?
    if start_tile.get_new_direction(heading) is None:
        return 0

    return length


def do_magic(data: list[ParsedType], do_extra_magic: bool) -> int:  # pylint: disable=unused-argument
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
        coordinates = to_explore.popleft()
        these_options = options[coordinates]

        if len(these_options) == 1:
            new_tile = these_options[0]
            data[coordinates[0]][coordinates[1]] = new_tile
            update_options(coordinates, data, options, new_tile, to_explore)
        else:
            to_explore.append(coordinates)

    if not do_extra_magic:
        return get_map_time(data)

    giant_loop_size = sum(tile != TileType.OBSTRUCTION for row in data for tile in row)

    options = {key: value for key, value in options.items() if data[key[0]][key[1]] == TileType.DAMAGED }

    to_try_out = deque(options.keys())

    while len(to_try_out) > 0:

        while any(len(value) == 1 for key, value in options.items()):
            coordinates = next(key for key, value in options.items() if len(value) == 1)

            these_options = options[coordinates]
            new_tile = these_options[0]
            data[coordinates[0]][coordinates[1]] = new_tile
            update_options(coordinates, data, options, new_tile, to_explore)
            options.pop(coordinates)

        to_try_now = to_try_out.popleft()

        if data[to_try_now[0]][to_try_now[1]] != TileType.DAMAGED:
            continue

        to_try_now_options = options[to_try_now]

        for chosen_option in to_try_now_options:
            data_copy = deepcopy(data)
            data_copy[to_try_now[0]][to_try_now[1]] = chosen_option

            updated_points = [to_try_now]

            to_explore_copy = deque()
            options_copy = deepcopy(options)
            update_options(to_try_now, data_copy, options_copy, chosen_option, to_explore_copy)  # Should update below and to right!

            while len(to_explore_copy) > 0 and any(len(options_copy.get(c, [])) == 1 for c in to_explore_copy):
                coordinates = to_explore_copy.popleft()
                these_options = options_copy[coordinates]

                if len(these_options) == 1:
                    new_tile = these_options[0]
                    data_copy[coordinates[0]][coordinates[1]] = new_tile
                    update_options(coordinates, data_copy, options_copy, new_tile, to_explore_copy)
                    updated_points.append(coordinates)
                else:
                    to_explore_copy.append(coordinates)

            loop_size = find_loop_length(data_copy, (0, 0))

            if loop_size == giant_loop_size:
                print("VICTORY!")
                return get_map_time(data_copy)

            if any(0 < find_loop_length(data_copy, updated_point) < giant_loop_size for updated_point in updated_points):
                # Bad option, kill.
                options[to_try_now].remove(chosen_option)
            elif any(len(value) == 0 for key, value in options_copy.items()):
                # Bad option, kill.
                options[to_try_now].remove(chosen_option)
        else:  # LOVE THIS!
            to_try_out.append(to_try_now)

    loop_size = find_loop_length(data, (0, 0))

    if loop_size == giant_loop_size:
        print("VICTORY?")
        return get_map_time(data)

    return get_map_time(data)


def part_1(is_test: bool) -> int:
    data = load_data(DAY, parser, "data", is_test=is_test)
    return do_magic(data, do_extra_magic=False)


def part_2(is_test: bool) -> int:
    data = load_data(DAY, parser, "data", is_test=is_test)
    return do_magic(data, do_extra_magic=True)
