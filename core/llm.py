"""LLM 调用模块 — 封装豆包 API"""

import time
from volcenginesdkarkruntime import Ark

_client = None


def _get_client() -> Ark:
    global _client
    if _client is None:
        import os

        _client = Ark(
            base_url="https://ark.cn-beijing.volces.com/api/v3",
            api_key=os.environ["ARK_API_KEY"],
        )
    return _client


def chat(system_prompt: str, user_prompt: str, temperature: float = 0.7) -> str:
    """单轮对话，返回纯文本。失败自动重试 3 次。"""
    for attempt in range(3):
        try:
            resp = _get_client().chat.completions.create(
                model="doubao-seed-1-8-251228",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                temperature=temperature,
            )
            if resp and resp.choices and resp.choices[0].message.content:
                return resp.choices[0].message.content
            time.sleep(2)
        except Exception as e:
            if attempt == 2:
                return f"[LLM 调用失败: {e}]"
            time.sleep(3)
    return "[LLM 返回为空，已重试 3 次]"
