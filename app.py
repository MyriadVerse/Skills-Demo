"""Streamlit 主界面"""

import os
import pathlib
import streamlit as st
from dotenv import load_dotenv

# 加载 .env（本地开发用）；Streamlit Cloud 走 secrets
load_dotenv()
for key in ("DEEPSEEK_API_KEY", "TAVILY_API_KEY"):
    val = None
    try:
        val = st.secrets[key]
    except Exception:
        val = os.getenv(key)
    if val:
        os.environ[key] = val

from core.distiller import distill

TEMPLATE = (
    pathlib.Path(__file__).parent / "templates" / "skill_template.md"
).read_text()

# ── 页面配置 ──────────────────────────────────────────────────

st.set_page_config(page_title="Skills 蒸馏系统", page_icon="🔮", layout="wide")
st.title("🔮 Skills 蒸馏系统")
st.caption("自适应采集维度 · 输入一个名字，蒸馏 Ta 的认知操作系统")

# ── 侧栏 ──────────────────────────────────────────────────────

with st.sidebar:
    st.header("使用说明")
    st.markdown(
        """
    1. 在右侧输入人物姓名
    2. 系统自动识别领域，选择采集维度
    3. 等待约 15 分钟完成蒸馏
    4. 在“试用对话”窗口下检验生成的 Skill 效果，或直接下载生成的 SKILL.md
    """
    )
    st.divider()
    st.markdown("**技术栈**：字节跳动火山引擎 API + Tavily + Streamlit")

# ── 主界面 ──────────────────────────────────────────────────────

tab_distill, tab_chat = st.tabs(["🧬 蒸馏", "💬 试用对话"])

with tab_distill:
    name = st.text_input("输入人物姓名", placeholder="例如：特朗普")

    if st.button("开始蒸馏", type="primary", disabled=not name):
        status_area = st.status("蒸馏进行中…", expanded=True)
        phase0_container = st.empty()
        log_expander = st.expander("📋 运行日志", expanded=True)
        log_display = log_expander.empty()  # 用 empty 避免重复
        log_lines = []

        def on_progress(phase, detail, data=None):
            status_area.update(label=f"{phase}: {detail}")
            # 空结果标红
            if "失败" in detail or "⚠️" in detail:
                log_lines.append(f"🔴 `{phase}` {detail}")
            else:
                log_lines.append(f"✅ `{phase}` {detail}")
            log_display.markdown("\n\n".join(log_lines))  # 替换而非追加
            if data and "dimensions" in data:
                with phase0_container.container():
                    st.markdown(f"**🏷️ 领域**：{', '.join(data['domain_tags'])}")
                    cols = st.columns(2)
                    for i, d in enumerate(data["dimensions"]):
                        cols[i % 2].markdown(f"✅ {d}")
                    st.caption(f"💡 {data.get('reason', '')}")

        with status_area:
            result = distill(name.strip(), TEMPLATE, progress_cb=on_progress)

        status_area.update(label="✅ 蒸馏完成", state="complete")

        # 检查是否有空响应
        failed = [r for r in result["research"] if r["summary"].startswith("[LLM")]
        if failed:
            st.warning(
                f"⚠️ {len(failed)}/{len(result['research'])} 个维度采集失败（LLM 返回为空），"
                f"蒸馏质量可能受影响。失败维度：{', '.join(r['dimension'] for r in failed)}。\n\n"
                f"建议：换一个更稳定的模型，或稍后重试。"
            )

        # 显示领域识别结果
        info = result["domain_info"]
        st.success(
            f"领域：{', '.join(info['domain_tags'])}  |  采集维度：{len(info['dimensions'])} 个"
        )
        with st.expander("查看采集维度详情"):
            for d in info["dimensions"]:
                st.markdown(f"- {d}")
            st.caption(f"选择理由：{info.get('reason', '')}")

        # 显示 SKILL.md
        st.subheader("生成结果")
        st.markdown(result["skill_md"])

        # 验证报告
        with st.expander("质量验证报告"):
            st.markdown(result["validation"])

        # 下载按钮
        st.download_button(
            "⬇️ 下载 SKILL.md",
            data=result["skill_md"],
            file_name=f"{name.strip()}-skill.md",
            mime="text/markdown",
        )

        # 保存到 session 供试用对话使用
        st.session_state["skill_md"] = result["skill_md"]
        st.session_state["person_name"] = name.strip()

with tab_chat:
    if "skill_md" not in st.session_state:
        st.info("请先在「蒸馏」Tab 中完成一次蒸馏，再来试用对话。")
    else:
        st.caption(f"当前视角：{st.session_state['person_name']}")

        # 初始化聊天记录
        if "messages" not in st.session_state:
            st.session_state["messages"] = []

        for msg in st.session_state["messages"]:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])

        if user_input := st.chat_input("向 Ta 提问…"):
            st.session_state["messages"].append({"role": "user", "content": user_input})
            with st.chat_message("user"):
                st.markdown(user_input)

            from core.llm import chat

            reply = chat(
                system_prompt=st.session_state["skill_md"],
                user_prompt=user_input,
            )
            st.session_state["messages"].append({"role": "assistant", "content": reply})
            with st.chat_message("assistant"):
                st.markdown(reply)
