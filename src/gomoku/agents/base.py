from abc import ABC , abstractmethod

from ..board import Move
from ..state import GameState

class Agent(ABC):
    @abstractmethod
    def select_move(self , state: GameState) -> Move:
        raise NotImplementedError

