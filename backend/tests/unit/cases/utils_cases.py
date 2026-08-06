from contextlib import nullcontext as does_not_raise
import pytest
from src.utils import Level


BUILD_LEVEL_CASES = (
    "levels, data, expectation, expected",
    [
        # 1. Базовая агрегация одного элемента
        (
            [Level(name="regions", main="reg_id")],
            [
                {"reg_id": "EU", "amount": 100},
            ],
            does_not_raise(),
            {
                "EU": {
                    "reg_id": "EU",
                    "count": 1,
                    "amount": 100,
                    "_children": {},
                }
            },
        ),

        # 2. Агрегация одинаковых сущностей
        (
            [Level(name="regions", main="reg_id")],
            [
                {"reg_id": "EU", "amount": 100},
                {"reg_id": "EU", "amount": 50},
            ],
            does_not_raise(),
            {
                "EU": {
                    "reg_id": "EU",
                    "count": 2,
                    "amount": 150,
                    "_children": {},
                }
            },
        ),

        # 3. Несколько сущностей одного уровня
        (
            [Level(name="regions", main="reg_id")],
            [
                {"reg_id": "EU", "amount": 100},
                {"reg_id": "US", "amount": 200},
            ],
            does_not_raise(),
            {
                "EU": {
                    "reg_id": "EU",
                    "count": 1,
                    "amount": 100,
                    "_children": {},
                },
                "US": {
                    "reg_id": "US",
                    "count": 1,
                    "amount": 200,
                    "_children": {},
                },
            },
        ),

        # 4. Сохранение дополнительных полей others
        (
            [
                Level(
                    name="regions",
                    main="reg_id",
                    others=["currency", "manager"],
                )
            ],
            [
                {
                    "reg_id": "EU",
                    "amount": 100,
                    "currency": "EUR",
                    "manager": "John",
                },
                {
                    "reg_id": "EU",
                    "amount": 50,
                    "currency": "EUR",
                    "manager": "John",
                },
            ],
            does_not_raise(),
            {
                "EU": {
                    "reg_id": "EU",
                    "currency": "EUR",
                    "manager": "John",
                    "count": 2,
                    "amount": 150,
                    "_children": {},
                }
            },
        ),

        # 6. Два уровня вложенности
        (
            [
                Level(name="regions", main="reg_id"),
                Level(name="cities", main="city_id"),
            ],
            [
                {
                    "reg_id": "EU",
                    "city_id": "MSK",
                    "amount": 100,
                },
                {
                    "reg_id": "EU",
                    "city_id": "MSK",
                    "amount": 50,
                },
                {
                    "reg_id": "EU",
                    "city_id": "PAR",
                    "amount": 300,
                },
            ],
            does_not_raise(),
            {
                "EU": {
                    "reg_id": "EU",
                    "count": 3,
                    "amount": 450,
                    "_children": {
                        "MSK": {
                            "city_id": "MSK",
                            "count": 2,
                            "amount": 150,
                            "_children": {},
                        },
                        "PAR": {
                            "city_id": "PAR",
                            "count": 1,
                            "amount": 300,
                            "_children": {},
                        },
                    },
                }
            },
        ),

        # 7. Три уровня вложенности
        (
            [
                Level(name="regions", main="reg_id"),
                Level(name="cities", main="city_id"),
                Level(name="shops", main="shop_id"),
            ],
            [
                {
                    "reg_id": "EU",
                    "city_id": "MSK",
                    "shop_id": "A",
                    "amount": 100,
                },
            ],
            does_not_raise(),
            {
                "EU": {
                    "reg_id": "EU",
                    "count": 1,
                    "amount": 100,
                    "_children": {
                        "MSK": {
                            "city_id": "MSK",
                            "count": 1,
                            "amount": 100,
                            "_children": {
                                "A": {
                                    "shop_id": "A",
                                    "count": 1,
                                    "amount": 100,
                                    "_children": {},
                                }
                            },
                        }
                    },
                }
            },
        ),

        # 8. Одинаковые дочерние сущности у разных родителей
        (
            [
                Level(name="regions", main="reg_id"),
                Level(name="cities", main="city_id"),
            ],
            [
                {
                    "reg_id": "EU",
                    "city_id": "MSK",
                    "amount": 100,
                },
                {
                    "reg_id": "US",
                    "city_id": "MSK",
                    "amount": 200,
                },
            ],
            does_not_raise(),
            {
                "EU": {
                    "reg_id": "EU",
                    "count": 1,
                    "amount": 100,
                    "_children": {
                        "MSK": {
                            "city_id": "MSK",
                            "count": 1,
                            "amount": 100,
                            "_children": {},
                        }
                    },
                },
                "US": {
                    "reg_id": "US",
                    "count": 1,
                    "amount": 200,
                    "_children": {
                        "MSK": {
                            "city_id": "MSK",
                            "count": 1,
                            "amount": 200,
                            "_children": {},
                        }
                    },
                },
            },
        ),

        # 9. Пустой список данных
        (
            [Level(name="regions", main="reg_id")],
            [],
            does_not_raise(),
            {},
        ),

        # 10. Отсутствует amount
        (
            [Level(name="regions", main="reg_id")],
            [
                {"reg_id": "EU"},
            ],
            pytest.raises(KeyError, match="amount"),
            None,
        ),

        # 11. Отсутствует основной ключ уровня
        (
            [Level(name="regions", main="reg_id")],
            [
                {"amount": 100},
            ],
            pytest.raises(KeyError, match="reg_id"),
            None,
        ),

        # 12. Отсутствует поле из others
        (
            [
                Level(
                    name="regions",
                    main="reg_id",
                    others=["currency"],
                )
            ],
            [
                {
                    "reg_id": "EU",
                    "amount": 100,
                },
            ],
            pytest.raises(KeyError, match="currency"),
            None,
        ),
    ],
)

