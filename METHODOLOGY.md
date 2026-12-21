# 评分方法论

> 本文档是 [README](README.md) 中评分方法的完整展开，包含权重推导、数据源与模型池、归一化细节、特征标准化、缺失值填补算法、留一验证和 R² 拟合质量。

## 数据源与模型池

### 模型池：主流旗舰精选

榜单严格执行**高真值准入门槛治理**，只收录国际 + 国内主流在售前沿旗舰（当前 91 个当季核心模型，拒绝过度回归推断；通用榜 30/31 行全实测），全量下架已弃用或实测缺失率 >50% 的历史退役条目。模型池定义在 [`scripts/model_registry.json`](scripts/model_registry.json)：

- **国际**：OpenAI（GPT-6.x / 6 / 5.x）、Anthropic（Claude Fable 5.x / Opus 5.x / Opus 4.x / Sonnet / Haiku）、Google（Gemini 4.x / 3.x）、xAI（Grok 4.x）、Meta（Muse Wonder / Ember / Spark）、Thinking Machines（Inkling 2）、Mistral（Large 4 / 5 Flash / 5 Nano）、Amazon（Ergo）、NVIDIA（Nemotron）
- **国内**：DeepSeek（V4 / V4.1）、Kimi（K3.x / K2.x）、Qwen（Qwen4 / 3.8 / 3.7 / 3.6）、GLM（5.4 / 5.3 / 5.2）、MiniMax（M4 / M3.x）、Xiaomi（MiMo）、Tencent（Hy）、StepFun（Step 5）

**为什么是精选而非全量**：AA 的 1000+ 模型里 90% 是重复变体（同一模型不同推理档）、长尾小厂、已弃用条目。精选池让覆盖率更高（18 个池指标的真值覆盖 26–49/91：LiveBench 系 32/91、AA 系 26–44/91、EQ-Bench 49/91）、填补更少、分数更「实」。停更的 DeepSWE 已淘汰，长程工程位置由 LiveBench 2.0 Long-Horizon 实测承担。

> 覆盖率数字随上游 release 变动。2026-11 起 LiveBench 只开放最新 release（当前 34 个模型）且 v1 补充口径下线，LB 系覆盖从 70/73 降到 32/91；落榜模型不是被删，而是**未达上榜门槛**（见「上榜门槛：每个领域最多缺 1 个基准值」）。2026-12 上游 AA 又移除了 `gpt-6-2-astra`、`glm-5-3` 等 12 个旧 slug，对应模型 AA 指标全空后同样因门槛落榜。

### 数据源（3 个评测源 + 汇率 + 模态元数据，全部公开可抓）

| 源 | 提供指标 | 维护方 | 抓取方式 |
|---|---|---|---|
| LiveBench 2.0 | Coding / Long-Horizon / Browser / Reasoning / Data Analysis / Research / Design | Abacus.AI + 学界 | `data/<release>/table.csv`（**只取最新 release**；一行一模型、无 effort 后缀，行带 `release` 标记） |
| EQ-Bench | Creative Writing Elo | 独立 | `creative_writing.js` 内嵌 CSV |
| Artificial Analysis | FrontierCode 2.0 / Terminal-Bench v4.1 / AA-Briefcase / AutomationBench / LCR / MLCR / Omniscience Accuracy / HLE Diamond / CritPt v2 Hard / FrontierPhysics + 官方牌价 | 独立评测机构 | RSC 流（三级解析链，兼容 initialRows 与 scores 体系） |
| Frankfurter | USD→CNY 汇率（ECB 官方） | 开源 | v2 rates API（备源 open.er-api.com） |
| OpenRouter | 视觉模态元数据（`vision` 字段） | 开源聚合 | `/api/v1/models`（仅元数据，不参与评分） |

> **已退役**：DeepSWE 上游停更，且自 2026-09 起不再进入任何榜单权重（其位置由 LiveBench 2.0 Long-Horizon 承担）。2026-11 正式退役抓取、合并与 registry 字段，见 [ADR-0002](docs/adr/0002-retire-deepswe.md)。SWE-bench 更早已停用（前沿厂商停止报告）。
>
> **LiveBench 1.0 补充口径已下线**：`table_2026_06_25.csv` 全路径 404（且错误页返回 200，旧实现会静默吃掉）。旧代码把 1.0 与 2.0 两代命名合表又不记版本，同一模型会出现多行矛盾数据。2026-11 起只抓最新 release 并打 `release` 标记，见 [ADR-0005](docs/adr/0005-livebench-latest-release-only.md)。

### 人民币价格

性价比榜同时输出美元与人民币价格：`Total ¥/1M` / `Effective ¥/1M` = 对应美元价 × 实时 USD→CNY 汇率。汇率每次构建实时抓取（Frankfurter 主、open.er-api 备），写入 `scripts/.cache/fx.json`，不硬编码。

### 缓存命中率假设

混合价按 90% 缓存命中率折算（`config.json` 的 `provider_cache_rates` 全厂商统一 0.9）：输入部分按 10% 未命中价 + 90% 缓存命中价混合，再按输入/输出占比（0.85/0.15）加权。AA 不公布分模型命中率，命中率取决于用户提示词复用程度；90% 取编程场景高复用假设（GLM 官方额度参考即按 95% 档标定），属偏乐观口径。`Total $/1M` 标准价列沿用全局中性假设（`cache_hit_rate` 0.5），与 `Effective` 列口径分离。

### 订阅套餐与倍率

官方订阅套餐定义在 `config.json` 的 `plans` 表（每条含 `creator_match` / `monthly` / `implied_value` 或 `credit_value` / `discount` / `url`）。两种价值基准：

- **`credit_value`**：官方随附的 API 额度（如 GitHub Copilot——月费直接买到等额 API 美元）
- **`implied_value`**：社区实测的订阅额度上限 API 等价（如 SemiAnalysis 2026-06 对 ChatGPT/Claude 各档跑满上限的实测）

