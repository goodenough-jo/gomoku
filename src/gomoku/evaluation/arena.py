# play_game()
# 核心对战, 在run_benchmark,benchmark,record 中调用

from dataclasses import dataclass
from typing import Optional
from ..agents.base import Agent
from ..state import GameState
from ..constants import BLACK,WHITE,EMPTY
from ..board import Move

@dataclass
class GameResult:
    winner:int
    num_moves:int
    moves:list[dict[str,int]]
    board_size:int
    black_agent_name:str
    white_agent_name:str
    last_move:Optional[Move]=None  # 最后一步落子位置，用于标记获胜线

# 获取agent名称（Random/Human），用于保存对战记录
def _agent_name(agent:Agent)->str:
    return agent.__class__.__name__

# 对战函数，ai对战
def play_game(black_agent:Agent,white_agent:Agent,board_size:int=15,verbose:bool=False)->GameResult:
    state = GameState.new_game(size=board_size)

    agents={
        BLACK:black_agent,
        WHITE:white_agent,
    }

    while not state.is_over():
        current_agent = agents[state.next_player]
        move = current_agent.select_move(state)
        state = state.apply_move(move)

        if verbose:
            state.board.display()
            print()
    
    #把move_history转化成适合保存的Json结构
    moves_data:list[dict[str,int]] = []
    for move,player in state.move_history:
        moves_data.append({
            "player":player,
            "row":move.row,
            "col":move.col,
        })


    # 获取最后一步
    last_move = state.move_history[-1][0] if state.move_history else None
    
    return GameResult(
        winner=state.winner(),
        num_moves=len(state.move_history),
        moves=moves_data,
        board_size=board_size,
        black_agent_name=_agent_name(black_agent),
        white_agent_name=_agent_name(white_agent),
        last_move=last_move,
    )