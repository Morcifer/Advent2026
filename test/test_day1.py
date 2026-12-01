import pytest

from src.day1 import part_1, part_2


@pytest.mark.parametrize(
    "part, is_test, expected_result",
    [
        (1, True, 186276),
        (1, False, 64195560),
        (2, True, 193050),
        (2, False, 294123312),
    ],
)
def test_actual(part, is_test, expected_result):
    method = part_1 if part == 1 else part_2
    assert method(is_test) == expected_result