`implied_value` 的变动只有两种合法来源：一是有了新实测；二是官方公告改变了额度，按公告比例对旧实测做等比重算。**没有实测、也没有可比的官方换算口径的套餐，一律不折算**——用同价位套餐类比推算会把倍率放大或缩小数倍，比留空更糟。这类套餐要么不纳入 `plans`，要么以 `discount = 1.0` 只作信息展示，并在 README 里写清不能折算的原因。按公告比重的第二条来源必须在 `source` 里写明「等比推算，非新实测」，否则会被误读为最新实测值。档位改名（如 Claude Max 20x → Ultra、ChatGPT Pro 5x/20x → Pro 100/Pro 200）只改 `name`，`implied_value` 的实测依据不随之改变。但若更名同时官方改变了额度倍数（2026-12 Claude Ultra 页面明确为 10× Pro 周额度 + $200/月 API credits，不再是旧 20×），则按新倍率等比推算并在 `source` 注明——2026-12-21 将 Ultra 的 implied_value 由 $6,600 纠正为 $3,300（$330×10，等比推算，非新实测）；$100/$200 的 API credits 与 ChatGPT Pro 的 credits 同口径，不计入倍率。

套餐的纳入标准是「订阅里能不能用上这个模型」，不是「套餐给不给 API 额度」——ChatGPT / Claude 的消费者订阅本来也不给 API 字节，是靠实测折算的。因此 `credit_value` / `implied_value` 描述的是「用满这份订阅时等价的 API 花费」，与套餐是否直接发放 API 额度无关；但**能否折算取决于有没有实测或官方换算口径**，与能不能用上模型是两件事。

三个派生量：

- **折扣 `discount` = monthly ÷ value**：乘在无折扣混合价上得到套餐内等效价
- **倍率 `multiplier` = value ÷ monthly**：每 1 元月费换到的 API 等价额度（如 ChatGPT Pro 200 = 70×）。从 value/monthly 直接计算而非 1/discount，避免 3 位小数折扣反算的舍入误差（0.014 → 71×，实际 70×）
- **`Blended $/1M`**：无折扣的 per-creator 缓存混合价（`Effective $/1M` = Blended × discount 的基准），用于在任意套餐下重算等效价

**≈Token/月（套餐购买指南列）**：优先用官方公布的 token 池（`plans[].tokens`，如 MiniMax 6 亿/18 亿/71 亿）；其余按 `API 等价价值 ÷ 最强模型官方混合价（Blended $/1M）` 折算——即把额度全部用于该最强模型时的 token 量级，实际使用便宜模型可换到更多。

**三类套餐**（`plans` 表）：

1. **implied_value 型**：订阅额度上限的 API 等价（SemiAnalysis 实测 ChatGPT/Claude 等）
2. **token 池型**：官方公布月 token 额度 × 榜单该厂商最强模型混合价折成 implied_value（MiniMax / GLM / 混元 / MiMo，折算口径随构建快照人工更新）。GLM 直接采用官方「可用额度参考」周 token 区间（95% 缓存命中率档；区间下限=全高峰 1×抵扣、上限=全非高峰 0.5×抵扣），×52/12 折月后再乘混合价；2026-12-21 起官方上线 GLM-5.4 并下调其积分系数（4.6/1.1/16，为 GLM-5.3 的 2/3），折算基准由 GLM-5.3 切到 GLM-5.4（Lite 0.72~1.46 亿 tokens/周 → implied_value $618.8，等比推算）
3. **Credit/积分计量型**：千问 Token Plan（Lite/Essential/Standard/Pro 四档，20k/45k/80k/200k Credits/月）、WorkBuddy、Poe、Kimi 新会员体系（Go/Plus/Pro/Max/Ultra，共享积分池 + 相对 Agent 额度 1/2/4/14/28×）与腾讯 Hy Token Plan 官方未公布可靠的 Credits→token 系数，使用 `discount = 1.0` 且无 `implied_value`，不折算 API 等价倍率；`_plan_for` 跳过这类套餐的成本折算，它们只出现在套餐购买指南。腾讯 Token Plan 自 2026-08-31 改积分制（20 积分 = 1 元面值，抵扣价按模型刊例 API 价）；Hy Token Plan 四档 ¥28/¥78/¥238/¥468 = 560/1,560/4,760/9,360 积分/月，模型为 Hy4 / Hy4 flash（Hy3 2026-12-30 下线），常规即面值 1:1、仅限时 5 折活动期间约 2×，故按积分制展示；通用 Token Plan 四档（780/1,980/5,980/11,980 积分）目前未收录。OpenCode Go 虽称 Credits/额度制，但官方按模型给出月用量上限（$200/$100/$60/$30/$20/$15 六档），config 以 $60 档为基准 6×（monthly $10 / credit_value $60），`model_cost_scale` = 60 ÷ 月限额（$200→0.3、$100→0.6、$30→2、$20→3、$15→4），白名单只收 20 个当前榜单模型；官方另售 Go Plus $40/月（额度更高但无绝对值，不纳入）。The X Subscription（原 SuperGrok $30 与 SuperGrok Heavy $300、Cursor Pro/Pro+/Ultra 的取代者，Plus $8 / Premium $30 / Super $100 / Ultra $200）只公布周用量池相对倍数（1×/4×/15×/50×）与自有模型名单（Grok 4.5/4.6/4.7、Composer 2.5），无绝对额度，四档 `discount = 1.0` 仅展示；第三方模型不在池内、按 API 牌价从预付额度扣（无折扣），故 Grok 自有模型由 Copilot 等聚合套餐提供折扣、其余按 API 或名义原价。token 量尽量给估算：WorkBuddy 按官方实得积分 × 社区实测（1 积分 ≈ 4,100 token）；其余仅列官方积分额。StepFun Step Plan 同为 Credit 制，但官方给出了消费侧换算 $1 ≈ 7M Credits，可直接折出 API 等价（`credit_value` = Credits ÷ 7），故不归入此类；同一套餐的高峰时段扣减翻倍属用量分布问题，倍率按全时段均值口径估算。

国内套餐人民币月费按固定口径 ÷7.2 折算为 USD（与构建时汇率独立，避免历史数据漂移）。

**倍率按用满额度上限估算**——轻量用户实际折扣更少；无订阅套餐的厂商（DeepSeek / Qwen / GLM 等）按 API 按量计费（倍率 1×）。`url` 为官方购买直链（展示用，构建不请求）。

