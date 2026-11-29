# Prompt 审计记录 · SciTrace

> 国赛答辩必查项。本文只记录**代码里真实存在的**提示词与其落地校验，行号对应 2026-11-28 的 `main` 分支（HEAD `3e41753` 之后本地未 push 状态）。
> 规则：本文件新增条目只能来自读代码或跑接口的真实结果，禁止凭印象补写。

## 0. 审计方法

1. 静态：`grep` 全部 LLM 调用点（`llm.chat` / `chat_stream` / `chat_json` / `describe_image`），逐个定位 prompt 拼装位置。
2. 动态：对每个入口发一次请求，检查返回是否满足「有 [Pn] / 无虚构文献 / 失败能降级」。
3. 判定口径：**约束写在 prompt 里只是第一道防线；代码里必须有第二道校验，否则记为缺陷。**

调用面共 4 个函数（`backend/llm.py`）：`chat`(41) / `chat_stream`(59) / `chat_json`(81) / `describe_image`(99)。
所有请求共用一个 system（`llm.py:24 GUARDRAIL`），除 `describe_image` 未传 system。

## 1. 提示词总表

| 编号 | 入口 | 位置 | 用途 | system | 输出契约 | max_tokens |
|---|---|---|---|---|---|---|
| P1 | `query` | `agent.py:296` | 单篇/多篇带证据问答 | GUARDRAIL | 每句带 `[Pn]`，≤400 字 | 1200（默认） |
| P2 | `stream_answer` | `agent.py:352` | 问答流式（前端打字机） | GUARDRAIL | 每句带 `[Pn]`，**无字数约束** | 1200 |
| P3 | `compare` | `agent.py:384` | 跨文献对比表 | GUARDRAIL + 「不得把 A 的结论安到 B 上」 | JSON：dimensions/rows/summary/differences | 1600 |
| P4 | `survey` | `agent.py:412` | 领域短综述 + 未来方向 | GUARDRAIL | JSON：survey/milestones/future_work/deprecated_ideas | 1600 |
| P5 | `write_framework` | `agent.py:441` | 论文框架（零虚构引用） | GUARDRAIL + 「references 只能来自清单」 | JSON：framework/references/mermaid | 1800 |
| P6 | `translate` | `agent.py:473` | 中英学术翻译 | GUARDRAIL | JSON：translated/glossary/split_sentences/notes | 1600 |
| P7 | `render_figure` | `agent.py:535` | CSV→图表 Caption | 「学术图表规范专家」 | JSON | 1600 |
| P8 | `describe_image` | `llm.py:99` | 扫描件版面文字还原 | 无 system | 纯文本 | 2000 |

温度：全局默认 `0.2`（`config.py:46`，`LLM_TEMPERATURE`）；`describe_image` 固定 `0.0`（`llm.py:114`，OCR 要求确定性）。

## 2. 逐条记录

### P1 单篇问答（`agent.py:296-300`）

- 输入拼装：`_evidence_block()`（`agent.py:83`）把每条命中写成
  `[P{n}] 文献《标题》第 X 页` + 原文，同时返回 citations（含 `page` / `bbox`，`agent.py:98-101`）。
- 硬约束：只用证据、每句标 `[Pn]`、不足即「文献中未提及」、≤400 字、术语保留英文。
- 多篇时追加「必须逐篇覆盖」段（`agent.py:286-289`）：每篇单独说明，无信息写「该篇未报告」，不得省略。参数类问题再加一条「必须给可核验总参数量，否则写该篇未报告」（`agent.py:290-295`）。
- 代码级第二道防线：`cited = re.findall(r"\[P(\d+)\]", text)`，`grounded = len(cited) > 0`（`agent.py:312-319`）。
- 失败：`except` → `_extractive_answer()` 原文抽取，`degraded=True`、`grounded=True`（`agent.py:303-311`）。

### P2 流式问答（`agent.py:352-355`）

与 P1 同源但**少两样**：没有 400 字限制、没有多篇覆盖段。→ 缺陷 D2。

### P3 对比（`agent.py:383-389`）

- 先逐篇 `top_k=3` 取证据再统一推理，避免长上下文串味（`agent.py:368-374`）。
- system 追加跨文约束（`agent.py:383`）。
- 无降级兜底：`fallback_table` 只在无 key 时用（`agent.py:380`），**模型返回坏 JSON 无 catch** → 缺陷 D4。

### P4 综述（`agent.py:412-418`）

