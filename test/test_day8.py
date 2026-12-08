import pytest

from src.day8 import part_1, part_2


@pytest.mark.parametrize(
    "part, is_test, expected_result",
    [
        (1, True, "dceacbed"),
        (1, False, "fqphvmkbmfbhvmfq"),
        (2, True, "edebcaac"),
        (2, False, "mkbqphhbfmkbqpmv"),
    ],
)
def test_actual(part, is_test, expected_result):
    method = part_1 if part == 1 else part_2
    assert method(is_test) == expected_result
