import pytest

from tests.forge import Forge


@pytest.fixture(scope="session")
def forge() -> Forge:
    return Forge()
