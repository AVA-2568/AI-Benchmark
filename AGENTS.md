# AA-AI-Benchmark Agent Guide

## 目标
按多源公开基准数据（LiveBench 2.0 / EQ-Bench / Artificial Analysis，外加 Frankfurter 汇率与 OpenRouter 模态元数据）生成 General / Text / Value 三个榜单。DeepSWE 已于 2026-11 退役，不再抓取或计权（`docs/adr/0002-retire-deepswe.md`）。

## 唯一入口
```bash
python scripts/build.py
```

离线复算现有缓存：
```bash
python scripts/build.py --offline
```

## 测试
```bash
python -m pytest -q
```

## 数据流
fetch(多源) -> detect(新模型发现，`--apply` 自动入池) -> merge(跨源合并) -> imputation -> validation -> scoring -> README

## 核心不变量
- leaderboard 权重总和必须为 1。
- 每个评分指标必须存在于 imputation_pool，且其固定锚点必须在 metric_scales 中。
- **两榜零共享、各自独立**：通用榜（偏编程，3 域）与文本榜（内容生产，4 域）不共享任何评分指标；每榜都同时含 Artificial Analysis 与 LiveBench 2.0 的原始基准（文本榜另用 EQ-Bench）。**不使用单一榜单的结论**——不引用任何上游综合分（AA Intelligence Index / LiveBench 总榜），不拿一张榜的结论定义另一张；指标入池、替换与权重调整必须同时在两榜数据上验证。见 ADR-0009。
- **基准准绳 = 本季 LiveBench 模型的 AA 覆盖率 + 头部区分度**（ADR-0008 / ADR-0009），不是全池覆盖率，也不是语义贴题：池里一半历史条目早已不被上游跟踪；HLE / Omniscience Index 在头部已饱和，分别由 HLE Diamond / Omniscience Accuracy **替换**，并引入 FrontierCode 2.0 强化代码域（Terminal-Bench 保留以覆盖终端 Agent 维度，2026-12 随上游升级为 v4.1；LiveBench Reasoning 因头部饱和被 FrontierPhysics 替换，见 ADR-0009 / ADR-0012 / ADR-0013）（不是叠加，池指标数保持 18、不重复计权）。替换前必须核对候选与同域指标的相关性（低于域内现有相关、不高于跨域难指标间相关），并在两榜数据上验证。AA 新增评分字段必须登记到 `parse_aa.NEW_SCORE_FIELDS`，未登记会被 `unmapped_score_fields()` 点名告警。
- **域定义唯一**：`domain_groups` 的 7 个域与两榜 `categories` 一一对应，每个域只服务一个榜；`validate_config` 强制每个池指标恰属一域，回归特征不可能借到另一张榜的指标。`domain_hierarchies` 因新指标难度阶梯未实证而清空，遵循「宁可无约束，不设错约束」。
- **结果字段**：除 `Weighted Total` 外输出 `Bottleneck`（最低域分）与 `Bottleneck Domain`，暴露加权平均抹平的短板；改这两个字段必须同步测试与 README。
- 上榜门槛：每个领域最多缺 1 个基准值（`max_missing_per_domain=1`；3 基准域至少 2 个实测，2 基准域至少 1 个实测，单基准域必须实测），缺的那个值由域内回归回测，缺 2 个则整行不上榜，**无例外**（ADR-0007 的 R² 放宽条款从未生效，已废止移除）。
- **2 指标域不填补**（ADR-0011）：填补严格域内，排除目标列后特征维度 = 域内指标数 − 1，所以 `imputation.min_domain_metrics=3` 以下的域缺值一律留空、不参与评分，权重按剩余项重新归一化。文本榜 3 个短域（`creative_writing` / `long_context` / `factuality`）占其 70% 权重，EQ-Bench 缺值曾被 LiveBench Design 的仿射变换顶替（`EQ ≈ −140 + 27.2·Design`，域得分偏差 < 0.5 分）。**禁止用 `imputed_weight_discount` 代替本规则**：同域降权只是重归一化，实测 ×0.5/×0.3 的排名 ρ 均 ≥ 0.995，等于没改。
- 原始值与填补值必须区分。
- 填补仅用评分指标交叉预测，不得引入任何合成综合分。
- README 只能替换标记区块；标记缺失时构建失败。头部结论（`HERO`）同样由 `build.hero_block()` 从 scored CSV + registry 渲染，**禁止手写**，`tests/test_readme_hero.py` 会校验一致性。
- 抓取失败时默认失败；`--allow-stale` 仅用于显式诊断，且不刷新 README。
- 每次构建生成 `results/manifest.json`，记录输入哈希、配置哈希、`stale`（输入可能过期）与 `offline`（本次未联网复算）两个独立状态，`algorithm_version` 由 `pipeline/*.py` 源码摘要派生，禁止写死。
- **AA 取行规则**（ADR-0010）：AA 把同一 Model Slug 的多推理档（non-reasoning / low / medium / high / xhigh / max）并列，取行按「池内指标覆盖度最高 → 最高 effort 档 → 官方 provider → 末位 tie-break」。覆盖度优先是硬约束：小模型的 non-reasoning 行常只挂 LCR 一个池指标，纯按档位选会导致整行指标变空。量化格式（FP8/FP4/NVFP4/BF16）与部署标记（FAST/ULTRA/Vertex/AI Studio）不是档位；禁止逐指标取各档最大值（拼接模型）。
- 模型池与别名映射在 `scripts/model_registry.json`，新增模型需同步维护。
- `detect_new_models.py` 默认只读，输出 `results/new_model_candidates.json` 候选清单（新模型 + 别名漏配两类）；build 以 `--apply` 运行：双源确认（LiveBench 出现 + AA 精确匹配）的新模型自动入池，条目带 `auto_added` 日期标记；单源孤立候选只报告不入池；registry 顶层可选 `auto_add_exclude`（fnmatch 通配）永久排除误报名称；发现候选不视为构建失败。

## 修改规则
- 修改算法必须同步更新 METHODOLOGY.md。
- 修改结果字段必须同步更新测试和 README。
- 不得在实验脚本复制评分逻辑。
- 修改后先运行 `python -m pytest -q`，再用 `python scripts/build.py --offline` 做端到端验证。
