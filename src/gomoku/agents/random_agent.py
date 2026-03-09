import random
from .base import Agent
from ..state import GameState
from ..board import Move


class RandomAgent(Agent):
    def select_move(self,state:GameState)->Move:
        moves = state.legal_moves()
        if not moves:
            raise ValueError("没有可用落子.")
        return random.choice(moves)     #random.choice从序列中随机选择一个元素
