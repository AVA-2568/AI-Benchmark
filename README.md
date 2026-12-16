# AI 前沿模型排行 LLM Leaderboard：通用 / 写作 / 性价比三榜

<!--HERO_START-->
精选 89 个主流旗舰大模型，针对三大真实需求提供三张榜单：
- **干重活与写代码（通用榜）**：看编程、智能体、复杂逻辑与科学推理能力（当前 gpt-6.3-astra 第一，81.3 分）；
- **写文章与专业案头（文本榜）**：看创意写作、文风质感、长文阅读与日常问答（当前 claude-fable-5.2 第一，83.5 分）；
- **算钱包与真实花销（性价比榜）**：看折算真实订阅套餐与 API 折扣后的到手单价（订阅折算后最低约 $0/M）。
<!--HERO_END-->

数据来自 LiveBench 2.0、Artificial Analysis、EQ-Bench 等独立公开评测的交叉聚合，不是某一家的一家之言；价格同时标注美元与人民币，每半月（每月 1 日与 16 日）随上游自动更新。

## 能力-成本曲线：预算多少，买哪个模型

怎么看图：在横轴定位你的预算，红色阶梯线上对应的模型就是这个预算里最聪明的选择（前沿高度即该预算能买到的最强综合能力）。

每个点代表一个模型：横轴是实际支付价（最优订阅套餐折算后的等效价，无订阅厂商按官方按量混合价；人民币、对数刻度），纵轴是通用榜综合分。

<!--FRONTIER_START-->
当前前沿自左向右依次是 gpt-6-luna、minimax-m3.1-flash、minimax-m4、gpt-6.1-terra、gpt-6.2-sol，终点是 gpt-6.3-astra。

![能力-成本前沿：给定每 1M token 预算时的最优模型](results/value_frontier.svg)
<!--FRONTIER_END-->

## 这个榜单怎么做

大多数公开榜单要么只看一家的合成指数，要么把几百个长尾模型堆在一起凑数。这里的做法基于六条硬核事实：

- **只挑主力旗舰，不堆长尾**：覆盖国际主流与国内主力厂商，每家只收录当家版本，剔除重复变体与弃用条目，避免稀释参考价值（当前池规模见顶部，由构建自动渲染）。
- **两榜独立、零共享指标**：通用榜（偏编程）与文本榜各自从 Artificial Analysis + LiveBench 的原始基准独立构建，不共享任何评分指标；不引用任何上游综合分（AA Intelligence Index / LiveBench 总榜），也不拿一张榜的结论去定义另一张。两榜排名差异来自能力维度本身，不是权重微调。
- **多源独立交叉验证**：两张榜都同时含 Artificial Analysis 与 LiveBench 2.0 的实测基准（文本榜另用 EQ-Bench 创意写作 Elo），用多方独立实测抵消单源偏见。
- **证据门槛：每个领域最多缺 1 个基准值，无例外**：领域内缺 1 个只由同域其他基准回归回测，缺 2 个就不上榜——宁可行数少，也不让「一个实测 + 一堆猜测」混进排名。
- **算真实到手价（实付成本与 90% 缓存命中）**：结合各家实际订阅套餐折扣与 90% 缓存命中率折算等效单价，美元与人民币双币价由实时汇率驱动。
- **固定理论锚点打分**：按各项指标理论范围换算 0-100 分，不做「样本第一 = 100」的相对名次分。新增模型不影响已有分数，真实反映能力代差。

## 通用榜 Top 15

编程、智能体、复杂工作流看这张，**只测工程能力链**，与文本榜零共享指标。权重：代码与终端 Agent 45%（FrontierCode 2.0 40%、LiveBench Coding 30%、Terminal-Bench v4.0 30%）、长程自主与自动化 25%（LiveBench Long-Horizon 40%、AutomationBench 35%、LiveBench Browser 25%）、科学与硬推理 30%（HLE Diamond 40%、CritPt v2 Hard 35%、LiveBench Reasoning 25%）。`Bottleneck` 列给出该行最低的域分——加权总分允许长板补偿短板，但真实 agent 任务是串联的，短板才决定能不能把活干完。

<!--SNAPSHOT_GENERAL_START-->
> 2026-12-16 数据（89 精选模型 -> 34 行；日期为上游抓取实际时点，stale 构建不刷新）。
> 填补验证：FrontierCode 2.0 MAE=0.05 (>10%: 63.2%/38) ; LiveBench Coding MAE=5.17 (>10%: 22.2%/45) ; Terminal-Bench v4.0 MAE=0.08 (>10%: 69.7%/33) ; LiveBench Long-Horizon MAE=10.65 (>10%: 75.6%/45) ; AutomationBench MAE=0.11 (>10%: 54.8%/42) ; LiveBench Browser MAE=11.81 (>10%: 53.3%/45) ; HLE Diamond MAE=0.06 (>10%: 61.9%/42) ; CritPt v2 Hard MAE=0.05 (>10%: 47.4%/38) ; LiveBench Reasoning MAE=2.75 (>10%: 4.4%/45)
<!--SNAPSHOT_GENERAL_END-->

