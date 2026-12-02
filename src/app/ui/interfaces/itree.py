from abc import abstractmethod

from app.ui.common import TreeReference
from .istate import IState


class ITree(IState):

    @abstractmethod
    def create_root(self, name: str) -> None:...

    @abstractmethod
    def clear(self) -> None:...

    @abstractmethod
    def refresh(self) -> None:...

    @abstractmethod
    def get_type_references(self) -> list[TreeReference]:...

# ITree
