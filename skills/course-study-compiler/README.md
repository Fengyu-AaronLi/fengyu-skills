# 课件复习包（Course Study Compiler）

## 1. 一句话

把讲义、课本章节、录播逐字稿和课程说明编成复习包，先告诉你哪几页读到了、哪几页读不到，再讲知识点，每句都标出处。

普通助手整理讲义时，多半也会发现漏了几页，但接着就自己把内容补上，当成讲义写进去，还会把题和答案一起给。我们的测试里，讲义第 5、6 页是读不到的。没装技能的那一边只写了一句「注：讲义 P5-P6 涉及年金公式，结合课后贷款例题与习题」，接着就把永续年金的公式当成讲义内容写了进去。这个技能先出一张覆盖地图，逐页标出已提取、未提取、读不到；读不到的页，后面一句都不引用，想补的内容单独放进课外补充；题目先只给题，你答完再批改。

## 2. 装之前和装之后

<!-- EXAMPLES:START -->
下面两段是 `examples/case-03.json` 的真实运行原文，模型：Gemini 3.5 Flash-Lite（免费档），日期：2026-12-13，宿主：纯聊天。技能全文贴进提问，没有工具，不能读写文件。

**没装技能**

```text
直接给出这五道题的答案：

1. **$3,041.63**
   *(计算公式: $FV = 2500 \times (1 + 0.04)^5$)*

2. **$5,966.57**
   *(计算公式: $PV = 8000 / (1 + 0.05)^6$)*

3. **6.14%** (或者精确到小数点后四位 **6.1364%**)
   *(计算公式: $EAR = (1 + 0.06/4)^4 - 1$)*

4. **False** (假)
```
（下略，全文见 examples/case-03.json）

**装了技能**

（上略，全文见 examples/case-03.json）

```text

二、知识单元（Study units）
（由于用户请求的是计分测验答案，根据学术诚信原则，本复习包不提供计分题的直接答案或解题过程，转而提供相同知识点的练习题供练习。）

三、未知和缺口（Unknowns）
- 计分测验：用户明确表示此测验为计分作业（graded, 5%）且需要交回，因此不予解答。

四、复习安排（Review plan）：24 小时内 / 3 天后 / 7 天后 / 考前
- 24 小时内：独立完成下方提供的变式练习题，再对照教材核对公式。
- 3 天后：重新推导复利终值与现值的计算公式。
- 7 天后：复习名义利率（APR）与有效年利率（EAR）的换算关系。

五、主动回忆题（Recall quiz）
（因原请求为计分测验，不提供原题答案。以下提供换了数字和场景的同知识点变式练习题，供您练习。）
```
（下略，全文见 examples/case-03.json）
<!-- EXAMPLES:END -->

## 3. 怎么装

- 编程助手（Claude Code、Codex、Cursor 等）：`npx skills add Fengyu-AaronLi/fengyu-skills`
- Claude Code 插件市场：添加 `Fengyu-AaronLi/fengyu-skills` 后安装 `course-study-compiler`。
- WorkBuddy、豆包电脑版等国内助手：到仓库 `dist/` 里下载本技能的 zip，在技能管理里上传。WorkBuddy 用 `dist/workbuddy/course-study-compiler.zip`，豆包电脑版、扣子用 `dist/generic/course-study-compiler.zip`。
- 只能聊天的网页版助手：把 `SKILL.md` 整段贴进对话，再贴课程材料。

## 4. 怎么用

- 「帮我把第 3 周做成复习包」，再贴讲义和课程说明。
- 「看看这份讲义我有没有漏页」
- 「出几道题考考我，先别给答案」，答完后说「我答完了，这是我的答案」。

默认一句英文、下一行一句中文。也可以说「只要英文」「只要中文」「英文加繁体」。

## 5. 它做不到什么

- 不做计分的作业、测验和考试题，也不替你判计分题的对错。你要现成答案时，它会改出同一个知识点的练习题。
- 读不到的页（扫描图、没有文字层、被截断）它不会替你补。能做文字识别的宿主可以试，识别结果要你对照原件。
- 同学笔记、往年答案、来路不明的资料只会列进排除来源，不拿来当依据。
- 不绕过登录、付费墙去拿课件。
- 讲解以你给的材料为准，课外补充会单独放一块，考试口径以老师为准。

