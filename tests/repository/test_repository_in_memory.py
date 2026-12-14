from apexdevkit.key_fn import AttributeKey
from apexdevkit.repository import InMemoryRepository
from tests.entities import Apple
from tests.forge import Forge
from tests.forgers import ForgerOf

from .tester import RepositoryTester


class TestRepositoryInMemory(RepositoryTester[Apple]):
    def forge(self) -> ForgerOf[Apple]:
        return Forge().apple()

    def repository(self) -> InMemoryRepository[Apple]:
        return InMemoryRepository[Apple]().with_key(function=AttributeKey("code"))
