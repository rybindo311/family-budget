import pytest

from src.utils import JsonTreeBuilder
from tests.integration.cases.utils_cases import BUILD_JSON_TREE


@pytest.mark.parametrize(*BUILD_JSON_TREE)
def test_build_json_tree_integration(levels, data, expectation, expected):
    """Интеграционный тест: проверяем весь конвейер целиком от плоских данных до JSON."""
    with (expectation):
        builder = JsonTreeBuilder(levels)
        result = builder.build_json_tree(data)

        if expected is not None:
            assert expected == result