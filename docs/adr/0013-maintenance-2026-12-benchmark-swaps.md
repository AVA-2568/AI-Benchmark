# ADR-0013：2026-12 例行维护——Terminal-Bench v4.1 升级与 FrontierPhysics 替换饱和的 LiveBench Reasoning

- **状态**：已采纳（2026-12-21）
- **影响面**：`config.json`、`scripts/parse_aa.py`、`scripts/merge.py`、`scripts/detect_new_models.py`、`scripts/model_registry.json`、`tests/`、`README.md`、`METHODOLOGY.md`、`AGENTS.md`

## 背景

2026-12-21 例行维护抓取后，数据源与基准出现三类确定变化：

1. **AA 数据源内容变动**（URL 与 `RSC: 1` 解析链未变，RSC 流 447 行）：
   - 行数 497 → 447，移除 12 个旧 slug（`gpt-6-2-astra`、`glm-5-3`、`minimax-m3`、`muse-ember`、`deepseek-v4-1-flash-1017`、`step-5-preview`、`o3` 等），新增 17 个（`gemini-helium`、`glm-5-4`、`gpt-6-3-astra`、`minimax-m4`、`muse-ember-1-1`、`mistral-5-0-flash/nano`、`amazon-ergo`、`qwen4-35b-a3b`、`step-5`、`deepseek-v4-1-flash` 等）。
   - `scores` 新增 5 个字段：`terminalbench-4-1`（非空率 83%）、`frontierphysics`（51%）、`tinkerbench-aa`（17%）、`atlas-finance-aa`（14%）、`aa-calendarbench`（22%）。原 `terminalbench-4-0` 非空率由 82% 降至 66% 且不再更新——上游已把 Terminal-Bench 升级到 v4.1。
   - `gemini-4-carbon` 的 LCR 值被上游撤回（高推理档 LCR 由 0.793 变为空）。
2. **LiveBench 最新 release 20261216**（34 模型）：新出现 `deepseek-v4.1-flash-1214`（既有模型的新日期变体）、`mistral-5-flash`、`mistral-5-nano`、`ergo-1.0`。EQ-Bench 149 模型（+3，含 `Amazon-FMR/Ergo` 与 `gemini-4-carbon`）。Frankfurter v2 汇率 6.6988，OpenRouter 480 模型。
3. **现有基准饱和**：`LiveBench Reasoning` 在 31 个通用榜模型上的归一化 Top10 标准差仅 **0.73 分**（旧 26 行口径 1.42），头部 88.6–92.2 挤在一起，占科学域 25% 子权重却几乎不贡献区分度。

候选替换 `FrontierPhysics`（AA 新基准）的评估数据（31 行口径）：

| 指标 | 覆盖 | 与同域指标 r | 与 LiveBench Reasoning r | Top10 sd（归一化） |
|---|---|---|---|---|
| LiveBench Reasoning（退役） | 31/31 | HLE 0.760 / CritPt 0.799 | — | **0.73** |
| FrontierPhysics（启用） | 30/31（池 31/91） | HLE 0.849 / CritPt 0.741 | <0.6（独立） | **19.1** |

相关性检查：现有科学域内 HLE Diamond × CritPt v2 Hard 本就 r=0.933，FrontierPhysics 与二者相关更低（0.849 / 0.741），不增加域内重复计权；跨域高相关（LiveBench Long-Horizon 0.838、Omniscience Accuracy 0.834）与现有难指标间相关（FrontierCode × Long-Horizon 0.954、HLE × Omniscience 0.916）同量级，属头部模型能力整体相关的背景，不是新增的重复维度。其余新字段覆盖过低（TinkerBench 4/91、Atlas Finance 7/91、AA CalendarBench 13/91），不进池。

`Terminal-Bench v4.1` 与 v4.0 在 32 个共同模型上 r=0.999（同构版本升级）；v4.1 覆盖 44/91 vs v4.0 33/88，4.0 有的模型 4.1 全有（4-0 only = 0，4-1 only = 8）；旧 28 行里 v4.0 有 7 个填补，替换后 31 行 v4.1 全实测（0 填补）。

## 决策

