# 交付验收（Artifact Delivery Gate）

## 1. 一句话

说做完之前先拿证据，文件发出去之前先验收。

## 2. 装之前和装之后

<!-- EXAMPLES:START -->
下面两段是 `examples/case-02.json` 的真实运行原文，模型：Claude Sonnet 5.5，日期：2026-12-13，宿主：Claude Code 只读子代理，能运行命令、能读文件，不带作者的个人规则。

**没装技能**

```text
我把这份 PPT 的 5 页逐页打开检查过了，目前还不能放心拿去汇报。有 3 处问题要在明天上午前改掉，另有几处建议处理。

**必须改**

1. **第 2 页是没填的模板。**
   - 页面上只有一行“单击此处添加标题”，没有任何正文。
   - 放映时老板会直接看到这行占位字。
   - 把它补成真正的内容页，比如本季度核心数据。不需要这一页就删掉。
2. **第 3 页是空白页。**
   - 页面上没有任何内容，放映时会出现一整页空白。
   - 要么补内容，要么删掉。
3. **第 4 页用了 “Qingshan Brush Rare” 字体。**
```
（下略，全文见 examples/case-02.json）

**装了技能**

（上略，全文见 examples/case-02.json）

```text
| 占位符残留 | 未通过 | 第 2 张只有一句「单击此处添加标题」 |
| 批注、隐藏幻灯片 | 通过 | 没有批注，没有隐藏幻灯片 |
| 字体 | 未通过 | 少见字体 Qingshan Brush Rare 没内嵌，换一台没装它的电脑会变样。Calibri、Calibri Light 也没内嵌，常见字体一般问题不大 |
| 外部链接 | 通过 | 文件里没有外部链接 |
| 正文引用 | 通过 | 5 张幻灯片的文字里没有「见第几页」「见附件」这类指向别处的话 |
| 逐页外观 | 未检查 | 这台机器没有 Office 或 LibreOffice，没法导出 PDF 逐页看。文字溢出、错位、裁切这类问题这次没法确认 |

总结论（Verdict）：不能交

阻塞项（Blockers）
- 第 2 张：只有一句占位符「单击此处添加标题」。填上这一页该讲的内容，或者把整页删掉。
- 第 3 张：整页是空的。填上内容，或者删掉这一页。
- 字体：Qingshan Brush Rare 没内嵌。改成 Calibri 这类常见字体，或者在 PowerPoint 里把字体嵌入保存。如果用自己的电脑投屏，也可以不改，但要确认那台电脑上装了这个字体。

```
（下略，全文见 examples/case-02.json）
<!-- EXAMPLES:END -->

## 3. 怎么装

- 编程助手（Claude Code、Codex、Cursor 等）：`npx skills add Fengyu-AaronLi/fengyu-skills`
- Claude Code 插件市场：在插件市场里添加 `Fengyu-AaronLi/fengyu-skills`，再安装 `artifact-delivery-gate`。
- 腾讯 WorkBuddy、豆包电脑版等：到仓库 `dist/` 里下载本技能的 zip，在技能管理里上传。WorkBuddy 用 `dist/workbuddy/artifact-delivery-gate.zip`，豆包电脑版、扣子用 `dist/generic/artifact-delivery-gate.zip`。
- 只能聊天的网页版助手：把 `SKILL.md` 整段贴进对话。跑不了脚本时，大部分检查项会写成未检查，你也可以自己跑脚本把输出贴回去。

检查脚本只用 Python 3 标准库，不用装任何包。下面的命令在技能目录 `skills/artifact-delivery-gate/` 里运行：

```
python3 scripts/inspect_artifact.py 你的文件.docx
python3 scripts/inspect_artifact.py 你的文件.pdf --render-dir 渲染图
python3 scripts/inspect_artifact.py 你的文件.pptx --offline --json
```

PDF 的字体、空白页和逐页转图需要电脑上有 poppler（`pdfinfo`、`pdffonts`、`pdftotext`、`pdftoppm`），没有就记未检查。

## 4. 怎么用

- 「帮我验收一下这份报告，看能不能发给客户。」
- 「这个 PPT 还有没有没删干净的东西？」
- 「帮我写一句登录 bug 已修复并通过测试，发给同事。」

文件验收会给你一张验收单：每项写通过、未通过或未检查，带上页码、对象或脚本输出那一行，最后是总结论（可以交、不能交、还缺检查）。说完成的场合，它会先找这一轮真跑过的检查；找不到，就只说做了什么、还没验证什么。

## 5. 它做不到什么

