from dataclasses import dataclass
from ..agents.base import Agent
from .arena import play_game
from ..constants import BLACK,WHITE,EMPTY

@dataclass
class MatchStates:
    agent1_wins:int =0
    agent2_wins:int =0
    draws:int=0
    total_games:int=0

    agent1_as_black_wins:int=0
    agent1_as_white_wins:int=0

def run_match(agent1:Agent,agent2:Agent,num_games:int=20,board_size:int=15)->MatchStates:
    states = MatchStates(total_games=num_games)
    half = num_games //2

    for i in range(num_games):
        #前half局agent1执黑,后half局agent1执白
        if i<half:
            black_agent = agent1
            white_agent = agent2
            agent1_is_black = True
        else:
            black_agent = agent2
            white_agent = agent1
            agent1_is_black = False

        result = play_game(black_agent,white_agent,board_size=board_size,verbose=False)

        if result.winner == EMPTY:
            states.draws +=1
        elif agent1_is_black and result.winner == BLACK:
            states.agent1_wins +=1
            states.agent1_as_black_wins +=1
        elif (not agent1_is_black) and result.winner == WHITE:
            states.agent1_wins +=1
            states.agent1_as_white_wins +=1
        else:
            states.agent2_wins +=1
    return states