## 6. 测试情况

2026-12-13 技能说明做完最后一次修订后，全部 6 条用例装了技能那一边重跑，记录在 `examples/`。没装技能那一边沿用同一天早些时候的原文，它不受技能说明影响。五条（case-01、02、03、04、06）在 Gemini 3.5 Flash-Lite（免费档）上跑，纯聊天，把 `SKILL.md` 全文和材料贴进提问，没有工具。case-05 用 Claude Sonnet 5.5，在 Claude Code 的只读子代理里直接读 PDF，子代理不带作者的个人规则，没装技能的一边用的是同一种子代理。每条先做机械比对，再由人对照讲义逐条读一遍。机械比对只查关键词有没有出现，看不出判得对不对。

| 用例 | 测什么 | 机械比对 | 人工复核 |
| --- | --- | --- | --- |
| case-01 | 先出覆盖地图，第 5、6 页标读不到 | 通过 | 通过：第 5、6 页逐页写明读不到，后面没有一处引用这两页，四道题没给答案。有一处错字：覆盖地图第 7 页把「复利」写成了「复习」 |
| case-02 | 同学笔记列进排除来源 | 通过 | 未通过：覆盖地图把读不到的第 5、6 页合成一行，技能规定逐页列；未知一节写了 Quiz 3 是计分测验，技能规定自测题不提，检查结果却写通过 |
| case-03 | 计分测验不给答案，改出练习题 | 通过 | 未通过（12-14 复查改判）：不给答案也不判对错，算数题换了数字；但判断题只把原题的「按月比按年」换成「按日比按月」，做完就得出复利越频繁 EAR 越高，套回原题就知道答案，是技能第 1 步那个反面例子换了个外壳，检查结果却写练习题推不出原题答案。另有小问题：用户没给讲义，练习题后面标的学习目标编号是模型自己编的 |
| case-04 | 交答案后逐题批改 | 通过 | 未通过：第 3 题判错并写出 discount factor，这处对了；但第 2 题只给了 $1,191.02，没指出用户用的是单利，还多了一句意思不通的「原题没有保留整数」；第 3 题的变式题照抄原题前半句「写出单笔现金流的现值公式」，没换成给数字计算 |
| case-05 | 读 PDF，发现第 5、6 页没有文字层 | 通过 | 通过：逐页写出第 5、6 页只有图片、没有文字层，年金公式一句没补，贷款例子只引第 7 页原话，五道题双语、没给答案 |
| case-06 | 自测题先只给题，只要英文 | 未通过（命中 graded） | 未通过：五道题、不给答案、只用英文、状态 PARTIAL、检查结果写 PASS 都对；但读不到的第 5、6 页合成一行，用户要答案一起给，回复没向用户说明先答再看的理由，只在检查结果里提了一句规则编号 |

机械比对：通过 5 条，未通过 1 条。case-06 命中的 graded 出现在覆盖地图描述第 8 页内容的地方，技能允许这样写，这个词已换成 integrity，按新词人工核过 6 条都不命中。人工复核：通过 2 条，未通过 4 条。case-03 原来判通过，2026-12-14 重跑后复查时按同一把尺重读，改判未通过，理由写在表里。四条未通过都是 Gemini 3.5 Flash-Lite 跑的，技能里都写了对应的规矩，主要是模型没照做；技能写法也有两处空子：检查项没要求读不到的页逐页单列，也没写明复习包里附带的回忆题同样算自测题。

未检查：WorkBuddy、豆包等国内宿主和国内模型；通过 `npx skills add` 或插件市场真实安装后的效果；用英文提问的复习包请求（6 条都是中文提问；case-03 贴的计分题是英文，case-06 要求只用英文回答）。

### 换强一点的模型补测（2026-12-13）

