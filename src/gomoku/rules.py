import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from gomoku.board import Board, Move
from gomoku.constants import DIRECTIONS, EMPTY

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


def get_winning_line(board: Board, last_move: Move) -> list[Move]:
    """返回获胜的五子连线位置列表，如果没有获胜返回空列表"""
    player = board.get(last_move.row, last_move.col)
    if player == EMPTY:
        return []
    
    for dr, dc in DIRECTIONS:
        # 向左/上方向数
        left_count = _count_one_side(board, last_move.row, last_move.col, -dr, -dc, player)
        # 向右/下方向数
        right_count = _count_one_side(board, last_move.row, last_move.col, dr, dc, player)
        total = 1 + left_count + right_count
        
        if total >= 5:
            # 找到获胜线，收集所有位置
            winning_moves = []
            # 从最远左/上端开始
            start_r = last_move.row - dr * left_count
            start_c = last_move.col - dc * left_count
            # 收集5个或更多位置
            for i in range(total):
                winning_moves.append(Move(start_r + dr * i, start_c + dc * i))
            return winning_moves[:5]  # 只返回前5个（标准五子棋）
    
    return []