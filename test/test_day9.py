import pytest

from src.day9 import part_1, part_2


@pytest.mark.parametrize(
    "part, is_test, expected_result",
    [
        (1, True, 1853455),
        (1, False, 8013614396),
        (2, True, 2663193),
        (2, False, 8745620588),
    ],
)
def test_actual(part, is_test, expected_result):
    method = part_1 if part == 1 else part_2
    assert method(is_test) == expected_result
