import json
from pathlib import Path
from .arena import GameResult

def game_result_to_dict(result:GameResult)->dict[str,any]:
    return{
        "board_szie":result.board_size,
        "black_agent":result.black_agent_name,
        "white_agent":result.white_agent_name,
        "winner":result.winner,
        "num_moves":result.num_moves,
        "moves":result.moves,
    }

def save_game_record_json(result:GameResult,filepath:str)->None:
    path = Path(filepath)

    #如果目录不存在，就自动创建
    path.parent.mkdir(parents=True,exist_ok=True)

    data=game_result_to_dict(result)

    with path.open("w",encoding="utf-8") as f:
        json.dump(data,f,ensure_ascii=False,indent=2)

def load_game_record_json(filepath:str)->dict[str,any]:
    path = Path(filepath)

    with path.open("r",encoding="utf-8") as f:
        return json.load(f)