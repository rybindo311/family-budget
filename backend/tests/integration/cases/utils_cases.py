from contextlib import nullcontext as does_not_raise

import pytest

from src.utils import Level

BUILD_JSON_TREE = (
    "levels, data, expectation, expected",
    [
        # 1. Полный happy path: два уровня вложенности
        (
            [
                Level(name="regions", main="reg_id", others=["currency"]),
                Level(name="cities", main="city_id"),
            ],
            [
                {
                    "reg_id": "EU",
                    "currency": "EUR",
                    "city_id": "MSK",
                    "amount": 100,
                },
                {
                    "reg_id": "EU",
                    "currency": "EUR",
                    "city_id": "MSK",
                    "amount": 50,
                },
                {
                    "reg_id": "EU",
                    "currency": "EUR",
                    "city_id": "PAR",
                    "amount": 200,
                },
                {
                    "reg_id": "US",
                    "currency": "USD",
                    "city_id": "NY",
                    "amount": 300,
                },
            ],
            does_not_raise(),
            [
                {
                    "reg_id": "EU",
                    "currency": "EUR",
                    "count": 3,
                    "amount": 350,
                    "cities": [
                        {
                            "city_id": "MSK",
                            "count": 2,
                            "amount": 150,
                        },
                        {
                            "city_id": "PAR",
                            "count": 1,
                            "amount": 200,
                        },
                    ],
                },
                {
                    "reg_id": "US",
                    "currency": "USD",
                    "count": 1,
                    "amount": 300,
                    "cities": [
                        {
                            "city_id": "NY",
                            "count": 1,
                            "amount": 300,
                        }
                    ],
                },
            ],
        ),

        # 2. Пустой вход
        (
            [
                Level(name="regions", main="reg_id"),
            ],
            [],
            does_not_raise(),
            [],
        ),

        # 3. Один уровень без вложенности
        (
            [
                Level(name="regions", main="reg_id"),
            ],
            [
                {
                    "reg_id": "EU",
                    "amount": 100,
                },
                {
                    "reg_id": "US",
                    "amount": 200,
                },
            ],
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

        # 4. Три уровня вложенности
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
                {
                    "reg_id": "EU",
                    "city_id": "MSK",
                    "shop_id": "B",
                    "amount": 200,
                },
            ],
            does_not_raise(),
            [
                {
                    "reg_id": "EU",
                    "count": 2,
                    "amount": 300,
                    "cities": [
                        {
                            "city_id": "MSK",
                            "count": 2,
                            "amount": 300,
                            "shops": [
                                {
                                    "shop_id": "A",
                                    "count": 1,
                                    "amount": 100,
                                },
                                {
                                    "shop_id": "B",
                                    "count": 1,
                                    "amount": 200,
                                },
                            ],
                        }
                    ],
                }
            ],
        ),

        # 5. Одинаковые дочерние элементы у разных родителей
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
                        }
                    ],
                },
                {
                    "reg_id": "US",
                    "count": 1,
                    "amount": 200,
                    "cities": [
                        {
                            "city_id": "MSK",
                            "count": 1,
                            "amount": 200,
                        }
                    ],
                },
            ],
        ),

        # 6. Отсутствие обязательного поля amount
        (
            [
                Level(name="regions", main="reg_id"),
            ],
            [
                {
                    "reg_id": "EU",
                },
            ],
            pytest.raises(KeyError, match="amount"),
            None,
        ),

        # 7. Отсутствие обязательного идентификатора
        (
            [
                Level(name="regions", main="reg_id"),
            ],
            [
                {
                    "amount": 100,
                },
            ],
            pytest.raises(KeyError, match="reg_id"),
            None,
        ),

        # 8. Отсутствие конфигурации уровней
        (
            [],
            [
                {
                    "reg_id": "EU",
                    "amount": 100,
                },
            ],
            pytest.raises(ValueError),
            None,
        ),

        # 9. Большая агрегация одного уровня
        (
            [
                Level(name="regions", main="reg_id"),
            ],
            [
                {
                    "reg_id": "EU",
                    "amount": 10,
                },
            ]
            * 100,
            does_not_raise(),
            [
                {
                    "reg_id": "EU",
                    "count": 100,
                    "amount": 1000,
                }
            ],
        ),
    ],
)