import itertools
import logging
from dataclasses import dataclass

from src.utilities import load_data, flatten

logger = logging.getLogger(__name__)


DAY = 11


@dataclass
class Range:
    # The range is including, i.e. [lower_acc, higher_acc], not (lower_acc, higher_acc) or any other variation
    lower_acc: float
    upper_acc: float
    count: int

    def split(self, split: float) -> list[Range]:
        first_lower = self.lower_acc
        first_upper = split
        second_lower = split + 1
        second_upper = self.upper_acc

        return [
            Range(first_lower, first_upper, self.count),
            Range(second_lower, second_upper, self.count),
        ]

    @staticmethod
    def merge_overlapping(ranges: list[Range]) -> list[Range]:
        cut_points = set()

        for range in ranges:
            cut_points.add(range.lower_acc)
            cut_points.add(range.upper_acc + 1)

        cut_points = sorted(cut_points)

        merged = []
        for start, next_start in itertools.pairwise(cut_points):
            end = next_start - 1
            count = sum(r.count for r in ranges if r.lower_acc <= start and end <= r.upper_acc)
            if count > 0:
                merged.append(Range(start, end, count))
        return merged

@dataclass
class Instruction:
    is_plus: bool
    to_add: int
    limit: int | None
    limit_is_lower_bound: bool | None  # TODO: MAKE ENUM!
    string: str

    def __str__(self) -> str:
        return self.string

    def apply_on_range(self, range: Range) -> list[Range]:
        if self.limit is not None and self.limit_is_lower_bound and range.lower_acc <= self.limit < range.upper_acc:
            range_1 = Range(range.lower_acc, self.limit, range.count)
            range_2 = Range(self.limit + 1, range.upper_acc, range.count)
            result = [range_1, range_2]
        elif self.limit is not None and not self.limit_is_lower_bound and range.lower_acc < self.limit <= range.upper_acc:
            range_1 = Range(range.lower_acc, self.limit - 1, range.count)
            range_2 = Range(self.limit, range.upper_acc, range.count)
            result = [range_1, range_2]
        else:
            result = [range]

        resulter = []

        for new_range in result:
            if (
                self.limit is None
                or (self.limit_is_lower_bound and new_range.lower_acc > self.limit)
                or (not self.limit_is_lower_bound and new_range.upper_acc < self.limit)
            ):
                sign = +1 if self.is_plus else -1
                new_lower_acc = self.to_add + sign * new_range.lower_acc
                new_higher_acc = self.to_add + sign * new_range.upper_acc

                newer_range = Range(
                    min(new_lower_acc, new_higher_acc),
                    max(new_lower_acc, new_higher_acc),
                    new_range.count,
                )

                resulter.append(newer_range)
            else:
                resulter.append(new_range)

        return resulter


ParsedType = Instruction


def parser(s: list[str]) -> ParsedType:
    # acc = acc + -8 if acc > 1554
    # acc = -41382636573142 - acc if acc < -20682143738700
    is_plus = s[2] == "acc"
    to_add = int(s[4 if is_plus else 2])
    if len(s) > 5:
        is_lower_bound = s[-2] == ">"
        limit = int(s[-1])
    else:
        is_lower_bound = False
        limit = None

    return Instruction(is_plus, to_add, limit, is_lower_bound, " ".join(s))


def apply_instructions(data: list[ParsedType], initial_range: Range) -> list[Range]:
    ranges = [initial_range]

    for instruction_index, instruction in enumerate(data):
        # print(f"I have {len(ranges)} ranges right now, for instruction {instruction_index} out of {len(data)}")
        ranges = flatten([instruction.apply_on_range(range) for range in ranges])
        ranges = Range.merge_overlapping(ranges)

    return ranges


def do_magic(data: list[ParsedType]) -> int:  # pylint: disable=unused-argument
    ranges = apply_instructions(data, initial_range=Range(2026, 2026, 1))
    return ranges[0].lower_acc


def do_other_magic(data: list[ParsedType],) -> int:
    ranges = apply_instructions(data, initial_range=Range(float("-inf"), float("inf"), 1))
    return sum(range.count for range in ranges if range.lower_acc <= 2026 <= range.upper_acc)


def part_1(is_test: bool) -> int:
    data = load_data(DAY, parser, "data", is_test=is_test)
    return do_magic(data)


def part_2(is_test: bool) -> int:
    data = load_data(DAY, parser, "data", is_test=is_test)
    return do_other_magic(data)
