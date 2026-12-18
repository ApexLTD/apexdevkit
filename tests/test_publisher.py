from dataclasses import dataclass, field

from apexdevkit.observer import Publisher


@dataclass
class Recorder:
    name: str
    events: list[tuple[str, str, list[int]]] = field(default_factory=list)

    def on_create(self, *, items: list[int]) -> None:
        self.events.append((self.name, "create", items))

    def on_update(self, *, items: list[int]) -> None:
        self.events.append((self.name, "update", items))

    def on_delete(self, *, items: list[int]) -> None:
        self.events.append((self.name, "delete", items))


def test_should_notify_every_observer_in_attachment_order() -> None:
    first, second = Recorder("first"), Recorder("second")
    publisher = Publisher[int]().attach(first).attach(second)

    assert publisher.notify_create(items=[1, 2]) == [1, 2]

    assert first.events == [("first", "create", [1, 2])]
    assert second.events == [("second", "create", [1, 2])]


def test_should_notify_updates_and_deletes() -> None:
    observer = Recorder("o")
    publisher = Publisher[int]().attach(observer)

    publisher.notify_update(items=[3])
    publisher.notify_delete(items=[4, 5])

    assert observer.events == [("o", "update", [3]), ("o", "delete", [4, 5])]


def test_should_wrap_a_single_item_and_return_it() -> None:
    observer = Recorder("o")
    publisher = Publisher[int]().attach(observer)

    assert publisher.notify_create_one(1) == 1
    assert publisher.notify_update_one(2) == 2
    assert publisher.notify_delete_one(3) == 3

    assert observer.events == [
        ("o", "create", [1]),
        ("o", "update", [2]),
        ("o", "delete", [3]),
    ]


def test_should_do_nothing_without_observers() -> None:
    assert Publisher[int]().notify_create(items=[1]) == [1]
