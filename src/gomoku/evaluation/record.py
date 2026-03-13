import json
from pathlib import Path
from .arena import GameResult
from typing import Optional


#附加元信息
def game_result_to_dict(result:GameResult,
                        extra_metadata:Optional[dict[str,any]] = None,
                        )->dict[str,any]:
    if result.winner == 0:
        winner_text = "DRAW"
    elif result.winner == 1:
        winner_text = "BLACK"
    else:
        winner_text="WHITE"
    
    data={
        "board_size":result.board_size,
        "black_agent":result.black_agent_name,
        "white_agent":result.white_agent_name,
        "winner":result.winner,
        "winner_text":winner_text,
        "num_moves":result.num_moves,
        "moves":result.moves,
    }

    if extra_metadata:
        data.update(extra_metadata)

    return data
    


def save_game_record_json(
                        result:GameResult,
                        filepath:str,
                        extra_metadata:Optional[dict[str,any]]=None,
                        )->None:
    
    path = Path(filepath)
    path.parent.mkdir(parents=True,exist_ok=True)

    data=game_result_to_dict(result,extra_metadata)

    with path.open("w",encoding="utf-8") as f:
        json.dump(data,f,ensure_ascii=False,indent=2)

def load_game_record_json(filepath:str)->dict[str,any]:
    path = Path(filepath)

    with path.open("r",encoding="utf-8") as f:
        return json.load(f)