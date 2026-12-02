import pytest

from src.day2 import do_magic, part_1, part_2


@pytest.mark.parametrize(
    "input, expected_result",
    [
        ("obbvb", 16),
        ("roygbv", 11),
        ("vbgyor", 30),
        ("vvvvvv", 35),
    ],
)
def test_do_magic(input, expected_result):
    assert do_magic(list(input)) == expected_result


@pytest.mark.parametrize(
    "part, is_test, expected_result",
    [
        (1, True, 16),
        (1, False, 3600),
        (2, True, 25),
        (2, False, 5911),
    ],
)
def test_actual(part, is_test, expected_result):
    method = part_1 if part == 1 else part_2
    assert method(is_test) == expected_result
