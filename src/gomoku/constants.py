#定义常量
EMPTY = 0
BLACK = 1
WHITE = 2

STONE_TO_CHAR = {
    EMPTY: ".",
    BLACK: "X",
    WHITE: "O",
}

#四个方向，根据board[row][col]
DIRECTIONS = [
    (0,1),  # 横向->
    (1,0),  # 纵向
    (1,1),  # 主对角线
    (1,-1), # 副对角线
]