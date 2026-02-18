from constants import EMPTY,STONE_TO_CHAR
from dataclasses import dataclass

@dataclass(frozen=True)
class Move:
    row : int
    col : int

# __init__ 
# 判断棋盘落子是否合法（超边界 是否已有）
# get
# 尝试放置棋子
# 判断棋子
# 获取所有空置格子
# 打印当前棋局 

class Board:
    def __init__(self,size: int = 15):
        self.size = size
        #采用列表实现棋盘15*15
        self.grid : list[list[int]] = [[EMPTY for _ in range(size)] for _ in range(size)]

    # 检查是否在棋盘内
    def is_on_grid(self,row : int,col : int) -> bool:
        return 0 <= row < self.size and 0 <= col < self.size
    
    # 检查某格子是否为空
    def is_empty(self,row : int , col : int) -> bool:
        return self.grid[row][col] == EMPTY
    
    # get某格子
    def get(self , row : int , col : int) -> int:
        return self.grid[row][col]
    
    # 尝试放置棋子，如果越界、已有棋子则返回false 如果为空则true
    def place_stone(self , move : Move , player : int) -> bool:
        if not self.is_on_grid(move.row,move.col):
            return False
        if not self.is_empty(move.row,move.col):
            return False
        self.grid[move.row][move.col] = player
        return True
    
    # 返回所有合法的落子位置
    def legal_moves(self) -> list[Move]:
        moves : list[Move] = []
        for r in range(self.size):
            for c in range(self.size):
                if self.grid[r][c] == EMPTY:
                    moves.append(Move(r,c))
        return moves
    
    # 打印棋盘
    # 有bug，需要调整格式
    def display(self) -> None:
        header = "   "+"  ".join(f"{c:d}" for c in range(self.size))
        print(header)
        for r in range(self.size):
            row_chars = "  ".join(f"{STONE_TO_CHAR[self.grid[r][c]]}" for c in range(self.size))
            print(f"{r:2d} {row_chars}")

    def copy(self) -> "Board":
        new_board = Board(size=self.size)
        new_board.grid = [row[:] for row in self.grid]
        return new_board
    
    
