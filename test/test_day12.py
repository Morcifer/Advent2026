import pytest

from src.day12 import part_1


@pytest.mark.parametrize(
    "part, is_test, expected_result",
    [
        (1, True, 19472200),
        (1, False, 952603973905150),
    ],
)
def test_actual(part, is_test, expected_result):
    assert part_1(is_test) == expected_result
