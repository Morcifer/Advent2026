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

    def opposite(self) -> Direction:
        match self:
            case Direction.WEST:
                return Direction.EAST
            case Direction.EAST:
                return Direction.WEST
            case Direction.NORTH:
                return Direction.SOUTH
            case Direction.SOUTH:
                return Direction.NORTH

@dataclass
class Room:
    name: str
    recursive: list[str]
    mundane: list[str]

    @property
    def size(self) -> int:
        return len(self.mundane)

    def north_entrance_points(self):
        return [(0, c) for c in range(self.size)]

    def south_entrance_points(self):
        return [(self.size - 1, c) for c in range(self.size)]

    def west_entrance_points(self):
        return [(c, 0) for c in range(self.size)]

    def east_entrance_points(self):
        return [(c, self.size - 1) for c in range(self.size)]

    def entrances(self, direction: Direction) -> list[tuple[int, int, Direction]]:
        match direction:
            case Direction.WEST:
                entrances = self.west_entrance_points()
            case Direction.NORTH:
                entrances = self.north_entrance_points()
            case Direction.SOUTH:
                entrances = self.south_entrance_points()
            case Direction.EAST:
                entrances = self.east_entrance_points()

        return [(row, column, direction) for row, column in entrances]

    def exits(self, direction: Direction) -> list[tuple[int, int, Direction]]:
        match direction:
            case Direction.WEST:
                exits = self.west_entrance_points()
            case Direction.NORTH:
                exits = self.north_entrance_points()
            case Direction.SOUTH:
                exits = self.south_entrance_points()
            case Direction.EAST:
                exits = self.east_entrance_points()

        return [(row, column, direction.opposite()) for row, column in exits]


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
    size = rooms[0].size

    room_by_id = {
        room.name: room
        for room in rooms
    }

    shortest_paths_mundane = {
        room.name: room.mundane_distances()
        for room in rooms
    }

    @lru_cache
    def calculate_distance(
        from_direction: Direction,
        to_direction: Direction,
        room_name: str,
        expansion: int,
    ) -> int:
        if expansion == 1:  # Is that going to need to be 0? Who knows.
            return shortest_paths_mundane[room_name][from_direction][to_direction]

        # TODO: I might need to define an "exit" area and allow going into indices -1 and size...
        all_vertices = []  # (row, column, how did I enter)

        for row_index in range(size):
            for column_index in range(size):
                for direction in Direction.all_directions():
                    all_vertices.append((row_index, column_index, direction))

        # let dist be a |V| × |V| array of minimum distances initialized to ∞ (infinity)
        # for each vertex v do
        #    dist[v][v] = 0
        distances = {
            from_vertex: {
                to_vertex: float("inf") if from_vertex != to_vertex else 0
                for to_vertex in all_vertices
            }
            for from_vertex in all_vertices
        }

        # for each edge (u, v) do
        #     dist[u][v] = w(u, v)  // The weight of the edge (u, v)
        for vertex in all_vertices:
            room_i_am_in = room_by_id[room_by_id[room_name].recursive[vertex[0]][vertex[1]]]

            for neighbour_delta in [(0, 1), (0, -1), (1, 0), (-1, 0)]:
                for neighbour_direction in Direction.all_directions():
                    neighbour = (
                        vertex[0] + neighbour_delta[0],
                        vertex[1] + neighbour_delta[1],
                        neighbour_direction,
                    )

                    if neighbour[0] < 0 or neighbour[0] >= size or neighbour[1] < 0 or neighbour[1] >= size:
                        continue

                    room_i_am_entering = room_by_id[room_name].recursive[neighbour[0]][neighbour[1]]
                    distance_to_enter_room = calculate_distance(
                        from_direction=vertex[2],
                        to_direction=neighbour_direction.opposite(),
                        room_name=room_i_am_in.name,
                        expansion=expansion - 1,
                    )

                    distances[vertex][neighbour] = distance_to_enter_room


        for k in all_vertices:
            for i in all_vertices:
                for j in all_vertices:
                    if distances[i][j] > distances[i][k] + distances[k][j]:
                        distances[i][j] = distances[i][k] + distances[k][j]

        all_entrances = room_by_id[room_name].entrances(from_direction)
        all_exits = room_by_id[room_name].exits(to_direction)

        return min(
            distances[entrance][exit]
            for entrance in all_entrances
            for exit in all_exits
        )

    return calculate_distance(Direction.WEST, Direction.EAST, "T", 1)


def part_1(is_test: bool) -> int:
    data = load_data(DAY, parser, "data", is_test=is_test, cluster_at_empty_line=True)
    rooms = [meta_parser(data[r:r+4]) for r in range(0, len(data), 4)]
    return do_magic(rooms)


def part_2(is_test: bool) -> int:
    return -1
