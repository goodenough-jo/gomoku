"""
蒙特卡洛树搜索 (MCTS) Agent

MCTS 四个步骤：
1. Selection: 从根节点选择最有希望的子节点（使用 UCT）
2. Expansion: 当到达未完全扩展的节点时，添加一个新子节点
3. Simulation: 从新节点开始随机模拟对局到结束
4. Backpropagation: 将模拟结果传回路径上的所有节点
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

import random
import math
import time
from typing import Optional

from gomoku.agents.base import Agent
from gomoku.state import GameState
from gomoku.board import Move
from gomoku.constants import BLACK, WHITE, EMPTY


class MCTSNode:
    """MCTS 树节点"""
    
    def __init__(self, state: GameState, parent: Optional['MCTSNode'] = None, move: Optional[Move] = None):
        self.state = state  # 当前游戏状态
        self.parent = parent  # 父节点
        self.move = move  # 到达此节点的走法
        self.children: list['MCTSNode'] = []  # 子节点
        self.visits = 0  # 访问次数
        self.wins = 0  # 胜利次数（从当前玩家视角）
        self.untried_moves = state.legal_moves()  # 未尝试的走法
    
    def is_fully_expanded(self) -> bool:
        """是否所有走法都已尝试过"""
        return len(self.untried_moves) == 0
    
    def best_child(self, exploration_constant: float = 1.414) -> 'MCTSNode':
        """使用 UCT 公式选择最佳子节点"""
        # 过滤掉未访问的子节点（避免除以零）
        visited_children = [c for c in self.children if c.visits > 0]
        if not visited_children:
            # 如果都没有访问过，随机选一个
            return random.choice(self.children)
        
        # UCT = wins/visits + c * sqrt(log(parent_visits) / visits)
        choices_weights = [
            (child.wins / child.visits) + exploration_constant * math.sqrt(
                math.log(self.visits) / child.visits
            )
            for child in visited_children
        ]
        return visited_children[choices_weights.index(max(choices_weights))]
    
    def expand(self) -> 'MCTSNode':
        """扩展一个新子节点"""
        move = self.untried_moves.pop(random.randrange(len(self.untried_moves)))
        new_state = self.state.apply_move(move)
        child = MCTSNode(new_state, parent=self, move=move)
        self.children.append(child)
        return child
    
    def update(self, result: float):
        """更新节点统计（result: 1=胜利, 0.5=平局, 0=失败）"""
        self.visits += 1
        self.wins += result
    
    def backpropagate(self, result: float):
        """反向传播结果到根节点"""
        self.update(result)
        if self.parent:
            # 结果需要翻转，因为父节点是对手视角
            self.parent.backpropagate(1 - result)


class MCTSAgent(Agent):
    """蒙特卡洛树搜索 AI"""
    
    def __init__(self, time_limit: float = 3.0, max_iterations: int = 5000):
        """
        Args:
            time_limit: 每次决策的时间限制（秒）
            max_iterations: 最大模拟次数（备用限制）
        """
        self.time_limit = time_limit
        self.max_iterations = max_iterations
    
    def select_move(self, state: GameState) -> Move:
        """使用 MCTS 选择最佳走法"""
        moves = state.legal_moves()
        if not moves:
            raise ValueError("没有可用落子.")
        
#        # 打印当前棋盘状态----------------------
#       print(f"\n[MCTS] 当前玩家: {'黑(X)' if state.next_player == 1 else '白(O)'}")
#       state.board.display()
#       print()
        
        # 如果只有一个可选走法，直接返回
        if len(moves) == 1:
            print(f"[MCTS] 只有一个可选走法，直接选择: ({moves[0].row}, {moves[0].col})")
            return moves[0]
        
        # 创建根节点
        root = MCTSNode(state)
        
        # 记录开始时间
        start_time = time.time()
        iterations = 0
        
        # 在时间和迭代次数限制内进行搜索
        while (time.time() - start_time < self.time_limit and 
               iterations < self.max_iterations):
            
            # 1. Selection: 从根节点选择到叶子节点
            node = self._select(root)
            
            # 2. Expansion: 如果节点未完全扩展，扩展一个新子节点
            if not node.state.is_over() and not node.is_fully_expanded():
                node = node.expand()
            
            # 3. Simulation: 从新节点开始随机模拟对局
            result = self._simulate(node.state)
            
            # 4. Backpropagation: 反向传播结果
            node.backpropagate(result)
            
            iterations += 1
        
        # 如果没有扩展任何子节点（时间太短），随机选择一个走法
        if not root.children:
            return random.choice(moves)
        
        # 选择访问次数最多的走法（最稳健的选择）
        best_child = max(root.children, key=lambda c: c.visits)
        
        # 打印调试信息
        print(f"[MCTS] 模拟次数: {iterations}, 选择走法: ({best_child.move.row}, {best_child.move.col}), "
              f"胜率: {best_child.wins/best_child.visits:.2%}")
        
        return best_child.move
    
    def _select(self, node: MCTSNode) -> MCTSNode:
        """选择阶段：从根节点遍历到可扩展的叶子节点"""
        # 一直往下走，直到找到：1) 游戏结束 或 2) 还有未尝试的走法
        while not node.state.is_over() and node.is_fully_expanded():
            if node.children:
                node = node.best_child()
            else:
                break
        return node
    
    def _simulate(self, state: GameState) -> float:
        """模拟阶段：使用启发式随机走棋直到结束，返回结果"""
        current_state = state
        
        # 启发式模拟对局 - 优先选择靠近已有棋子的位置
        while not current_state.is_over():
            moves = current_state.legal_moves()
            if not moves:
                break
            
            # 使用启发式选择走法，而不是纯随机
            move = self._heuristic_select_move(current_state, moves)
            current_state = current_state.apply_move(move)
        
        # 返回结果（从原始状态玩家的视角）
        winner = current_state.winner()
        if winner == EMPTY:
            return 0.5  # 平局
        elif winner == state.next_player:
            return 1.0  # 胜利
        else:
            return 0.0  # 失败
    
    def _heuristic_select_move(self, state: GameState, moves: list) -> Move:
        """启发式选择走法：基于五子棋棋型评估，只考虑已有棋子周围2格内的位置"""
        if not moves:
            raise ValueError("没有可用走法")
        
        # 获取棋盘大小和当前玩家
        board_size = state.board.size
        player = state.next_player
        opponent = 3 - player  # 黑=1,白=2, 3-1=2, 3-2=1
        center = board_size // 2
        
        # 8个方向：横、竖、两对角（双向检测）
        directions = [
            (-1, 0), (1, 0),   # 竖直
            (0, -1), (0, 1),   # 水平
            (-1, -1), (1, 1),  # 主对角
            (-1, 1), (1, -1)   # 副对角
        ]
        
        def is_near_existing_stone(board, r, c, radius=2):
            """检查位置 (r,c) 是否在已有棋子周围 radius 格内"""
            for dr in range(-radius, radius + 1):
                for dc in range(-radius, radius + 1):
                    if dr == 0 and dc == 0:
                        continue
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < board_size and 0 <= nc < board_size:
                        if board.grid[nr][nc] != EMPTY:
                            return True
            return False
        
        def evaluate_position_8dir(board, r, c, p):
            """评估位置 (r,c) 对玩家 p 的分数（8个方向）"""
            score = 0
            # 四个轴向，每个轴向检测双向
            line_dirs = [
                [(-1, 0), (1, 0)],    # 竖直
                [(0, -1), (0, 1)],    # 水平
                [(-1, -1), (1, 1)],   # 主对角
                [(-1, 1), (1, -1)]    # 副对角
            ]
            
            for dir_pair in line_dirs:
                # 获取该轴向上的棋型（包含当前位置）
                line = get_line_pattern_bidirectional(board, r, c, dir_pair, p)
                score += score_pattern(line, p)
            return score
        
        def get_line_pattern_bidirectional(board, r, c, dir_pair, p):
            """获取某轴向上的棋型模式（双向）"""
            pattern = [p]  # 当前位置假设为 p
            
            # 向两个方向延伸
            for dr, dc in dir_pair:
                for i in range(1, 5):  # 向该方向延伸最多4格
                    nr, nc = r + dr * i, c + dc * i
                    if 0 <= nr < board_size and 0 <= nc < board_size:
                        pattern.append(board.grid[nr][nc])
                    else:
                        pattern.append(-1)  # 边界
                        break
            return pattern
        
        def score_pattern(pattern, p):
            """根据棋型评分（检测连续子）"""
            if len(pattern) < 5:
                return 0
            
            # 从当前位置向两边统计
            consecutive = 1  # 包含当前位置
            empty_before = 0
            empty_after = 0
            blocked = False
            
            # 统计连续子（从索引1开始，因为0是当前位置）
            for i in range(1, min(5, len(pattern))):
                if pattern[i] == p:
                    consecutive += 1
                elif pattern[i] == EMPTY:
                    empty_after = 1
                    break
                else:  # 对手或边界
                    blocked = True
                    break
            
            # 评分标准
            if consecutive >= 5:
                return 100000  # 五连
            elif consecutive == 4:
                if not blocked or empty_after:
                    return 10000   # 活四/冲四
                else:
                    return 1000
            elif consecutive == 3:
                if empty_after:
                    return 1000    # 活三/眠三
                else:
                    return 100
            elif consecutive == 2:
                if empty_after:
                    return 100     # 活二
                else:
                    return 10
            return 0
        
        # 第一步：筛选出已有棋子周围2格内的位置
        candidate_moves = []
        for move in moves:
            # 检查是否在已有棋子周围2格内
            if is_near_existing_stone(state.board, move.row, move.col, radius=2):
                candidate_moves.append(move)
        
        # 如果没有候选位置（开局空棋盘），选择中心附近
        if not candidate_moves:
            # 选择距离中心最近的走法
            best_move = min(moves, key=lambda m: abs(m.row - center) + abs(m.col - center))
            return best_move
        
        # 第二步：评估候选位置的分数
        move_scores = []
        for move in candidate_moves:
            score = 0.0
            
            # 1. 中心偏好（次要）
            dist_to_center = abs(move.row - center) + abs(move.col - center)
            score += max(0, 20 - dist_to_center)
            
            # 2. 邻居权重（距离越近分数越高）
            for dr in range(-2, 3):
                for dc in range(-2, 3):
                    if dr == 0 and dc == 0:
                        continue
                    nr, nc = move.row + dr, move.col + dc
                    if 0 <= nr < board_size and 0 <= nc < board_size:
                        dist = abs(dr) + abs(dc)  # 曼哈顿距离
                        weight = (5 - dist) * 10  # 距离越近权重越高
                        if state.board.grid[nr][nc] == player:
                            score += weight * 2  # 自己棋子权重更高
                        elif state.board.grid[nr][nc] == opponent:
                            score += weight      # 对手棋子
            
            # 3. 棋型评估（8方向）
            score += evaluate_position_8dir(state.board, move.row, move.col, player) * 1.0
            score += evaluate_position_8dir(state.board, move.row, move.col, opponent) * 0.8
            
            move_scores.append((move, score))
        
        # 按分数排序，选择前25%的走法
        move_scores.sort(key=lambda x: x[1], reverse=True)
        top_k = max(1, len(move_scores) // 4)  # 前25%
        
        candidates = [m for m, s in move_scores[:top_k]]
        return random.choice(candidates)
