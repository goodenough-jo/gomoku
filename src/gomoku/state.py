# 把“棋盘 + 轮到谁 + 历史记录 + 终局信息”封装成 GameState
# 并且提供 apply_move() 来推进对局。
# 这样的好处是：AI更好调用
from dataclasses import dataclass
from gomoku.board import Board , Move
from gomoku.constants import BLACK , WHITE , EMPTY
from gomoku.rules import check_winner
from typing import Optional

def _other_player(player: int) -> int:
    return WHITE if player == BLACK else BLACK

#GameState封装了board.py 额外添加了历史记录已经赢家
@dataclass
class GameState:
    board: Board
    next_player: int
    move_history: list[tuple[Move , int]]   #(move , player)
    last_move: Optional[Move] = None    #最后一步
    _winner : int = EMPTY   #胜者

    @classmethod    #工厂模式区别与__init__
    def new_game(cls , size: int = 15)-> "GameState":
        return cls(board = Board(size = size) , next_player = BLACK , move_history = [])
    
    # 判断是否终局
    def is_over(self) -> bool:
        if self._winner != EMPTY:
            return True
        return len(self.move_history) >= self.board.size * self.board.size
    
    
    def winner(self) -> int:
        return self._winner
    
    def is_legal(self , move: Move) -> bool:
        return self.board.is_on_grid(move.row , move.col) and self.board.is_empty(move.row , move.col)
     
    def legal_moves(self) -> list[Move]:
        return self.board.legal_moves()
    
    # 推进一步棋，放回新的GameState
    # 注意：这里是复制棋盘，避免修改旧的状态（更适合搜索AI）
    def apply_move(self , move: Move) -> "GameState":
        if self.is_over():
            raise ValueError("游戏已结束,不能继续落子")
        if not self.is_legal(move):
            raise ValueError("非法落子:越界或位置非空")
        
        # 复制棋盘：复制grid
        new_board = Board(size=self.board.size)
        # new_board.grid = [row[:] for row in self.board.grid]
        new_board = self.board.copy()

        player = self.next_player
        #下棋
        new_board.place_stone(move , player)

        new_history = self.move_history + [(move , player)]

        win = check_winner(new_board , move)

        return GameState(
            board=new_board,
            next_player=_other_player(player),
            move_history=new_history,
            last_move=move,
            _winner=win,
        )
    
    def undo(self , steps: int = 1) -> "GameState":
        if steps <= 0:
            return self
        
        if steps > len(self.move_history):
            raise ValueError("悔棋步数超过历史步数")
        
        # 取剩余历史
        remaining = self.move_history[:-steps]

        # 从新居开始重放
        state = GameState.new_game(size=self.board.size)
        #不使用apply_move是因为player是基于悔棋的一方修改的，所以为了避免耦合性过强，重新写一份
        for mv , player in remaining:
            state = state._replay_one(mv , player)
        
        return state
    # undo内部使用的方法
    def _replay_one(self , move: Move , player: int) -> "GameState":
        new_board = self.board.copy()
        new_board.place_stone(move , player)

        new_history = self.move_history + [(move , player)]
        win = check_winner(new_board , move)

        return GameState(
            board= new_board,
            next_player= _other_player(player),
            move_history= new_history,
            last_move= move,
            _winner= win,
        )

    def current_player(self) -> int:
        return self.next_player
    
    def last_player(self) -> int:
        if not self.move_history:
            return EMPTY
        return self.move_history[-1][1]