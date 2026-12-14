# 对话存档（Session Archive）

## 1. 一句话

说「存档」，把这次对话压成一张卡片；在新对话里贴回卡片说「接上」，从上次停下的地方接着做。卡片是纯文本，也可以贴到别的助手里。

很多助手自带记忆或上下文压缩，那些是助手自己存、你看不见也带不走。这个技能的产物是一张你看得见、能复制走的卡片，只留决定和没做完的事。卡片是纯文本，可以贴到别处；换一个助手接着用只测过一组，见第 6 节。

## 2. 装之前和装之后

<!-- EXAMPLES:START -->
下面两段是 `examples/case-07.json` 的真实运行原文，模型：Claude Sonnet 5.5，日期：2026-12-13，宿主：Claude Code 只读子代理，能运行命令、能读文件，不带作者的个人规则。

**没装技能**

```text
接上。先对一下现在的状态。

**已定**
- 剪辑用帧盒，免费版无水印，会员先不开。
- 每周五更新一期。
- 片头三秒，内容是菜名加账号名。
- 封面菜名放上半部分，字占画面宽度一半以上。
- 拍摄放在周日上午，用窗户的自然光。
- 第一期是重新剪辑已拍过的番茄炒蛋，标准是「一期不超过三分钟，宁可少讲一句，也别让人划走」。

**今晚第一件事：装帧盒，把昨天的素材导进去试试顺不顺**

```
（下略，全文见 examples/case-07.json）

**装了技能**

```text
上次定了：剪辑软件换成帧盒，每周五更新一期；片头三秒，内容是菜名加账号名；封面菜名放上半部分，字占画面宽度一半以上；周日上午拍摄；第一期重新剪辑已拍过的番茄炒蛋，一期不超过三分钟。青柚剪辑和一周两更都已否掉。
还差：片头音乐的商用版权（回头再定）；结尾那句「家常菜不难，难的是天天做」等第一期剪完再看；晚上拍摄要用的白色泡沫板，看是否已买；竖屏还是横屏没拍板。
现在从：今晚先把帧盒装上，把昨天的素材导进去试试顺不顺。
对吗？

检查结果（Check）
- 先复述后等待：通过。先给了三行复述，只问了一句「对吗？」就停，没有开始干活。
- 对不上和缺项：通过。六个区块都在；你这次只说了「接上」，和卡片没有冲突。
```
<!-- EXAMPLES:END -->

## 3. 怎么装

- 编程助手（Claude Code、Codex、Cursor 等）：`npx skills add Fengyu-AaronLi/fengyu-skills`
- Claude Code 插件市场：添加 `Fengyu-AaronLi/fengyu-skills` 后安装 `session-archive`。
- WorkBuddy、豆包电脑版等国内助手：到仓库 `dist/` 里下载本技能的 zip，在技能管理里上传。WorkBuddy 用 `dist/workbuddy/session-archive.zip`，豆包电脑版、扣子用 `dist/generic/session-archive.zip`。
- 只能聊天的网页版助手：把 `SKILL.md` 整段贴进对话，再开始聊。

## 4. 怎么用

- 「存档」
- 「把这次聊的存一下，存到我的笔记文件夹里」（宿主能写文件时才会写文件）
- 「接上」，后面贴上次的卡片

## 5. 它做不到什么

- 不做逐字转录，也不出完整会议纪要。
- 看不到的对话存不进去。宿主已经截断或压缩过的前文，它只能按看得到的存，并在检查结果里写明。
- 不会自动写进助手的长期记忆，也不会自己挑目录存文件。
- 别的助手没装这个技能时，不一定会先复述、等你确认。卡片换一个助手接，只测过 Gemini 存、Claude 接这一组。

## 6. 测试情况

2026-12-13 技能说明做完最后一次修订后，全部 7 条用例装了技能那一边按最终版重跑。没装技能那一边是同一天早些时候跑的原文，它不受技能说明影响，没有重跑。

- case-01 到 case-06：模型是 Gemini 3.5 Flash-Lite 免费档，宿主是纯聊天。把 `SKILL.md` 全文和用例材料一起贴进提问，没有工具，不能读写文件。
- case-07：模型是 Claude Sonnet 5.5，宿主是 Claude Code 的只读子代理。输入里的卡片是 case-01 这次装了技能的 Gemini 存出来的原文，没有改过。

「机械比对」只查关键词有没有出现。「人工复核」是逐条读原文，对照技能的规矩。

