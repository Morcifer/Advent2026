import pytest

from src.day11 import part_1, part_2


@pytest.mark.parametrize(
    "part, is_test, expected_result",
    [
        (1, True, 3545),
        (1, False, 551968297),
        (2, True, 40),
        (2, False, 153509377631616),
    ],
)
def test_actual(part, is_test, expected_result):
    method = part_1 if part == 1 else part_2
    assert method(is_test) == expected_result
