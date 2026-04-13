"""LLM 调用模块 — 封装 DeepSeek API（兼容 OpenAI 格式）"""

from openai import OpenAI

_client = None


def _get_client() -> OpenAI:
    """懒加载，避免 import 时就要求环境变量存在"""
    global _client
    if _client is None:
        import os
        _client = OpenAI(
            api_key=os.environ["DEEPSEEK_API_KEY"],
            base_url="https://openrouter.ai/api/v1",
        )
    return _client


def chat(system_prompt: str, user_prompt: str, temperature: float = 0.7) -> str:
    """单轮对话，返回纯文本"""
    resp = _get_client().chat.completions.create(
        model="nvidia/nemotron-3-super-120b-a12b:free",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        extra_body={"reasoning": {"enabled": True}},
        temperature=temperature,
    )
    return resp.choices[0].message.strip()
