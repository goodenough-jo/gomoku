from board import Board , Move
from constants import DIRECTIONS , EMPTY

#这个检查的算法时间复杂度很低，最多只有20-30次检查，值得学习

#从起点(start_row, start_col)往(dr, dc)方向数连续同色棋子数量（不含起点）。
def _count_one_side(board : Board , start_row : int , start_col : int , dr : int ,dc : int , player : int) -> int:
    count = 0
    r , c = start_row + dr , start_col + dc
    while board.is_on_grid(r,c) and board.get(r , c) == player:
        count += 1
        r += dr
        c += dc
    return count

#输入最后一步落子的位置，返回赢家（BLACK/WHILTE），如果没赢返回EMPTY
def check_winner(board : Board , last_move : Move) -> int:
    player = board.get(last_move.row , last_move.col)
    if player == EMPTY:
        return EMPTY
    
    #遍历DIRECTIONS，每次遍历计算前后方向所有的棋子
    for dr , dc in DIRECTIONS:
        left = _count_one_side(board , last_move.row , last_move.col , -dr , -dc ,player)
        right = _count_one_side(board , last_move.row , last_move.col , dr , dc ,player)
        total = 1 + left + right
        if total >=5:
            return player
                
    return EMPTY