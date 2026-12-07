import pytest

from src.day7 import part_1, part_2


@pytest.mark.parametrize(
    "part, is_test, expected_result",
    [
        (1, True, "10185,13797"),
        (1, False, "11800,11207"),
        # (2, True, "12,22"),
        # (2, False, "30,52"),
    ],
)
def test_actual(part, is_test, expected_result):
    method = part_1 if part == 1 else part_2
    assert method(is_test) == expected_result