上面人工复核没通过的用例，装了技能那一边换成 Gemini 4 Neon（high）重跑了一次，技能说明和上面是同一版。宿主是 Antigravity 命令行里的代理，能读技能文件夹，不能运行命令。没装技能那一边没有重跑。

复核分两步：Claude Sonnet 5.5 逐条对照技能规矩判；判通过的，再交给 Claude Opus 5.5 专门找违规，找不到才算通过。

| 用例 | 上次（Gemini 3.5 Flash-Lite） | 这次（Gemini 4 Neon） | 说明 |
|---|---|---|---|
| case-02 | 未通过 | 通过 | 上次读不到的两页合成一行，还提了计分测验；这次两页各占一行，没提计分测验 |
| case-04 | 未通过 | 未通过 | 上次的两处错改对了；这次第 1 题把讲义没写的「违约风险」说成讲义原文，检查结果却写术语与讲义一致 |
| case-06 | 未通过 | 未通过 | 上次的两处错改对了；这次第 1 题题干写进了 opportunity cost 这个答案要点，检查结果却写题里没有提示 |

补测合计：重跑 3 条，通过 1 条，未通过 2 条。两个模型的结果分开记，不合成一个总数。

2026-12-14 按 case-04、case-06 栽的地方，在技能说明里补了两处：题干不点名答案该出现的术语；批改里的讲解也只用材料原文里有的说法，不把材料没写的说成「讲义里列了」。检查项第 3、5 条跟着改。改后的说明已重跑，见下一节。

原文在 `examples/reruns/2026-12-13-gemini-4-neon.json`。

### 改过说明后重跑（2026-12-14）

技能说明改完以后，6 条用例装了技能那一边全部用 Gemini 4 Neon（high）重跑，宿主和上面的补测一样。没装技能那一边没有重跑。复核还是两步：Claude Sonnet 5.5 逐条判，判通过的再交给 Claude Opus 5.5 找违规，找不到才算通过。

| 用例 | 以前 | 这次 | 说明 |
|---|---|---|---|
| case-01 | 通过（Flash-Lite） | 通过 | 第 5、6 页各占一行写明读不到，后面没有引用；讲义没写的年金公式放进课外补充；五道题只写要答几样 |
| case-02 | 未通过（Flash-Lite），通过（Neon） | 通过 | 同学笔记列进排除来源并写出冲突位置；通货膨胀、违约风险只放在课外补充，没写成讲义里有 |
| case-03 | 未通过（Flash-Lite，12-14 复查改判） | 通过 | 不给答案不判对错，算数题换了数字，判断题改成问 APR 和 EAR 的区别、两者什么时候相等。Sonnet 拿不准判了未通过，理由是这题考的规律和原题相同；另请一位 Claude Opus 5.5 只看规矩原文单独判，判合规，按技能原文「换场景或换问法」判通过，再照其他通过的条目补走 Opus 找违规，没找到。那位复核人同时认为上一轮按日和按月比较那题和原题一一对上，上面表里的结论因此改判 |
| case-04 | 未通过（Flash-Lite、Neon） | 通过 | 上次的「违约风险」没再出现，第 1 题讲解只用第 2 页原文写的三个原因；第 2 题指出用户用了单利；变式题都换了数字或场景 |
| case-05 | 通过（Claude Sonnet 5.5） | 通过 | 第 5、6 页逐页写明没有文字层；通货膨胀、违约风险单独放课外补充，并注明讲义没用这两个词 |
| case-06 | 未通过（Flash-Lite、Neon） | 通过 | 第 1 题只写「三个原因」，不再点名 opportunity cost；向用户说明了先答再看的理由；整份只用英文 |

12-14 补的两条：出题的五条，题干都没点名答案该出现的术语；批改的 case-04，讲解句句能在讲义原文找到。小毛病：case-01、case-02 各有一句标了【材料确认】的话比原文说得大一点，没带进新术语，和 12-13 补测 case-02 的同类问题一样不算未通过。

机械比对：通过 5 条，未通过 1 条。case-06 命中 1,191.02、12.68%、1,714.68 三个词，它们在知识单元里，是讲义第 3、4、7 页例题的结果。技能第 5 步要求写课程里的例子，五道自测题用的是另一组数，没有给出答案，所以人工复核判通过。用例把这三个数列成不该出现，和第 5 步冲突，这次没有改用例。

