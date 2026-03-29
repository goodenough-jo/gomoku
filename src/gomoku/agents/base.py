from abc import ABC , abstractmethod

from ..board import Move
from ..state import GameState

class Agent(ABC):
    @abstractmethod
    def select_move(self , state: GameState) -> Move:
        raise NotImplementedError
        # 策略模式，统一接口，具体实现由子类完成；抽象方法，强制子类实现select_move方法
        # 游戏循环调用只需agent.select_move(state)即可
