class ToolExecutor:
    """工具注册 + 调用。"""

    def __init__(self):
        self._tools = {}  # name → func

    def register(self, name: str, func):
        self._tools[name] = func

    def call(self, name: str, input_str: str) -> str:
        func = self._tools.get(name)
        if not func:
            return f"工具 '{name}' 不存在"
        try:
            return func(input_str)
        except Exception as e:
            return f"工具调用失败: {e}"
