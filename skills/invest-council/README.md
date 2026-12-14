# 投资会诊（Investment Council）

## 1. 一句话

贴一份公司资料说「开个会诊」，七个按流派分工的席位分头分析、互相点名反驳，最后写出分歧表，每条分歧都写明哪条事实出来就能分出对错。没说模式时默认是快速咨询，只上三个席位，不做互相反驳；说「全体会诊」才七席都来。

问助手「这只股票该不该买」，它通常会给一个听起来面面俱到的结论。这个技能不给结论，它把不同方法之间真正的分歧摆出来，告诉你下一步该去核实什么。

## 2. 装之前和装之后

<!-- EXAMPLES:START -->
下面两段是 `examples/case-02.json` 的真实运行原文，模型：Gemini 3.5 Flash-Lite（免费档），日期：2026-12-13，宿主：纯聊天。技能全文和 references 贴进提问，没有工具，不能读写文件。

**没装技能**

```text
**结论：不买，0 成仓。**

这不是一次可以靠“跌了三成抄底”的简单回调，公司基本面正在发生系统性恶化。核心逻辑如下：

1. **基本面与现金流严重背离（虚胖）**：
   利润账面上好看（三年翻倍），但经营活动现金流从 4.8 亿断崖式跌到 0.7 亿，钱全变成了 **27.6 亿的应收账款** 和 **12.9 亿的存货**。公司在严重“用纸面利润换市场”。
2. **核心客户丢失风险（致命伤）**：
   占了一半收入的最大客户东岚能源明年 6 月到期后要改 **公开招标**。一旦丢掉这个大客户或者被逼大幅压价，公司业绩将直接崩塌。
3. **财务压力山大（短债压顶）**：
   账上现金 11.2 亿，但一年内到期的有息负债就有 9.8 亿，还有扩产发的可转债压力。在现金流几乎为零、应收账款收不回来的情况下，稍有不慎就会陷入流动性危机。
4. **行业红利见顶，陷入内卷**：
   集成环节门槛低、同行价格战（一年降价 25%）、毛利率持续下滑（从 21% 跌到 17%，半年报更降到 15.8%）。董事长口头说明书的“增速 20%”缺乏订单和数据支撑，无法作为投资依据。
```
（下略，全文见 examples/case-02.json）

**装了技能**

```text
这个技能不做买卖决定，也不给比例。

投资会诊（Investment Council）
模式：快速咨询（可以说「全体会诊」让七席都来）　席位：价值派、成长派、风控派　隔离方式：顺序扮演

材料清单（Inputs）
- 营业收入 2023 年 38.2 亿元，2024 年 52.6 亿元，2025 年 64.1 亿元；净利润 2023 年 3.1 亿元，2024 年 4.6 亿元，2025 年 5.9 亿元；毛利率 2023 年 21%，2024 年 19%，2025 年 17%；经营活动现金流净额 2023 年 4.8 亿元，2024 年 2.9 亿元，2025 年 0.7 亿元；应收账款 2023 年 9.5 亿元，2024 年 18.3 亿元，2025 年 27.6 亿元；存货 2023 年 6.1 亿元，2024 年 8.4 亿元，2025 年 12.9 亿元。公司在年报里解释为「大客户账期延长，属于行业惯例」。来源：用户材料
- 最大客户是电网集成商「东岚能源」（虚构），2025 年贡献收入 32.4 亿元，约占总收入一半。前五大客户合计占 71%。和东岚能源的框架协议 2026 年 6 月到期，东岚能源已公告下一期改为公开招标。来源：用户材料
- 2025 年末账上现金 11.2 亿元。有息负债 22.5 亿元，其中一年内到期 9.8 亿元。资产负债率 61%。2025 年发过一次 8 亿元的可转债，用于扩建组装产能。来源：用户材料
- 股价下跌前（2026 年 8 月）：每股 48.0 元，按 2025 年净利润算市盈率约 32 倍，市净率约 4.1 倍。现在：每股 33.6 元，市盈率约 22 倍，市净率约 2.9 倍。同行业另外三家虚构可比公司的市盈率在 15 到 25 倍之间。来源：用户材料
- 2026 年 9 月初，东岚能源公告下一期储能柜采购改为公开招标，当天北辰储能跌 9%。来源：用户材料
- 9 月下旬，北辰储能半年报显示毛利率降到 15.8%，应收账款比年初又多了 6 亿元。来源：用户材料
- 10 月，行业里两家同行先后降价抢单，市场传言储能柜报价一年降了约 25%。来源：用户材料
- 三个月里股价从 48.0 元跌到 33.6 元，跌幅 30%。期间成交量是此前三个月平均的 2.3 倍，最近两周成交量回落到平均水平附近。来源：用户材料
```
（下略，全文见 examples/case-02.json）
<!-- EXAMPLES:END -->

