from dataclasses import dataclass
from pathlib import Path
from ..agents.base import Agent
from .arena import play_game
from ..constants import BLACK,WHITE,EMPTY
from .record import save_game_record_json
import json

@dataclass
class MatchStates:
    agent1_wins:int =0
    agent2_wins:int =0
    draws:int=0
    total_games:int=0

    agent1_as_black_wins:int=0
    agent1_as_white_wins:int=0

def _safe_name(name:str)->str:
    #把名字转化成适合当文件夹/文件名的形式.
    return name.replace(" ","_").replace("/","_")

#save_records是开关,平时快速测试时,不保存文件;正式实验时,再保存文件
#record_dir时根目录,意思是放在records下面
#每次benchmark会自动创建一个专属文件夹

def run_match(agent1:Agent,
              agent2:Agent,
              num_games:int=20,
              board_size:int=15,
              save_records:bool =False,
              record_dir:str="records",
              )->MatchStates:
    
    states = MatchStates(total_games=num_games)
    half = num_games //2

    # 例：records/RandomAgent_vs_HeuristicAgent/
    match_dir = Path(record_dir)/f"{_safe_name(agent1.__class__.__name__)}_vs_{_safe_name(agent2.__class__.__name__)}"

    if save_records:
        match_dir.mkdir(parents=True,exist_ok=True)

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

        #-----统计结果-------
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

        #------保存棋谱--------
        if save_records:
            game_index = i+1
            filename = match_dir/f"game_{game_index:03d}.json"

            extra_metadata = {
                "game_index":game_index,
                "agent1_name":agent1.__class__.__name__,
                "agent2_name":agent2.__class__.__name__,
                "agent1_is_black":agent1_is_black,
            }

            save_game_record_json(result,str(filename),extra_metadata=extra_metadata)

        #--------生成总表-----------
        if save_records:
            summary_path = match_dir / "summary.json"
            summary_data={
                "agent1_name":agent1.__class__.__name__,
                "agent2_name":agent2.__class__.__name__,
                "board_size":board_size,
                "total_games":states.total_games,
                "agent1_wins":states.agent1_wins,
                "agent2_wins":states.agent2_wins,
                "draws":states.draws,
                "agent1_as_black_wins":states.agent1_as_black_wins,
                "agent2_as_white_wins":states.agent1_as_white_wins,
            }
            with summary_path.open("w",encoding="utf-8") as f:
                json.dump(summary_data,f,ensure_ascii=False,indent=2)

    return states
