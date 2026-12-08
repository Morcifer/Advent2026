import logging

logger = logging.getLogger(__name__)


DAY = 8

ParsedType = str


def parser(s: list[str]) -> ParsedType:
    return s[0]


def do_magic(seed: str, start: int, length: int) -> int:  # pylint: disable=unused-argument
    pass_password_word = seed
    for n in range(start + length):
        pass_password_word = pass_password_word + "".join(reversed(pass_password_word[n:2*n+1]))
        if len(pass_password_word) >= start + length:
            return pass_password_word[start-1:start+length-1]


day_data = {
    True: ("abcde", 60, 8),
    False: ("qkbfmvhp", 1453, 16),
}


def part_1(is_test: bool) -> int:
    return do_magic(*day_data[is_test])


def part_2(is_test: bool) -> int:
    data = day_data[is_test]
    return do_magic(data[0], data[1] + 100000000000000, data[2])