**分模型成本修正 `model_cost_scale`**：积分/Credits 制套餐对不同模型的抵扣密度可能不同——套餐折扣以旗舰锚点折出，对积分系数不同的衍生模型会系统性偏差。典型案例：智谱 GLM Coding Plan 自 2026-12-21 起以 GLM-5.4 为基准（官方积分系数 Input 4.6 / Cached 1.1 / Output 16 每万 token，为 GLM-5.3 的 2/3；同样积分换到的 5.4 token 是 5.3 的 1.5×）；glm-5.3 消耗系数为基准 1.5× → scale 1.5；glm-5.3-flash 系数是 5.4 的一半，但 API 混合价只有其约 1/8.8，有效折扣需 ×4.4（2026-12-21 前以 GLM-5.3 为基准时为 ×3.0）。config 在 plan 上以 `model_cost_scale` 给出经官方积分系数核实的乘数。**乘数在套餐选择之前应用**：`_plan_for` 按修正后的实付折扣比较、选出对「这个模型」实付最优的套餐并返回带修正折扣的副本——不存在「选择用名义、实付用修正」的分离（旧语义会让 kimi-k3 选中名义 6× 但 $15 档实付 1.5× 的 OpenCode Go，比固定 4.5× 的 Kimi 会员贵 3 倍）。Claude 的 Fable 于 2026-12 纳入 Max/Ultra，但官方限定「最多占周额度 50%」，等价于该模型可用的额度只有总池一半 → `model_cost_scale = {"claude-fable*": 2.0}`；Pro 档 Fable 需额外 usage credits、不属订阅额度，仍在 `exclude_match`。其他厂商（OpenAI / xAI / Copilot 等）未公布分模型配额，属不可修黑盒，维持锚点折扣。

### 套餐-模型精确白名单与排除机制（映射表）

为避免套餐不包含的模型（或同厂商中未开放给该套餐的模型）错误享受套餐倍率优惠，系统对所有套餐实施**白名单（`model_match`）+ 排除黑名单（`exclude_match`）精准映射**：

1. **跨厂商聚合与 AI IDE 严禁粗粒度厂商匹配**：GitHub Copilot、The X Subscription、Windsurf、Trae、Factory Droid、Poe、OpenCode Go、火山方舟等聚合套餐，全部移除 `creator_match`，必须以 `model_match` 显式列出实际支持的模型模式（如 Copilot 2026-12-21 按官方模型清单匹配 `claude-sonnet*`、`claude-opus-5.5/4.8`、`claude-fable-5/5.1/5.2`、`gemini-3.8-flash`、`gemini-4-carbon/hydrogen/neon`、`gemini-helium`、`gpt-5.6*`、`gpt-6*`、`grok-4.5/4.6/4.7`、`kimi-k3.1-pro`；已下线的 GPT-5.4/5.5、Gemini 3.1 Pro 与未列入官方 docs 支持表的 `gemini-4-argon`、`gemma*` 不匹配）。
2. **第一方订阅排除非目标模型**：ChatGPT（Plus/Pro）与 Claude（Pro/Max/Ultra）通过 `exclude_match` 明确排除 API 端专用微型模型（`*-nano`、`*-codex`）以及轻量档（`claude-haiku*`）；Claude Pro 另排除 `claude-fable*`（需额外 usage credits 付费），Max/Ultra 的 Fable 由 `model_cost_scale` 限到周额度 50%（见上节）。
3. **判定算法统一对齐（`_plan_matches`）**：
   - 若模型命中 `exclude_match`，一票否决；
   - 若套餐定义了 `model_match`，模型必须命中 `model_match`（定义了 `creator_match` 时还须满足厂商归属），未命中则坚决判定不匹配，严禁被 `creator_match` 旁路；
   - 若套餐未定义 `model_match`，才按 `creator_match` 判定。
4. **未收录模型正确定价**：未收录于任何有效折扣套餐的模型（如 OpenAI 的 GPT-5.4 Nano / GPT-5.2 Codex、xAI 的 Grok Build 0.1、Meta 的 Muse 系列、Thinking Machines 的 Inkling、NVIDIA 的 Nemotron、Google 的 Gemma 4 31B、Amazon 的 Ergo），在性价比榜与透视表中统一明确归为 `API 按量`（倍率 1×、Effective $/1M 等于混合价），真实反映无订阅时的实际调用成本。仅落到 `discount = 1.0` 积分/展示型套餐的模型（如 qwen3.6-plus、qwen4-35b-a3b、hy3、grok-4.3）记为「名义原价（套餐名）」，同样不享受折扣。

### 套餐数据自动核验

套餐是性价比榜的地基，且口径随官方调价漂移。`scripts/verify_plans.py` 做三层检查，人只在告警时介入：

1. **一致性（离线，确定性）**：必填字段与 discount 取值域；`discount` 与 `monthly/implied_value`（或 `credit_value`）算术自洽（偏差 ≤1% 通过、1~5% WARN 历史舍入、>5% FAIL）；同产品线（按名称首词分组）月费升档时额度（implied_value/credit_value/tokens）必须非降。
2. **时效（离线）**：`source` 距最近一次核验超过 21 天、或从未写核验日期 → WARN。每次人工/模型复核后应把复核日期写回 `source`。
3. **可达性（联网，best-effort）**：官方购买页 URL 状态码；定价页多为 JS 渲染，只查可达性不做内容匹配。

FAIL（算术硬伤 / 档位额度反降 / 字段缺失）使脚本 exit 1。离线层同时固化为 `tests/test_plans_consistency.py`，随 pytest 在每次 push/PR 运行；联网全量由 `.github/workflows/plan-audit.yml` 每周一跑，产出 `results/plan_audit.json`，FAIL 时开 issue。语义级变化（官方调价、额度口径改动）无法纯靠脚本发现——审计 WARN 是「该复核了」的信号，不是「数据错误」的证明。

### 跨源模型名对齐

各源模型命名风格各异（如 LiveBench `claude-opus-4-7-xhigh-effort`、AA `claude-opus-4-7`、EQ-Bench `Qwen/Qwen3.8-27B`）。`model_registry.json` 为每个统一 slug 维护各源别名，`merge.py` 按别名合并。**新增模型需同步维护别名映射**。

