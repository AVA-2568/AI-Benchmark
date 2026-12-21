# ADR-0014：2026-12-21 套餐数据例行维护——Claude Fable 纳管、GLM-5.4 基准切换、OpenCode Go 重建与 The X Subscription 合并

- **状态**：已采纳（2026-12-21）
- **影响**：`config.json`（plans）、`tests/test_plans_consistency.py`、`tests/fixtures/expected_sample_general.csv`、`README.md`、`METHODOLOGY.md`、`results/*`

## 背景

上次套餐核验停在 2026-11-02 / 11-12，至 2026-12-21 已 39~49 天，`verify_plans --offline` 对全部 57 套餐报时效 WARN。逐家复核官方定价页 / 文档 / 模型清单 API 后，出现以下结构性变化（非单纯改价）：

1. **Anthropic**：官方页 Max（$100，5× Pro 周额度，含 $100/月 API credits）与 Ultra（$200，**10× Pro 周额度**，无 5 小时限额，含 $200/月 API credits）均**包含 Fable**（最多占周额度 50%）；Pro（$20，年付折合 $17）的 Fable 需额外 usage credits。config 原 exclude `claude-fable*` 且 Ultra `implied_value` 仍为更名前 20× 口径的 $6,600。
2. **OpenAI**：ChatGPT 定价页确认 Pro 三档（Pro 100/200/500，AED 含税价折算对应 $100/$200/$500）并新增 Go 档（≈$8）；Pro 500 / Go 无实测或可换算额度，维持不纳入。
3. **GitHub Copilot**：价格与 credits 不变（$10/$15、$39/$70、$100/$200），但官方模型清单已更新：新增 Opus 5.5/4.8、Fable 5/5.1/5.2、Gemini 4 Carbon/Hydrogen/Neon/Helium、Gemini 3.8 Flash、Grok 4.5/4.6/4.7、Kimi K3.1 Pro；GPT-5.4/5.5、Gemini 3.1 Pro 不在清单内；Gemini 4 Argon 仅在套餐页出现、docs 支持表未列。
4. **OpenCode Go**：官方模型清单 API（`/inference/go/v1/models`）大改：40 个条目，月限额分 $200/$100/$60/$30/$20/$15 六档（另有 $10 决策/嵌入模型与免费项）；新增闭源模型 claude-haiku-5.5、gemini-4-argon、grok-4.7、gpt-5.6-luna、gpt-6-luna，以及 glm-5.4、minimax-m4、qwen4-max、kimi-k3.1-pro、muse-ember-1.1、step-5 等；原白名单多为已下线模型（kimi-k2.6、muse-spark-1.x、hy3、deepseek-v4-flash-vision 等），且基准档已是 $60（$200 档 glm-5.3 为 0.3×）。另新增 Go Plus $40/月，无绝对额度。
5. **Kimi**：新会员体系 Go/Plus/Pro/Max/Ultra 已上线（月付 ¥49/99/199/699/1399，年付折合 ¥39/79/159/559/1119），旧 Andante/Moderato/Allegretto/Allegro 转 legacy（仅老用户续费/升级，不再新购）；新体系为共享积分池 + 相对 Agent 额度 1/2/4/14/28×，Go 不含 Kimi Code，官方未公布 Credits→token 绝对换算。
6. **GLM Coding Plan**：价格（¥118/¥538/¥1078 挂牌，连续包月 8 折）与周积分（10k/60k/140k）不变；上线 GLM-5.4 并下调积分系数至 4.6/1.1/16（GLM-5.3 为 6.9/1.7/24，5.3-Flash 为 2.3/0.56/8），官方「可用额度参考」新增 GLM-5.4 行（Lite 0.72~1.46 亿 tokens/周、Pro 4.4~8.7、Max 10.14~20.28）。
7. **xAI / Cursor**：`x.ai/pricing` 重定向 `grok.com/pricing`；原 SuperGrok（$30）/ SuperGrok Heavy（$300）与 Cursor Pro/Pro+/Ultra 成为 legacy，新订阅统一为 **The X Subscription**（Plus $8 / Premium $30 / Super $100 / Ultra $200；周用量池 1×/4×/15×/50×，覆盖 Grok 4.7/4.6/4.5 + Composer 2.5；第三方模型不在池内，Premium 起按 API 牌价用预付额度、无折扣）。
8. **千问 Token Plan**：改为 Lite/Essential/Standard/Pro 四档，Credits 20,000/45,000/80,000/200,000 每月；日常价 ¥39/¥79/¥139/¥312（原价 ¥60/¥120/¥180/¥380，新客活动价另计）。
9. **腾讯 Hy Token Plan**：2026-08-31 起积分制（20 积分 = 1 元面值）；四档 ¥28/¥78/¥238/¥468 = 560/1,560/4,760/9,360 积分/月；模型改为 Hy4 / Hy4 flash（Hy3 2026-12-30 下线）；积分按 Hy4 刊例价（120/360/6 积分每 M）抵扣，常规即面值 1:1。
10. **Google AI**：订阅页列明 Plus 含 Gemini 4 Hydrogen（+ 有限 Omni Flash），Pro 含 Gemini 4 Neon / Carbon（AI Mode、Antigravity），Ultra 更高额度；原 Plus 白名单 gemini-4-argon / gemini-3.*-flash 过期。
11. 一致无变化（已刷新 source 日期）：MiMo（4 档价格/41/110/380/820 亿 Credits 一致，模型为 mimo-v2.6-pro/flash）、WorkBuddy（月付 ¥99/199/999 与实得 4k/9k/50k 积分一致）、Mistral（个人档 $14.99 一致）、火山方舟（模型清单扩展至 GLM-5.4/Kimi K3.1 Pro/DeepSeek V4.1 Flash 等，现有 model_match 覆盖）。

