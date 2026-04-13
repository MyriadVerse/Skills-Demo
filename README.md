# 女娲蒸馏系统 — 自适应采集 Python 版

输入一个人名，自动完成深度调研 → 框架提炼 → 生成可运行的人物 Skill。

基于 [女娲.skill](https://github.com/alchaincyf/nuwa-skill) 方法论，做了以下关键改造：

| 对比项 | 原版女娲 | 本项目 |
|--------|---------|--------|
| 采集维度 | 固定 6 路，所有人物相同 | **自适应 5-8 路**，按领域动态选择 |
| 领域识别 | 无 | **Phase 0 自动识别**领域后规划维度 |
| 验证标准 | 三重验证 | **双重验证 + 可操作性**筛选 |
| 运行环境 | Claude Code（需 Claude API） | **Streamlit + 豆包大模型**（免费额度） |

## 快速开始

### 1. 安装依赖

**Linux / 已配置 Python 环境：**

```bash
pip install -r requirements.txt
```

**macOS：**

macOS 自带的 Python 通常没有 `pip` 命令，需要使用 `pip3`：

```bash
pip3 install -r requirements.txt
```

如果仍然报 `command not found`，用模块方式调用：

```bash
python3 -m pip install -r requirements.txt
```

### 2. 配置 API Key

在项目根目录手动创建 `.env` 文件，写入你的 API Key：

```bash
# 创建 .env 文件
touch .env
```

在 `.env` 中填入以下内容（替换为你自己的 Key）：

```
ARK_API_KEY=你的火山引擎API密钥
TAVILY_API_KEY=tvly-你的Tavily密钥
```

> **注意**：`.env` 已被 `.gitignore` 排除，不会被推送到 GitHub，请放心填写。

#### API Key 获取方式

**豆包大模型（火山引擎方舟平台）：**

1. 打开[火山引擎方舟平台模型管理页](https://console.volcengine.com/ark/region:ark+cn-beijing/openManagement?LLM=%7B%7D&advancedActiveKey=model)，注册并完成**实名认证**
2. 在模型列表中找到你想使用的模型（如 `doubao-seed-1-8-251228`），点击**开通服务**
3. **开通时务必选择「安心体验」**，这样免费额度用完后会自动停止服务，不会产生超额费用
4. 实名认证后每个模型可获得 **50 万 tokens 免费额度**（约够蒸馏 3 次）
5. 进入 API Key 管理页面，创建并复制你的 API Key

**Tavily 搜索 API：**

| 服务 | 注册地址 | 免费额度 |
|------|---------|---------|
| Tavily | https://tavily.com | 1000 次/月 |

### 3. 运行

**Linux：**

```bash
streamlit run app.py
```

**macOS：**

```bash
python3 -m streamlit run app.py
```

浏览器自动打开 `http://localhost:8501`。

## 额度用完后切换模型

火山引擎每个模型独立赠送 50 万 tokens。当运行日志出现额度已满的报错时，可以通过切换模型来继续使用免费额度。

### 操作步骤

1. 在[方舟平台](https://console.volcengine.com/ark/region:ark+cn-beijing/openManagement?LLM=%7B%7D&advancedActiveKey=model)开通另一个模型（同样选择「安心体验」）
2. 修改 `core/llm.py` 中的模型名称：

```python
# 将这一行的模型名替换为新开通的模型
model="doubao-seed-1-8-251228",  # ← 改成新模型名
```

## VS Code 开发配置

如果使用 VS Code 进行开发，建议配置自动加载 `.env` 环境变量，避免每次手动 export。

### 启用 .env 自动加载

1. `Cmd + ,`（macOS）或 `Ctrl + ,`（Linux/Windows）打开设置
2. 搜索 `python.envFile`
3. 确认值为 `${workspaceFolder}/.env`

或者直接编辑 `settings.json`（`Cmd + Shift + P` → `Open Settings (JSON)`）：

```json
{
    "python.envFile": "${workspaceFolder}/.env",
    "python.terminal.activateEnvInCurrentTerminal": true
}
```

### 验证是否生效

在 VS Code 终端中运行：

```bash
python3 -c "import os; print(os.getenv('ARK_API_KEY', '未加载'))"
```

如果输出你的 Key 就说明生效了。如果输出"未加载"，关闭终端重开一个新的再试。

## 远程服务器运行指南

如果你在远程开发机（如 DevBox、云服务器）上运行本项目，Streamlit 启动后浏览器可能打不开页面。这是因为 `localhost:8501` 指向的是远程机器，而你的浏览器在本地机器上，建议在本地运行项目。

### 解决方法：SSH 端口转发

在**本地终端**（不是远程机器上）执行：

```bash
ssh -L 8501:localhost:8501 你的用户名@远程机器IP
```

保持该终端不关闭，然后在本地浏览器打开 `http://localhost:8501` 即可访问。

### 其他方式

如果端口转发不方便，可以用 VS Code Remote-SSH 插件连接远程机器，它会自动转发端口：

1. VS Code 安装 **Remote - SSH** 插件
2. `Cmd + Shift + P` → `Remote-SSH: Connect to Host` → 输入远程机器地址
3. 在远程终端中运行 `streamlit run app.py`
4. VS Code 会自动检测到 8501 端口并提示转发，点击确认即可在本地浏览器打开

## 项目结构

```
nuwa-demo/
├── app.py                    # Streamlit 主界面（蒸馏 + 试用对话）
├── core/
│   ├── llm.py                # 豆包大模型 API 封装
│   ├── searcher.py           # Tavily 搜索封装
│   ├── prompts.py            # 各阶段 Prompt 模板 + 维度池
│   └── distiller.py          # 蒸馏流水线（Phase 0-4）
├── templates/
│   └── skill_template.md     # SKILL.md 生成模板
├── requirements.txt
├── .gitignore
└── README.md
```

## 蒸馏流程

```
Phase 0  领域识别（新增）  快速搜索 → 判定领域 → 选择采集维度
   ↓
Phase 1  多维度串行采集    按选定维度逐个搜索 + LLM 摘要（间隔 2 秒避免限流）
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
   ARK_API_KEY = "你的火山引擎密钥"
   TAVILY_API_KEY = "tvly-xxx"
   ```
5. 点击 Deploy，等待 1-3 分钟

## 常见问题

| 问题 | 原因 | 解决 |
|------|------|------|
| `pip: command not found` | macOS 默认无 pip | 用 `pip3` 或 `python3 -m pip` |
| 浏览器打不开 localhost:8501 | 在远程服务器运行 | SSH 端口转发或 VS Code Remote-SSH |
| `StreamlitSecretNotFoundError` | 本地无 secrets.toml | 确认 `.env` 文件存在且 Key 正确 |
| `ChatCompletionMessage has no attribute` | llm.py 返回类型错误 | 确认 `chat()` 返回 `resp.choices[0].message.content` |
| 运行日志显示 🔴 额度已满 / 429 | 当前模型免费额度用完 | 在方舟平台开通新模型，修改 `core/llm.py` 中的模型名 |
| 蒸馏结果全是空的 | LLM 多次返回空响应 | 检查运行日志中的 🔴 条目，确认 API Key 和模型额度是否正常 |

## 费用

| 服务 | 费用 | 免费额度 |
|------|------|---------|
| 豆包大模型 | 免费体验 | 每个模型 50 万 tokens（实名认证后） |
| Tavily 搜索 | 免费 | 1000 次/月 |
| Streamlit Cloud | 免费 | 最多 3 个应用 |

蒸馏一个人物约消耗 15-20 万 tokens + 10-15 次搜索。单个模型的免费额度约可蒸馏 3 次，通过切换模型可以延长使用。

## License

MIT
