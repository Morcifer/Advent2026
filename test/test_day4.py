import pytest

from src.day4 import part_1, part_2


@pytest.mark.parametrize(
    "part, is_test, expected_result",
    [
        (1, True, 16),
        (1, False, 8073),
        (2, True, 29),
        (2, False, 1861),
    ],
)
def test_actual(part, is_test, expected_result):
    method = part_1 if part == 1 else part_2
    assert method(is_test) == expected_result
