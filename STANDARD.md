# 这个仓库里每个技能长什么样

这份文件是施工图。往仓库里加技能、改技能，都照它做。`tools/check.py` 按它检查。

## 1. 给谁用，在哪里跑

同一个技能要能在这些地方用：

- Claude Code、Codex、Cursor 这类能跑脚本、能读写文件的编程助手（用 `npx skills add` 或插件市场安装）。
- 腾讯 WorkBuddy、豆包电脑版、扣子这类国内助手（上传 zip 安装）。
- 只能聊天的网页版助手（把 `SKILL.md` 整段贴进去）。

所以有一条硬规矩：**只靠 `SKILL.md` 一个文件、只靠聊天，主流程必须能走完。** 脚本、子代理、读写文件、联网都算加分项，统一写在「宿主差异」一节，没有就降级，不许卡死。

## 2. 目录

```
skills/<slug>/
  SKILL.md          必须。自包含。
  listing.json      必须。上架用的展示信息。
  README.md         必须。给人看的说明，中文在前，English 在后。
  LICENSE           必须。
  NOTICE            有改编来源时必须。
  references/       可选。长清单、席位提示词、检查表。
  scripts/          可选。只用 Python 标准库，跨平台，不联网装依赖。
  evals/cases.json  必须。测试用例。
  evals/fixtures/   可选。用例要用的材料，全部原创或虚构。
  examples/         真实运行记录，由运行脚本写入，不手写。
```

`<slug>` 用小写英文和连字符，和 `SKILL.md` 里的 `name` 一字不差。

## 3. SKILL.md

### 3.1 文件头

只用 Agent Skills 开放标准认的字段：

```yaml
---
name: session-archive
description: 中文一两句，讲清做什么、什么时候用，带上用户会说的话。再跟一句 English，带英文触发词。总长不超过 1024 个字符。
license: MIT
metadata:
  author: "风谕 Fengyu (Aaron Li)"
  version: "1.0.0"
---
```

WorkBuddy 要的 `display_name` 这类字段不写在这里，写在 `listing.json`，打包时由 `tools/build.py` 加进去。

### 3.2 正文

- 正文不超过 9000 个字符。放不下的清单挪到 `references/`，在正文里用相对路径指过去，并写明什么时候才需要读。
- 固定七节，标题一字不改：

```
## 管什么
## 什么时候用
## 怎么做
## 输出格式
## 做不到时怎么说
## 宿主差异
## 例子
```

- 「管什么」一句话，不超过 40 个字。
- 「什么时候用」里同时写「什么时候不用」。触发方式写自然语言，中英各至少两句。斜杠命令可以写，但不能是唯一入口。
- 「怎么做」用编号步骤。每一步写清楚做什么、做到什么算完。
- 「输出格式」给固定模板。小标题中英各一个，写成 `定了什么（Decisions）` 这样。用户用什么语言，就用什么语言回，小标题跟着换。
- 「例子」放一个短例子，不超过 25 行。

### 3.3 全系列共用的结尾

每次输出的最后都有一段检查结果。这是这个仓库所有技能的共同点：

```
检查结果（Check）
- 检查项：通过 / 未通过 / 未检查。一句依据。
```

每项只写这三种结论之一，英文是 PASS / FAIL / NOT RUN。没做的事不许写成做了。拿不到材料、宿主做不到、用户没给信息，都写「未检查」并说明缺什么。每个技能在「做不到时怎么说」一节列出自己固定的检查项，三到五项。

### 3.4 不许出现的东西

- 本机路径、知识库目录、编号卡片（`VP-`、`HL-`、`SCENE-` 这类）、`[[双链]]`。
- 任何真人的私人信息：名字、关系、健康、学校、持仓、客户。作者名只出现在文件头、`LICENSE`、`NOTICE`、`listing.json` 和 README 的出处一节。
- 别的没随包发布的技能名、私有命令名。
- 对某个付费工具或某个模型的硬依赖。可以写「有条件时换一个模型复核」，不能写「必须用某某」。
- 扮演真人。可以用流派、角色、方法的名字。
- 没核到出处的引语和数字。核不到就删。

### 3.5 写法

大白话。不用破折号。不写三个一组的排比句。不造新词。一个术语第一次出现，先用一句话说清它是什么。

## 4. listing.json

```json
{
  "display_name_zh": "对话存档",
  "display_name_en": "Session Archive",
  "one_liner_zh": "一句话，不超过 30 个字，拍视频和首页用",
  "description_zh": "简短中文介绍，两三句",
  "description_en": "A brief English introduction, two or three sentences.",
  "examples_zh": ["用户会说的一句话", "第二句", "第三句"],
  "examples_en": ["what a user would say", "second", "third"],
  "version": "1.0.0",
  "author": "风谕 Fengyu (Aaron Li)",
  "license": "MIT",
  "episode": 2
}
```

