import sys

sys.path.append("src")

from gomoku.board import Board , Move
from gomoku.constants import BLACK , WHITE , EMPTY
from gomoku.rules import check_winner
from gomoku.state import GameState

def main():
    state = GameState.new_game(size=15)

    while True:
        state.board.display()
        print()

        if state.is_over():
            w = state.winner()
            if w == BLACK:
                print("BLACK(X) 获胜!")
            elif w == WHITE:
                print("WHIITE(O) 获胜！")
            else:
                print("平局")
            return
        
        who = "BLACK(X)" if state.next_player == BLACK else "WHITE(O)"
        raw = input(f"{who} 输入落子坐标 'row col' , 或输入 u[n] 悔棋: ").strip()


        if raw.lower() in {"q" , "quit" , "exit"}:
            print("退出对局")
            return
        
        # 悔棋
        if raw.lower().startswith("u"):
            parts = raw.split()
            steps = 1
            if len(parts) == 2:
                try:
                    steps = int(parts[1])
                except ValueError:
                    print("悔棋格式: u 或 u 3\n")
                    continue
            
            try:
                state = state.undo(steps= steps)
            except ValueError as e:
                print(f"{e}\n")
            continue

        parts = raw.split()
        if len(parts) != 2:
            print("输入格式错误,请输入两个整数: row col\n")
            continue
        try:
            r = int(parts[0])
            c = int(parts[1])
        except ValueError:
            print("请你输入整数坐标\n")
            continue

        move = Move(r , c)
        
        try:
            state = state.apply_move(move)
        except ValueError as e:
            print(f"{e}\n")
            continue

        print()

# def main():
#     #定义：board 当前棋手current 回合 最大回合数
#     board = Board(size=15)
#     current = BLACK
#     moves_played = 0
#     max_moves = board.size * board.size

#     #每回合
#     while True:
#         # 打印棋盘
#         board.display()
#         print()

#         # 提示输入 raw接收
#         who = "BLACK(X)" if current == BLACK else "WHITE(O)"
#         raw = input(f"{who} 输入落子坐标 'row col'(例如 7 7): ").strip()
#         ##退出对局
#         if raw.lower() in {"q" , "quit" , "exit"}:
#             print("退出对局.")
#             return
#         parts = raw.split()
#         ## 检验输入
#         if len(parts) != 2:
#             print("输入格式错误,请输入两个整数: row col\n")
#             continue

#         try:
#             r = int(parts[0])
#             c = int(parts[1])
#         except ValueError:
#             print("请输入整数坐标。\n")
#             continue

#         move = Move(r , c)
#         ok = board.place_stone(move,current)
#         if not ok:
#             print("非法落子：越界或该位置已有棋子\n")
#             continue

#         moves_played += 1
#         winner = check_winner(board , move)
#         if winner != EMPTY:
#             board.display()
#             print("\nBLACK(X) 获胜!" if winner == BLACK else "\nWHITE(O) 获胜!")
#             return
        
#         if moves_played >= max_moves:
#             board.display()
#             print("\n平局(棋盘下满)")
#             return
        
#         current = WHITE if current == BLACK else BLACK
#         print()

if __name__ == "__main__":
    main()


        