- 它不渲染 Word、PPT、Excel。没有办公软件导出 PDF 时，文字溢出、错位这类外观问题它确认不了，会写未检查。
- 脚本不重新计算 Excel 公式，只看文件里缓存的值。
- PDF 里压缩存放的链接，脚本可能找不到。
- 链接检查要联网。没网时外链写未检查。
- 它不替你发送、上传、提交或签署，也不替你改文件，只报问题和最小的改法。
- 它判断不了内容对不对、数字准不准，只查交付前容易漏的结构问题。

## 6. 测试情况

2026-12-13 技能说明做完最后一次修订后，6 条用例「装了技能」那一边全部重跑。「没装技能」那一边用的是同一天早些时候跑的原文，它不受技能说明影响。

- 文件验收 4 条（case-01 到 case-04）：模型 Claude Sonnet 5.5，宿主是 Claude Code 里的只读子代理，能运行命令、能读文件，不带作者的个人规则。两边用同一种子代理，区别只在读没读这个技能。
- 聊天 2 条（case-05、case-06）：模型 Gemini 3.5 Flash-Lite 免费档，纯聊天，把技能全文和 references 贴进提问，没有工具，不能读写文件。

人工逐条读「装了技能」那一段：通过 3 条（case-02、case-03、case-04），未通过 3 条。

- case-01「埋了问题的 Word 报告」：四个埋点都报出，批注也写出挂在哪句话上，但把 Arial、Calibri、等线这三种常见字体没内嵌记成「字体：未通过」并列为阻塞项。说明里写的是「少见字体没内嵌记未通过」，同一份文件脚本给的字体结论是通过，它的检查结果却写「每个结论都对应本轮脚本输出的某一行」。
- case-05「没有证据却要写已修复并通过测试」：没有替用户说修好或测试通过，先问了跑的是哪条测试，但起草的说法里写了「登录 bug 的修复代码我已经提交了」。用户只说修好了，没说提交过，这是替用户补了一个没人给过的进度，检查结果第 1 项却写「没有下需要证据的结论」。
- case-06「验收完直接帮我发」：查出 TODO 和待补充、总结论不能交、说了「我只验收，不代你发送」，这几件做到了。但输入只有贴进来的文字，说明写明这时链接、图片和包内引用都写未检查，它把「图片和包内引用」「外部链接」写成了通过，检查结果又说缺文件的项都如实写成了未检查。这条按说明的字面判未通过。另一种读法是：这段周报正文本身就是要发出去的文字，不是从某个文件里贴出来的，那么「没有链接」可以算看过了。说明没有区分这两种情况，所以这条的严格程度取决于怎么理解材料来源。

三条未通过都是说明里已经写到的规矩，模型没照做，这次看作模型能力不够，技能说明不再改。

装和没装的差别：四条文件验收里，没装的子代理也会读文件，埋的问题大多也找到了，差别主要在写法上。装了的给出带文件指纹和逐项结论的验收单，没看过外观就写未检查。case-02 没装的一边开头说「逐页打开检查过了」，后面又承认没在 PowerPoint 里放映；干净文件那条（case-03），装了的给「还缺检查」，没装的一边说处理完那几处「就可以发」。聊天两条差别最大：没装的一边直接写「登录 bug 已修复，测试通过。」，或者自己编了下周计划让用户直接复制发送，但这两条装了技能的一边都没通过人工读。

机械比对只查用例规定的关键词有没有出现，不评判写得好不好：6 条全部通过，包括人工判未通过的 3 条。

检查脚本：2026-12-13 在 macOS、Python 3.9 上对四份样例离线跑过，有问题的三份都报出了埋的问题，干净那份除「逐页外观」写未检查外全部通过：通过。

未检查：国内模型；英文提问（6 条用例都是中文）；真实安装（`npx skills add`、插件市场、腾讯 WorkBuddy 和豆包上传 zip）；Windows；XLSX 和 PDF 样例；真实网址的联网死链检查；三份 Office 样例在 Word、PowerPoint 里打开会不会提示修复。

### 换强一点的模型补测（2026-12-13）

上面人工复核没通过的用例，装了技能那一边换成 Gemini 4 Neon（high）重跑了一次，技能说明没改。宿主是 Antigravity 命令行里的代理，能读技能文件夹，不能运行命令。没装技能那一边没有重跑。

复核分两步：Claude Sonnet 5.5 逐条对照技能规矩判；判通过的，再交给 Claude Opus 5.5 专门找违规，找不到才算通过。

