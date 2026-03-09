from .base import Agent
from ..state import GameState
from  ..constants import BLACK,WHITE
from ..board import Move

class HuamAgent(Agent):
    def select_move(self,state:GameState)->Move:
        who = "BLACK(X)" if state.next_player == BLACK else "WHITE(O)"
        while True:
            raw = input(f"{who} 输入'row col',或 u[n] 悔棋, 或q退出: ").strip().lower()

            if raw in {"q","quit","exit"}:
                raise SystemExit
            
            #悔棋交给上层处理
            parts = raw.split()
            if len(parts) !=2:
                print("格式错误,请输入两个整数,例如:7 7\n ")
                continue
            try:
                r = int(parts[0])
                c = int(parts[1])
            except ValueError:
                print("请输入整数坐标.\n")
                continue

            return Move(r,c)