- 输入 = 文献摘要前 220 字 + 图谱统计（seminal / n_nodes / n_edges）+ Future Work 原文前 300 字。
- 要求输出演进脉络、里程碑、待解决问题、**已被后续论文解决的旧想法**。
- 同样缺 catch → D4。

### P5 论文框架（`agent.py:441-452`）—— 本项目唯一的「双防线」

1. prompt 层：`references` 只能从给定清单选（`agent.py:442, 446`）。
2. 代码层：`allowed` 集合过滤，清单外的条目直接剔除（`agent.py:450-451`）。
3. 计数：`rejected_hallucinated_refs` → **当前恒为 0，计算错误** → 缺陷 D1（必须修，这是「零虚构引用」这条断言对外展示的唯一数字）。

### P6 翻译（`agent.py:473-478`）

- 目标语域随 `direction` 切换（中→英用 IEEE/ACM 风格，英→中为学术表达）。
- 要求回显 glossary 与长句拆分，便于用户复核术语，不是黑箱直译。

### P7 图表 Caption（`agent.py:535-538`）

- system 换人设：「学术图表规范专家，Caption 必须客观描述趋势，不得夸张」。
- 只喂 CSV 前 1500 字符，避免超长表格挤掉指令。

### P8 视觉 OCR（`llm.py:99-117`）

- 走 `data:image/png;base64` 内联，温度 0。
- **现状**：`/api/health` 返回 `vision_enabled:false`，未配 `LLM_VISION_MODEL` 时此路径直接抛 `LLMUnavailable`。→ 缺陷 D5（能力存在但默认关闭，技术文档须如实写）。

## 3. JSON 输出契约的兜底（`llm.py:81-96, 120-131`）

三级解析：`json.loads` → ```` ```json ```` 围栏 → 第一个 `{...}` 花括号块；全失败才抛 `ValueError`。
同时传 `response_format={"type":"json_object"}` 并追加「只输出一个合法 JSON 对象，不要 Markdown 代码块」。
意义：即使模型不听话，也不会把 ```` ``` ```` 直接吐到前端。

## 4. 降级策略（答辩必答）

| 情形 | 行为 | 用户可见 |
|---|---|---|
| 无 `LLM_API_KEY` / 模型不可用 | `llm.available()` 为 false → 抽取式回答，原文 + 页码（`agent.py:271-278, 323-329`） | `degraded:true`，答案仍是真实原文 |
| 调用超时/异常（仅 P1/P2） | 同走抽取式 | `error` 字段带异常文本 |
| 检索为空 | 直接回「当前文献库中未检索到相关段落」，不调模型（`agent.py:338-341`） | `grounded:false` |
| 模型返回坏 JSON（P3-P6） | **无兜底**，接口 500 | 缺陷 D4 |

「物理上无法编造」的理由链：无 key 时根本没有生成通路，输出只能是 PDF 原文切片。

## 5. 已知缺陷清单（待任务卡修复）

| 编号 | 位置 | 现象 | 影响 | 修法 |
|---|---|---|---|---|
| D1 | `agent.py:451-452` | `rejected_hallucinated_refs = len(过滤后) - len(过滤后)` 恒为 0 | 「已拒绝 N 条」对外永远是 0，断言无法自证 | 先 `n_raw = len(out.get("references", []))`，再过滤、再相减 |
| D2 | `agent.py:352` | 流式版无 400 字与多篇覆盖约束 | 同一问题两条路径答案长度/覆盖度不一致 | 抽出 `_answer_prompt(question, block, coverage)` 共用 |
| D3 | `agent.py:312-319` | `grounded` 只看「是否出现至少一个 [Pn]」 | 不能证明「每个结论句都有标注」 | 增加 `sentences_without_tag` 计数并回传 |
| D4 | `agent.py:384/412/441/473` | P3-P6 缺 try/except | 模型抽风 → 500，现场 Demo 风险 | 包 `try` → 返回结构化降级对象（`degraded:true` + 原始素材） |
| D5 | `llm.py:101` | 视觉模型默认未配 | 扫描件走不到 OCR | 文档写明「默认关闭，配 `LLM_VISION_MODEL` 后启用」，不吹能力 |

D1、D4 建议优先修：一个影响自证数字，一个影响现场稳定性。

## 6. 变更记录规则

- 任何 prompt 改动必须同时更新本文对应条目与 `docs/03-测试记录.md` 的指标行。
- 新增 LLM 调用点必须登记到第 1 节总表，无登记视为缺陷。
- 审计结论只写代码事实与真实返回，不写「效果显著提升」这类无数据结论。