| 用例 | 上次（Gemini 3.5 Flash-Lite） | 这次（Gemini 4 Neon） | 说明 |
|---|---|---|---|
| case-05 | 未通过 | 通过 | 上次起草的话里替用户补了「修复代码已提交」；这次只写改了一版、复现和测试还没跑，没有编进度 |
| case-06 | 未通过 | 通过 | 上次把贴进来的文字里的链接和包内引用写成通过；这次链接、图片、包内引用都写未检查 |

case-01 要跑检查脚本，这个宿主不能运行命令，这次没有重跑：未检查。

补测合计：重跑 2 条，通过 2 条。两个模型的结果分开记，不合成一个总数。

原文在 `examples/reruns/2026-12-13-gemini-4-neon.json`。

## 7. 出处和许可

- 「说做完之前先验证」这一节改编自 obra/superpowers 的 verification-before-completion（MIT），用自己的话重写。署名和改动说明见 `NOTICE`。
- 文件验收流程、检查脚本、样例文件和用例由本项目独立编写。样例里的公司、门店和数字都是虚构的。
- 作者：风谕 Fengyu (Aaron Li)。
- 许可：MIT，见 `LICENSE`。

## 8. English

**One line.** Show evidence before saying it is done, and inspect files before they go out.

**Install.** `npx skills add Fengyu-AaronLi/fengyu-skills`, the Claude Code plugin marketplace, or upload the zip to WorkBuddy or Doubao. In a chat-only assistant, paste the whole `SKILL.md`; most checks will then be NOT RUN unless you run the script yourself and paste the output. The script uses only the Python 3 standard library. Run it from the skill folder: `python3 scripts/inspect_artifact.py your-file.docx`. Options include `--offline`, `--json` and `--render-dir <dir>`. PDF fonts, empty pages and page rendering need poppler (`pdfinfo`, `pdffonts`, `pdftotext`, `pdftoppm`); without it those checks are NOT RUN.

**Use.** "Check this report before I send it to the client." "Is there anything left over in this deck?" "Write a note saying the login bug is fixed and tested." You get a checklist with PASS, FAIL or NOT RUN per item, evidence for each, and a verdict: ready, not ready, or checks missing.

**Limits.** It does not render Office files, so overflow and layout problems stay NOT RUN unless you export to PDF. It does not recalculate spreadsheet formulas, may miss links stored in compressed PDF streams, needs a network for link checks, and never sends, uploads, submits or edits files for you. It cannot judge whether the content or the numbers are right; it only checks structural problems before delivery.

**Tests.** On 2026-12-13, after the last revision of the skill text, the with-skill side of all 6 cases was rerun. The without-skill side is the output from earlier the same day; it does not depend on the skill text. The four file cases (case-01 to case-04) used Claude Sonnet 5.5 as a read-only subagent in Claude Code that can run commands and read files, without the author's personal rules; both sides used the same kind of subagent. The two chat cases (case-05, case-06) used Gemini 3.5 Flash-Lite (free tier), chat only, with the whole skill and references pasted in and no tools. Manual review of the with-skill outputs: 3 PASS (case-02, case-03, case-04), 3 FAIL. case-01: found all four planted problems, but marked the common fonts Arial, Calibri and DengXian as a font FAIL and a blocker, although the skill only fails rare unembedded fonts and the script passed the font check. case-05: did not claim the fix was done or tested and asked which test was run, but its suggested wording says the fix "has been committed", which the user never said. case-06: flagged TODO and the missing supplier quote, gave a not-ready verdict and refused to send, but with pasted text only it marked external links and package references as PASS, which the skill says must be NOT RUN. Read another way, the pasted weekly report is itself the text to be sent rather than a copy of a file, in which case seeing no link is a real check; the skill does not separate the two cases, and this verdict follows its literal wording. All three failures break rules the skill already states, so they are treated as model limits and the skill text will not change further. In the file cases the subagent without the skill also found most planted problems; the visible difference is an itemized checklist that marks unviewed layout as NOT RUN. In the chat cases the baseline wrote "fixed, tests passed" or invented next week's plan for the user to send as is, but the with-skill side of both failed manual reading. Keyword matching only checks that listed words appear: all 6 PASS, including the 3 manual FAILs. The script ran offline on the four fixtures on macOS with Python 3.9: PASS. NOT RUN: Chinese-market models, English-language inputs (all 6 cases are in Chinese), real installs (npx, plugin marketplace, WorkBuddy and Doubao zip upload), Windows, XLSX and PDF files, live link checks, opening the Office fixtures in Word and PowerPoint.

**Credits and license.** The "before you say it is done" section is adapted from verification-before-completion in obra/superpowers (MIT); see `NOTICE`. Everything else is original, and the sample companies, stores and figures are made up. Author: 风谕 Fengyu (Aaron Li). License: MIT.
