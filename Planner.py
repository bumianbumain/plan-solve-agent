PROMPT = """你是一个任务规划师。把用户问题拆成步骤列表，每行一个步骤，用 "1. 2. 3." 编号。
不要输出其他内容。

用户问题：{question}"""


class Planner:
    """把用户问题拆成步骤列表。"""

    def __init__(self, llm_client):
        self.llm = llm_client

    def plan(self, question: str) -> list[str]:
        prompt = PROMPT.format(question=question)
        text = self.llm.think([{"role": "user", "content": prompt}])

        # 解析：每行一个步骤，去掉编号
        steps = []
        for line in text.split("\n"):
            line = line.strip()
            if not line:
                continue
            # 去掉 "1." "1、" "-" 等前缀
            for sep in [".", "、", ")", " "]:
                idx = line.find(sep)
                if idx > 0 and line[:idx].isdigit():
                    line = line[idx + 1 :].strip()
                    break
            if line:
                steps.append(line)
        return steps
