from app.domain.invoice import Invoice


class InMemoryRepository[T]:
    """A simple in-memory repository for storing objects by ID."""

    def __init__(self) -> None:
        self._items: dict[str, T] = {}

    def save(self, item_id: str, item: T) -> None:
        self._items[item_id] = item

    def get(self, item_id: str) -> T | None:
        return self._items.get(item_id)

    def delete(self, item_id: str) -> bool:
        if item_id in self._items:
            del self._items[item_id]
            return True
        return False

    def list_all(self) -> list[T]:
        return list(self._items.values())


InvoiceRepository = InMemoryRepository[Invoice]
