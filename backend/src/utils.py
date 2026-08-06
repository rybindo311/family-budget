from dataclasses import dataclass, field
from typing import Any


@dataclass
class Level:
    name: str
    main: str
    others: list[str] = field(default_factory=list)

class JsonTreeBuilder:

    def __init__(self, levels: list[Level]):
        self.levels = levels
        self.max_depth = len(levels)

    def _build_level(
            self,
            row: dict,
            root: dict,
            depth: int = 0
    ) -> None:
        cur_level = self.levels[depth]
        item_id_name = cur_level.main
        item_id = row[item_id_name]

        if item_id not in root:
            root[item_id] = (
                    {item_id_name: item_id}
                    | {item: row[item] for item in cur_level.others}
                    | {"count": 1, "amount": row["amount"]}
                    | {"_children": {}}
            )
        else:
            root[item_id]["count"] += 1
            root[item_id]["amount"] += row["amount"]

        if depth + 1 < self.max_depth:
            self._build_level(
                row=row,
                root=root[item_id]["_children"],
                depth=depth + 1
            )

    def _format_to_lists(
            self,
            data: dict[str, Any],
            depth: int = 0
    ) -> list[dict]:

        list_data = []

        for row in data.values():
            child_group = row.pop("_children", {})
            next_depth = depth + 1
            if next_depth < self.max_depth and child_group:
                child_group_name = self.levels[next_depth].name
                row[child_group_name] = self._format_to_lists(
                    data=child_group,
                    depth=next_depth,
                )

            list_data.append(row)
        return list_data

    def build_json_tree(self, flat_data: list[dict[str, any]]) -> list[dict]:

        tree_data = {}

        for row in flat_data:
            self._build_level(row=row, root=tree_data)

        return self._format_to_lists(data=tree_data)