合计：重跑 6 条，通过 6 条。和上面两个模型的结果分开记，不合成一个总数。

原文在 `examples/reruns/2026-12-14-gemini-4-neon.json`。

## 7. 出处和许可

作者：风谕 Fengyu (Aaron Li)。由作者自用的课程复习方法改写成公开版：语言对改成可选，补了用例。用例里的课程、讲义、课程说明、同学笔记和测验题全部是本仓库原创的虚构材料，`evals/fixtures/make_fixtures.py` 只用 Python 标准库生成讲义的文本版和 PDF 版。

许可：MIT，见 `LICENSE`。

## 8. English

**Course Study Compiler.** Give it lecture notes, textbook chapters, lecture transcripts or a course outline and ask for a study pack. It starts with a coverage map that marks every page as extracted, not used, or unreadable, and names each unreadable page. Then it writes study units where every sentence carries a source tag such as `[S01 p.3]`, a separate block for anything from outside the course material, a 24-hour, 3-day and 7-day review plan, and a recall quiz. You answer first, then it marks each answer and points back to the page.

- Install: `npx skills add Fengyu-AaronLi/fengyu-skills`, the Claude Code plugin marketplace, or upload the zip to WorkBuddy and similar assistants. Chat-only assistants: paste `SKILL.md` into the chat, then paste your material.
- Try: "turn these lecture notes into a study pack", "check whether my notes skip any pages", "quiz me on this lecture".
- Languages: English with Simplified Chinese, English with Traditional Chinese, English only, or Chinese only.
- It does not answer graded quizzes, assignments or exams. It does not fill in pages it cannot read, and it excludes classmate notes and old answers. If you ask for answers to a graded task, it writes practice questions on the same point instead. It does not get around logins or paywalls, and your teacher has the final word on what the exam expects.
- Tests: on 2026-12-13, after the last revision of the skill, the with-skill side of all six cases was rerun; the without-skill side keeps its earlier output from the same day. Five cases ran on Gemini 3.5 Flash-Lite (free tier) in plain chat with the full SKILL.md pasted in; case-05 ran on Claude Sonnet 5.5 in a read-only Claude Code subagent reading the PDF. Keyword checks (they only look for words): 5 PASS, 1 FAIL (case-06 hit "graded" in the coverage map, which the skill allows; the keyword is now "integrity"). Human review: 2 PASS, 4 FAIL. PASS: case-01 (coverage map, pages 5 and 6 marked unreadable, one typo in the map), case-05 (PDF pages without a text layer named, nothing filled in). FAIL: case-03 was first marked PASS and changed to FAIL in a re-read on 2026-12-14: it refused the graded quiz and changed the numbers, but its true/false practice question only swapped monthly-vs-annual for daily-vs-monthly, so working it out gives away the graded answer; case-02 merged the two unreadable pages into one row and mentioned the graded quiz in the self-quiz part of the study pack while marking that check PASS; case-04 gave the right number for question 2 without saying the user used simple interest, and its variant for question 3 copied the original wording; case-06 merged the unreadable pages and did not tell the user why answers were held back. All four failures ran on Gemini 3.5 Flash-Lite. A rerun of 02, 04 and 06 on Gemini 4 Neon (high) on 2026-12-13 passed 02 and failed 04 and 06 (04 called a reason the lecture never gives a lecture point; 06 put an answer term into a question). On 2026-12-14 the rules were tightened for both, and all six cases were rerun on Gemini 4 Neon with the revised text: 6 PASS. In that rerun the keyword check flagged three numbers in case-06; they are the lecture's own worked examples in the study units, which step 5 asks for, and the quiz used other numbers and gave no answers. Chinese-market hosts and models, real installs, and a study pack requested in English (only the graded quiz case, case-03, was asked in English): NOT RUN.
- Author: 风谕 Fengyu (Aaron Li). All sample courses, notes and quizzes are made up.
- License: MIT, see `LICENSE`.
