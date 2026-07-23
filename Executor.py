PROMPT = """执行计划的第 {step} 步。

【用户问题】{question}
【完整计划】{plan}
【已完成的历史】{history}

如果需要搜索，严格输出：
TOOL: Search
INPUT: 搜索词

如果不需要搜索，直接输出本步结果。"""


class Executor:
    """逐步骤执行：让 LLM 决定是否调工具，真调工具，收集结果。"""

    def __init__(self, llm_client, tools):
        self.llm = llm_client
        self.tools = tools

    def execute(self, question: str, plan: list[str]) -> str:
        history = ""
        result = ""

        for i, step in enumerate(plan):
            print(f"\n[Step {i+1}/{len(plan)}] {step}")

            prompt = PROMPT.format(
                step=f"{i+1}. {step}",
                question=question,
                plan="\n".join(f"{j+1}. {s}" for j, s in enumerate(plan)),
                history=history or "（这是第一步）",
            )
            text = self.llm.think([{"role": "user", "content": prompt}])

            # 解析工具调用
            if text.strip().startswith("TOOL:") or "TOOL:" in text:
                tool_name = self._extract(text, "TOOL:", "INPUT:")
                tool_input = self._extract(text, "INPUT:", None)
                if tool_name and tool_input:
                    print(f"  -> 调用工具: {tool_name}({tool_input})")
                    result_text = self.tools.call(tool_name, tool_input)
                    text = f"[工具结果: {tool_name}({tool_input})]\n{result_text}"
                    print(f"  -> 工具返回: {result_text[:80]}...")

            print(f"  -> 结果: {text[:100]}...")
            history += f"Step{i+1}: {step} → {text}\n"
            result = text

        return result

    def _extract(self, text, key, next_key):
        """从文本里提取 key 之后的内容。"""
        try:
            start = text.index(key) + len(key)
            end = text.index(next_key) if next_key and next_key in text[start:] else len(text)
            return text[start:end].strip()
        except ValueError:
            return ""