FORMAT_TO_LIST_CASES = (
    "levels, data, expectation, expected",
    [
        # 1. Пустой словарь -> пустой список
        (
            [Level(name="regions", main="reg_id")],
            {},
            does_not_raise(),
            [],
        ),

        # 2. Один уровень
        (
            [Level(name="regions", main="reg_id")],
            {
                "EU": {
                    "reg_id": "EU",
                    "count": 2,
                    "amount": 150,
                    "_children": {},
                }
            },
            does_not_raise(),
            [
                {
                    "reg_id": "EU",
                    "count": 2,
                    "amount": 150,
                }
            ],
        ),

        # 3. Несколько элементов одного уровня
        (
            [Level(name="regions", main="reg_id")],
            {
                "EU": {
                    "reg_id": "EU",
                    "count": 1,
                    "amount": 100,
                    "_children": {},
                },
                "US": {
                    "reg_id": "US",
                    "count": 1,
                    "amount": 200,
                    "_children": {},
                },
            },
            does_not_raise(),
            [
                {
                    "reg_id": "EU",
                    "count": 1,
                    "amount": 100,
                },
                {
                    "reg_id": "US",
                    "count": 1,
                    "amount": 200,
                },
            ],
        ),

        # 4. Два уровня вложенности
        (
            [
                Level(name="regions", main="reg_id"),
                Level(name="cities", main="city_id"),
            ],
            {
                "EU": {
                    "reg_id": "EU",
                    "count": 3,
                    "amount": 450,
                    "_children": {
                        "MSK": {
                            "city_id": "MSK",
                            "count": 2,
                            "amount": 150,
                            "_children": {},
                        },
                        "PAR": {
                            "city_id": "PAR",
                            "count": 1,
                            "amount": 300,
                            "_children": {},
                        },
                    },
                }
            },
            does_not_raise(),
            [
                {
                    "reg_id": "EU",
                    "count": 3,
                    "amount": 450,
                    "cities": [
                        {
                            "city_id": "MSK",
                            "count": 2,
                            "amount": 150,
                        },
                        {
                            "city_id": "PAR",
                            "count": 1,
                            "amount": 300,
                        },
                    ],
                }
            ],
        ),

        # 5. Пустые дети не создают ключ вложенности
        (
            [
                Level(name="regions", main="reg_id"),
                Level(name="cities", main="city_id"),
            ],
            {
                "EU": {
                    "reg_id": "EU",
                    "count": 1,
                    "amount": 100,
                    "_children": {},
                }
            },
            does_not_raise(),
            [
                {
                    "reg_id": "EU",
                    "count": 1,
                    "amount": 100,
                }
            ],
        ),

        # 6. Три уровня вложенности
        (
            [
                Level(name="regions", main="reg_id"),
                Level(name="cities", main="city_id"),
                Level(name="shops", main="shop_id"),
            ],
            {
                "EU": {
                    "reg_id": "EU",
                    "count": 1,
                    "amount": 100,
                    "_children": {
                        "MSK": {
                            "city_id": "MSK",
                            "count": 1,
                            "amount": 100,
                            "_children": {
                                "A": {
                                    "shop_id": "A",
                                    "count": 1,
                                    "amount": 100,
                                    "_children": {},
                                }
                            },
                        }
                    },
                }
            },
            does_not_raise(),
            [
                {
                    "reg_id": "EU",
                    "count": 1,
                    "amount": 100,
                    "cities": [
                        {
                            "city_id": "MSK",
                            "count": 1,
                            "amount": 100,
                            "shops": [
                                {
                                    "shop_id": "A",
                                    "count": 1,
                                    "amount": 100,
                                }
                            ],
                        }
                    ],
                }
            ],
        ),

        # 7. Сохранение дополнительных полей
        (
            [Level(name="regions", main="reg_id", others=["currency"])],
            {
                "EU": {
                    "reg_id": "EU",
                    "currency": "EUR",
                    "count": 1,
                    "amount": 100,
                    "_children": {},
                }
            },
            does_not_raise(),
            [
                {
                    "reg_id": "EU",
                    "currency": "EUR",
                    "count": 1,
                    "amount": 100,
                }
            ],
        ),

        # 8. Неизменность данных при отсутствии детей
        (
            [Level(name="regions", main="reg_id")],
            {
                "EU": {
                    "reg_id": "EU",
                    "count": 1,
                    "amount": 100,
                    "_children": {},
                }
            },
            does_not_raise(),
            [
                {
                    "reg_id": "EU",
                    "count": 1,
                    "amount": 100,
                }
            ],
        ),
    ],
)