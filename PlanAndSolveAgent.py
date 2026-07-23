from Planner import Planner
from Executor import Executor
from ToolExecutor import ToolExecutor
from search import search


class PlanAndSolveAgent:
    """Plan-and-Solve Agent：规划 → 执行。"""

    def __init__(self, llm_client):
        # 1. 工具
        self.tools = ToolExecutor()
        self.tools.register("Search", search)

        # 2. 规划器 + 执行器
        self.planner = Planner(llm_client)
        self.executor = Executor(llm_client, self.tools)

    def run(self, question: str):
        plan = self.planner.plan(question)
        if not plan:
            print("规划失败")
            return
        print(f"计划: {plan}")
        answer = self.executor.execute(question, plan)
        print(f"\n=== 最终答案 ===\n{answer}")