**跨 release 取最新，同 release 内取最高档**：合并一条模型的多个别名时，先比 `release`（新者优先），同一 release 内再多档比较，按「行内数值列均值」取最高的一行，同分按别名顺序取先出现者（确定性）。当前 LiveBench 最新 release 是一行一模型、无 effort 后缀，所以实际生效的基本是「按 release 取最新」；多档比较只在同一 release 真的给出多行时起作用，若某模型只公布 `-high` 就以 `-high` 为准。
历史教训：旧实现直接返回别名列表首个命中，既不比 release 也不比分，导致 `claude-haiku-5.5` 同时出现三行（Coding 77.6 / 91.4）并任选其一。见 [ADR-0004](docs/adr/0004-livebench-multi-alias-max-tier.md) 与 [ADR-0005](docs/adr/0005-livebench-latest-release-only.md)。

### 新模型自动发现与别名漏配检测

`merge.py` 以 `model_registry.json` 为白名单，registry 维护不当会静默丢数据。`detect_new_models.py` 在每次构建时做两类检测，结果写入 `results/new_model_candidates.json` 并打印告警：

1. **新模型**：源里出现、registry 完全没有收录的模型。只扫 LiveBench 一个「前沿模型评测源」（命名规范、几乎无长尾噪音）；EQ-Bench / AA 因含大量 open-weights 长尾与旧模型不纳入新模型扫描。
2. **别名漏配**：registry 已收录但某源字段为 null，而该源里存在「规范化 slug」（点/连字符互换）对应的数据 —— 数据其实有，只是别名没配。这类检测覆盖 aa / eqbench / livebench 三源，用 registry slug 做确定性反向匹配，无长尾噪音问题。

构建以 `detect_new_models.py --apply` 运行，对「新模型」做**自动入池**：

- **双源确认门槛**：候选需在 LiveBench 出现，且能在 AA 精确匹配到同一模型（Model Slug 或 Host API ID）才自动写入 registry；只有 LiveBench 单源信号的条目（特评项、内部实验名等）只留在候选清单并标注 `insufficient_confirmation`，避免错误模型污染榜单。
- **确定性 slug/别名**：slug 由源名小写、剥离 effort 后缀、剥离 LiveBench 发布日分量（`gpt-5.2-2025-12-11-high` → `gpt-5.2`）、再把版本号分隔符收敛为点号派生（裸 `-max` 有歧义——`qwen3.8-max` 是型号名、`gpt-5.6-luna-max` 的 max 是档位——仅当前段非版本数字才剥离）。各源别名只取源数据里真实存在的名字，livebench 别名保留 effort 后缀原文。AA 别名匹配时额外归一化实验版 `-exp` 后缀（LiveBench `deepseek-v4-flash-vision-exp` vs AA `deepseek-v4-flash-vision` 是同一模型，去后缀后才双源确认入池）。

> **版本分隔符必须收敛为点号。** 各源对版本号的写法不一致：registry 与 EQ-Bench 用点（`claude-fable-5.1`、`qwen3.8-max`），LiveBench 与 AA 用连字符（`claude-fable-5-1-max-effort`、`qwen3-8-max`）。早期实现直接拿源名当 slug，LiveBench 的连字符写法被原样写成 `claude-fable-5-1`（2026-09-02 修复），既与 `claude-fable-5.1` 的正名不符、又让读者误以为是 `claude-fable-5` 的变体。现在候选先按规范化 slug 归组（点/连字符两种写法合并成一个条目），再取各源内真实存在的名字作别名。点号化只作用于「纯数字分量之间」的最左侧一对，`llama-3-70b`、`nemotron-3-ultra-550b-a55b` 这类不会被改坏。
- **creator 推断**：AA 命中时取其 Creator（经 `Z AI→Z.AI` 等修正表归一），未命中时按 slug 前缀推断主流厂商，均不中则 `Unknown`。
- **审计与回滚**：入池条目带 `auto_added` 日期标记，可随时 `grep auto_added scripts/model_registry.json` 定位；registry 顶层可选 `auto_add_exclude`（fnmatch 通配）永久排除误报名称；未入池候选连同原因一并写入候选 JSON。
- **发现候选不视为构建失败**：新模型上线是正常事件，不应阻塞榜单刷新。

> **漏配必须人工清零。** `--apply` 只自动入池「新模型」，**不会**自动补写已有条目的缺失别名——`missing_aliases` 是只读报告。漏配的后果是静默的：该源的真实分数被丢弃，指标落进岭回归填补，README 里显示成 `指标(reg)`，看上去像"这个模型没测过"而已。典型案例 glm-5.3（2026-09-01 修复）：registry 漏配 livebench/eqbench 两个字段，导致 EQ-Bench Elo 用填补值 1857 代替真值 2062.4，Text 榜被压到 #13 而非真实的 #6。因此每次构建后应确认 `results/new_model_candidates.json` 的 `missing_aliases` 四个源均为空数组。

## 指标选取与权重

本仓库维护**三个榜单**（通用榜 / 文本榜 / 性价比榜），共用同一次抓取、合并与缺失值填补；通用榜与文本榜使用**互不相交的指标集**（见下节），性价比榜与通用榜同指标同权重。性价比榜与通用榜同权重、同名次（`rank_by: "score"`，按综合分排序，避免便宜小模型霸榜），每行展示官方 API 混合价、最优订阅套餐的月费 / 倍率 / 套餐内等效价与购买链接；`Value = 综合分 ÷ 套餐内 $/1M` 仅作参考列。配套的「套餐购买指南」按套餐维度汇总：每个套餐取其覆盖厂商在通用榜上的最强模型，`套餐内 Value = 最强模型综合分 ÷ (Blended $/1M × 折扣)`，按该值降序——同时反映套餐可用的模型上限与折算价格（详见「订阅套餐与倍率」一节）。

### 上榜门槛：每个领域最多缺 1 个基准值

每个领域由 2–3 个基准值构成（如通用榜「代码与终端 Agent」= FrontierCode 2.0 + LiveBench Coding + Terminal-Bench v4.1，来自 AA 与 LiveBench 两个源）。数据缺口的容忍度按**领域内缺失的基准值个数**计算，而不是按数据源个数：

- **域内缺 1 个** → 可回测：由同域其他基准的岭回归填补，仍上榜。前提是该域有 ≥ 3 个指标——2 指标域缺的那个**不填补**，直接不参与评分（见 [ADR-0011](docs/adr/0011-short-domain-no-imputation.md)）。
- **域内缺 2 个**（或单基准域缺这唯一一个）→ 该行不上榜。纸面证据不足时，补出来的是「猜」不是「测」。
- 参数 `max_missing_per_domain = 1`（`config.json`），逐榜按其 `categories` 判定；`max_imputed_ratio`（0.6）作为指标层面的二次保护。**门槛无例外**。

