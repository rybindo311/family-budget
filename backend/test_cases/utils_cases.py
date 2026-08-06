from contextlib import nullcontext as does_not_raise
import pytest
from src.utils import Level

BUILD_LEVEL_CASES = [
    'levels, data, expectation, expected_check',
    [
        # 1. Позитивный: базовый кейс (твой исходный)
        (
            [Level(name="regions", main="reg_id")],
            [
                {"reg_id": "EU", "amount": 100},
                {"reg_id": "EU", "amount": 50},
            ],
            does_not_raise(),
            lambda root: (
                root["EU"]["amount"] == 150 and
                root["EU"]["count"] == 2 and
                root["EU"]["_children"] == {}
            )
        ),

        # 2. Позитивный: несколько разных сущностей на одном уровне
        (
            [Level(name="regions", main="reg_id")],
            [
                {"reg_id": "EU", "amount": 100},
                {"reg_id": "US", "amount": 200},
            ],
            does_not_raise(),
            lambda root: (
                len(root) == 2 and
                root["EU"]["amount"] == 100 and
                root["US"]["amount"] == 200
            )
        ),

        # 3. Позитивный: проверка сохранения дополнительных полей (others)
        (
            [Level(name="regions", main="reg_id", others=["currency", "manager"])],
            [
                {"reg_id": "EU", "amount": 100, "currency": "EUR", "manager": "John"},
                {"reg_id": "EU", "amount": 50, "currency": "EUR", "manager": "John"}, # Повторная строка не должна затирать original others
            ],
            does_not_raise(),
            lambda root: (
                root["EU"]["currency"] == "EUR" and
                root["EU"]["manager"] == "John"
            )
        ),

        # 4. Позитивный: многоуровневая структура (глубокая агрегация)
        (
            [
                Level(name="regions", main="reg_id"),
                Level(name="cities", main="city_id")
            ],
            [
                {"reg_id": "EU", "city_id": "MSK", "amount": 100},
                {"reg_id": "EU", "city_id": "MSK", "amount": 50},
                {"reg_id": "EU", "city_id": "PAR", "amount": 300},
            ],
            does_not_raise(),
            lambda root: (
                root["EU"]["amount"] == 450 and  # Сумма по всему региону
                root["EU"]["count"] == 3 and     # Общее кол-во строк в регионе
                "MSK" in root["EU"]["_children"] and
                root["EU"]["_children"]["MSK"]["amount"] == 150 and # Сумма конкретно по Москве
                root["EU"]["_children"]["MSK"]["count"] == 2 and
                root["EU"]["_children"]["PAR"]["amount"] == 300
            )
        ),

        # 5. Негативный: в словаре данных отсутствует обязательное поле "amount"
        (
            [Level(name="regions", main="reg_id")],
            [
                {"reg_id": "EU"}, # Нет ключа amount
            ],
            pytest.raises(KeyError, match="amount"),
            None
        ),

        # 6. Негативный: в словаре данных отсутствует главный ключ уровня (main ID)
        (
            [Level(name="regions", main="reg_id")],
            [
                {"amount": 100}, # Нет ключа reg_id
            ],
            pytest.raises(KeyError, match="reg_id"),
            None
        ),

        # 7. Негативный: отсутствует поле, указанное в секции "others"
        (
            [Level(name="regions", main="reg_id", others=["missing_field"])],
            [
                {"reg_id": "EU", "amount": 100}, # Забыли передать missing_field
            ],
            pytest.raises(KeyError, match="missing_field"),
            None
        ),
    ]
]

FORMAT_TO_LIST_CASES  = [
    'levels, data, expectation, expected_check',
    [
        # 1. Позитивный: пустой словарь на входе -> пустой список на выходе
        (
            [Level(name="regions", main="reg_id")],
            {},
            does_not_raise(),
            lambda result: result == []
        ),

        # 2. Позитивный: один уровень (проверяем, что узел стал чистым, без _children)
        (
            [Level(name="regions", main="reg_id")],
            {
                "EU": {"reg_id": "EU", "count": 2, "amount": 150, "_children": {}}
            },
            does_not_raise(),
            lambda result: (
                len(result) == 1 and
                result[0]["reg_id"] == "EU" and
                "_children" not in result[0]  # Ключ должен быть удален!
            )
        ),

        # 3. Позитивный: два уровня (проверяем успешное переименование во вложенный список)
        (
            [
                Level(name="regions", main="reg_id"),
                Level(name="cities", main="city_id")
            ],
            {
                "EU": {
                    "reg_id": "EU",
                    "count": 1,
                    "amount": 100,
                    "_children": {
                        "MSK": {"city_id": "MSK", "count": 1, "amount": 100, "_children": {}}
                    }
                }
            },
            does_not_raise(),
            lambda result: (
                len(result) == 1 and
                "cities" in result[0] and                  # Появилось правильное имя группы
                isinstance(result[0]["cities"], list) and   # Теперь это список
                len(result[0]["cities"]) == 1 and
                result[0]["cities"][0]["city_id"] == "MSK" and
                "_children" not in result[0] and            # У региона нет _children
                "_children" not in result[0]["cities"][0]   # У города тоже нет _children
            )
        ),

        # 4. Позитивный: глубокий уровень пуст (проверяем, что пустой _children не создает пустой ключ)
        (
            [
                Level(name="regions", main="reg_id"),
                Level(name="cities", main="city_id")
            ],
            {
                "EU": {
                    "reg_id": "EU",
                    "count": 1,
                    "amount": 100,
                    "_children": {}  # У региона нет городов в данных
                }
            },
            does_not_raise(),
            lambda result: (
                len(result) == 1 and
                "cities" not in result[0] and  # Ключ "cities" не должен создаваться, если детей нет
                "_children" not in result[0]
            )
        ),

        # 5. Негативный: структура row повреждена (отсутствует ключ _children)
        (
            [Level(name="regions", main="reg_id")],
            {
                "EU": {"reg_id": "EU", "count": 2, "amount": 150}  # Забыли положить _children
            },
            does_not_raise(),  # .pop() с дефолтным значением {} не упадет
            lambda result: (
                len(result) == 1 and
                "_children" not in result[0]
            )
        ),
    ]
]