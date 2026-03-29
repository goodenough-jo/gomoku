# 人机交互下一盘棋

import sys
from typing import Optional

sys.path.append("src")

from gomoku.constants import BLACK , WHITE , EMPTY
from gomoku.state import GameState
from gomoku.agents.human_agent import HumanAgent
from gomoku.agents.random_agent import RandomAgent

#处理命令(悔棋/退出)
def try_handle_command(state:GameState)->Optional[GameState]:
    raw = input("输入命令(直接回车继续下棋;u[n] 悔棋;q 退出: )").strip().lower()

    if raw == "":
        return None
    if raw in {"q","quit","exit"}:
        raise SystemExit
    
    #处理悔棋
    if raw.startswith("u"):
        parts = raw.split()
        steps = 1
        if len(parts) == 2:
            try:
                steps = int(parts[1])
            except ValueError:
                print("悔棋格式:u 或 u 3\n")
                return state
            
        try:
            return state.undo(steps=steps)
        except ValueError as e:
            print(f"{e}\n")
            return state
        
    print("未知命令.\n")
    return state



def main():
    state = GameState.new_game(size=15)

    black_agent = HumanAgent() 
    white_agent = RandomAgent()

    agents ={
        BLACK:black_agent,
        WHITE:white_agent,
    }    

    while True:
        #打印棋盘
        state.board.display()
        print()

        #判断是否结束
        if state.is_over():
            w = state.winner()
            if w == BLACK:
                print("BLACK(X) 获胜!")
            elif w == WHITE:
                print("WHIITE(O) 获胜！")
            else:
                print("平局")
            return
        
        try:
            maybe_state = try_handle_command(state)
        except SystemExit:
            print("退出对局.")
            return
        
        if maybe_state is not None:
            state = maybe_state
            continue

        agent = agents[state.next_player]

        #下棋
        try:
            move = agent.select_move(state)
            state = state.apply_move(move)
        except SystemExit:
            print("退出对局.")
            return
        except ValueError as e:
            print(f"{e}\n")
            continue

        print()
            



if __name__ == "__main__":
    main()


        