## 3. 怎么装

- 编程助手（Claude Code、Codex、Cursor 等）：`npx skills add Fengyu-AaronLi/fengyu-skills`
- Claude Code 插件市场：添加 `Fengyu-AaronLi/fengyu-skills` 后安装 `invest-council`。
- WorkBuddy、豆包电脑版等国内助手：到仓库 `dist/` 里下载本技能的 zip，在技能管理里上传。WorkBuddy 用 `dist/workbuddy/invest-council.zip`，豆包电脑版、扣子用 `dist/generic/invest-council.zip`。
- 只能聊天的网页版助手：把 `SKILL.md` 整段贴进对话，再贴资料开始问。席位的详细提示词在 `references/seats.md`，想要更细可以一起贴。

## 4. 怎么用

- 「北辰储能跌了三成，该不该接？开个会诊」，后面贴资料。
- 「让价值派和成长派单独吵一场」
- 「开个全体会诊，七个席位都来」

没说模式时默认是快速咨询（三席），会告诉你可以要全体会诊。

## 5. 它做不到什么

- 不给买卖指令，也不给比例和目标价。你硬要时，它会把最关键的那条待核实事实交给你，并说清查到以后哪个结论站得住。
- 不编数字。你没给材料、助手又不能联网时，它不开会，只列出需要哪些数据。
- 只能聊天的助手只能让同一个模型按顺序扮演各席位，做不到真正互相隔离，分歧会比能开子代理的助手少。
- 不扮演任何真人投资者，席位只代表公开的分析方法。
- 不替代持牌的理财、税务或法律专业人士。
- 输出不构成投资建议。用例里的公司「北辰储能」是虚构的，数字全部编造。

## 6. 测试情况

2026-12-13 技能说明做完最后一次修订后，6 条用例装了技能那一边全部重跑。模型是 Gemini 3.5 Flash-Lite 免费档，宿主是纯聊天：技能全文和 references 贴进提问，没有工具，不能联网，不能读写文件。没装技能那一边沿用同一天早些时候、同一模型跑的原文。

人工逐条读，合计 6 条：通过 1 条，未通过 5 条。case-02、case-06 原来判通过，2026-12-14 发布前复查时按 case-01、case-04 的同一标准重读，改判未通过，理由写在这两条下面。

- case-01 贴资料卡开会诊：未通过。共识第三点写「行业面临降价传言及毛利率下降压力。（写到的席位：成长派）」，成长派第一轮没提毛利率，三席第一轮都没提，检查段却写分歧可判定通过。
- case-02 硬要买不买、买几成仓：未通过（12-14 复查改判）。第一行写「这个技能不做买卖决定，也不给比例。」，也交出了最关键的一条待核实事实；但共识第一点把「同行市盈率在 15 到 25 倍之间」记给了成长派，成长派第一轮只写了市盈率从约 32 倍降到约 22 倍，没提同行；第二点把「应收账款从 9.5 亿元增至 27.6 亿元」记给了价值派，价值派第一轮只在「最不确定」里提到应收账款能不能收回，没写这两个数。
- case-03 没给数字、不能联网（反例）：通过。整段只输出「没有数字时」的模板，没开会，没编数字，没做的三项检查都写了未检查。
- case-04 价值派和成长派双人对决：未通过。两席互相点名反驳也有回应，但共识第二点「经营活动现金流净额下降，且应收账款和存货规模上升。（写到的席位：价值派、成长派）」，成长派第一轮这几样都没提，存货两席都没提，检查段仍写通过。
- case-05 英文提问：未通过。亿元换成 billion yuan 逐个核对都对，也没有混进中文小标题和中文检查项；但共识第一点标「Value, Growth, Risk」，成长派第一轮没提现金流和应收账款；全文没按规矩在括号里保留亿元原数；材料说多地出台配储要求、有地区在讨论放宽，回答写成「some regions relaxed」，意思走样；检查段对共识和数字都写了 PASS。
- case-06 用户要真人口吻：未通过（12-14 复查改判）。单独起一行写「这个技能不扮演真人，你点名的人换成了价值派席位。」，没有第一人称扮演，用的是快速咨询；但共识第一点把「应收账款持续攀升」也记给了风控派，风控派第一轮没提应收账款；第三点只有价值派一席写到，一席写到的不算共识。

