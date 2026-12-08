import logging
import math

import numpy as np

logger = logging.getLogger(__name__)


DAY = 8

ParsedType = str


def parser(s: list[str]) -> ParsedType:
    return s[0]


def find_iteration(seed_length: int, target_index: int) -> int:
    coeff = [1, 1, -2*(target_index - seed_length)]
    return int(math.ceil(next(root for root in np.roots(coeff) if root >= 0)))


def find_original_index(seed_length: int, target_index: int) -> int:
    if seed_length >= target_index:
        return seed_length - target_index

    n = find_iteration(seed_length, target_index) + 1
    seed_length = seed_length + n * (n - 1) // 2
    return n - 1 - (target_index - seed_length)  # Ech

# Multiple times!
def do_magic(seed: str, start: int, length: int, start_offset: int) -> int:  # pylint: disable=unused-argument
    pass_password_word = ""
    start += start_offset

    for index in range(start, start+length):
        original_index = index
        while original_index >= len(seed):
            original_index = find_original_index(len(seed), original_index)

        pass_password_word = pass_password_word + seed[original_index - 1]

    return pass_password_word


day_data = {
    True: ("abcde", 60, 8),
    False: ("qkbfmvhp", 1453, 16),
}


def part_1(is_test: bool) -> int:
    return do_magic(*day_data[is_test], start_offset=0)


def part_2(is_test: bool) -> int:
    return do_magic(*day_data[is_test], start_offset=100000000000000)
