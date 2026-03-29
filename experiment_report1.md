# 实验1：MCTSAgent 对战 RandomAgent 基准测试

## 实验目标

验证当前蒙特卡洛树搜索（MCTS）Agent 相比纯随机落子（RandomAgent）是否具有更强的棋力。通过自动对局统计胜率，评估 MCTS 算法在五子棋场景下的有效性。

## 实验方法和过程

### 算法描述

**MCTSAgent** (`src/gomoku/agents/mcts_agent.py`)：

基于蒙特卡洛树搜索，采用 UCT（Upper Confidence bounds applied to Trees）策略的四阶段循环：

1. **Selection**（选择）：从根节点沿 UCT 值最高的子节点向下遍历，直到找到未完全展开的节点或终局节点。UCT 公式：`UCT = wins/visits + 1.414 * sqrt(log(parent_visits) / visits)`。
2. **Expansion**（扩展）：从当前节点的 `untried_moves` 中随机取出一个走法，创建新子节点并加入搜索树。
3. **Simulation**（模拟）：从新节点出发，使用 `_heuristic_select_move()` 进行启发式随机模拟直到终局。启发式策略包含：
   - **邻域过滤**：`is_near_existing_stone(radius=2)` 只考虑已有棋子周围 2 格内的空位，开局空棋盘时选中心。
   - **双向棋型评估**：`get_line_pattern_bidirectional()` 在四个轴向（竖直、水平、主对角、副对角）上双向延伸各 4 格收集棋型数据；`score_pattern()` 根据连子数评分（五连 100000、活四/冲四 10000/1000、活三/眠三 1000/100、活二/眠二 100/10）。
   - **攻防加权**：进攻评分权重 1.0，防守评分权重 0.8。
   - **邻居加权**：周围 2 格内已有棋子按曼哈顿距离加权（距离越近分越高），己方棋子权重 x2。
   - **中心偏好**：距棋盘中心越近额外加分（最多 +20）。
   - 从评分前 25% 的候选走法中随机选取。
4. **Backpropagation**（回传）：将模拟结果（胜=1.0、平=0.5、负=0.0）沿路径回传至根节点，每层翻转结果（`1 - result`）以适应对手视角。

最终决策时选择访问次数最多的子节点作为落子（而非胜率最高的，更稳健）。

**RandomAgent** (`src/gomoku/agents/random_agent.py`)：

对照组基线。从 `state.legal_moves()` 返回的所有合法位置中使用 `random.choice()` 均匀随机选择一个落子。

### 超参数

| 参数 | 值 | 来源 |
|---|---|---|
| MCTS 每步思考时间 `time_limit` | 3.0 秒 | `run_benchmark.py:16` |
| MCTS 最大模拟次数 `max_iterations` | 8000 | `run_benchmark.py:16` |
| UCT 探索常数 `exploration_constant` | 1.414 (sqrt(2)) | `mcts_agent.py:42` |
| 邻域过滤半径 `radius` | 2 | `mcts_agent.py:289` |
| 候选走法选取比例 | 前 25% | `mcts_agent.py:329` |
| 棋盘大小 `board_size` | 15 x 15 | `run_benchmark.py:20` |
| 总对局数 `num_games` | 10 | `run_benchmark.py:18` |
| 先后手策略 | 前 5 局 MCTS 执黑，后 5 局 MCTS 执白 | `benchmark.py:58,68` |

### 硬件/软件环境

| 项目 | 配置 |
|---|---|
| 操作系统 | Windows |
| Python 版本 | 3.13 |
| 硬件 | 本地 PC（未使用 GPU） |

### 评测框架

| 模块 | 文件 | 职责 |
|---|---|---|
| 单局对战 | `evaluation/arena.py` | `play_game()` 执行一局完整对战，返回 `GameResult`（胜方、步数、走法列表、最后一步位置） |
| 批量调度 | `evaluation/benchmark.py` | `run_match()` 调度 N 局，前 N/2 局 agent1 执黑、后 N/2 局 agent1 执白，统计 `MatchStates` |
| 棋谱保存 | `evaluation/record.py` | 将每局结果序列化为 JSON 棋谱，保存至 `records/` 目录 |
| 终局展示 | `benchmark.py:_display_final_board()` | 重建终局棋盘，通过 `rules.get_winning_line()` 标出获胜五子连线 |

