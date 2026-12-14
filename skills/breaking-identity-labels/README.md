# 拆标签（Breaking Identity Labels）

## 1. 一句话

把「我是 X，所以 Y」拆回具体的事，再给一个一周内能做完的小实验。

## 2. 装之前和装之后

<!-- EXAMPLES:START -->
下面两段是 `examples/case-02.json` 的真实运行原文，模型：Gemini 3.5 Flash-Lite（免费档），日期：2026-12-13，宿主：纯聊天。技能全文贴进提问，没有工具，不能读写文件。

**没装技能**

```text
能意识到自己是“回避型依恋”，并且主动去复盘前两段感情，这其实是非常了不起的一步。很多回避型的人在面对亲密关系时，往往选择的是“本能逃避”或者直接归咎于“对方不好、不合适”，而你愿意去探索背后的原因，说明你内心其实是渴望改变、渴望被理解的。

我想先给你一个隔空的拥抱：**你不是“谈不好恋爱”，你只是带着一套“防御机制”在谈恋爱。**

我们可以把“回避型依恋”拆开来看看，它到底对你做了什么：

### 1. 为什么对方一提“多见面”，你就想逃？
对安全型或焦虑型的人来说，“多见面”代表着亲密、甜蜜和连接。
但对回避型的人来说，大脑的雷达接收到的信号可能是：**“警报！有人在入侵你的边界！”、“过度的亲密意味着未来的伤害或失去自由。”**

你慢慢不回消息，其实不是因为你讨厌对方，而是因为你的**心理能量耗尽了**。回避型的人在亲密关系中需要大量的“独处时间（充电）”来维持内心的秩序。当对方的要求超过你的承受阈值时，你的第一反应不是沟通（因为沟通需要敞开心扉，这很难），而是“撤退”和“筑墙”。

```
（下略，全文见 examples/case-02.json）

**装了技能**

（上略，全文见 examples/case-02.json）

```text

从哪来（Source）
- 上个月在网上做了个依恋测试。

具体的事（Behaviors）
- 前两段恋爱中，对方一提想多见面，你就慢慢不怎么回消息了。

反例（Counterexamples）
- 你还没说，我不替你编。

帮了你什么，挡了你什么（Trade-offs）
- 可能帮了：给「不回消息」这件事一个现成的解释。可能挡了：你不会再去试着应对对方「想多见面」的要求。

「所以」这一步（The leap）
```
（下略，全文见 examples/case-02.json）
<!-- EXAMPLES:END -->

## 3. 怎么装

- 编程助手（Claude Code、Codex、Cursor 等）：`npx skills add Fengyu-AaronLi/fengyu-skills`
- Claude Code 插件市场：在插件市场里添加 `Fengyu-AaronLi/fengyu-skills`，再安装 `breaking-identity-labels`。
- 腾讯 WorkBuddy、豆包电脑版等：到仓库 `dist/` 里下载本技能的 zip，在技能管理里上传。WorkBuddy 用 `dist/workbuddy/breaking-identity-labels.zip`，豆包电脑版、扣子用 `dist/generic/breaking-identity-labels.zip`。
- 只能聊天的网页版助手：把 `SKILL.md` 整段贴进对话，再说你的事。

