from dataclasses import dataclass, field


@dataclass
class Level:
    name: str
    main: str
    others: list[str] = field(default_factory=list)


def build_json_tree(flat_data: list[dict[str, any]], levels: list[Level]) -> list[dict]:

    max_depth = len(levels)

    def build_level(
        row_data: dict,
        root: dict,
        levels: list[Level],
        depth: int = 0,
        max_depth: int = max_depth,
    ) -> None:
        cur_level = levels[depth]
        item_id_name = cur_level.main
        item_id = row_data[item_id_name]

        if item_id not in root:
            level_atributes = (
                {item_id_name: item_id}
                | {
                    cur_level.others[i]: row_data[cur_level.others[i]]
                    for i, other in enumerate(cur_level.others)
                }
                | {"count": 1, "amount": row_data["amount"]}
            )
            root[item_id] = level_atributes
        else:
            root[item_id]["count"] += 1
            root[item_id]["amount"] += row_data["amount"]

        depth += 1

        if depth < max_depth:
            next_level = levels[depth].name
            if next_level not in root[item_id]:
                root[item_id][next_level] = {}
            build_level(
                row_data=row_data,
                root=root[item_id][next_level],
                levels=levels,
                depth=depth,
            )

        depth -= 1

    tree_data = {}

    for row in flat_data:
        build_level(row_data=row, root=tree_data, levels=levels)

    def format_to_lists(
        data: dict, levels: list[Level], depth: int = 0, max_depth: int = max_depth
    ) -> list[dict]:

        list_data = []

        for row in data.values():
            next_depth = depth + 1
            if next_depth < max_depth:
                child_group = levels[next_depth].name
                if child_group in row:
                    row[child_group] = format_to_lists(
                        data=row[child_group], levels=levels, depth=next_depth
                    )

            list_data.append(row)
        return list_data

    return format_to_lists(data=tree_data, levels=levels)