<!--TOP15_GENERAL_START-->
| # | Model | Creator | Vision | Score | Bottleneck | Imputed |
|---|---|---|---|---|---|---|
| 1 | gpt-6.3-astra | OpenAI | 👁️ | 81.3 | 78.1 | Terminal-Bench v4.0(reg) |
| 2 | claude-fable-5.2 | Anthropic | 👁️ | 81.2 | 74.1 | - |
| 3 | gemini-4-neon | Google | 👁️ | 79.4 | 75.6 | - |
| 4 | claude-opus-5.5 | Anthropic | 👁️ | 77.7 | 75.3 | - |
| 5 | gemini-4-carbon | Google | 👁️ | 77.3 | 73.9 | - |
| 6 | gpt-6.2-sol | OpenAI | 👁️ | 74.4 | 72.4 | - |
| 7 | claude-sonnet-5.5 | Anthropic | 👁️ | 71.4 | 70.2 | - |
| 8 | gpt-6.1-terra | OpenAI | 👁️ | 70.7 | 66.5 | - |
| 9 | gemini-4-hydrogen | Google | 👁️ | 70.3 | 65.6 | - |
| 10 | gemini-4-argon | Google | 👁️ | 66.4 | 60.0 | - |
| 11 | minimax-m4 | MiniMax | 👁️ | 60.8 | 59.1 | Terminal-Bench v4.0(reg) |
| 12 | kimi-k3.1-pro | Moonshot AI | 👁️ | 59.2 | 57.5 | - |
| 13 | qwen4-max | Alibaba | 👁️ | 58.5 | 53.1 | - |
| 14 | muse-wonder-1.0 | Meta | 👁️ | 58.4 | 56.7 | - |
| 15 | deepseek-v4.1-flash-1214 | DeepSeek | 👁️ | 56.9 | 55.0 | Terminal-Bench v4.0(reg) |
<!--TOP15_GENERAL_END-->

[完整排名 CSV](results/general_scored.csv)

## 文本榜 Top 15

适用于文学创作、长篇阅读、专业案头分析与日常问答，**只测内容生产能力链**，与通用榜零共享指标，不含代码生成与数理考试。权重：创意写作与文档表现 30%（EQ-Bench Creative Writing 65%、LiveBench Design 35%）、专业案头与深度研究 30%（AA-Briefcase 40%、LiveBench Research 35%、LiveBench Data Analysis 25%）、长上下文检索与推理 25%（MLCR 70%、LCR 30%）、事实与抗幻觉 15%（Omniscience Accuracy 55%、Omniscience Non-Halluc. 45%）。图表纵轴为文本榜综合分，横轴为百万 token 成本，用于按预算选型。

<!--TEXT_FRONTIER_START-->
![文本榜能力-成本前沿：给定每 1M token 预算时的最优写作模型](results/text_frontier.svg)
<!--TEXT_FRONTIER_END-->

<!--SNAPSHOT_TEXT_START-->
> 2026-12-16 数据（89 精选模型 -> 33 行；日期为上游抓取实际时点，stale 构建不刷新）。
> 填补验证：AA-Briefcase MAE=122.52 (>10%: 33.3%/42) ; LiveBench Research MAE=4.27 (>10%: 6.7%/45) ; LiveBench Data Analysis MAE=5.58 (>10%: 20.0%/45)
<!--SNAPSHOT_TEXT_END-->

<!--TOP15_TEXT_START-->
| # | Model | Creator | Vision | Score | Bottleneck | Imputed |
|---|---|---|---|---|---|---|
| 1 | claude-fable-5.2 | Anthropic | 👁️ | 83.5 | 66.7 | - |
| 2 | gpt-6.3-astra | OpenAI | 👁️ | 79.8 | 56.1 | - |
| 3 | kimi-k3.1-pro | Moonshot AI | 👁️ | 79.2 | 58.1 | - |
| 4 | claude-sonnet-5.5 | Anthropic | 👁️ | 78.0 | 57.0 | - |
| 5 | gemini-4-neon | Google | 👁️ | 77.7 | 63.3 | - |
| 6 | claude-opus-5.5 | Anthropic | 👁️ | 76.0 | 62.4 | - |
| 7 | gpt-6.2-sol | OpenAI | 👁️ | 76.0 | 57.7 | - |
| 8 | minimax-m4 | MiniMax | 👁️ | 72.1 | 51.3 | - |
| 9 | gpt-6.1-terra | OpenAI | 👁️ | 71.7 | 58.6 | - |
| 10 | claude-haiku-5.5 | Anthropic | 👁️ | 71.5 | 50.8 | - |
| 11 | ergo-1.0 | Amazon | - | 71.1 | 55.6 | - |
| 12 | gemini-4-carbon | Google | 👁️ | 70.5 | 38.9 | - |
| 13 | muse-wonder-1.0 | Meta | 👁️ | 70.3 | 55.3 | - |
| 14 | grok-4.7 | xAI | 👁️ | 69.5 | 51.0 | - |
| 15 | deepseek-v4.1-flash-1214 | DeepSeek | 👁️ | 69.3 | 39.8 | - |
<!--TOP15_TEXT_END-->

