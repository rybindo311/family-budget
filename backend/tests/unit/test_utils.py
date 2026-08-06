import pytest
from src.utils import JsonTreeBuilder
from tests.unit.cases.utils_cases import BUILD_LEVEL_CASES, FORMAT_TO_LIST_CASES


@pytest.mark.parametrize(*BUILD_LEVEL_CASES)
def test_build_level(levels, data, expectation, expected):
    with expectation:
        builder = JsonTreeBuilder(levels)
        result = {}

        for item in data:
            builder._build_level(item, result)

        if expected is not None:
            assert expected == result


@pytest.mark.parametrize(*FORMAT_TO_LIST_CASES)
def test_format_to_list(levels, data, expectation, expected):
    with expectation:
        builder = JsonTreeBuilder(levels)
        result = builder._format_to_lists(data)

        if expected is not None:
            assert expected == result