> ADR-0007 曾允许「域内缺 2 个但缺口指标域内 R² ≥ 0.85」放行，实测本季从未生效（池内最高 R² 为 CritPt v2 Hard 0.776 < 0.85，有/无放宽均为 26 行），2026-11-13 已连同配置、代码、测试一并移除，门槛回到 ADR-0006 的无例外语义。见 [ADR-0006](docs/adr/0006-per-domain-missing-cap.md)、[ADR-0007](docs/adr/0007-r2-gated-domain-gate-relax.md)。

当前效果（2026-12 维护后）：91 个池模型中 **31 个达标**（通用榜 / 性价比榜 31 行，文本榜 28 行）；通用榜 30/31 行全实测（仅 `minimax-m3.1-flash` 缺 FrontierPhysics 一项，由域内回归填补）。文本榜 28 行里 EQ-Bench 有实测的只有 8 行，其余 20 行该指标留空、不参与评分，由同域的 LiveBench Design 单独承担「创意写作与文档表现」域（2 指标域不填补，见 [ADR-0011](docs/adr/0011-short-domain-no-imputation.md)）。与 2026-11 重铸时相比，通用榜 Top5 首尾分差 9.2 → 10.0、全榜标准差 20.1 → 17.88，两榜排名 Spearman 0.884 → 0.785。门槛的作用是把证据不足的模型挡在榜外，而不是靠填补把行数撑满。


### 两榜重铸：零共享指标的能力链（ADR-0009）

旧版把 17 个指标按「任务格子」切成两榜各 5 域，两榜共享 LCR / MLCR / Omniscience / Reasoning / CritPt 等底层指标，结果两榜排名 Spearman 0.928、Top15 重合 13/15——本质是同一张榜换权重。2026-11 重铸为**两条互不相交的能力链**：

- **通用榜（偏编程）= 工程能力链**：3 个域、9 个指标，全部来自 AA + LiveBench。
- **文本榜 = 内容生产能力链**：4 个域、9 个指标，AA + LiveBench + EQ-Bench。
- 两榜**零共享评分指标**，各自独立打分；不引用任何上游综合分（AA Intelligence Index / LiveBench 总榜），也不拿一张榜的结论去定义另一张。任何指标入池、替换或权重调整都必须同时在两榜数据上验证，不以单一榜单的结论为准。

**为什么换掉三个基准**：旧指标在头部已饱和——以 2026-11 重铸时的 26 个上榜模型计，Terminal-Bench v4.0 的 Top10 标准差只有 4.4 分、HLE 7.2 分、Omniscience Index 9.1 分，而填补 MAE 分别达 6.4 / 3.9 / 17.5 分，头部名次实际落在噪声里。AA 已拉取但未入池的同构难版在头部区分度显著更高：FrontierCode 2.0（Top10 sd 16.3）、HLE Diamond（16.1）、Omniscience Accuracy（13.8）。三者是**替换**而非叠加，池指标数保持 18、不构成重复计权；其中 Omniscience Accuracy 与 Omniscience Non-Halluc. 的 r 仅 -0.066，是真正独立的一维。

> 已知妥协：FrontierCode 2.0 与 LiveBench Long-Horizon 的 r=0.944，二者分属「代码与终端 Agent」与「长程自主与自动化」两域，存在同源重复计权。保留是因为前者测难题代码上限、后者测长程工程耐力，且长程域权重仅 25%。ADR-0008 否决的是「已有 LB Long-Horizon 时再叠加 FrontierCode 2.0」，与本处的分域共存不是同一情形。

> 2026-12 维护：`LiveBench Reasoning` 因同样原因（31 行口径 Top10 sd 仅 0.73 分）被 AA 新基准 `FrontierPhysics` 替换（Top10 sd 19.1 分，与同域 HLE Diamond / CritPt 相关 0.849 / 0.741，低于现有 HLE–CritPt 的 0.933）；`Terminal-Bench v4.0` 随上游升级换为 v4.1（覆盖 66% → 83%，通用榜 31 行由 7 个填补降为 0）。见 [ADR-0013](docs/adr/0013-maintenance-2026-12-benchmark-swaps.md)。

#### 通用榜 General（工程能力链，3 域）

| 领域 (权重) | 基准指标 | 子权重 | 来源 |
|---|---|---|---|
| **代码与终端 Agent** (45%) | FrontierCode 2.0 | 40% | AA |
| | LiveBench Coding | 30% | LiveBench |
| | Terminal-Bench v4.1 | 30% | AA |
| **长程自主与自动化** (25%) | LiveBench Long-Horizon | 40% | LiveBench |
| | AutomationBench | 35% | AA |
| | LiveBench Browser | 25% | LiveBench |
| **科学与硬推理** (30%) | HLE Diamond | 40% | AA |
| | CritPt v2 Hard | 35% | AA |
| | FrontierPhysics | 25% | AA |

#### 文本榜 Text（内容生产能力链，4 域）

| 领域 (权重) | 基准指标 | 子权重 | 来源 |
|---|---|---|---|
| **创意写作与文档表现** (30%) | EQ-Bench Creative Writing | 65% | EQ-Bench |
| | LiveBench Design | 35% | LiveBench |
| **专业案头与深度研究** (30%) | AA-Briefcase | 40% | AA |
| | LiveBench Research | 35% | LiveBench |
| | LiveBench Data Analysis | 25% | LiveBench |
| **长上下文检索与推理** (25%) | MLCR | 70% | AA |
| | LCR | 30% | AA |
| **事实与抗幻觉** (15%) | Omniscience Accuracy | 55% | AA |
| | Omniscience Non-Halluc. | 45% | AA |

权重按「该指标在头部模型上能否拉开分差 × 信噪比」配置，而不是按语义重要性平均分配：MLCR 的归一化 Top10 sd 达 8.8 而 LCR 仅 1.6，故 70/30；EQ-Bench 实测时 sd 23 而 LiveBench Design 仅 2.2，故 65/35。