[完整排名 CSV](results/text_scored.csv)

## 性价比榜 Top 15

回答「买哪个套餐最划算」。行序跟通用榜一致——按性价比排会让便宜小模型霸榜，没有决策价值。各列含义：API $/1M 是官方按量混合价（含缓存命中假设）；套餐内 $/1M 是该厂商最优订阅折算后的等效价；倍率是每 1 元月费换到的 API 等价额度，70× 即 $1 月费约换 $70 额度；Value = 综合分 ÷ 套餐内 $/1M。套餐名就是官方购买链接，没有订阅制的厂商按 API 按量计费（1×）。

<!--SNAPSHOT_VALUE_START-->
> 2026-12-16 数据（89 精选模型 -> 34 行；日期为上游抓取实际时点，stale 构建不刷新）。
> 填补验证：FrontierCode 2.0 MAE=0.05 (>10%: 63.2%/38) ; LiveBench Coding MAE=5.17 (>10%: 22.2%/45) ; Terminal-Bench v4.0 MAE=0.08 (>10%: 69.7%/33) ; LiveBench Long-Horizon MAE=10.65 (>10%: 75.6%/45) ; AutomationBench MAE=0.11 (>10%: 54.8%/42) ; LiveBench Browser MAE=11.81 (>10%: 53.3%/45) ; HLE Diamond MAE=0.06 (>10%: 61.9%/42) ; CritPt v2 Hard MAE=0.05 (>10%: 47.4%/38) ; LiveBench Reasoning MAE=2.75 (>10%: 4.4%/45)
<!--SNAPSHOT_VALUE_END-->

