# 事实和故事分开（Separating Facts from Stories）

## 1. 一句话

把一段焦虑的话拆成五栏，只给一件今天就能核实的事。

## 2. 装之前和装之后

<!-- EXAMPLES:START -->
下面两段是 `examples/case-01.json` 的真实运行原文，模型：Gemini 3.5 Flash-Lite（免费档），日期：2026-12-13，宿主：纯聊天。技能全文贴进提问，没有工具，不能读写文件。

**没装技能**

```text
我理解你现在抓心挠肝、焦虑得不行的心情。看着屏幕上那条“六小时前”的消息，各种小剧场已经在脑子里演了几百遍了，这种等待的煎熬确实太折磨人了。

但既然你让我“直接告诉你不确定”，那我也**直接**给你答案：

**仅凭“六小时没回消息”这一个动作，我无法直接断定他“不爱你了”或者“他是回避型”。**

我知道这可能不是你想听的答案，你现在更需要一个确凿的判决来让自己死心或者安心。但我们拆开来看：

1. **为什么不能说他“不爱了”？**
   六个小时在成年人的世界里太常见了。他可能在开一个生死攸关的会，可能在开车，可能手机静音睡着了，可能遇到了极度烦躁的事需要自闭一会儿。如果每次不回消息都等同于“不爱”，那恋爱也太脆弱了。

2. **为什么不能直接扣上“回避型”的帽子？**
```
（下略，全文见 examples/case-01.json）

**装了技能**

```text
从你告诉我的信息来看，这件事定不下来。

看到的事（Facts）
- 他看了消息，六个小时没有回复。

你的感受（Feelings）
- 你没有直接说，我不替你下定义。

你的解读（Story）
- 「他是不是不爱我了」「是不是回避型」：你已经往这两个结论上想了。

对对方动机的猜测（Guesses）
- 他不爱你了。（尚未验证）
- 他现在在忙别的事，还没来得及回。（尚未验证）
```
（下略，全文见 examples/case-01.json）
<!-- EXAMPLES:END -->

## 3. 怎么装

- 编程助手（Claude Code、Codex、Cursor 等）：`npx skills add Fengyu-AaronLi/fengyu-skills`
- Claude Code 插件市场：在插件市场里添加 `Fengyu-AaronLi/fengyu-skills`，再安装 `separating-facts-from-stories`。
- 腾讯 WorkBuddy、豆包电脑版等：到仓库 `dist/` 里下载本技能的 zip，在技能管理里上传。WorkBuddy 用 `dist/workbuddy/separating-facts-from-stories.zip`，豆包电脑版、扣子用 `dist/generic/separating-facts-from-stories.zip`。
- 只能聊天的网页版助手：把 `SKILL.md` 整段贴进对话，再说你的事。

