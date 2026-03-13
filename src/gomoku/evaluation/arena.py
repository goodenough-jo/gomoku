from dataclasses import dataclass
from ..agents.base import Agent
from ..state import GameState
from ..constants import BLACK,WHITE,EMPTY

@dataclass
class GameResult:
    winner:int
    num_moves:int
    moves:list[dict[str,int]]
    board_size:int
    black_agent_name:str
    white_agent_name:str

def _agent_name(agent:Agent)->str:
    return agent.__class__.__name__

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


    return GameResult(
        winner=state.winner(),
        num_moves=len(state.move_history),
        moves=moves_data,
        board_size=board_size,
        black_agent_name=_agent_name(black_agent),
        white_agent_name=_agent_name(white_agent),
    )