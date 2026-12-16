class NotFoundError(Exception):
    """Запрошенный объект не существует."""


class ConflictError(Exception):
    """Операция противоречит текущему состоянию данных."""
