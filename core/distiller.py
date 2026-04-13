"""蒸馏流水线 — Phase 0 → Phase 4

与原版女娲.skill 的核心差异：
  新增 Phase 0（领域识别），采集维度由固定 6 路改为自适应 5-8 路。
"""

import asyncio
import json
import time
from concurrent.futures import ThreadPoolExecutor

from core import llm, searcher, prompts


# ── Phase 0: 领域识别与维度规划 ────────────────────────────────


def phase0_identify_domain(name: str) -> dict:
    """快速搜索人物基本信息，判定领域并选择采集维度。"""
    info = searcher.search_and_format(f"{name} 简介 领域 职业 代表成就", max_results=5)
    raw = llm.chat(
        prompts.PHASE0_SYSTEM,
        prompts.PHASE0_USER.format(name=name, info=info),
        temperature=0.3,
    )
    # 容错：提取 JSON 部分
    try:
        start = raw.index("{")
        end = raw.rindex("}") + 1
        return json.loads(raw[start:end])
    except (ValueError, json.JSONDecodeError):
        # 兜底：返回原版 6 路
        return {
            "domain_tags": ["通用"],
            "dimensions": [
                "著作与核心观点",
                "访谈与对话",
                "社交媒体金句",
                "批评与争议",
                "重大决策与转折点",
                "人生时间线",
            ],
            "reason": "领域识别失败，使用默认维度",
        }


# ── Phase 1: 多维度并行采集 ────────────────────────────────────


def _collect_one(name: str, dimension: str) -> dict:
    """单维度采集 + LLM 摘要"""
    query_tpl = prompts.DIMENSION_QUERIES.get(dimension, "{name} " + dimension)
    query = query_tpl.format(name=name)
    raw_results = searcher.search_and_format(query)
    summary = llm.chat(
        prompts.PHASE1_SYSTEM,
        prompts.PHASE1_USER.format(
            name=name, dimension=dimension, search_results=raw_results
        ),
    )
    return {"dimension": dimension, "summary": summary}


def phase1_collect(name: str, dimensions: list[str], progress_cb=None) -> list[dict]:
    """串行采集所有维度，每次间隔 2 秒，避免免费 API 限流。"""
    import time

    results = []
    fail_count = 0
    for i, d in enumerate(dimensions):
        if progress_cb:
            progress_cb("Phase 1", f"采集中 ({i+1}/{len(dimensions)}): {d}")
        result = _collect_one(name, d)
        # 检测空响应
        if result["summary"].startswith("[LLM"):
            fail_count += 1
            if progress_cb:
                progress_cb("Phase 1", f"⚠️ {d} 采集失败: {result['summary']}")
        results.append(result)
        time.sleep(2)
    if progress_cb:
        progress_cb(
            "Phase 1",
            f"采集完成（成功 {len(dimensions)-fail_count}/{len(dimensions)}）",
        )
    return results


# ── Phase 2: 框架提炼 ─────────────────────────────────────────


def phase2_extract(name: str, research: list[dict]) -> str:
    """将多维度调研合并，提炼认知框架。"""
    merged = "\n\n---\n\n".join(
        f"## {r['dimension']}\n{r['summary']}" for r in research
    )
    return llm.chat(
        prompts.PHASE2_SYSTEM,
        prompts.PHASE2_USER.format(name=name, research_data=merged),
        temperature=0.5,
    )


# ── Phase 3: 生成 SKILL.md ────────────────────────────────────


def phase3_generate(
    name: str, domain_tags: list[str], framework: str, template: str
) -> str:
    """将提炼结果按模板组装为 SKILL.md。"""
    return llm.chat(
        prompts.PHASE3_SYSTEM,
        prompts.PHASE3_USER.format(
            name=name,
            domain_tags=", ".join(domain_tags),
            framework=framework,
            template=template,
        ),
        temperature=0.4,
    )


# ── Phase 4: 质量验证 ─────────────────────────────────────────


def phase4_validate(name: str, skill_content: str) -> str:
    """用 3+1 个问题验证 SKILL 质量。"""
    return llm.chat(
        prompts.PHASE4_SYSTEM,
        prompts.PHASE4_USER.format(name=name, skill_content=skill_content),
        temperature=0.6,
    )


# ── 完整流水线 ────────────────────────────────────────────────


def distill(name: str, template: str, progress_cb=None) -> dict:
    """
    端到端蒸馏。

    Args:
        name: 人物姓名
        template: SKILL.md 模板文本
        progress_cb: 可选回调 fn(phase: str, detail: str)

    Returns:
        {"skill_md": str, "validation": str, "domain_info": dict, "research": list}
    """

    def _log(phase, detail, data=None):
        if progress_cb:
            progress_cb(phase, detail, data)

    # Phase 0
    _log("Phase 0", "识别领域，规划采集维度…")
    domain_info = phase0_identify_domain(name)
    dimensions = domain_info["dimensions"]
    _log(
        "Phase 0",
        f"领域：{domain_info['domain_tags']}，维度：{len(dimensions)} 个",
        domain_info,
    )

    # Phase 1
    _log("Phase 1", f"并行采集 {len(dimensions)} 个维度…")
    research = phase1_collect(name, dimensions, progress_cb=progress_cb)
    _log("Phase 1", "采集完成")

    # Phase 2
    _log("Phase 2", "提炼认知框架…")
    framework = phase2_extract(name, research)
    _log("Phase 2", "提炼完成")

    # Phase 3
    _log("Phase 3", "生成 SKILL.md…")
    skill_md = phase3_generate(name, domain_info["domain_tags"], framework, template)
    _log("Phase 3", "生成完成")

    # Phase 4
    _log("Phase 4", "质量验证…")
    validation = phase4_validate(name, skill_md)
    _log("Phase 4", "验证完成")

    return {
        "skill_md": skill_md,
        "validation": validation,
        "domain_info": domain_info,
        "research": research,
    }