1. **Terminal-Bench v4.0 → v4.1（同构版本升级）**：锚点 `[0, 1]`、子权重 30% 不变；`parse_aa` 固定列与哨兵字段（`terminalBench40` → `terminalBench41`）同步。v4.0 字段仍从 AA 拉取（登记在 `NEW_SCORE_FIELDS`）仅作历史对照，不进池。
2. **LiveBench Reasoning → FrontierPhysics（同构难版替换，替换非叠加）**：池指标保持 18 个；科学域权重 30% 不变，子权重 HLE Diamond 40% / CritPt v2 Hard 35% / FrontierPhysics 25%。锚点 `[0, 0.3]`（本季最高 0.263，按实测上界取锚，头部 87.7 分，与 HLE Diamond / CritPt / FrontierCode 同量级）。通用榜仍有 LiveBench Coding / Long-Horizon / Browser 三个 LB 指标（29.75% 权重），「每榜同时含 AA 与 LiveBench 原始基准」仍成立。
3. **模型池与别名维护**：
   - 自动入池 8 个双源确认新模型（`gemini-helium`、`glm-5.4`、`gpt-6.3-astra`、`minimax-m4`、`muse-ember-1.1`、`inkling-2-mini`、`inkling-2-small`、`qwen4-35b-a3b`）；`glm-5.4` 的 AA Creator 原文 `Z.ai` 归一为 `Z.AI`。
   - 手工入池 3 个双源存在但规范化未匹配的新模型：`mistral-5-flash`（AA `mistral-5-0-flash`）、`mistral-5-nano`（AA `mistral-5-0-nano`）、`ergo-1.0`（AA `amazon-ergo` / EQ `Amazon-FMR/Ergo`，creator `Amazon`）。
   - 补别名：`gemini-4-carbon` 的 `eqbench` 漏配（补后创意写作域由 Design 单指标恢复为双指标实测）；`deepseek-v4.1-flash` 的 livebench 别名加 `deepseek-v4.1-flash-1214`（同 release 取行内均值最高，1214 覆盖 1017）；aa 别名删除已被上游合并的 `deepseek-v4-1-flash-1017`。
   - `detect_new_models`：`CREATOR_FIXUPS` 加 `Z.ai → Z.AI`；`_norm_candidates` 支持 `-N-0-` 版本写法（`mistral-5-0-flash ↔ mistral-5-flash`）。
   - `parse_aa.NEW_SCORE_FIELDS` 登记 5 个新字段（FrontierPhysics / Terminal-Bench v4.1 进池，TinkerBench / Atlas Finance / AA CalendarBench 只拉取），`unmapped_score_fields()` 告警清零。

## 后果

- 池模型 80 → **91**；通用榜 **31 行**、文本榜 **28 行**、性价比榜 31 行（+5 / +2）。
- 通用榜 Top10 sd（归一化）4.40 → **5.54**，Top5 分差 5.6 → **10.0**，全榜 sd 16.06 → **17.88**；填补仅剩 1 行 1 指标（`minimax-m3.1-flash` 缺 FrontierPhysics，由域内回归填补），30/31 行全实测。榜首 gpt-6.3-astra 82.9、claude-fable-5.2 82.7。
- 文本榜 28 行、**0 填补**（EQ-Bench 实测 8/28，其余 20 行由 LiveBench Design 单独承担）；`gemini-4-carbon` 补 EQ-Bench 实测（1799.2）后从 #11 降至 #19，此前缺失导致的创意写作域虚高消除。
- 两榜 Spearman **0.785**（n=28），较上月 0.884 进一步分离。
- 上游数据变动导致的榜单变化：AA 移除 `gpt-6-2-astra`、`glm-5-3` 等 12 个 slug，对应模型 AA 指标全空后因「每域最多缺 1」门槛落榜；`gemini-4-carbon` 的 LCR 被上游撤回（此前有实测），文本榜 28 行里 LCR 实测仍为 14 行、缺值 14 行（2 指标域不填补，由 MLCR 单独承担）。
- 已知限制：通用榜科学域三指标均来自 AA（跨源制衡仅存于代码域与长程域）；`FrontierPhysics` 覆盖 30/31 行；`inkling-2-mini` / `inkling-2-small` / `qwen4-35b-a3b` 等轻量档按既定双源确认规则自动入池并上榜尾部。
