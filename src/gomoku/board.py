from gomoku.constants import EMPTY,STONE_TO_CHAR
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
    def display(self, winning_moves: list[Move] = None) -> None:
        """
        打印棋盘
        Args:
            winning_moves: 获胜连线的位置列表，这些位置会用 * 标记
        """
        # 将获胜位置转换为集合以便快速查找
        winning_set = set((m.row, m.col) for m in winning_moves) if winning_moves else set()
        
        # 列标题：每个列号占3字符宽度（右对齐）
        header = "    " + "".join(f"{c:>3}" for c in range(self.size))
        print(header)
        print("   +" + "---" * self.size)
        for r in range(self.size):
            # 每个棋子占3字符宽度，获胜位置用 * 包裹
            row_chars = ""
            for c in range(self.size):
                char = STONE_TO_CHAR[self.grid[r][c]]
                if (r, c) in winning_set:
                    # 获胜位置用 * 标记，如 *X* 或 *O*
                    row_chars += f"*{char}*" if self.grid[r][c] != EMPTY else f"{char:>3}"
                else:
                    row_chars += f"{char:>3}"
            print(f"{r:>3}|{row_chars}")

    def copy(self) -> "Board":
        new_board = Board(size=self.size)
        new_board.grid = [row[:] for row in self.grid]
        return new_board
    
    