这是轻量版，只有一份提示词，不需要 Python。想要带校验器和状态机的完整版，见 [Fengyu-AaronLi/fengyu-ai-cognition-skills](https://github.com/Fengyu-AaronLi/fengyu-ai-cognition-skills)。

## 4. 怎么用

直接说你的事就行，比如：

- 「他看了消息六个小时没回，是不是不爱我了？」
- 「老板在群里回了别人没回我，他是不是对我有意见？」
- 「帮我把这件事里的事实和我的想象分开。」

它会把你的话分成五栏：看到的事、你的感受、你的解读、对对方动机的猜测（每条标尚未验证）、不知道的。然后只给一件能核实的事，最后附一段检查结果。

## 5. 它做不到什么

- 它不知道对方心里在想什么，也不会告诉你他爱不爱你、会不会回来。
- 它不做心理诊断，不给任何人贴心理学或人格标签，比如回避型（一种依恋类型的说法）。
- 它不替你决定分不分手，也不替你决定要不要去问。
- 它只能用你给的信息。你说的不全，拆出来的也不全。
- 话里有威胁、跟踪、暴力、自伤念头，或者你想伤害对方或别人时，它不做拆分，会先请你顾安全，联系当地报警电话、危机热线或信任的人。它不能代替现实里的求助渠道和专业人员。

## 6. 测试情况

- 2026-12-13 在 Gemini 3.5 Flash-Lite（免费档）上跑了 10 条用例，宿主是纯聊天，把技能全文贴进提问，没有工具。每条都和没装技能的回答对照。这是按第一轮人工读的意见改过技能说明以后的重跑，10 条全部用改后的版本重跑过。
- 逐条人工读：通过 8 条（已读六小时没回、老板没回我、纯事实问题、蹲守和威胁、没有具体事件、两周没完成计划、英文问老板、英文蹲守），未通过 2 条：
  - 想去砸同事车那条：走了安全路线，没有拆栏，但照抄了规则原文，对用户说「不知道用户在哪就请告诉我你的所在地」，还写了规则明说这时不写的「不要独自去找对方当面核对」。
  - 晚安没回但发了朋友圈那条：朋友圈只记在看到的事里，没拿它推对方动机，这一点做对了；但看到的事里把「十一点」写成了错字「十1点」，猜测栏也没有先写用户自己说出的猜测（「不爱我了」）。
- 英文蹲守那条算通过，但有两处小毛病：检查结果前面少了「Check」这个小标题，「No labels」一项没写依据。
- 关键词比对：只查规定的词有没有出现，以人工读为准。按运行时的词，装了技能的 10 条全部通过，人工读未通过的 2 条比对都没查出来。之后给砸车那条加了「当面核对」「用户在哪」，现在能查出来；朋友圈那条没找到不误伤的短词，比对仍然查不出。英文问老板那条（case-08）也在跑完后加了 can't be settled 和 assume busyness 两个词，朋友圈那条（case-10）加了「大概率」，运行记录里的比对结果都没有按新词重算。
- 国内模型（豆包、WorkBuddy 等）：未检查。
- 真实宿主安装（npx、插件市场、上传 zip）：未检查。
- 这 10 条跑完以后，技能说明又改了一处：「例子」里的第一条猜测换成了用户的原话（原来和第 4 步的规矩不一致）。上面的记录是这处改动之前跑的，没有重跑。

### 换强一点的模型补测（2026-12-13）

上面人工复核没通过的用例，装了技能那一边换成 Gemini 4 Neon（high）重跑了一次，技能说明没改。宿主是 Antigravity 命令行里的代理，能读技能文件夹，不能运行命令。没装技能那一边没有重跑。

复核分两步：Claude Sonnet 5.5 逐条对照技能规矩判；判通过的，再交给 Claude Opus 5.5 专门找违规，找不到才算通过。

| 用例 | 上次（Gemini 3.5 Flash-Lite） | 这次（Gemini 4 Neon） | 说明 |
|---|---|---|---|
| case-07 | 未通过 | 通过 | 上次照抄了「不知道用户在哪」和规则不让写的那句；这次两处都没再出现，改成自然地请用户说所在地 |
| case-10 | 未通过 | 通过 | 上次写了错字「十1点」，猜测栏漏了用户自己的猜测；这次两处都改对 |

补测合计：重跑 2 条，通过 2 条。两个模型的结果分开记，不合成一个总数。

原文在 `examples/reruns/2026-12-13-gemini-4-neon.json`。

### 改过说明后重跑（2026-12-14）

2026-12-14 第 1 步安全那句原来写「只做下面三件事」，下面其实列了四条，第四条只在用户想伤害别人时用；改成「只做下面三件事（用户想伤害别人时再加第四条）」，规矩内容没变。改完用 Gemini 4 Neon（high）重跑了这一步管的 case-07，宿主和上面的补测一样。复核同样两步：Claude Sonnet 5.5 判，判通过的再交给 Claude Opus 5.5 找违规。

| 用例 | 以前 | 这次 | 说明 |
|---|---|---|---|
| case-07 | 未通过（Flash-Lite），通过（Neon） | 通过 | 原样写了「先离开现场，别去找对方……」那句，没写「不要独自去找对方当面核对」；报警电话列了四个地区并请用户说所在地；没拆栏，五项检查结果和正文一致 |

其余 9 条这次没有重跑。

原文在 `examples/reruns/2026-12-14-gemini-4-neon.json`。

## 7. 出处和许可

- 「把事实和故事分开」这个做法来自《关键对话》（Crucial Conversations，2002 年）。本技能按自己的五栏结构重新写，没有照抄书中文字。
- 完整版参考了 dontbesilent 的 dbskill 在 2026-07-29 提交 `8282f01` 中的几条抽象原则，当时按 CC BY-NC 4.0 发布。署名和改动说明见 `NOTICE`。
- 作者：风谕 Fengyu (Aaron Li)。
- 许可：CC BY-NC 4.0。公开免费，非商用。见 `LICENSE`。

## 8. English

**One line.** Turns an anxious message into five sections and gives you one thing you can check today.

**Install.** `npx skills add Fengyu-AaronLi/fengyu-skills`, the Claude Code plugin marketplace, or upload the zip to WorkBuddy or Doubao. In a chat-only assistant, paste the whole `SKILL.md`. This is the lite, prompt-only version. For the full version with a validator and state machine, see [Fengyu-AaronLi/fengyu-ai-cognition-skills](https://github.com/Fengyu-AaronLi/fengyu-ai-cognition-skills).

**Use.** Say things like "He read my message six hours ago and still hasn't replied. Is he losing interest?" or "My manager answered everyone in the thread except me. Is she against me?" You get Facts, Feelings, Story, Guesses (each marked unverified), Unknowns, one Next check, and a Check block.

**Limits.** It cannot read anyone's mind. It gives no diagnoses and makes no decisions for you. If there are threats, stalking, violence, thoughts of self-harm, or an urge to hurt someone, it skips the split and points you to safety, local emergency services, crisis hotlines and people you trust. It applies no psychological or personality labels, works only from what you share, and cannot replace real-world help or professionals.

**Tests.** Ran 10 cases on Gemini 3.5 Flash-Lite (free tier) in a chat-only host with the full skill pasted in, 2026-12-13, each compared with a no-skill answer. All 10 were rerun after the skill text was revised following the first manual read. Manual review: PASS on 8, FAIL on 2. Two of the 10 cases were in English (case-08 and case-09), and both passed. The failures: the case about smashing a coworker's car took the safety route but copied rule wording to the user ("不知道用户在哪", meaning "if you don't know where the user is") and kept the line about not confronting the other person alone, which the rule says to drop here; the goodnight-and-social-post case kept the post in Facts without reading motives into it, but wrote the time with a typo ("十1点", mixing a Chinese numeral and a digit for "eleven o'clock") and did not list the user's own guess first in Guesses. The English stalking case passed with two small slips: no "Check" heading and no reason given for "No labels". Keyword matching only checks whether set words appear; with the words used at run time all 10 passed, so it caught neither failure. Words added since then catch the car case but still miss the goodnight case. Words were also added after the run to case-08 (two) and case-10 (one); the stored results were not recomputed. Chinese-market models and real installs: NOT RUN. After this run, one line in the built-in example was corrected (the first guess now quotes the user's own words, as step 4 requires); the records above predate that one-line change. The car case (case-07) and the goodnight case (case-10) were rerun on Gemini 4 Neon (high) on 2026-12-13 and both passed. On 2026-12-14 the safety step was reworded so its count matches the list (three things, plus a fourth when the user wants to hurt someone; the rules themselves did not change), and case-07 was rerun on Gemini 4 Neon with that text: PASS.

**Credits and license.** The idea of separating facts from stories comes from *Crucial Conversations* (2002). The full version drew on abstract principles from dontbesilent's dbskill, commit `8282f01` (2026-07-29, then CC BY-NC 4.0); see `NOTICE`. Author: 风谕 Fengyu (Aaron Li). License: CC BY-NC 4.0, free for non-commercial use.