## 5. evals/cases.json

```json
{
  "cases": [
    {
      "id": "case-01",
      "title": "这条测什么，一句话",
      "demo": true,
      "counter": false,
      "host": "chat",
      "input": "用户发来的原话。材料太长就放 fixtures，这里写「见附件」。",
      "fixtures": ["evals/fixtures/xxx.md"],
      "must_include": ["输出里必须出现的词或句"],
      "must_not_include": ["输出里不该出现的词或句"],
      "why": "为什么要测这条"
    }
  ]
}
```

- 至少四条。其中两条标 `"demo": true`，拍视频用，要一眼看得出装和没装的差别。
- 至少一条反例，标 `"counter": true`：不该触发，或者该拒绝、该转给专业的人。
- `host` 写 `chat`（只靠聊天能跑）或 `agent`（要跑脚本、读文件）。`chat` 用例的材料必须是文本，运行时会整段贴进提问里。
- `must_include` 和 `must_not_include` 是机械比对用的，写短词，不写长句。
- 材料全部原创或虚构。虚构的公司、人名、数字，在材料开头写明是虚构。

## 6. examples/case-XX.json

由运行脚本写入，记录真实跑出来的原文，一个字不改：

```json
{
  "id": "case-01",
  "title": "",
  "input": "",
  "baseline": { "label": "没装技能", "output": "原文" },
  "with_skill": { "label": "装了技能", "output": "原文" },
  "highlights": [ { "quote": "with_skill.output 里的原句", "note": "这句说明了什么" } ],
  "checks": [ { "item": "必须出现：某词", "result": "通过" } ],
  "run": { "date": "2026-12-12", "model": "", "host": "", "note": "" }
}
```

`highlights` 里的 `quote` 必须能在 `with_skill.output` 里原样找到，`tools/check.py` 会比对。

## 7. 每个技能的 README.md

固定小节，顺序不变：

1. 一句话。
2. 装之前和装之后。引用 `examples/` 里的真实片段，两边各不超过 12 行，注明是哪个模型跑的。
3. 怎么装。四种：`npx skills add {{REPO}}`、Claude Code 插件市场、WorkBuddy 和豆包上传 zip、只能聊天的助手贴 `SKILL.md`。仓库地址一律写 `{{REPO}}`，发布时换成真地址。
4. 怎么用。三句用户会说的话。
5. 它做不到什么。
6. 测试情况。只写通过、未通过、未检查，写清是在哪个模型、哪个宿主上测的。
7. 出处和许可。
8. English。上面内容的短版。

## 8. 许可

- 自己从头做的：MIT。`LICENSE` 版权行写 `Copyright (c) 2026 Aaron Li (风谕)`。
- 改编自别人的：保留对方要求的署名和许可，写进 `NOTICE`。
- `separating-facts-from-stories` 和 `breaking-identity-labels`：CC BY-NC 4.0。`NOTICE` 保留对 dontbesilent 的 dbskill（2026-07-29 的提交 `8282f01`，当时按 CC BY-NC 4.0 发布）的署名。不引用、不改写 dbskill 在 2026-11-02 改许可以后的任何文字。

## 9. 说明文字的红线

README、listing、视频稿都守这几条：

- 不说「已验证有效」。只说测了什么、在哪测的、结果是什么。
- CC BY-NC 的技能说「公开免费，非商用」，不说「开源」。
- 不暗示任何真人或机构背书。
- 投资类只用虚构标的，写明「不构成投资建议」，不给买卖指令和仓位比例。
- 涉及人身安全、医疗、法律的情况，技能要先转给专业的人，不硬做。

## 10. 演示回放页

`demo/template.html` 是一张单文件网页，把 `examples/` 里的真实记录按「没装」和「装了」两栏回放出来，录屏用。模板里有一处占位：

```
window.DEMO = /*__DEMO_DATA__*/null;
```

`tools/build.py` 把它换成下面这个对象，生成 `demo/<slug>.html`：

```json
{
  "series": "风谕的公开技能",
  "episode": 2,
  "slug": "session-archive",
  "display_name_zh": "对话存档",
  "display_name_en": "Session Archive",
  "one_liner_zh": "",
  "install": "npx skills add {{REPO}}",
  "cases": [ "examples/ 里 demo 用例的完整对象" ]
}
```