## 决策

1. **Claude**：Max/Ultra 移出 exclude `claude-fable*`，新增 `model_cost_scale = {"claude-fable*": 2.0}`（Fable ≤ 周额度 50% → 有效折扣 ×2）；Pro 保留排除。Ultra `implied_value` 由 $6,600 纠正为 $3,300（Pro $330 × 官方 10×，等比推算非新实测），discount 0.0606。$100/$200 API credits 与 ChatGPT Pro 的 credits 同口径不计入倍率。
2. **ChatGPT**：3 条 source 追加 2026-12-21 复核（Go / Pro 500 无依据不纳入）。
3. **GitHub Copilot**：3 档 model_match 统一为新官方清单（精确列表），移除 GPT-5.4/5.5、Gemini 3.1 Pro；Gemini 4 Argon 不入（docs 未列）。
4. **OpenCode Go**：白名单重建为 20 个 registry ∩ Go 当前模型；`model_cost_scale` 全量显式映射（60 ÷ 月限额：0.3/0.6/1.0/2.0/3.0/4.0）；Go Plus 不纳入。
5. **Kimi**：删除 legacy 4 档，新增 Go/Plus/Pro/Max/Ultra 5 条 `discount=1.0` 展示记录（共享积分池，不折算）。
6. **GLM Coding Plan**：以 GLM-5.4 为基准重算 `implied_value`（618.8 / 3,687 / 8,595，tokens 列 3.1~6.3 / 19.1~37.7 / 43.9~87.9 亿月），`model_cost_scale = {"glm-5.3": 1.5, "glm-5.3-flash": 4.4}`（旧基准 5.3 时为 3.0）。
7. **xAI / Cursor**：删除 SuperGrok、SuperGrok Heavy、Cursor Pro/Pro+/Ultra 5 条；新增 X Subscription Plus/Premium/Super/Ultra 4 条（discount=1.0，model_match 仅 grok-4.5/4.6/4.7）。
8. **千问 Token Plan**：替换为 4 条展示记录（Lite $5.4 / Essential $11.0 / Standard $19.3 / Pro $43.33，credits 20k/45k/80k/200k）。
9. **腾讯 Hy Token Plan**：4 条改 `discount=1.0` 展示（移除基于已下线 Hy3 的 implied_value），tokens 改为 560/1,560/4,760/9,360 积分/月，model_match `hy*` 保持。
10. **Google AI**：Plus `model_match = ["gemini-4-hydrogen"]`；Pro/Ultra 4 条 source 追加复核记录。
11. **测试/文档同步**：`tests/test_plans_consistency.py` 断言更新（新白名单、scale、uncovered 口径），e2e golden 重生成；README 数据来源/积分制/Google/API 按量清单/FAQ 段落与 METHODOLOGY 三类套餐、model_cost_scale、白名单/排除/未收录清单同步更新。

## 后果

- 套餐数 57 → **58**：可折算 37 条 + 展示/积分制 21 条（Kimi 5、Qwen 4、X Subscription 4、WorkBuddy 3、腾讯 Hy 4、Poe 1）。
- 性价比榜：`claude-fable-5.2` 由 API 按量（6.833）转为 Claude Max（$100，scale 2.0，effective 0.823，Value 12.1 → 100.5）；`claude-opus-5.5`/`claude-sonnet-5.5` 由 Claude Ultra 改由 Claude Max 提供（更便宜）；`claude-haiku-5.5`、`gemini-4-argon`、`qwen4-max`、`muse-ember-1.1` 因 OpenCode Go 新清单获得覆盖；`kimi-k3.1-pro` 由火山方舟 Pro（0.349）覆盖（Kimi 新体系不再折算）；`grok-4.7` 由 GitHub Copilot Max（0.5）覆盖（X Subscription 无折扣）。GLM-5.4 token 额度上修 1.5×、GLM 三档 effective 折扣由 2.9~4.5% → 1.7~2.6%。
- 通用榜 / 文本榜不受影响（仅 value/README 套餐区块与前沿图随成本列变化）。
- `verify_plans --offline`：58 套餐 → pass 44 / warn 14 / fail 0；残留 WARN 为未完成复核的 14 条（见下）。
- 已知未完成（留待下轮）：MiniMax（官网订阅页跳转 M Plan 宣传页，需确认 Token Plan 是否仍售）、StepFun（定价表 JS 渲染）、Trae、Factory Droid、Windsurf（已更名 Devin Desktop，Pro $20/月，需重核额度与模型）、Command Code、R4 Coder、Ollama Pro、Poe（均未取得 2026-12 官方数字，沿用 11 月记录并保留时效 WARN）。火山方舟价格页动态加载，仅确认模型清单。
