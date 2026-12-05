import pytest

from src.day5 import part_1, part_2


@pytest.mark.parametrize(
    "part, is_test, expected_result",
    [
        (1, True, 4268),
        (1, False, 21013),
        (2, True, 35332647),
        (2, False, 39895704),
    ],
)
def test_actual(part, is_test, expected_result):
    method = part_1 if part == 1 else part_2
    assert method(is_test) == expected_result
