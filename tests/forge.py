from dataclasses import dataclass, field

from pytest_apex import GeneralistForger

from tests.forgers import AnimalForger, CompanyForger


@dataclass(frozen=True)
class Forge:
    forge: GeneralistForger = field(default_factory=GeneralistForger)

    def animal(self) -> AnimalForger:
        return AnimalForger(forge=self.forge)

    def company(self) -> CompanyForger:
        return CompanyForger(forge=self.forge)
