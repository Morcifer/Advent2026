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

    def delta(self) -> tuple[int, int]:
        match self:
            case Direction.WEST:
                return 0, -1
            case Direction.NORTH:
                return -1, 0
            case Direction.SOUTH:
                return 1, 0
            case Direction.EAST:
                return 0, 1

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
        result = defaultdict(defaultdict)

        all_locations = []

        for row_index, row in enumerate(self.mundane):
            for column_index, cell in enumerate(row):
                if cell == ".":
                    all_locations.append((row_index, column_index))

        for source_direction in Direction.all_directions():
            source_location = source_direction.room_entrance(self)

            # Now we Dijkstra
            queue = set(all_locations)  # There's no point in an actual queue

            distances = {
                to_location: float("inf")
                for to_location in all_locations
            }

            distances[source_location] = 0

            while len(queue) > 0:
                u = min(queue, key=lambda x: distances[x])
                queue.remove(u)

                for neighbour_delta in [(0, 1), (0, -1), (1, 0), (-1, 0)]:
                    v = (u[0] + neighbour_delta[0], u[1] + neighbour_delta[1])

                    if 0 <= v[0] < self.size and 0 <= v[1] < self.size:
                        if self.mundane[v[0]][v[1]] == ".":
                            alternative_distance = distances[u] + 1
                            if alternative_distance < distances[v]:
                                distances[v] = alternative_distance

            for target_direction in Direction.all_directions():
                target_location = target_direction.room_entrance(self)
                result[source_direction][target_direction] = distances[target_location]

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
        # TODO: we might actually be able to get rid of mundane_distances by calculating the termination exit on 0.
        if expansion == 1:
            return shortest_paths_mundane[room_name][from_direction][to_direction]

        this_room = room_by_id[room_name]

        # TODO: I might need to define an "exit" area and allow going into indices -1 and size...
        all_vertices = []  # (row, column, side of room)

        for row_index in range(size):
            for column_index in range(size):
                for direction in Direction.all_directions():
                    all_vertices.append((row_index, column_index, direction))

        all_entrances = room_by_id[room_name].entrances(from_direction)
        all_exits = room_by_id[room_name].exits(to_direction)

        all_entrance_to_exit_distances = []

        for entrance in all_entrances:
            queue = set(all_vertices)  # There's no point in an actual queue

            distances = {
                vertex: float("inf")
                for vertex in all_vertices
            }

            distances[entrance] = 0

            while len(queue) > 0:
                u = min(queue, key=lambda x: distances[x])
                u_room_name = this_room.recursive[u[0]][u[1]]

                queue.remove(u)

                for move_direction in Direction.all_directions():
                    # Say I want to go east.
                    # If I'm in any room side other than the east side, I go to the east side of the same room.
                    # Only if I'm in the east side do I go to the neighbour in the east, ending on the west side.
                    if move_direction == u[2]:
                        neighbour_delta = move_direction.delta()
                        v = (
                            u[0] + neighbour_delta[0],
                            u[1] + neighbour_delta[1],
                            move_direction.opposite(),
                        )

                        if v[0] < 0 or v[0] >= size or v[1] < 0 or v[1] >= size:
                            continue

                        alternative_distance = distances[u] + 1
                    else:
                        v = (
                            u[0],
                            u[1],
                            move_direction,
                        )

                        alternative_distance = calculate_distance(
                            u[2],  # Side where I was
                            v[2],  # Side that I'm going
                            u_room_name,
                            expansion - 1,
                        )  # Might be infinity if it's inaccessible

                    if alternative_distance < distances[v]:
                        distances[v] = alternative_distance

            for exit in all_exits:
                all_entrance_to_exit_distances.append(distances[exit])

        return min(all_entrance_to_exit_distances)

    return calculate_distance(Direction.WEST, Direction.EAST, "T", 2)  # a level 2 expansion should be length 40


def part_1(is_test: bool) -> int:
    data = load_data(DAY, parser, "data", is_test=is_test, cluster_at_empty_line=True)
    rooms = [meta_parser(data[r:r+4]) for r in range(0, len(data), 4)]
    return do_magic(rooms)


def part_2(is_test: bool) -> int:
    return -1