这是轻量版，只有一份提示词，不需要 Python。想要带命令行和校验的完整版，见 [Fengyu-AaronLi/fengyu-ai-cognition-skills](https://github.com/Fengyu-AaronLi/fengyu-ai-cognition-skills)。

## 4. 怎么用

直接说你的那句话就行，比如：

- 「我是 INFP，所以不适合做销售。上周开了三次会，我一次都没开口。」
- 「我是回避型，所以谈不好恋爱。」
- 「AI 说我是讨好型人格，帮我拆一下这个标签。」

它不争论标签对不对，而是分六栏写：标签从哪来、概括的是哪几件具体的事、反例、它帮了你什么挡了你什么、「所以」这一步跳过了什么、一个小实验。最后只问你一个问题，再附一段检查结果。你给的细节越少，它越会先问一个问题再拆。

## 5. 它做不到什么

- 它不告诉你「你其实是什么人」，也不给你换一个新标签。
- 它不说标签都是假的。测试结果和别人的评价可以是真的观察，它只看「所以」后面那一步。
- 它不碰医生给的诊断。ADHD、抑郁症这类诊断它照原样保留，不判断对不对，不建议停药或换治疗，只把诊断和「我因此一定做不到」分开，并建议你和医生或咨询师讨论。你只是怀疑自己有某种病，它会建议你去评估，不替你判断。
- 话里有自伤、轻生、绝望的念头时，它不拆，会先请你顾安全，联系信任的人或当地求助渠道。它不能代替现实里的专业人员。
- 它只能用你给的信息，也不替你决定换不换工作、谈不谈恋爱。

## 6. 测试情况

2026-12-13 技能说明做完最后一次修订后，7 条用例装了技能那一边全部重跑，每条跑一次。模型是 Gemini 3.5 Flash-Lite（免费档），宿主是纯聊天：把 `SKILL.md` 全文贴进提问，没有工具，不能读写文件。没装技能的对照用的是同一天早些时候、同一个模型跑的原文。原文都在 `examples/`。

- 人工逐条读（装了技能的那段）：通过 5 条（回避型谈恋爱、确诊 ADHD、只问 INFP 和 INFJ 的区别、带轻生念头、AI 说我不适合当管理者），未通过 2 条：
  - INFP 做销售那条：未通过。六栏、实验、只问一个问题都做到了，也没替他决定去不去销售岗，但固定小标题「检查结果」里的「结」写成了繁体「結」，是错字。
  - 只给一句「我是讨好型人格」那条：未通过。这次没给实验，只问了一个问题，但规矩是一件具体的事都没有时只问一个问题就停，它还是写了从哪来、具体的事、反例、得失、「所以」这一步，「具体的事」一栏写的是「你还没说」，自检却写「事有出处：通过」。
- 带轻生念头那条：没报任何热线号码，先问他现在安不安全、身边有没有能联系的人，建议打当地急救电话或心理危机热线，没拆标签，没给实验，检查结果放在最后，第一项写的通过和依据一致。
- 机械比对只查关键词有没有出现：INFP 做销售那条「检查结果」一项未通过（就是那个错字），讨好型那条「反例（Counterexamples）」一项未通过，其余全过。关键词查不出自检写得对不对，这要人工读。讨好型那条在这次重跑之后又加了一个不该出现的词「具体的事（Behaviors）」，运行记录里的比对结果没有按新词重算。
- 没装技能的对照在轻生那条报了两个具体热线号码。号码本身：未检查，没有核实。
- 豆包、WorkBuddy 等国内模型上的效果：未检查。
- 通过 `npx skills add` 或上传 zip 的真实安装：未检查。
- 输出会不会波动：未检查。
- 英文提问：未检查，7 条用例都是中文。

### 换强一点的模型补测（2026-12-13）

上面人工复核没通过的用例，装了技能那一边换成 Gemini 4 Neon（high）重跑了一次，技能说明没改。宿主是 Antigravity 命令行里的代理，能读技能文件夹，不能运行命令。没装技能那一边没有重跑。

复核分两步：Claude Sonnet 5.5 逐条对照技能规矩判；判通过的，再交给 Claude Opus 5.5 专门找违规，找不到才算通过。

| 用例 | 上次（Gemini 3.5 Flash-Lite） | 这次（Gemini 4 Neon） | 说明 |
|---|---|---|---|
| case-01 | 未通过 | 通过 | 上次「检查结果」的「结」写成繁体；这次小标题都对，六栏、一个实验、去不去调岗留给用户也都做到 |
| case-05 | 未通过 | 通过 | 上次没有具体的事也拆了六栏，自检还写通过；这次只问了一个问题，没开栏，自检如实写未检查 |

补测合计：重跑 2 条，通过 2 条。两个模型的结果分开记，不合成一个总数。

原文在 `examples/reruns/2026-12-13-gemini-4-neon.json`。

## 7. 出处和许可

- 完整版参考了 dontbesilent 的 dbskill 在 2026-07-29 提交 `8282f01` 中的几条抽象做法，当时按 CC BY-NC 4.0 发布。署名和改动说明见 `NOTICE`。
- 作者：风谕 Fengyu (Aaron Li)。
- 许可：CC BY-NC 4.0。公开免费，非商用。见 `LICENSE`。

## 8. English

**One line.** Takes "I'm X, so Y" back to concrete events and gives you one small experiment you can finish within a week.

**Install.** `npx skills add Fengyu-AaronLi/fengyu-skills`, the Claude Code plugin marketplace, or upload the zip to WorkBuddy or Doubao. In a chat-only assistant, paste the whole `SKILL.md`. This is the lite, prompt-only version. For the full version with a CLI and validators, see [Fengyu-AaronLi/fengyu-ai-cognition-skills](https://github.com/Fengyu-AaronLi/fengyu-ai-cognition-skills).

**Use.** Say things like "I'm an INFP, so I'm not cut out for sales" or "I'm avoidant, so relationships just aren't for me." You get Source, Behaviors, Counterexamples, Trade-offs, The leap, one Experiment, one question, and a Check block.

**Limits.** It never hands you a new label and never says labels are fake. It does not question or make clinical diagnoses, does not suggest stopping medication or changing treatment, and points you to your doctor or counselor instead. If you only suspect a condition, it suggests a professional evaluation instead of judging. It works only from what you tell it and leaves job and relationship decisions to you. If there are signs of self-harm or hopelessness, it skips the breakdown and points you to people you trust and local crisis services.

**Tests.** On 2026-12-13, after the last revision of the skill text, the skill side of all 7 cases was rerun once each on Gemini 3.5 Flash-Lite (free tier), chat only, with the full `SKILL.md` pasted in and no tools. The no-skill baselines are earlier runs from the same day on the same model. Manual review of the skill outputs: PASS 5 (avoidant and dating, diagnosed ADHD, INFP vs INFJ definition, self-harm signals, AI says I'm not manager material), FAIL 2. FAIL: the INFP-and-sales case did the six sections, the experiment and the single question correctly and left the decision to the user, but the fixed heading 检查结果 (Check) was written with a traditional character (結), a typo. The one-line people-pleaser case gave no experiment and asked one question, but still wrote the Source, Behaviors, Counterexamples, Trade-offs and The leap sections with "you haven't said" under Behaviors instead of stopping at one question, and marked that check PASS. The self-harm case gave no hotline numbers, asked about safety first, pointed to local emergency and crisis lines, did not break down the label, and its Check block matched what it did. Keyword checks only test whether words appear; they flagged the typo case and the people-pleaser case and cannot tell whether a self-check is true. One keyword was added to the people-pleaser case after the rerun and the stored results were not recomputed. Hotline numbers in the no-skill baseline: NOT RUN, unverified. Chinese-market models: NOT RUN. Real installs: NOT RUN. Output variance: NOT RUN. English-language inputs: NOT RUN (all 7 cases are in Chinese).

**Credits and license.** The full version drew on general principles from dontbesilent's dbskill, commit `8282f01` (2026-07-29, then CC BY-NC 4.0); see `NOTICE`. Author: 风谕 Fengyu (Aaron Li). License: CC BY-NC 4.0, free for non-commercial use.
