from __future__ import annotations

from dataclasses import dataclass

from pypebbles.http import HttpUrl


@dataclass
class RestfulName:
    singular: str

    plural: str = ""

    def __post_init__(self) -> None:
        self.plural = self.plural or as_plural(self.singular)

    def __add__(self, other: str) -> str:
        return HttpUrl(self.plural) + other


# Words that end in "f" or "fe" and take "ves". Others, such as "chef" or "roof",
# just take "s".
_VES_ENDINGS = (
    "elf",
    "wolf",
    "leaf",
    "loaf",
    "half",
    "calf",
    "thief",
    "life",
    "knife",
    "wife",
)
_SIBILANTS = ("ch", "sh", "s", "x", "z")
_VOWELS = "aeiou"


def as_plural(singular: str) -> str:
    """Pluralize a singular English noun; pass `plural` to name an exception."""
    for ending in _VES_ENDINGS:
        if singular.endswith(ending):
            return singular.removesuffix("fe").removesuffix("f") + "ves"

    if singular.endswith("y") and singular[-2:-1] not in _VOWELS:
        return singular.removesuffix("y") + "ies"

    if singular.endswith(_SIBILANTS):
        return singular + "es"

    return singular + "s"