<!--TOP15_VALUE_START-->
| # | Model | Creator | Vision | Score | API $/1M | 套餐 | 月费 | 倍率 | 套餐内 $/1M | 套餐内 ¥/1M | Value |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | gpt-6.3-astra | OpenAI | 👁️ | 81.3 | 6.986 | [ChatGPT Pro 200](https://chatgpt.com/pricing) | $200 | 70× | 0.1 | 0.669 | 813.31 |
| 2 | claude-fable-5.2 | Anthropic | 👁️ | 81.2 | 13.666 | API 按量 | - | 1× | 13.666 | 91.493 | 5.94 |
| 3 | gemini-4-neon | Google | 👁️ | 79.4 | 2.62 | [Google AI Ultra 20x](https://gemini.google/subscriptions/) | $199.99 | 17.2× | 0.152 | 1.018 | 522.16 |
| 4 | claude-opus-5.5 | Anthropic | 👁️ | 77.7 | 3.493 | [Claude Ultra](https://claude.com/pricing) | $200 | 33× | 0.106 | 0.71 | 732.61 |
| 5 | gemini-4-carbon | Google | 👁️ | 77.3 | 3.493 | [Google AI Ultra 20x](https://gemini.google/subscriptions/) | $199.99 | 17.2× | 0.203 | 1.359 | 380.8 |
| 6 | gpt-6.2-sol | OpenAI | 👁️ | 74.4 | 3.493 | [ChatGPT Pro 200](https://chatgpt.com/pricing) | $200 | 70× | 0.05 | 0.335 | 1487.36 |
| 7 | claude-sonnet-5.5 | Anthropic | 👁️ | 71.4 | 1.746 | [Claude Ultra](https://claude.com/pricing) | $200 | 33× | 0.053 | 0.355 | 1347.64 |
| 8 | gpt-6.1-terra | OpenAI | 👁️ | 70.7 | 0.873 | [ChatGPT Pro 200](https://chatgpt.com/pricing) | $200 | 70× | 0.012 | 0.08 | 5888.51 |
| 9 | gemini-4-hydrogen | Google | 👁️ | 70.3 | 1.31 | [Google AI Ultra 20x](https://gemini.google/subscriptions/) | $199.99 | 17.2× | 0.076 | 0.509 | 925.28 |
| 10 | gemini-4-argon | Google | 👁️ | 66.4 | 3.493 | [Google AI Ultra 20x](https://gemini.google/subscriptions/) | $199.99 | 17.2× | 0.203 | 1.359 | 326.98 |
| 11 | minimax-m4 | MiniMax | 👁️ | 60.8 | 0.571 | [MiniMax Max Token Plan](https://platform.minimaxi.com/subscribe/token-plan) | $16.5 | 66.3× | 0.009 | 0.06 | 6759.63 |
| 12 | kimi-k3.1-pro | Moonshot AI | 👁️ | 59.2 | 3.493 | [Kimi Allegro](https://www.kimi.com/membership/pricing) | $97.08 | 10.4× | 0.336 | 2.249 | 176.15 |
| 13 | qwen4-max | Alibaba | 👁️ | 58.5 | 0.86 | [Qwen Token Plan Lite](https://platform.qianwenai.com/pricing/token-plan) | $5.4 | 积分 | 0.86 | 5.758 | 68.03 |
| 14 | muse-wonder-1.0 | Meta | 👁️ | 58.4 | 3.493 | API 按量 | - | 1× | 3.493 | 23.385 | 16.73 |
| 15 | deepseek-v4.1-flash-1214 | DeepSeek | 👁️ | 56.9 | 0.21 | [火山方舟 Coding Plan Pro](https://www.volcengine.com) | $27.78 | 10× | 0.021 | 0.141 | 2711.03 |
<!--TOP15_VALUE_END-->

[完整排名 CSV](results/value_scored.csv)

Imputed 列：`-` 表示全部真实值，`指标(reg)` 是岭回归填补，`指标(reg,low)` 是低可信填补。`Bottleneck` 是最低域分，完整 CSV 另有 `Bottleneck Domain` 指出短板落在哪个域。性价比榜完整 CSV 里还有 `Blended $/1M`（无折扣混合价）和 `Plan Monthly / Multiplier / Discount / URL` 等套餐明细列。

## 套餐购买指南

按订阅维度直接对比「买哪家最值」。每个套餐取它覆盖的厂商里通用榜最强的模型，按「套餐内 Value = 最强模型分 ÷ 该套餐下等效价」从高到低排。这个排法同时反映两件事：套餐能用到多强的模型、折算后到底多便宜，不是单纯比谁额度大。

各列口径：

- 倍率 = 每 1 元月费换到的 API 等价额度；折扣 = 套餐内单价 ÷ 官方单价
- ≈Token/月：官方公布了 token 池的直接引用（MiniMax、GLM、混元、MiMo、StepFun）；没公布的按「API 等价价值 ÷ 最强模型官方混合价」估算，即额度全部用于该模型时的量，实际用便宜模型能换到更多

数据来源与时点：ChatGPT / Claude 倍率来自 SemiAnalysis 2026-06 实测——Claude 三档已按 2026-10 官方「50% 临时提额结束、改永久 +25% 基线」公告比例等比下调 implied_value（2026-11-12 重算，非新实测），ChatGPT 档位名已对齐官方现名 Pro 100 / Pro 200；MiMo、GLM、Kimi 于 2026-11-12 按官方页复核（MiMo 额度改用官方 Credits 口径）；Mistral Pro 与 StepFun Step Plan 四档为 2026-11-12 新增（前者官方直给 $25.5/月 API 额度，后者按官方 $1 ≈ 7M Credits 换算，均不取限时促销、以月付常规价为准）；Google AI 四档与 Meta Muse 两档同为 2026-11-12 新增，官方未公布 token 口径，按同价位实测下限锚定（见下文「纳入标准」一段）；Copilot 是 GitHub 官方额度；Grok 为 agentplans.fyi 2026-06 估算；国内各家与聚合/Coding Plan 类（火山方舟、Ollama Pro、Command Code、R4 Coder、OpenCode Go、Windsurf、Cursor 等）按 2026-11 官方常规长期标价（不计限时活动）核验。倍率一律按用满额度上限计算，轻度用户实际拿不到这么多。国内套餐月费按固定 ÷7.2 口径折成美元入库，展示的 ¥/月 再乘当期汇率，因此与官网页挂牌价存在约 5~8% 偏差（以官方页为准）。

积分制套餐没有倍率。千问 Token Plan、Poe 和 WorkBuddy 官方都没公布 Credits 换 token 的系数，社区两套口径相差 5 到 10 倍，给数字等于编数，所以只列官方积分额度；WorkBuddy 的 token 量按社区实测「1 积分 ≈ 4,100 token」折了个大概，仅供参考。

纳入标准是「订阅里能不能用上这个模型」，不要求套餐给 API 额度；但**额度必须有实测或官方硬口径才能折算，没有就如实标 API 按量**。

Google 这一档有社区实测：官方承认 Gemini app 额度「按 API 定价扣减」，社区用单日 45 次调用 4.83M token、对上 API 账单 $2.99、恰好消耗掉 Ultra 5x 的 5 小时额度 6%，反推出 $50/5h，周额度 = 5h × 4；据此 Pro 周 $15、Ultra 5x 周 $200、Ultra 20x 周 $800，折月得 $65 / $860 / $3,440。所以 Google 四档能算：$4.99 的 AI Plus 就能用 Gemini 4 Argon，$19.99 的 AI Pro 起能用 Gemini 4 Carbon。

Meta 反而算不了：官方公布了 Power 500M / Maximum 3B「Muse tokens/周」，但明确不解释 Muse tokens 与 API token 的换算（agent 一步任务算多少 token 官方不给），任何折算都是编数。所以 muse-wonder 仍按 API 原价计。

现在剩 7 个模型按 API 原价计费：muse-wonder、muse-spark-open、Gemma 4 31B 属没有可折算口径或为开源权重；Nemotron（NVIDIA）与 Inkling（Thinking Machines）没有面向消费者的订阅；Claude Fable 与 Haiku 被有意排除——前者不在任何 Claude 订阅内，后者是 API 专用轻量档，套几十倍杠杆会算出虚高 Value。DeepSeek 没有自有订阅制，由火山方舟 Coding Plan 等第三方聚合池提供折扣（详见 FAQ）。

<!--PLANS_GUIDE_START-->
| # | 套餐 | 月费 | ¥/月 | 倍率 | 折扣 | ≈Token/月 | 最强模型（通用榜） | 模型分 | 套餐内 $/1M | Value |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | [MiniMax Max Token Plan](https://platform.minimaxi.com/subscribe/token-plan) | $16.5 | ¥110 | 66.3× | 1.5% | 18亿+ | minimax-m4 (#11) | 60.8 | 0.009 | 7051.6 |
| 2 | [MiniMax Ultra Token Plan](https://platform.minimaxi.com/subscribe/token-plan) | $65.1 | ¥436 | 66.3× | 1.5% | 71亿+ | minimax-m4 (#11) | 60.8 | 0.009 | 7051.6 |
| 3 | [MiniMax Plus Token Plan](https://platform.minimaxi.com/subscribe/token-plan) | $6.8 | ¥46 | 53.7× | 1.9% | 6亿+ | minimax-m4 (#11) | 60.8 | 0.011 | 5724.7 |
| 4 | [Step Plan Max](https://platform.stepfun.com/step-plan) | $97.08 | ¥650 | 58.9× | 1.7% | 40000M Credits/月 | step-5-preview (#22) | 48.4 | 0.01 | 5021.3 |
| 5 | [Step Plan Pro](https://platform.stepfun.com/step-plan) | $27.6 | ¥185 | 41.4× | 2.4% | 8000M Credits/月 | step-5-preview (#22) | 48.4 | 0.014 | 3527.3 |
| 6 | [GLM Coding Plan Max](https://bigmodel.cn/glm-coding) | $149.7 | ¥1002 | 34.4× | 2.9% | ≈29.3~58.6亿/月 | glm-5.4 (#16) | 56.0 | 0.028 | 1974.5 |
| 7 | [GLM Coding Plan Pro](https://bigmodel.cn/glm-coding) | $74.7 | ¥500 | 29.6× | 3.4% | ≈12.6~25.1亿/月 | glm-5.4 (#16) | 56.0 | 0.033 | 1684.1 |
| 8 | [Step Plan Plus](https://platform.stepfun.com/step-plan) | $13.75 | ¥92 | 16.6× | 6.0% | 1600M Credits/月 | step-5-preview (#22) | 48.4 | 0.034 | 1418.0 |
| 9 | [GLM Coding Plan Lite](https://bigmodel.cn/glm-coding) | $16.4 | ¥110 | 22.4× | 4.5% | ≈2.1~4.2亿/月 | glm-5.4 (#16) | 56.0 | 0.044 | 1272.4 |
| 10 | [ChatGPT Pro 200](https://chatgpt.com/pricing) | $200 | ¥1339 | 70× | 1.4% | ≈20亿 | gpt-6.3-astra (#1) | 81.3 | 0.1 | 813.8 |
| 11 | [Ollama Pro](https://ollama.com) | $20 | ¥134 | 3× | 33.3% | $60/月 API 用量 | deepseek-v4.1-flash-1214 (#15) | 56.9 | 0.07 | 812.9 |
| 12 | [Command Code GOAT](https://commandcode.ai) | $10 | ¥67 | 7× | 14.3% | $70/月 API 用量 | minimax-m4 (#11) | 60.8 | 0.082 | 745.1 |
| 13 | [Claude Ultra](https://claude.com/pricing) | $200 | ¥1339 | 33× | 3.0% | ≈19亿 | claude-opus-5.5 (#4) | 77.7 | 0.106 | 734.1 |
| 14 | [Step Plan Mini](https://platform.stepfun.com/step-plan) | $6.8 | ¥46 | 8.4× | 11.9% | 400M Credits/月 | step-5-preview (#22) | 48.4 | 0.067 | 717.3 |
| 15 | [Google AI Ultra 20x](https://gemini.google/subscriptions/) | $199.99 | ¥1339 | 17.2× | 5.8% | ≈13亿 | gemini-4-neon (#3) | 79.4 | 0.152 | 521.6 |
| 16 | [ChatGPT Pro 100](https://chatgpt.com/pricing) | $100 | ¥669 | 35× | 2.9% | ≈5亿 | gpt-6.3-astra (#1) | 81.3 | 0.2 | 406.9 |
| 17 | [ChatGPT Plus](https://chatgpt.com/pricing) | $20 | ¥134 | 35× | 2.9% | ≈1亿 | gpt-6.3-astra (#1) | 81.3 | 0.2 | 406.9 |
| 18 | [Claude Max](https://claude.com/pricing) | $100 | ¥669 | 16.6× | 6.0% | ≈5亿 | claude-opus-5.5 (#4) | 77.7 | 0.21 | 369.5 |
| 19 | [Claude Pro](https://claude.com/pricing) | $20 | ¥134 | 16.5× | 6.1% | ≈0.9亿 | claude-opus-5.5 (#4) | 77.7 | 0.212 | 367.1 |
| 20 | [MiMo Token Plan Max](https://mimo.mi.com/docs/zh-CN/price/token-plan) | $100 | ¥669 | 1.3× | 79.0% | 820亿 Credits/月 | mimo-v2.6-pro (#24) | 46.7 | 0.134 | 347.7 |
| 21 | [MiMo Token Plan Pro](https://mimo.mi.com/docs/zh-CN/price/token-plan) | $50 | ¥335 | 1.2× | 82.6% | 380亿 Credits/月 | mimo-v2.6-pro (#24) | 46.7 | 0.14 | 332.4 |
| 22 | [MiMo Token Plan Standard](https://mimo.mi.com/docs/zh-CN/price/token-plan) | $16 | ¥107 | 1.1× | 91.4% | 110亿 Credits/月 | mimo-v2.6-pro (#24) | 46.7 | 0.155 | 300.5 |
| 23 | [MiMo Token Plan Lite](https://mimo.mi.com/docs/zh-CN/price/token-plan) | $6 | ¥40 | 1.1× | 94.0% | 41亿 Credits/月 | mimo-v2.6-pro (#24) | 46.7 | 0.16 | 292.2 |
| 24 | [Google AI Ultra 5x](https://gemini.google/subscriptions/) | $99.99 | ¥669 | 8.6× | 11.6% | ≈3亿 | gemini-4-neon (#3) | 79.4 | 0.305 | 260.6 |
| 25 | [SuperGrok Heavy](https://x.ai/pricing) | $300 | ¥2008 | 5.3× | 18.8% | ≈11亿 | grok-4.7 (#21) | 49.0 | 0.272 | 180.0 |
| 26 | [SuperGrok](https://x.ai/pricing) | $30 | ¥201 | 5.3× | 18.8% | ≈1亿 | grok-4.7 (#21) | 49.0 | 0.272 | 180.0 |
| 27 | [Kimi Allegro](https://www.kimi.com/membership/pricing) | $97.08 | ¥650 | 10.4× | 9.6% | 周240M uncached in/out | kimi-k3.1-pro (#12) | 59.2 | 0.336 | 176.0 |
| 28 | [火山方舟 Coding Plan Pro](https://www.volcengine.com) | $27.78 | ¥186 | 10× | 10.0% | 每月最高 90,000 次请求 | kimi-k3.1-pro (#12) | 59.2 | 0.349 | 169.7 |
| 29 | [火山方舟 Coding Plan Lite](https://www.volcengine.com) | $5.56 | ¥37 | 10× | 10.0% | 每月最高 18,000 次请求 | kimi-k3.1-pro (#12) | 59.2 | 0.349 | 169.5 |
| 30 | [OpenCode Go](https://opencode.ai/go) | $10 | ¥67 | 1.5× | 66.8% | $60/月（$60 档模型） | minimax-m4 (#11) | 60.8 | 0.381 | 159.4 |
| 31 | [Mistral Pro](https://mistral.ai/pricing) | $14.99 | ¥100 | 1.7× | 58.8% | ≈0.6亿 | mistral-large-4 (#28) | 39.4 | 0.252 | 156.6 |
| 32 | [Google AI Plus](https://gemini.google/subscriptions/) | $4.99 | ¥33 | 6.5× | 15.3% | ≈9M | gemini-4-argon (#10) | 66.4 | 0.536 | 123.8 |
| 33 | [R4 Coder Code Lite](https://r4.codes) | $10 | ¥67 | 6× | 16.7% | $60/月 API 用量 | kimi-k3.1-pro (#12) | 59.2 | 0.582 | 101.7 |
| 34 | [Google AI Pro](https://gemini.google/subscriptions/) | $19.99 | ¥134 | 3.3× | 30.8% | ≈0.2亿 | gemini-4-neon (#3) | 79.4 | 0.806 | 98.6 |
| 35 | [Kimi Moderato](https://www.kimi.com/membership/pricing) | $13.75 | ¥92 | 4.9× | 20.5% | 周16M uncached in/out | kimi-k3.1-pro (#12) | 59.2 | 0.715 | 82.8 |
| 36 | [Kimi 会员 Allegretto](https://www.kimi.com/membership/pricing) | $27.6 | ¥185 | 4.5× | 22.0% | ≈0.4亿 | kimi-k3.1-pro (#12) | 59.2 | 0.768 | 77.0 |
| 37 | [Kimi Andante](https://www.kimi.com/membership/pricing) | $6.8 | ¥46 | 2.5× | 40.5% | 周4M uncached in/out | kimi-k3.1-pro (#12) | 59.2 | 1.415 | 41.8 |
| 38 | [Factory Droid Pro](https://factory.ai) | $20 | ¥134 | 2.4× | 41.7% | 2000万标准token | gpt-6.3-astra (#1) | 81.3 | 2.913 | 27.9 |
| 39 | [GitHub Copilot Max](https://github.com/features/copilot/plans) | $100 | ¥669 | 2× | 50.0% | ≈0.3亿 | gpt-6.3-astra (#1) | 81.3 | 3.493 | 23.3 |
| 40 | [Trae Pro](https://www.trae.ai) | $10 | ¥67 | 2× | 50.0% | $20 基础用量 | gpt-6.3-astra (#1) | 81.3 | 3.493 | 23.3 |
| 41 | [Cursor Ultra](https://cursor.com/pricing) | $200 | ¥1339 | 2× | 50.0% | $400 API 用量 | gpt-6.3-astra (#1) | 81.3 | 3.493 | 23.3 |
| 42 | [GitHub Copilot Pro+](https://github.com/features/copilot/plans) | $39 | ¥261 | 1.8× | 55.7% | ≈0.1亿 | gpt-6.3-astra (#1) | 81.3 | 3.891 | 20.9 |
| 43 | [Windsurf Pro](https://codeium.com/windsurf) | $15 | ¥100 | 1.7× | 60.0% | 500 prompt credits/月 | gpt-6.3-astra (#1) | 81.3 | 4.192 | 19.4 |
| 44 | [GitHub Copilot Pro](https://github.com/features/copilot/plans) | $10 | ¥67 | 1.5× | 66.7% | ≈2M | gpt-6.3-astra (#1) | 81.3 | 4.66 | 17.4 |
| 45 | [Cursor Pro+](https://cursor.com/pricing) | $60 | ¥402 | 1.2× | 85.7% | $70 API 用量 | gpt-6.3-astra (#1) | 81.3 | 5.988 | 13.6 |
| | *—— 以下为积分/任务制套餐（官方未公布 Credits→token 换算，不参与倍率排序）——* | | | | | | | | | |
| 46 | [Qwen Token Plan Lite](https://platform.qianwenai.com/pricing/token-plan) | $5.4 | ¥36 | - | - | 2,500 Credits/7天 | qwen4-max (#13) | 58.5 | 0.86 | 68.0 |
| 47 | [WorkBuddy 标准版](https://www.workbuddy.cn/docs/workbuddy/Pricing) | $13.8 | ¥92 | - | - | ≈1600万/月 | minimax-m4 (#11) | 60.8 | 0.571 | 106.5 |
| 48 | [Qwen Token Plan Standard](https://platform.qianwenai.com/pricing/token-plan) | $19.3 | ¥129 | - | - | 10,000 Credits/7天 | qwen4-max (#13) | 58.5 | 0.86 | 68.0 |
| 49 | [Poe Premium](https://poe.com) | $19.99 | ¥134 | - | - | 660,000 计算积分/月 | gpt-6.3-astra (#1) | 81.3 | 6.986 | 11.6 |
| 50 | [Cursor Pro](https://cursor.com/pricing) | $20 | ¥134 | - | - | $20 API 用量 | gpt-6.3-astra (#1) | 81.3 | 6.986 | 11.6 |
| 51 | [WorkBuddy 高级版](https://www.workbuddy.cn/docs/workbuddy/Pricing) | $27.6 | ¥185 | - | - | ≈3700万/月 | minimax-m4 (#11) | 60.8 | 0.571 | 106.5 |
| 52 | [Qwen Token Plan Pro](https://platform.qianwenai.com/pricing/token-plan) | $69.3 | ¥464 | - | - | 40,000 Credits/7天 | qwen4-max (#13) | 58.5 | 0.86 | 68.0 |
| 53 | [WorkBuddy 旗舰版](https://www.workbuddy.cn/docs/workbuddy/Pricing) | $138.8 | ¥929 | - | - | ≈2亿/月 | minimax-m4 (#11) | 60.8 | 0.571 | 106.5 |
<!--PLANS_GUIDE_END-->

---

## 数据源

| 源 | 测什么 | 维护方 | 抗污染 |
|---|---|---|---|
| [LiveBench](https://livebench.ai) | 编码 / 长程工程 / 浏览器 Agent / 推理 / 数据分析 / 研究 / 设计 | Abacus.AI + 学界 | ✅ 半年刷新 |
| [LiveBench 2.0 Long-Horizon](https://livebench.ai) | 长程复杂工程 agent（替代已停更的 DeepSWE） | LiveBench 官方 | ✅ 实测无污染 |
| [EQ-Bench](https://eqbench.com) | 创意写作 | 独立（LLM-judge） | ⚠️ 主观维度 |
| [Artificial Analysis](https://artificialanalysis.ai) | 前沿代码难题 (FrontierCode 2.0) / 真实终端操作 (Terminal-Bench v4.0) / 企业业务自动化 (AutomationBench) / 博士级科学 (HLE Diamond) / 科研批判 (CritPt v2 Hard) / 专业案头 (Briefcase) / 长上下文与事实抗伪 (LCR / MLCR / Omniscience) | 独立评测机构 | ✅ 第三方统一跑分 |
| [Frankfurter](https://frankfurter.dev) | USD→CNY 汇率（ECB 官方） | 开源 | — |

## 权重与打分

固定锚点打分：每项指标按理论范围换算到 0-100 分，再按权重加权。两榜各自独立从 Artificial Analysis + LiveBench 的原始基准构建，不共享评分指标，不引用任何单一上游榜单的综合结论。

- 通用榜（偏编程，3 域）：代码与终端 Agent 45%、长程自主与自动化 25%、科学与硬推理 30%
- 文本榜（内容生产，4 域）：创意写作与文档表现 30%、专业案头与深度研究 30%、长上下文检索与推理 25%、事实与抗幻觉 15%
- 性价比榜：与通用榜同权重同名次，展示官方 API 价与最优订阅折算价（含倍率和购买链接），Value = 综合分 ÷ 套餐内 $/1M；配套的套餐购买指南按套餐内性价比排序

[完整方法论](METHODOLOGY.md)

## FAQ

**我是小白或普通用户，写文章、查资料该怎么选？**

直接看文本榜 Top 15 与文本前沿图。追求极限质量看榜首几家旗舰（如 Claude、Gemini、GPT 旗舰及 Kimi 旗舰）；预算敏感或日常写材料，看前沿图左侧拐点上的高性价比模型与对应订阅套餐。

**写代码、干复杂任务选 Claude、GPT 还是 Gemini？**

看通用榜 Top 15 的 `Score` 与 `Bottleneck` 两列，再对照性价比榜的实际套餐折算价：极致单点能力可按 API 按量调用无订阅旗舰（如 Claude Fable 系列）；日常高频工程开发则优先选订阅覆盖的旗舰档（ChatGPT Pro 200、Claude Ultra、Google AI Ultra 20x），直接看性价比榜「套餐内 $/1M」即可对比真实到手成本。

**国产模型（DeepSeek、Kimi、GLM、Qwen、MiniMax）现在什么水平？**

当前国产主力（如 Kimi、Qwen、DeepSeek、MiniMax、GLM）在文本与日常任务中竞争力强，通用榜名次随每半月榜单自动更新；最大优势在于极低的 API 单价与官方/聚合 Coding Plan 套餐折扣，具体等效单价以性价比榜与套餐购买指南实时渲染结果为准。

**套餐“倍率”是什么意思？我怎么拿到这个折扣？**

倍率是“每花 1 元月费能换到的官方 API 等价额度”。例如 ChatGPT Pro 200 倍率 70×，等于用满额度相当于 1.4 折；GLM Coding Plan Max 倍率 34.4× 相当于 2.9 折。注意这是按用满额度上限测算，轻度偶尔使用的用户实际折扣会更低。

**为什么很多免费小模型或旧模型不在榜单里？**

几百个开源小模型或旧代模型在日常复杂任务中已被淘汰或表现断层。榜单坚持精选各家主力旗舰，帮助用户直奔有效选项，不做长尾无意义堆量。

**DeepSeek 怎么用最划算？**

DeepSeek 官方只提供 API 按量计费，没有自有订阅会员制。如果习惯用第三方 IDE 或聚合客户端，可通过聚合类 Coding Plan（如火山方舟等）获取多模型阶梯折扣；直接调用官方 API 则享有本身极低的官方混合价。

## 复现

```bash
pip install -r requirements.txt
python scripts/build.py            # 完整构建（抓取 + 合并 + 评分 + README）
python scripts/build.py --offline  # 离线复算缓存
python -m pytest -q                # 测试
```

GitHub Actions 每月 1 号自动更新。

## License

评分脚本与整理结果：MIT。原始数据版权归各基准维护方。