### 实验设计

| 编号 | 对战配置 | 总局数 | 目的 |
|---|---|---|---|
| E001 | MCTSAgent vs RandomAgent | 10 | 验证 MCTS 对随机的优势 |
| E002 | RandomAgent vs RandomAgent | 10 | 获取随机基线数据 |

## 实验数据

### E001：MCTSAgent vs RandomAgent

| 编号 | MCTS 执 | 胜方 | 总步数 | MCTS 结果 |
|---|---|---|---|---|
| E001-01 | 黑 | 白 (Random) | 86 | 负 |
| E001-02 | 黑 | 白 (Random) | 104 | 负 |
| E001-03 | 黑 | 白 (Random) | 132 | 负 |
| E001-04 | 黑 | 白 (Random) | 136 | 负 |
| E001-05 | 黑 | 白 (Random) | 140 | 负 |
| E001-06 | 白 | 黑 (Random) | 135 | 负 |
| E001-07 | 白 | 黑 (Random) | 145 | 负 |
| E001-08 | 白 | 黑 (Random) | 97 | 负 |
| E001-09 | 白 | 黑 (Random) | 67 | 负 |
| E001-10 | 白 | 黑 (Random) | 141 | 负 |

| 指标 | 值 |
|---|---|
| MCTS 总胜率 | **0% (0/10)** |
| MCTS 执黑胜率 | 0% (0/5) |
| MCTS 执白胜率 | 0% (0/5) |
| 平均对局步数 | 118.3 |
| 最短对局 | 67 步 (E001-09) |
| 最长对局 | 145 步 (E001-07) |
| 平局 | 0 |

### E002：RandomAgent vs RandomAgent（对照组）

| 编号 | 胜方 | 总步数 |
|---|---|---|
| E002-01 | 黑 | 91 |
| E002-02 | 黑 | 163 |
| E002-03 | 白 | 104 |
| E002-04 | 黑 | 101 |
| E002-05 | 黑 | 95 |
| E002-06 | 黑 | 101 |
| E002-07 | 黑 | 97 |
| E002-08 | 白 | 124 |
| E002-09 | 黑 | 133 |
| E002-10 | 白 | 100 |

| 指标 | 值 |
|---|---|
| Agent1 总胜率 | 60% (6/10) |
| Agent1 执黑胜率 | 80% (4/5) |
| Agent1 执白胜率 | 40% (2/5) |
| 先手（黑）总胜率 | 70% (7/10) |
| 平均对局步数 | 110.9 |
| 平局 | 0 |

### 对比总表

| 编号 | 对战配置 | Agent1 胜率 | 平均步数 | 先手胜率 | 平局 | 结论 |
|---|---|---|---|---|---|---|
| E001 | MCTS vs Random | 0% | 118.3 | - | 0 | MCTS 完败 |
| E002 | Random vs Random | 60% | 110.9 | 70% | 0 | 随机基线 |

## 实验详细说明

### E001

MCTS 执黑（先手）的 5 局（E001-01 ~ E001-05）平均步数 119.6，均以 Random 白方获胜告终。MCTS 执白（后手）的 5 局（E001-06 ~ E001-10）平均步数 117.0，同样全部落败。

以 E001-01 为例，MCTS 执黑第一手落在 (10,6)，远离棋盘中心 (7,7)，随后各步分散在 (3,5)、(12,1)、(1,9)、(2,13) 等位置，未形成有效连子。对局 86 步后 Random 白方偶然连成五子获胜。

E001-09 是最短的一局（67 步），MCTS 执白，Random 执黑仅 34 手即连成五子，说明 MCTS 完全缺乏防守能力。

### E002

Random vs Random 基线显示先手（黑）胜率为 70%，符合五子棋先手优势的一般规律。平均对局步数 110.9，两个随机 Agent 均无攻防意识，对局持续到棋盘较满时才偶然连成五子。

