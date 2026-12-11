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

    def split(self, split: float) -> list[Range]:
        first_lower = self.lower_acc
        first_upper = split
        second_lower = split + 1
        second_upper = self.upper_acc

        return [
            Range(first_lower, first_upper),
            Range(second_lower, second_upper),
        ]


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
            range_1 = Range(range.lower_acc, self.limit)
            range_2 = Range(self.limit + 1, range.upper_acc)
            result = [range_1, range_2]
        elif self.limit is not None and not self.limit_is_lower_bound and range.lower_acc < self.limit <= range.upper_acc:
            range_1 = Range(range.lower_acc, self.limit - 1)
            range_2 = Range(self.limit, range.upper_acc)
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


def do_magic(data: list[ParsedType]) -> int:  # pylint: disable=unused-argument
    acc = 2026
    for instruction in data:
        instruction = instruction[6:]
        if "if" in instruction:
            instruction = instruction + " else acc"
        acc = eval(instruction)
    return acc


def do_other_magic(data: list[ParsedType]) -> int:
    ranges = [Range(float("-inf"), float("inf"))]

    for instruction_index, instruction in enumerate(data):
        print(f"I have {len(ranges)} ranges right now, for instruction {instruction_index} out of {len(data)}")
        ranges = flatten([instruction.apply_on_range(range) for range in ranges])

    answer = 0

    for range in ranges:
        if range.lower_acc <= 2026 <= range.upper_acc:  # We'll never have more than one 2026 per range
            answer += 1

    return answer


def part_1(is_test: bool) -> int:
    data = load_data(DAY, None, "data", is_test=is_test)
    return do_magic(data)


def part_2(is_test: bool) -> int:
    data = load_data(DAY, parser, "data", is_test=is_test)
    return do_other_magic(data)