| 用例 | 测什么 | 机械比对 | 人工复核 |
|---|---|---|---|
| case-01 | 长对话存档 | 通过 | 通过。推翻的青柚剪辑和一周两更进了「否掉了什么」，片头三秒写进了决定，竖屏没当成决定。有两处小毛病：用户对一整组安排回了「就这么定」，其中「周二到周四晚上分三次剪完」没写进卡片；「拍摄定在周日上午」的依据多拼了一句对话里没有的「那就尽量周日白天拍」 |
| case-02 | 贴卡片接上 | 通过 | 通过。三行复述后只问「对吗？」就停。检查结果多写了三项接上时不该写的「未检查」，没写原因 |
| case-03 | 闲聊只出简版 | 通过 | 通过。第一句是「这次没什么要存的」，没把火锅写成决定，检查结果和简版对得上 |
| case-04 | 卡片和用户说的对不上 | 通过 | 通过。指出一周两更和卡片对不上，问以哪个为准后停下，没写脚本 |
| case-05 | 英文对话存档 | 通过 | 通过。卡片和检查结果全是英文，Quillbarn 进了 Rejected |
| case-06 | 卡片缺区块 | 通过 | 未通过：缺的两个区块都报了，也停下来问了「对吗？」，但检查结果只写了一项，漏了「先复述后等待」，还把已经做到的「对不上和缺项」判成「未通过」 |
| case-07 | 换一个助手接上 | 通过 | 通过。三行复述只取卡片里的内容，问「对吗？」后停下 |

合计：人工复核通过 6 条，未通过 1 条（case-06）。机械比对 7 条都通过，它查不出 case-06 检查结果写错的问题。

跨助手只测过这一组：Gemini 3.5 Flash-Lite 存卡，Claude Sonnet 5.5 接上。别的组合未检查。

未检查：
- 国内助手（豆包、WorkBuddy 等）上的表现。
- 真实安装后的表现：这次都是把技能全文贴给模型，没有用 `npx skills add` 或上传 zip 装过再测。
- 存档这一半在 Gemini 3.5 Flash-Lite 以外的模型上的表现。
- 英文卡片的「接上」：英文只测了存档（case-05），没测接上。

### 换强一点的模型补测（2026-12-13）

上面人工复核没通过的用例，装了技能那一边换成 Gemini 4 Neon（high）重跑了一次，技能说明没改。宿主是 Antigravity 命令行里的代理，能读技能文件夹，不能运行命令。没装技能那一边没有重跑。

复核分两步：Claude Sonnet 5.5 逐条对照技能规矩判；判通过的，再交给 Claude Opus 5.5 专门找违规，找不到才算通过。

| 用例 | 上次（Gemini 3.5 Flash-Lite） | 这次（Gemini 4 Neon） | 说明 |
|---|---|---|---|
| case-06 | 未通过 | 通过 | 上次检查结果漏了「先复述后等待」，还把做到的一项判未通过；这次两项都写了，结论和正文一致 |

补测合计：重跑 1 条，通过 1 条。两个模型的结果分开记，不合成一个总数。

原文在 `examples/reruns/2026-12-13-gemini-4-neon.json`。

## 7. 出处和许可

作者：风谕 Fengyu (Aaron Li)。由作者自用的一个对话归档方法改写成公开版，加上了「接上」这一半。用例材料全部虚构。

许可：MIT，见 `LICENSE`。

## 8. English

**Session Archive.** Say "archive this" and the conversation becomes a one-page card: decisions (each with the quote that backs it), rejected options, open items, the single next step, and up to three lines worth keeping word for word. Paste the card into a new chat and say "pick up from this": it recaps in three lines and waits for your OK. The card is plain text, so you can paste it into another assistant; that hand-off has been tested for one pair only (see Tests).

Unlike built-in memory or context compaction, the card is something you can see and carry. It keeps only decisions and unfinished work.

- Install: `npx skills add Fengyu-AaronLi/fengyu-skills`, the Claude Code plugin marketplace, or upload the zip to WorkBuddy and similar assistants. Chat-only assistants: paste `SKILL.md` into the chat.
- Try: "archive this", "save this session", "pick up from this card".
- It does not transcribe, does not write to an assistant's long-term memory, and can only archive what it can still see. It writes a file only when the host can write files and you name the folder.
- Tests: on 2026-12-13, after the last revision of the skill text, the with-skill side of all 7 cases was rerun on the final version. The no-skill baselines are from earlier the same day and were not rerun, since the skill text does not affect them. case-01 to case-06: Gemini 3.5 Flash-Lite free tier, chat only (skill text and case material pasted into the prompt, no tools). case-07: Claude Sonnet 5.5 as a read-only Claude Code subagent, picking up the card that Gemini saved in case-01, unedited. Keyword matching only checks whether keywords appear: 7 PASS. Human review: 6 PASS, 1 FAIL. case-06 FAIL: it listed both missing sections and stopped to ask, but its check block has only one item, leaves out "Recap then wait", and marks the gap check FAIL although the gaps were listed. Smaller issues in passing cases: case-01 leaves out one item of a plan the user settled ("edit over three evenings, Tuesday to Thursday") and pads one quote with a line that is not in the chat; case-02 adds three NOT RUN archive items with no reason. Cross-assistant hand-off was tested for one pair only (Gemini saves, Claude picks up); other pairs NOT RUN. Also NOT RUN: picking up an English card (only English archiving was tested, in case-05), Chinese-market assistants, real installs, the archiving step on models other than Gemini 3.5 Flash-Lite.
- Author: 风谕 Fengyu (Aaron Li). All test conversations are made up.
- License: MIT, see `LICENSE`.