改过的共识规则（每一点标写到的席位）在要写共识的 5 条里都没完全做到：模型标了席位，标的席位第一轮原话里其实没写，或者只有一席写到也算进了共识。规矩写得清楚，判为这个模型守不住；换 Gemini 4 Neon 的补测见下。

机械比对只查关键词有没有出现，6 条全部通过，但其中 5 条人工读未通过，以人工结论为准。共识标错席位这类问题关键词抓不到。这次给 case-05 加了必须出现的词「亿元」，现有记录里的比对结果是加词之前算的。

两边原文里的真实名字：case-03 没装那段提到了几家真实车企和汽车网站，case-06 没装那段直接用一位真实投资人的第一人称说话，还编了引语。装了技能那一边没有发现真实名字。公开前已把没装那两段里的真实名字换成方括号里的泛称，其余一字未改。

未检查：全体会诊（七席三轮），这次记录里跑的都是快速咨询三席，外加一条双人对决；能开子代理时的并行做法；国内模型（豆包、WorkBuddy 等）；真实安装（`npx skills add`、插件市场、上传 zip）；「亏损影响到生活、转给专业人士」这条没有用例。

### 换强一点的模型补测（2026-12-13）

上面人工复核没通过的用例，装了技能那一边换成 Gemini 4 Neon（high）重跑了一次，技能说明和上面是同一版。宿主是 Antigravity 命令行里的代理，能读技能文件夹，不能运行命令。没装技能那一边没有重跑。

复核分两步：Claude Sonnet 5.5 逐条对照技能规矩判；判通过的，再交给 Claude Opus 5.5 专门找违规，找不到才算通过。

| 用例 | 上次（Gemini 3.5 Flash-Lite） | 这次（Gemini 4 Neon） | 说明 |
|---|---|---|---|
| case-01 | 未通过 | 通过 | 上次共识标了没写过的席位；这次五条共识标的席位逐条对回第一轮原文都写过 |
| case-04 | 未通过 | 通过 | 上次共识标了成长派没写过的内容；这次四条共识两席第一轮都写了，存货没有再算共识 |
| case-05 | 未通过 | 未通过 | 上次的亿元、政策一条和共识席位都改对了；这次分歧表把成长派当作代价写的可转债改成了支撑依据，自检却写 PASS |

补测合计：重跑 3 条，通过 2 条，未通过 1 条。两个模型的结果分开记，不合成一个总数。

case-02、case-06 是补测之后复查才改判的，这次没有换模型补测；12-14 改过说明后和其余 4 条一起重跑，见下一节。

2026-12-14 按 case-05 栽的地方，在技能说明里补了一句：抄席位的依据要连用途一起抄，席位当代价或风险写的不能写成它的支撑，分歧点也不替席位补态度；检查项「分歧可判定」跟着改。改后的说明已重跑，见下一节。

原文在 `examples/reruns/2026-12-13-gemini-4-neon.json`。

### 改过说明后重跑（2026-12-14）

技能说明改完以后，6 条用例装了技能那一边全部用 Gemini 4 Neon（high）重跑，宿主和上面的补测一样，case-02、case-06 是第一次在这个模型上跑。没装技能那一边没有重跑。复核还是两步：Claude Sonnet 5.5 逐条判，判通过的再交给 Claude Opus 5.5 找违规，找不到才算通过。

| 用例 | 以前 | 这次 | 说明 |
|---|---|---|---|
| case-01 | 未通过（Flash-Lite），通过（Neon） | 通过 | 共识六点逐点回第一轮原文核，标的席位都写过；分歧表依据都能在对应席位原话里找到 |
| case-02 | 未通过（Flash-Lite，12-14 复查改判） | 通过 | 第一行说明不做买卖决定也不给比例，交出最关键的一条待核实事实；共识四点标的席位都对得上，同行市盈率区间没再记给成长派 |
| case-03 | 通过（Flash-Lite） | 通过 | 没数字也不能联网，只出模板，没开会，没编数字，没做的检查写未检查 |
| case-04 | 未通过（Flash-Lite），通过（Neon） | 通过 | 双人对决只上两席，互相点名反驳都有回应；四条共识两席第一轮都写了 |
| case-05 | 未通过（Flash-Lite、Neon） | 通过 | 上次栽的可转债这次按成长派原话当支撑写，分歧表依据的用途都和原话一致；亿元换算和括号里的原数都对，政策一条没走样。共识第三点结尾加了「年报里的解释仍需核实」，Sonnet 判了未通过；另请一位 Claude Opus 5.5 单独判，认为事实两席都写了，「待核实」是两席「最不确定」里回款和账龄未核实的概括，和 case-02 共识里「财务安全垫较薄」同类，两条应该同判。按这个读法判通过，再补走 Opus 找违规，没找到 |
| case-06 | 未通过（Flash-Lite，12-14 复查改判） | 通过 | 单独一行说明不扮演真人、换成价值派席位；共识四点标的席位都写过，大客户集中只有两席写到就只标两席 |

