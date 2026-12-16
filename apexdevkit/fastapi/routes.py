from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Any, Protocol

from fastapi.routing import APIRoute

if TYPE_CHECKING:
    from collections.abc import Callable

    from fastapi import APIRouter


class Routes(Protocol):  # pragma: no cover
    """Somewhere to add a route. Each implementation adds one concern."""

    def add(self, path: str, endpoint: Callable[..., Any], **kwargs: Any) -> None:
        pass


@dataclass(frozen=True, kw_only=True)
class PlainRoutes:
    """Adds routes to an `APIRouter` as they are."""

    router: APIRouter

    def add(self, path: str, endpoint: Callable[..., Any], **kwargs: Any) -> None:
        self.router.add_api_route(path, endpoint, **kwargs)


@dataclass(frozen=True, kw_only=True)
class UniqueRoutes:
    """Rejects a route whose method and path are already taken on the router.

    Starlette keeps the first route for a method and path and silently ignores later
    ones, so a duplicate is always a mistake. Routes that were on the router before
    it was wrapped count too.
    """

    router: APIRouter
    inner: Routes

    def add(self, path: str, endpoint: Callable[..., Any], **kwargs: Any) -> None:
        self._ensure_free(self.router.prefix + path, kwargs.get("methods"))

        self.inner.add(path, endpoint, **kwargs)

    def _ensure_free(self, full_path: str, methods: list[str] | None) -> None:
        new_methods = {method.upper() for method in methods or ["GET"]}

        for route in self.router.routes:
            if not isinstance(route, APIRoute) or route.path != full_path:
                continue

            taken = new_methods & (route.methods or set())
            if taken:
                raise ValueError(
                    f"{'/'.join(sorted(taken))} '{full_path}' is already added by "
                    f"'{route.summary}', use only one route for each method and path, "
                    "for example one of with_read_all and with_read_many."
                )


@dataclass(frozen=True, kw_only=True)
class HiddenUnderscoreRoutes:
    """Also serves a path containing `-` with `_` in its place.

    The extra route points at the same endpoint, is left out of the OpenAPI schema and
    gets the operation id `<operation>_alias`.
    """

    inner: Routes

    def add(self, path: str, endpoint: Callable[..., Any], **kwargs: Any) -> None:
        self.inner.add(path, endpoint, **kwargs)

        if "-" not in path:
            return

        operation = kwargs.get("operation_id") or endpoint.__name__

        self.inner.add(
            path.replace("-", "_"),
            endpoint,
            **{
                **kwargs,
                "operation_id": f"{operation}_alias",
                "include_in_schema": False,
            },
        )
