import os
from serpapi.serp_api_client import SerpApiClient
from dotenv import load_dotenv

load_dotenv()


def search(query: str) -> str:
    """用 SerpApi 搜索网页，返回摘要文本。"""
    try:
        params = {
            "engine": "google",
            "q": query,
            "api_key": os.getenv("SERPAPI_API_KEY"),
            "gl": "cn",
            "hl": "zh-cn",
        }
        results = SerpApiClient(params).get_dict()

        # 优先取答案/知识图谱，否则取前3条摘要
        if "answer_box" in results:
            return str(results["answer_box"])
        if "knowledge_graph" in results:
            return str(results["knowledge_graph"].get("description", results["knowledge_graph"]))
        snippets = []
        for r in results.get("organic_results", [])[:3]:
            snippets.append(f"- {r.get('title', '')}: {r.get('snippet', '')}")
        return "\n".join(snippets) if snippets else "未找到结果"
    except Exception as e:
        return f"搜索失败: {e}"