## 实验分析

### 1. 核心结论

MCTSAgent 以 0% 胜率完败于 RandomAgent。不仅未超越随机基线，反而显著低于预期的 50% 胜率。MCTS 搜索产生的信息非但无用，反而误导了决策。

### 2. 原因分析

**(a) `score_pattern()` 只统计了单侧连子（`mcts_agent.py:243-283`）**

`get_line_pattern_bidirectional()` 收集了双向数据，返回结构为 `[当前位置, 正方向1..4, 反方向1..4]`。但 `score_pattern()` 从索引 1 顺序遍历，只统计了正方向的连子数，反方向的数据被收集但未被使用：

```python
# mcts_agent.py:254-263
for i in range(1, min(5, len(pattern))):
    if pattern[i] == p:
        consecutive += 1     # 只累加了正方向的连子
    elif pattern[i] == EMPTY:
        empty_after = 1
        break
    else:
        blocked = True
        break
```

比如某个位置左边已有 3 子、右边有 1 子，本应识别为四连 (1+3=4)，但实际只识别到一连（正方向 1 子）。棋型评估只看到一半信息，导致攻防判断严重偏差。

**(b) Selection/Expansion 阶段分支因子未缩减（`mcts_agent.py:36`）**

`MCTSNode.__init__` 中 `untried_moves = state.legal_moves()` 使用全盘合法位置。虽然 `_heuristic_select_move()` 在 Simulation 阶段做了邻域过滤，但搜索树的 Selection 和 Expansion 阶段仍面对全部 225 个走法。8000 次模拟分摊到 225 个子节点，平均每个仅约 35 次访问，采样密度不足。

**(c) Python 深拷贝开销（`state.py:44-69`）**

每次 `apply_move()` 执行 `Board.copy()`（深拷贝 15x15 列表）和历史列表拼接 `self.move_history + [(move, player)]`。Simulation 阶段一次模拟约 100+ 步，每步都产生深拷贝。3 秒内实际完成的有效模拟次数受此严重限制。

**(d) 对局步数异常偏长**

MCTS vs Random 平均 118.3 步，长于 Random vs Random 的 110.9 步。MCTS 不仅没有通过主动进攻加速获胜，反而延长了对局，给了 Random 更多偶然连成五子的机会。

### 3. 异常记录

- `summary.json` 显示 `agent1_wins=0, agent2_wins=1`（总计仅 1 局），与实际 10 个 game 文件不符。可能是程序中途中断重启，`MatchStates` 内存计数器被重置，而 JSON 棋谱文件逐局写入不受影响。
- `benchmark.py:126` 字段名 `agent2_as_white_wins` 实际存储的是 `states.agent1_as_white_wins`，命名与内容不一致。

### 4. 改进方向

| 优先级 | 改进项 | 说明 |
|---|---|---|
| P0 | 修复 `score_pattern()` 使其合并双向连子统计 | 当前收集了双向数据但只用了正方向 |
| P0 | `MCTSNode` 的 `untried_moves` 也使用邻域过滤 | Selection/Expansion 仍面对全盘 225 个走法 |
| P1 | Simulation 阶段改用可变状态（place/undo） | 避免每步深拷贝，大幅提升模拟吞吐量 |
| P1 | `legal_moves()` 改为增量维护的邻域候选集 | 消除每步全盘扫描的 O(n^2) 开销 |
| P2 | 引入 RAVE / AMAF | 利用走法在不同模拟中的共享信息加速收敛 |
| P2 | 用 numpy 数组或 C 扩展实现棋盘操作 | 提升底层运算速度 |

### 5. 实验结论

当前 MCTSAgent 因 `score_pattern()` 只统计单侧连子和 Selection 阶段分支因子未缩减，在五子棋对局中棋力不如纯随机落子（0% 胜率）。启发式评估函数的信息缺失导致 MCTS 搜索产生误导性结果，使表现劣于不使用任何策略的 RandomAgent。首要修复项是让 `score_pattern()` 正确合并双向连子数，并将邻域过滤同步应用到 `MCTSNode` 的走法列表中。
