# 女娲蒸馏系统 — 自适应采集版

输入一个人名，自动完成深度调研 → 框架提炼 → 生成可运行的人物 Skill。

基于 [女娲.skill](https://github.com/alchaincyf/nuwa-skill) 方法论，做了以下关键改造：

| 对比项 | 原版女娲 | 本项目 |
|--------|---------|--------|
| 采集维度 | 固定 6 路，所有人物相同 | **自适应 5-8 路**，按领域动态选择 |
| 领域识别 | 无 | **Phase 0 自动识别**领域后规划维度 |
| 验证标准 | 三重验证 | **双重验证 + 可操作性**筛选 |
| 运行环境 | Claude Code（需 Claude API） | **Streamlit + DeepSeek**（免费） |

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置 API Key

```bash
cp .env.example .env
# 编辑 .env，填入你的 Key
```

| 服务 | 注册地址 | 免费额度 |
|------|---------|---------|
| DeepSeek | https://platform.deepseek.com | 500 万 tokens |
| Tavily | https://tavily.com | 1000 次/月 |

### 3. 运行

```bash
streamlit run app.py
```

浏览器自动打开 `http://localhost:8501`。

## 项目结构

```
nuwa-demo/
├── app.py                    # Streamlit 主界面（蒸馏 + 试用对话）
├── core/
│   ├── llm.py                # DeepSeek API 封装
│   ├── searcher.py           # Tavily 搜索封装
│   ├── prompts.py            # 各阶段 Prompt 模板 + 维度池
│   └── distiller.py          # 蒸馏流水线（Phase 0-4）
├── templates/
│   └── skill_template.md     # SKILL.md 生成模板
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## 蒸馏流程

```
Phase 0  领域识别（新增）  快速搜索 → 判定领域 → 选择采集维度
   ↓
Phase 1  多维度并行采集    按选定维度并行搜索 + LLM 摘要
   ↓
Phase 2  框架提炼          双重验证 + 可操作性筛选 → 心智模型/决策启发式/表达DNA
   ↓
Phase 3  生成 SKILL.md     按模板组装完整 Skill 文件
   ↓
Phase 4  质量验证          3+1 个问题测试方向一致性和不确定性表达
```

### Phase 0 维度池

**通用维度**（默认包含）：著作与核心观点、访谈与对话、批评与争议、人生时间线

**领域专属维度**（按需选用）：

| 维度 | 适用领域 |
|------|---------|
| 学术论文与引用 | 学术圈 |
| 教学与课程 | 学术/教育 |
| 社交媒体金句 | 创作者/公众人物 |
| 重大决策与转折点 | 商业/政治 |
| 产品与技术决策 | 科技商业 |
| 投资案例与逻辑 | 投资 |
| 政策与公开立场 | 政治 |
| 作品分析 | 内容创作/艺术 |
| 竞技数据与复盘 | 体育 |

## 部署到 Streamlit Cloud

1. 推送代码到 GitHub（确保 `.env` 在 `.gitignore` 中）
2. 打开 https://share.streamlit.io，用 GitHub 登录
3. 新建应用，选择仓库和 `app.py`
4. 在 Advanced settings → Secrets 中填入：
   ```
   DEEPSEEK_API_KEY = "sk-xxx"
   TAVILY_API_KEY = "tvly-xxx"
   ```
5. 点击 Deploy，等待 1-3 分钟

## 费用

蒸馏一个人物约消耗 20 万 tokens + 60 次搜索。免费额度可支撑约 25 次蒸馏。

## License

MIT
