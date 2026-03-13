import sys
sys.path.append("src")

from gomoku.agents.random_agent import RandomAgent
from gomoku.evaluation.benchmark import run_match
from gomoku.evaluation.record import save_game_record_json
from gomoku.evaluation.arena import play_game


def main():
    old_agent = RandomAgent()
    new_agent = RandomAgent()

    states = run_match(new_agent,old_agent,num_games=10,board_size=15,save_records=True,record_dir="records")

    print("=== 对战结果 ===")
    print(f"总对局数:{states.total_games}")
    print(f"新AI对局:{states.agent1_wins}")
    print(f"旧AI对局:{states.agent2_wins}")
    print(f"平局:{states.draws}")
    print(f"新AI执黑胜局:{states.agent1_as_black_wins}")
    print(f"新AI执白胜局:{states.agent1_as_white_wins}")

    if states.total_games>0:
        win_rate = states.agent1_wins/states.total_games*100
        print(f"新AI总胜率:{win_rate:.1f}%")

if __name__ == "__main__":
    main()

