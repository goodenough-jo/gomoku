from dataclasses import dataclass
from ..agents.base import Agent
from ..state import GameState
from ..constants import BLACK,WHITE,EMPTY

@dataclass
class GameResult:
    winner:int
    num_moves:int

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

    return GameResult(
        winner=state.winner(),
        num_moves=len(state.move_history),
    )