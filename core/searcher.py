"""搜索模块 — 封装 Tavily API"""

from tavily import TavilyClient

_client = None


def _get_client() -> TavilyClient:
    global _client
    if _client is None:
        import os
        _client = TavilyClient(api_key=os.environ["TAVILY_API_KEY"])
    return _client


def search(query: str, max_results: int = 10) -> list[dict]:
    """执行一次搜索，返回结果列表"""
    resp = _get_client().search(query, max_results=max_results)
    return resp.get("results", [])


def search_and_format(query: str, max_results: int = 10) -> str:
    """搜索并格式化为可读文本"""
    results = search(query, max_results)
    if not results:
        return "(无搜索结果)"
    parts = []
    for i, r in enumerate(results, 1):
        parts.append(f"[{i}] {r.get('title', '无标题')}\n{r.get('content', '')}\nURL: {r.get('url', '')}")
    return "\n\n".join(parts)
