import pytest
from contextlib import nullcontext as does_not_raise
from src.utils import JsonTreeBuilder, Level
from test_cases.utils_cases import BUILD_LEVEL_CASES, FORMAT_TO_LIST_CASES


@pytest.mark.parametrize(*BUILD_LEVEL_CASES)
def test_build_level(levels, data, expectation, expected_check):
    """Проверяем, что сборка строк корректно разносит данные и считает агрегаты."""
    with expectation:
        builder = JsonTreeBuilder(levels)
        result = {}

        for item in data:
            builder._build_level(item, result)

        if expectation is not None:
            assert expected_check (result) is True

@pytest.mark.parametrize(*FORMAT_TO_LIST_CASES)
def test_format_to_list(levels, data, expectation, expected_check):
    with expectation:
        builder = JsonTreeBuilder(levels)
        result = builder._format_to_lists(data)

        if expected_check is not None:
            assert expected_check (result) is True