**短板列**：`Bottleneck` / `Bottleneck Domain` 输出每行最低的域分及所属域。加权总分允许长板补偿短板，但真实 agent / 案头任务是串联的，短板才决定能不能把活干完。当前通用榜 31 行里 23 行短板落在「科学与硬推理」、8 行落在「代码与终端 Agent」，这在单一综合分里完全看不见。

全局权重之和均为 1.00；性价比榜与通用榜同指标、同权重、同名次。

### 多模态（Vision）特性呈现与前沿标识

在日常代码排错（看终端截图、看 UI 设计稿）、文档阅读与日常选型中，模型**“具备图片识别能力”**还是**“纯文本模型”**具有质的体验差异。

- **不跑学术视觉跑分、不人为干预总分**：MMMU 等多模态学术跑分存在题库老化与偏题问题，且人为在综合分上加常数会破坏基准分数的纯粹性。因此**总分 100% 忠实于客观硬核基准加权求和**；
- **权威模态核准（基于 OpenRouter 官方元数据）**：所有模型的 Vision 特性均自动拉通 OpenRouter API 官方架构元数据（`architecture.input_modalities` 与 `architecture.modality`）进行 100% 机器可复核校验，杜绝人工误配与盲目全 True；新模型入池自动执行模态解析；
- **全链路决策呈现（选型维度）**：
  - **表格标识**：CSV 与 Top 15 表格增设 `Vision` 显式列（`👁️` / `-`）；
  - **双帕累托前沿图**：散点图清晰区分**实心圆点（支持视觉）**与**三角形点（纯文本）**，帮助用户在同一预算/能力档位下快速直观地做出多模态选型决策。



> 各榜权重与领域分组均可在 [`config.json`](config.json) 中自定义，无需修改源码。

## 数据预处理

### 跨源合并

`merge.py` 读 `model_registry.json` + 各源 CSV，把 5 个源的分数合并成统一宽表（行 = 统一 slug，列 = 18 个池指标 + Model/Creator）。LiveBench 别名可为列表（如 `deepseek-v4-pro` 的正式版 `-0813` 与预览版），多个匹配时取分数最高者。缺失值留空，交由评分阶段的岭回归填补。

**AA 定价取官方行**：AA 是按（Model Slug × Provider）的宽表，同一模型有 N 个 Provider 行（如 `deepseek-v4-flash` 15 行）。定价是各 Provider 自报的分销价——排行榜展示的必须是模型官方牌价（`Provider` 与 `Creator` 归一化互含，如 DeepSeek 行 0.44/1.32），而非 CSV 末行的分销价（Makora 0.09/0.195）。无官方行的模型（如 hy3 纯第三方分销）回退末行。视觉变体是独立 Model Slug（如 `deepseek-v4-flash-vision`），不会混入对应文本模型的行。

**AA 同 slug 多 reasoning 档**：2026-11 起 AA 把同一模型的多档并列在同一个 Model Slug 下，靠 label 括号区分（`(non-reasoning)` / `(low)` / `(medium)` / `(high)` / `(xhigh)` / `(max)`）。档位间分数差距极大——`deepseek-v4.1-flash` 的 FrontierCode 在 non-reasoning 档只有 0.061、max 档 0.285。取行按「池内指标覆盖度最高 → 最高 effort 档 → 官方 provider → 末位 tie-break」四级判定（ADR-0010）：覆盖度优先是因为小模型的 non-reasoning 行常常只挂 LCR 一个池指标，纯按档位选会让其余指标全空；量化格式（FP8 / FP4 / NVFP4 / BF16）与部署标记（FAST / ULTRA / Vertex / AI Studio）不是档位，不参与排序。该规则取代了原先「返回第一个官方行」的实现——后者完全依赖上游行序，2026-11-22 因 AA 重排导致 `deepseek-v4.1-flash` 在无任何能力变化的情况下从 #12 跌到 #21。

### 数据哨兵（AA）

AA 解析沿用三级降级链（RSC 流 → `__next_f.push` → `__NEXT_DATA__`）+ 数据哨兵（行数 + join key 非空率 + 评分字段非空率），不达标即失败退出，避免半残数据静默污染排名。

**join key 哨兵**：`Model Slug` 是 merge / 新模型发现把 AA 行对到 registry 的唯一键，要求非空率 ≥ 95%。2026-11-16 上游把 slug 从 `model.slug` 挪进 `model.release.slug`——评分列照常有值、旧的评分哨兵全过、CSV 也照常生成，但 join key 全空，合并后 10 个 AA 指标覆盖率全部归零，最终只在填补阶段报出「有效样本 < 2」。解析侧保留两条 slug 候选路径（`model.release.slug` → `model.slug`），并在 `merge.py` 增加反向哨兵：registry 配了 aa 别名却一行都匹配不上即失败。

**EQ-Bench join 哨兵**：同样的失效模式在 eqbench 上更隐蔽——源表照常解析、行数正常，但 `model` 列整体换写法（`claude-opus-5` → `claude-opus-5-1`）时不会报错，只会让「创意写作」域的可信覆盖悄悄归零。`merge.py` 的 `_check_eqbench_join` 在 registry 配了 eqbench 别名却 0 行匹配时直接失败。同时把 registry 里 7 个指向源中不存在模型的别名置为 `null`（`gpt-5.4-nano` / `gpt-5.2-codex` / `gemini-3.5-flash` / `grok-4.6` / `grok-4.3` / `kimi-k2.7-code` / `qwen3.7-max`），与「null = 该源未评测」的既有约定一致。

## 归一化方法（固定锚点缩放）

```
归一化得分 = (原始值 - 锚点下限) / (锚点上限 - 锚点下限) × 100
```

- 锚点是**固定的理论范围**（不是样本动态 min/max），定义在 `config.json` 的 `metric_scales`
- 结果范围 0–100，代表「原始值在理论范围中的位置」，即**真实能力分**而非**名次分**
- 保留绝对难度信息：Terminal-Bench v4.1 池内最高 0.682（基准难）就是 68 分，HLE Diamond 最高 0.802 就是 89 分，两者不会被同等拍成 100
- 加新模型不影响已有模型的分数（锚点固定，不随样本漂移）
- **越界裁剪**：原始值超出锚点范围时裁剪到 0–100（如 EQ-Bench Elo 超过 2200 上限不再产生 >100 的异常分）


各指标锚点：

