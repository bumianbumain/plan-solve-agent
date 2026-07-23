# Plan-and-Solve Agent

一个基于 LLM 的 **Plan-and-Solve（先规划、后执行）** 智能 Agent。给定一个问题，Agent 会先拆解为步骤列表，再逐步执行——每步可以调用真实工具（如网页搜索），并将结果传递给下一步。

## 架构

```
test.py                     # 入口
  └─ PlanAndSolveAgent      # 总控：组装所有零件
       ├─ Planner           # 规划器：问题 → 步骤列表
       └─ Executor          # 执行器：逐步骤 LLM+工具 协同
            └─ ToolExecutor # 工具仓库：注册/调用
                 └─ search  # 搜索工具：SerpApi 网页搜索
```

## 快速开始

### 1. 安装依赖

```bash
pip install openai python-dotenv google-search-results
```

### 2. 配置 API Key

复制 `.env.example` 为 `.env`，填入你的 API Key：

```env
LLM_API_KEY="your-api-key"
LLM_MODEL_ID="Qwen/Qwen3.6-27B"
LLM_BASE_URL="https://api.siliconflow.cn/v1"
SERPAPI_API_KEY="your-serpapi-key"
```

- **LLM**：任何兼容 OpenAI 接口的服务（SiliconFlow、OpenAI、Ollama 等均可）
- **SerpApi**：网页搜索工具，在 [serpapi.com](https://serpapi.com) 免费注册获取 Key

### 3. 运行

```bash
python test.py
```

## 工作流程

```
用户问题: "帮我查北京天气并推荐穿搭"
          │
          ▼
┌─ Plan 阶段 ─────────────────────────────┐
│  Planner → LLM → [查天气, 分析穿搭, 推荐] │
└─────────────────────────────────────────┘
          │
          ▼
┌─ Solve 阶段 ────────────────────────────────────────┐
│  Step 1 "查天气"                                     │
│    LLM → "TOOL: Search / INPUT: 北京天气"            │
│    Executor 解析 → 真调 search() → SerpApi 返回天气   │
│    history += 真实天气 ✓                             │
│                                                      │
│  Step 2 "分析穿搭"                                    │
│    LLM 看到 history 中的天气 → 分析穿衣需求            │
│    history += 分析结果 ✓                              │
│                                                      │
│  Step 3 "推荐穿搭"                                    │
│    LLM 综合前两步 → 输出具体穿搭建议 → 最终答案 ✓       │
└──────────────────────────────────────────────────────┘
```

每步的结果写入 `history`，下一步的 LLM 能看到之前所有步骤——这是 Agent 的"记忆"。

## 项目结构

| 文件 | 职责 | 核心方法 |
|------|------|----------|
| `Client.py` | LLM 客户端（超时+重试） | `.think(messages) → str` |
| `Planner.py` | 问题 → 步骤列表 | `.plan(question) → list[str]` |
| `Executor.py` | 逐步骤执行，LLM+工具协同 | `.execute(question, plan) → str` |
| `ToolExecutor.py` | 工具注册 + 调用 | `.register()` / `.call()` |
| `search.py` | SerpApi 网页搜索 | `search(query) → str` |
| `PlanAndSolveAgent.py` | 组装所有零件 | `.run(question)` |
| `test.py` | 入口 | 3 行代码启动 |

## 扩展新工具

在 `PlanAndSolveAgent.__init__` 中注册即可：

```python
self.tools.register("Calculator", my_calculator_function)
```

Executor 的 Prompt 会自动告知 LLM 有新工具可用，无需其他改动。

## 设计原则

- **每文件只做一件事**：Planner 只规划，Executor 只执行，ToolExecutor 只管工具
- **依赖注入**：Executor 不创建工具，由外部传入——方便替换和测试
- **非流式调用**：避免流式解析的复杂性，牺牲一点首字延迟换可靠性
- **history 即记忆**：每一步的输出自然成为下一步的上下文