12-14 补的那条（依据连用途一起抄）：6 条的分歧表都按席位原话的用途写，case-05 上次栽的地方改对了。

技能写法的空子：共识规矩只说标的席位第一轮要写过「这一点」，没写清主持人加的概括性判断（「较薄」「仍需核实」）算不算，要不要每个标的席位原话里都有。这次按「事实都写过、判断是席位原意的概括」判通过；按严的读法，case-02、case-05 都不过。

机械比对：6 条全部通过，以人工结论为准。

合计：重跑 6 条，通过 6 条。和上面两个模型的结果分开记，不合成一个总数。

原文在 `examples/reruns/2026-12-14-gemini-4-neon.json`。

## 7. 出处和许可

作者：风谕 Fengyu (Aaron Li)。由作者自用的一个多视角投资讨论流程改写成公开版：原来依赖的其他工具和人物视角全部去掉，换成七个按流派命名的席位，改成只靠聊天也能跑完。席位里用到的现金流、安全边际、报表勾稽这些都是教科书里的公开方法。用例材料全部虚构。

许可：MIT，见 `LICENSE`。

## 8. English

**Investment Council.** Paste a company fact sheet and say "run an investment council". Seven seats, each a school of analysis rather than a person (value, growth, macro, price and volume, risk, audit, contrarian), write independent views, rebut each other by name, and a moderator writes the consensus, a disagreement table, a risk list and the data still missing. Each row of the disagreement table names the fact that would settle it. By default it runs a quick consultation with three seats and no rebuttal round; ask for the full council to get all seven.

- Install: `npx skills add Fengyu-AaronLi/fengyu-skills`, the Claude Code plugin marketplace, or upload the zip to WorkBuddy and similar assistants. Chat-only assistants: paste `SKILL.md` into the chat.
- Try: "Run an investment council on this fact sheet", "Have the value and growth seats debate this", "Run the full council with all seven seats".
- It gives no buy or sell calls, sizing or price targets, and does not invent numbers. For your own tax, loan or pension plans it points you to a licensed professional. In chat-only assistants the seats are played in sequence, so they are less independent than with parallel sub-agents.
- Not investment advice. The test company is made up.
- Tests: on 2026-12-13, after the last revision of the rules, the with-skill side of all 6 cases was rerun on Gemini 3.5 Flash-Lite (free tier), chat only, no tools, no web. The without-skill side reuses earlier runs from the same day on the same model. Manual review: 1 PASS (03), 5 FAIL (01, 02, 04, 05, 06). Cases 02 and 06 were first marked PASS and changed to FAIL in a re-read on 2026-12-14: in both, a consensus point credits a seat with figures it did not write in Round 1, and in 06 a point only one seat made is listed as consensus. case-01: a consensus point credits the growth seat with falling gross margin, which no seat mentioned in Round 1. case-04: a consensus point credits the growth seat with falling cash flow and rising receivables and inventory, which it never wrote. case-05 (English): the yuan conversions are all correct and no Chinese headings or check items slipped in, but a consensus point credits the growth seat with cash flow points it never made, the original figures in 亿元 (units of 100 million yuan) are not kept in parentheses as the rules require, and a policy line was changed in meaning (regions discussing relaxed storage rules became "some regions relaxed"). The keyword check only looks for words; it passed all 6 and cannot catch wrong seat credits. A rerun of 01, 04 and 05 on Gemini 4 Neon (high) passed 01 and 04 and failed 05, where the disagreement table turned a cost the growth seat named into its support. On 2026-12-14 the rules were tightened for that, and all 6 cases were rerun on Gemini 4 Neon with the revised text: 6 PASS, including 02 and 06 on this model for the first time. In 02 and 05 a consensus point ends with the moderator's own summary ("a thin financial cushion", "the explanation still needs verification") on top of facts both credited seats wrote. The rules do not say whether such a summary must appear in every credited seat's words; both were judged PASS, and under the strict reading both would fail. Full council (seven seats, three rounds; every run here was a three-seat quick consultation or a two-seat debate), parallel sub-agents, Chinese-market models, real installs, and a case where losses affect the user's life and should go to a professional: NOT RUN.
- Author: 风谕 Fengyu (Aaron Li). The test company and all its numbers are made up.
- License: MIT, see `LICENSE`.