| 指标 | 锚点 [lo, hi] | 说明 |
|---|---|---|
| LiveBench 2.0 各分类（Coding / Long-Horizon / Browser / Data Analysis / Research / Design） | [0, 100] | 官方 0–100 百分比 |
| LCR / AutomationBench / Omniscience Non-Halluc. / Terminal-Bench v4.1 | [0, 1] | 0–1 比例，×100 映射到 0–100 分 |
| CritPt v2 Hard | [0, 0.8] | 按本季实测上界取锚（最高 0.765）；锚在 1.0 会把头部压进 80 分以下 |
| HLE Diamond / Omniscience Accuracy | [0, 0.9] | 按本季实测上界取锚（HLE 最高 0.802、Accuracy 最高 0.791） |
| MLCR | [0, 0.5] | 按本季实测上界取锚（最高 0.439） |
| FrontierCode 2.0 | [0, 0.6] | 按本季实测上界取锚（最高 0.488） |
| FrontierPhysics | [0, 0.3] | 按本季实测上界取锚（最高 0.263） |
| EQ-Bench Creative Writing | [1400, 2200] | Elo 实际分布约 1280~2170 |
| AA-Briefcase | [350, 2000] | Elo 实际分布约 378~1813（AA v4.3 重锚后） |

> 与旧版 min-max 的区别：min-max 用「样本最高=100、最低=0」动态锚点，把名次差当能力差（离群值敏感、样本小不稳定、二次归一化抹掉难度）；固定锚点保留绝对难度与稳定性。难题类指标（FrontierCode 2.0 / HLE Diamond / MLCR / CritPt v2 Hard / FrontierPhysics）按本季实测上界而非理论满分取锚：锚在理论 1.0 会把头部压进 80 分以下、损失区分度，也反映不出题目本身的难度。

## 特征标准化（岭回归输入）

> 适用对象：**只用于缺失值填补阶段的岭回归输入 X**，不影响归一化（固定锚点 0-100）和最终加权求和。

跨源指标量纲差异大（EQ-Bench Elo 200–2100 vs 其他 0–100），`X^TX` 病态 → β 估计不稳。做法：

1. **fit 一次**：用全量 raw 真实值构造 (n × 10) 矩阵 → `StandardScaler.fit`
2. **最多 100 轮迭代 + LOO + R² 都用同一个 scaler** —— 不重 fit，避免随填补值漂移
3. **每次 transform 10 列**（含 target），删 target 列 + 加 bias 列 → 9 维标准化特征
4. **α=0.1**（z-score 空间统一）

`config.json` 加 `standardize_features` 开关（默认 `true`），设 `false` 退回原始 X + α=1.0。

## 缺失值填补与防刷分单调性约束

### 分域填补池（Domain Groups）

填补在 7 个互不相交的领域分组上进行，**严格禁止跨领域特征污染**（如禁止用文学写作分预测终端代码能力）。各领域池成员在 `config.json` `domain_groups` 中声明；`validate_config` 强制每个池指标恰属一域（重叠声明或漏声明都会构建失败，避免静默退化）。


| 域 | 所属榜 | 成员（真值覆盖 n/91） | 说明 |
|---|---|---|---|
| `code_agent` | 通用 | FrontierCode 2.0 (40) / LiveBench Coding (32) / Terminal-Bench v4.1 (44) | 代码与终端 Agent |
| `long_horizon_automation` | 通用 | LiveBench Long-Horizon (32) / AutomationBench (40) / LiveBench Browser (32) | 长程自主与自动化 |
| `hard_reasoning` | 通用 | HLE Diamond (44) / CritPt v2 Hard (40) / FrontierPhysics (31) | 科学与硬推理 |
| `creative_writing` | 文本 | EQ-Bench Creative Writing (49) / LiveBench Design (32) | 创意写作与文档表现 |
| `professional_work` | 文本 | AA-Briefcase (44) / LiveBench Research (32) / LiveBench Data Analysis (32) | 专业案头与深度研究 |
| `long_context` | 文本 | MLCR (37) / LCR (26) | 长上下文检索（英文 + 多语言） |
| `factuality` | 文本 | Omniscience Accuracy (40) / Omniscience Non-Halluc. (40) | 事实与抗幻觉 |

每个域只服务一个榜，域内成员与该榜 `categories` 的指标完全一致——回归特征不可能借到另一张榜的指标。`validate_config` 强制每个池指标恰属一域。

**域内指标数决定能否填补。** 排除目标列后特征维度 = 域内指标数 − 1，所以 `imputation.min_domain_metrics`（当前 3）以下的域不做填补：3 个通用榜域都够 3 个指标，文本榜的 `creative_writing` / `long_context` / `factuality` 只有 2 个，**合计承担文本榜 70% 权重**，这三个域的缺值一律留空、不参与评分。理由见下节。

### 填补算法：分域多变量岭回归 + 物理层级单调性约束

对每个目标指标 `T`，仅提取同一领域内部的其他已知指标进行预测：

1. **初始化**：缺失值用该领域内的基准均值填充；
2. **每轮分域迭代**：提取领域内真实值样本训练独立标准化 Scaler 与岭回归 → 预测缺失值 → 裁剪到 P95；
3. **物理层级单调性与防刷分天花板约束（Hierarchy Envelope）**：
   - 现实中，高阶前沿指标（如 `Terminal-Bench v4.1` 终端交互、`HLE Diamond` 博士考场）的难度必然高于基础指标（如 `LiveBench Coding`）；
   - 算法内置领域层级链（`domain_hierarchies`），强制执行单调性约束：**高层级预测分严格不得脱离底层基础能力分**（防止未公布高难指标的普通模型被盲目抬高虚高分）；
   - 重铸后所有域均不设链（`domain_hierarchies` 为空）：新指标的实证难度阶梯尚未建立，按「宁可无约束，不设错约束」清空全部层级链。历史教训：`humanities_mind` 曾设 `CritPt→Theory of Mind` 链，方向与数据相反（ToM 均值 78 是基础项、CritPt 均值 0.15 是高难项），导致无 ToM 真值的模型被压到 4~5 分，已删除（ToM 指标本身也已随 LiveBench 2.0 升级退出池）；
4. **阻尼更新**：`cur = 0.5 * cur + 0.5 * pred`，迭代直至收敛（量程容差 0.5%）。

### 最小样本门槛

