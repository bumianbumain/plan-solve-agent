import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()


class HelloAgentsLLM:
    """最简 LLM 客户端：同步调用，返回文本。"""

    def __init__(self):
        self.model = os.getenv("LLM_MODEL_ID")
        self.client = OpenAI(
            api_key=os.getenv("LLM_API_KEY"),
            base_url=os.getenv("LLM_BASE_URL"),
            timeout=60,  # 60 秒超时，长 prompt 需要更多时间
        )

    def think(self, messages: list[dict], retries: int = 2) -> str:
        """调用 LLM，失败自动重试。"""
        for attempt in range(retries + 1):
            tag = f"(重试{attempt})" if attempt > 0 else ""
            print(f"  -> 调用 {self.model}...{tag}", end=" ", flush=True)
            try:
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    temperature=0,
                    stream=False,
                )
                text = response.choices[0].message.content or ""
                print(f"({len(text)} 字符)")
                return text
            except Exception as e:
                print(f"失败: {e}")
                if attempt < retries:
                    print(f"  -> 2秒后重试...")
                    import time
                    time.sleep(2)
        return ""
