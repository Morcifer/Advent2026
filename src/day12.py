import logging
from collections import defaultdict
from dataclasses import dataclass
from enum import auto, Enum
from functools import lru_cache

from src.utilities import load_data

logger = logging.getLogger(__name__)


DAY = 12

ParsedType = str | list[str]


class Direction(Enum):
    WEST = auto()
    NORTH = auto()
    EAST = auto()
    SOUTH = auto()

    def room_entrance(self, room: Room) -> tuple[int, int]:
        room_size = len(room.mundane)
        halfway_size = room_size // 2

        match self:
            case Direction.WEST:
                return halfway_size, 0
            case Direction.NORTH:
                return 0, halfway_size
            case Direction.EAST:
                return halfway_size, room_size - 1
            case Direction.SOUTH:
                return room_size - 1, halfway_size

    @classmethod
    def all_directions(cls) -> list[Direction]:
        return [
            cls.WEST,
            cls.NORTH,
            cls.EAST,
            cls.SOUTH,
        ]


@dataclass
class Room:
    name: str
    recursive: list[str]
    mundane: list[str]

    @property
    def size(self) -> int:
        return len(self.mundane)

    def mundane_distances(self) -> dict[Direction, dict[Direction, int]]:
        all_locations = []

        for row_index, row in enumerate(self.mundane):
            for column_index, cell in enumerate(row):
                if cell == ".":
                    all_locations.append((row_index, column_index))

        distances = {
            from_location: {
                to_location: float("inf") if to_location != from_location else 0
                for to_location in all_locations
            }
            for from_location in all_locations
        }

        for location in all_locations:
            for neighbour_delta in [(0, 1), (0, -1), (1, 0), (-1, 0)]:
                neighbour = (location[0] + neighbour_delta[0], location[1] + neighbour_delta[1])

                if 0 <= neighbour[0] < self.size and 0 <= neighbour[1] < self.size:
                    if self.mundane[neighbour[0]][neighbour[1]] == ".":
                        distances[location][neighbour] = 1
                        distances[neighbour][location] = 1

        for k in all_locations:
            for i in all_locations:
                for j in all_locations:
                    if distances[i][j] > distances[i][k] + distances[k][j]:
                        distances[i][j] = distances[i][k] + distances[k][j]

        result = defaultdict(dict)

        for from_direction in Direction.all_directions():
            from_location = from_direction.room_entrance(self)

            for to_direction in Direction.all_directions():
                to_location = to_direction.room_entrance(self)

                distance = distances[from_location][to_location]
                result[from_direction][to_direction] = distance
                result[to_direction][from_direction] = distance

        return result

def parser(s: list[str]) -> ParsedType:
    if len(s[0]) == 2:  # Room name + empty space
        return s[0][1][1]
    else:
        return [row[0] for row in s if row[0] != ""]  # Room + possible empty list


def meta_parser(s: list[ParsedType]) -> Room:
    return Room(
        name=s[0],
        recursive=s[1],
        mundane=s[2],
    )


def do_magic(rooms: list[Room]) -> int:  # pylint: disable=unused-argument
    # First let's figure out the distance from-to all entrances/exists in each room
    shortest_paths_mundane = {
        room.name: room.mundane_distances()
        for room in rooms
    }

    @lru_cache
    def calculate_distance(
        starting_point: tuple[int, int, Direction],
        ending_point: tuple[int, int, Direction],
        expansion: int,
    ) -> int:
        if expansion == 0:  # Is that going to need to be 0? Who knows.
            return 1

        # Don't forget to for loop over every entrance from a direction
        return -1

    return -1


def part_1(is_test: bool) -> int:
    data = load_data(DAY, parser, "data", is_test=is_test, cluster_at_empty_line=True)
    rooms = [meta_parser(data[r:r+4]) for r in range(0, len(data), 4)]
    return do_magic(rooms)


def part_2(is_test: bool) -> int:
    return -1