若某指标有效训练样本 < `imputation_min_samples`（当前 4），不回归填补，缺失值保留下层基础能力锚定均值，Imputed 列标注 `(reg,low)`。

### 短域不填补（2 指标域）

域内只有 2 个指标时，排除目标列后特征只剩 1 列，岭回归退化为**单变量 OLS**——预测值就是兄弟指标的仿射变换，等于宣称两者可以互相替代。这不是"填补不太准"，而是把两个指标塌缩成一个：

- 文本榜 17 个 EQ-Bench 缺值行的填补值全部落在 `EQ ≈ −140 + 27.2 × Design` 上，域得分与"纯 Design 线性代理"的偏差只有 0.03–0.46 分（满分 100），而该指标仍按 0.65 子权重参与评分，表里还显示成 `2135.0*` 这种"像一次测量"的值。
- 更根本的是「能跑通」不等于可信：`factuality` 域两指标实测相关性 **r = −0.13**（n=354），单特征回归比取域均值还差；它现在 0 填补纯属运气。

因此 2 指标域改为**缺值即不可用**：不进入加权、单元格留空（与 `merged.csv`「空 = 上游未测」同义）、域得分与总分按剩余权重重新归一化。上榜门槛不变，所以行数不减——只是不再编造第二个数据点。见 [ADR-0011](docs/adr/0011-short-domain-no-imputation.md)。

> 为什么不靠降权解决：`imputed_weight_discount` 按指标打折后域内重归一化，但被降权的那项本身就是同域另一项的函数，重归一化恰好把权重还了回去——实测 ×0.5 时排名 ρ=0.998、×0.3 时 ρ=0.995，等于没改。

### 填补降权（可配置）

填补值可信度低于真实值（留一验证 MAE 越大越不可靠）。`score_board` 支持对填补指标的权重打折：填补指标的权重 × `imputed_weight_discount`，其余真实指标权重不变，再**重新归一化**到总权重 1，保证总分仍落在 0–100 可比。

- `imputed_weight_discount = 1.0`（默认）= 不降权，与旧版一致。
- `discount < 1` 时，填补指标对总分贡献降低、真实指标权重相对上升——用于抑制填补误差对排名的干扰。
- 参数在 `config.json` 顶层 `imputed_weight_discount` 配置，缺失时默认 1.0。

## 留一验证

每次评分运行后，自动对每个指标做留一交叉验证（假装修饰一个真实值，用其余样本训练岭回归预测，报告 MAE 与 >10% 误差比例）。结果按榜单拆分写入 `results/validation_general.json` / `results/validation_text.json` / `results/validation_value.json`（性价比榜与通用榜同指标，数值相同）。2 指标短域不做填补、也不做 LOO，因此 `validation_text.json` 只含 `professional_work` 域的 3 个指标。

**乐观偏差（须知）**：当前 LOO 在迭代填补写满 `cur` 之后运行，其他指标的已填补值会进入特征，故 MAE 略偏乐观（低估真实填补误差）。解读时按上界参考。


## 模型拟合质量（R²）

用全量训练集拟合后，计算每个指标的训练集 R²（z-score 空间），由 `ImputationEngine.r2_log()` 在每次构建时输出到控制台。R² 越高，该指标的缺失值预测越可信。ADR-0007 曾把它用作上榜门槛的放宽依据，实测从未生效（本季最高仅 0.776 < 0.85），该条款已废止；R² 现在**只作诊断，不影响上榜判定**。判断填补可信度请以 `results/validation_*.json` 的留一验证 MAE 为准，数字随上游变动，不在本文档写死。

这份诊断也印证了短域规则：3 指标域的 R² 普遍在 0.67–0.93（FrontierCode 0.895、HLE Diamond 0.925、AA-Briefcase 0.811、FrontierPhysics 0.769、Terminal-Bench v4.1 0.777、AutomationBench 0.672），而 2 指标域低到近乎为零——EQ-Bench Creative Writing **0.069**、Omniscience Accuracy / Non-Halluc. 均 **0.013**、LCR 0.227。跨指标预测在这些域上不成立，填补本就无从谈起。见 [ADR-0011](docs/adr/0011-short-domain-no-imputation.md)。

## 能力-成本前沿图

`results/value_frontier.svg`（通用榜，纵轴 = 通用榜综合分）与 `results/text_frontier.svg`（文本榜，纵轴 = 文本榜综合分）随每次构建重新生成，算法在 `scripts/plot_frontier.py`：

- **横轴**：实际等效价（`Effective $/1M`，最优订阅套餐折算后的等效价，无订阅厂商即官方按量混合价）× 当次汇率折人民币，对数刻度；**纵轴**：对应榜单的 Weighted Total。
- **前沿定义**：价格升序中综合分严格递增的点序列（Pareto 最优）；红色阶梯线在预算 x 处的高度即该预算能买到的最强模型。
- **y 轴自适应**：下界 floor(min/5)×5、上界 ceil(max/5)×5+2，刻度间隔 5。
- **标注布局**：标签水平放点右侧，按水平投影分簇、簇内按锚点高度贪心垂直排布（重叠沿初始方向单调外推）、画布边界回退；离锚点较远的标签带细引线和白底框。布局用纯文本包围盒在 display 像素空间计算，与字体后端无关。

## 注意事项

1. **非绝对排名**：分数是相对排名，不代表能力绝对值
2. **填补值可信度**：留一验证 MAE 越低的指标填补越可靠；`(reg,low)` 填补仅供参考
3. **权重可自定义**：权重设计反映「编程 + 智能体 + 日常对话」的平衡，可通过 `config.json` 调整
4. **模型池需维护**：主流旗舰模型池与别名映射在 `model_registry.json`，新增模型需同步
5. **特征独立性**：填补仅用评分指标交叉预测，不含任何合成综合分，避免循环论证
6. **文本榜写作指标覆盖最薄**：EQ-Bench 上游长期滞后于 AA，28 行里只有 8 行有实测。按 ADR-0011 这些缺值不再填补——「创意写作与文档表现」域在其余 20 行由 LiveBench Design 单独承担，看该域得分时须知它只有一个维度。eqbench 源现有 149 个模型，缺的那 20 个在其中确实不存在（不是别名漏配）；LiveBench 2.0 只有 7 类、无写作项，AA 的评分列亦无写作项，因此暂时没有可替换源。
