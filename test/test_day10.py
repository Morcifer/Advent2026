import pytest

from src.day10 import part_1, part_2


@pytest.mark.parametrize(
    "part, is_test, expected_result",
    [
        (1, True, 48384),
        (1, False, 45237104640),
        (2, True, 21 * 16 * 34),
        (2, False, 949939200),
    ],
)
def test_actual(part, is_test, expected_result):
    method = part_1 if part == 1 else part_2
    assert method(is_test) == expected_result
