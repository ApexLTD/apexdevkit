from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any

from pypebbles import JsonDict

if TYPE_CHECKING:
    from collections.abc import Iterable, Mapping

    from apexdevkit.formatter import Formatter
    from apexdevkit.repository import Entity, Repository


@dataclass(frozen=True, kw_only=True)
class RestfulResource[T]:
    service: RestfulService[T]
    formatter: Formatter[Mapping[str, Any], T]

    def create_one(self, item: Mapping[str, Any]) -> Mapping[str, Any]:
        result = self.service.create_one(self.formatter.load(item))

        return self.formatter.dump(result)

    def read_one(self, item_id: str) -> Mapping[str, Any]:
        result = self.service.read_one(item_id)

        return self.formatter.dump(result)

    def read_many(self, **params: Any) -> Iterable[Mapping[str, Any]]:
        result = self.service.read_many(JsonDict(params))

        return [self.formatter.dump(item) for item in result]

    def update_one(self, item_id: str, **with_fields: Any) -> Mapping[str, Any]:
        current = self.service.read_one(item_id)
        updated = {**self.formatter.dump(current), **with_fields}
        result = self.service.update_one(self.formatter.load(updated))

        return self.formatter.dump(result)

    def replace_one(self, item: Mapping[str, Any]) -> Mapping[str, Any]:
        result = self.service.update_one(self.formatter.load(item))

        return self.formatter.dump(result)

    def delete_one(self, item_id: str) -> None:
        self.service.delete_one(item_id)

    @dataclass(kw_only=True)
    class Builder[BT](ABC):
        """Builds the `RestfulResource` of one request. Implement `service`.

        `DependableBuilder` calls `with_user` when it was given a user extractor and
        `with_parent` when it was given the parent's name, both before `build`. A
        subclass may override either, call `super()` and then read `self.user` or
        `self.parent_id`, the parent's id from the path. Both are unset until then.

        `DependableBuilder.from_builder` gives each request a shallow copy. Values set
        on `self` belong to that request. The objects in the fields, such as a
        repository, are shared by all requests, so never store a value of a request
        inside them.
        """

        formatter: Formatter[Mapping[str, Any], BT]

        parent_id: str = field(init=False)
        user: Any = field(init=False)

        def with_user(self, user: Any) -> RestfulResource.Builder[BT]:
            self.user = user

            return self

        def with_parent(self, identity: str) -> RestfulResource.Builder[BT]:
            self.parent_id = identity

            return self

        def build(self) -> RestfulResource[BT]:
            return RestfulResource(
                service=self.service(),
                formatter=self.formatter,
            )

        @abstractmethod
        def service(self) -> RestfulService[BT]:
            pass

    @dataclass(kw_only=True)
    class PreBuilt[PBT](Builder[PBT]):  # pragma: no cover
        instance: RestfulService[PBT]

        def service(self) -> RestfulService[PBT]:
            return self.instance


class RestfulService[T]:
    """What a REST resource needs from its storage; override what the routes use.

    Every method takes its arguments positionally: `item` is a whole item and
    `item_id` the id of one. Raise `DoesNotExistError` for an id that is not there,
    `ExistsError` when creating one that is, and `ForbiddenError` when the caller may
    not; the routes answer 404, 409 and 403.
    """

    def create_one(self, item: T) -> T:
        """Store a new item and return it."""
        raise NotImplementedError

    def read_one(self, item_id: str) -> T:
        """Return the item with `item_id`."""
        raise NotImplementedError

    def read_all(self) -> Iterable[T]:
        """Return every item."""
        raise NotImplementedError

    def read_many(self, query: JsonDict) -> Iterable[T]:
        """Read the items the `query` selects; override it to support a filter.

        `query` holds only the parameters that were sent. Without a filter, which is an
        empty `query`, this reads every item through `read_all`.
        """
        if query:
            raise NotImplementedError

        return self.read_all()

    def update_one(self, item: T) -> T:
        """Store the whole `item` over the one with the same id and return it."""
        raise NotImplementedError

    def delete_one(self, item_id: str) -> T:
        """Delete the item with `item_id` and return it."""
        raise NotImplementedError


@dataclass(frozen=True)
class RestfulRepository[T: Entity](RestfulService[T]):
    repository: Repository[T]

    def create_one(self, item: T) -> T:
        return self.repository.create(item)

    def read_one(self, item_id: str) -> T:
        return self.repository.read(item_id)

    def read_all(self) -> Iterable[T]:
        yield from self.repository

    def update_one(self, item: T) -> T:
        self.repository.update(item)

        return item

    def delete_one(self, item_id: str) -> T:
        result = self.repository.read(item_id)

        self.repository.delete(item_id)

        return result
