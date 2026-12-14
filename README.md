# 风谕的公开技能 Fengyu Skills

这里的每个技能都管一件 AI 默认会糊弄过去的事。每次输出最后都有一段检查结果，只写通过、未通过、未检查。

技能（skill）是一份写给 AI 助手的做事说明，装上以后，你说到相关的事，助手会照着它做。

English: see [English](#english) below.

## 技能表

<!-- SKILLS -->
| 期数 Ep. | 中文名 | English | 一句话 | 许可 License |
| --- | --- | --- | --- | --- |
| 1 | [事实和故事分开](skills/separating-facts-from-stories/) | Separating Facts from Stories | 把一段焦虑的话拆成五栏，只给一件能核实的事 | CC-BY-NC-4.0 |
| 2 | [对话存档](skills/session-archive/) | Session Archive | 把对话存成一张卡片，新对话里接着聊 | MIT |
| 3 | [交付验收](skills/artifact-delivery-gate/) | Artifact Delivery Gate | 说做完之前先拿证据，文件发出去之前先验收 | MIT |
| 4 | [课件复习包](skills/course-study-compiler/) | Course Study Compiler | 把讲义编成带出处的复习包，漏页一眼看见 | MIT |
| 5 | [拆标签](skills/breaking-identity-labels/) | Breaking Identity Labels | 把「我是 X 所以 Y」拆回具体的事，给一个小实验 | CC-BY-NC-4.0 |
| 6 | [投资会诊](skills/invest-council/) | Investment Council | 七个流派席位吵一架，写清分歧和待核实的事实 | MIT |
<!-- /SKILLS -->

## 怎么装

### 1. 用 npx skills（Claude Code、Codex、Cursor 等编程助手）

```bash
npx skills add Fengyu-AaronLi/fengyu-skills
```

它会列出仓库里的技能，让你选装哪几个、装给哪个助手。只装一个可以加 `--skill <技能目录名>`。技能目录名就是 `skills/` 下的文件夹名，比如 `session-archive`。

### 2. 用 Claude Code 插件市场

```bash
claude plugin marketplace add Fengyu-AaronLi/fengyu-skills
claude plugin install fengyu-skills-all@fengyu-skills
```

第二行装上全部技能。只想要其中一个，把 `fengyu-skills-all` 换成技能目录名（`skills/` 下的文件夹名，技能表里中文名链接到的就是它），比如 `claude plugin install session-archive@fengyu-skills`。在对话里也可以输入 `/plugin` 打开同样的界面。

Claude Code 2.1.275 及以后的版本，也可以在对话里一步装好：

```
/plugin install fengyu-skills-all --marketplace Fengyu-AaronLi/fengyu-skills
```

### 3. 上传 zip（WorkBuddy、豆包电脑版、扣子）

到 `dist/` 里下载对应的 zip：

- WorkBuddy 用 `dist/workbuddy/<技能目录名>.zip`，这份的文件头已经按 WorkBuddy 开放平台的字段写好。
- 豆包电脑版、扣子用 `dist/generic/<技能目录名>.zip`。豆包电脑版上传的技能，个人账号只能给自己用。

### 4. 只能聊天的网页版助手

打开技能目录里的 `SKILL.md`，整段贴进对话。每个技能都要求只靠这一个文件、只靠聊天就能走完主流程。

## 许可

每个技能的许可不一样，以技能目录里的 `LICENSE` 为准。根目录的 `LICENSE`（MIT）只管 `tools/`、`demo/` 和不属于某个技能的文件。改编自别人作品的三个技能另有 `NOTICE`，写署名和改动说明。

<!-- LICENSES -->
- CC-BY-NC-4.0（公开免费，非商用。署名见各自的 NOTICE）：`separating-facts-from-stories`、`breaking-identity-labels`
- MIT：`session-archive`、`artifact-delivery-gate`、`course-study-compiler`、`invest-council`
<!-- /LICENSES -->

## 这些技能怎么测的

每个技能的 `evals/cases.json` 里有至少四条测试用例，其中至少一条是不该触发或该转给专业人士的反例。

真实运行记录放在各技能的 `examples/` 里。每份记录把同一个问题分别交给没装技能和装了技能的助手，原文一个字不改地存下来，用的是哪个模型、哪个宿主（运行助手的软件或环境，比如纯聊天的网页、Claude Code）、哪天跑的，都写在记录的 `run` 一项里。还没跑过的技能，测试情况写「未检查」。

这里只说测了什么、在哪里测的、结果是什么，不说「已验证有效」。

## 自己跑检查和打包

只要 Python 3，不用装别的东西。

```bash
# 按 STANDARD.md 检查全部技能，有未通过时退出码是 1
python3 tools/check.py

# 只查一个技能，或者输出 JSON
python3 tools/check.py --skill <技能目录名>
python3 tools/check.py --json

# 打包：生成 dist/ 里的两种 zip、demo/ 里的回放页，刷新这份 README 的技能表和插件市场清单
python3 tools/build.py
```

想往仓库里加技能，先读 [STANDARD.md](STANDARD.md)。

---

# English

Note: the `SKILL.md` files, the reference files and the output of the check scripts are written in Chinese. Each skill's README says which of its test cases were run in English.

Each skill here handles one thing that AI assistants tend to gloss over by default. Every answer ends with a check section, and each check is marked only PASS, FAIL, or NOT RUN, with a short reason.

A skill is a set of instructions for an AI assistant. Once installed, the assistant follows it when you bring up the matching task.

## Skills

The one-line descriptions in the table above are in Chinese. Each skill's own README ends with an English section. The folder names below are the names used in the install commands.

| Folder | Skill | License |
| --- | --- | --- |
| [`separating-facts-from-stories`](skills/separating-facts-from-stories/) | Separating Facts from Stories | CC BY-NC 4.0 |
| [`session-archive`](skills/session-archive/) | Session Archive | MIT |
| [`artifact-delivery-gate`](skills/artifact-delivery-gate/) | Artifact Delivery Gate | MIT |
| [`course-study-compiler`](skills/course-study-compiler/) | Course Study Compiler | MIT |
| [`breaking-identity-labels`](skills/breaking-identity-labels/) | Breaking Identity Labels | CC BY-NC 4.0 |
| [`invest-council`](skills/invest-council/) | Investment Council | MIT |

## Install

1. With `npx skills` (Claude Code, Codex, Cursor and other coding agents):

   ```bash
   npx skills add Fengyu-AaronLi/fengyu-skills
   ```

   Add `--skill <folder-name>` to install just one. The folder name is the skill's folder under `skills/`, for example `session-archive`.

2. With the Claude Code plugin marketplace:

   ```bash
   claude plugin marketplace add Fengyu-AaronLi/fengyu-skills
   claude plugin install fengyu-skills-all@fengyu-skills
   ```

   To install a single skill, replace `fengyu-skills-all` with the skill's folder name, for example `claude plugin install session-archive@fengyu-skills`. On Claude Code 2.1.275 or later you can also do it in one step from the chat: `/plugin install fengyu-skills-all --marketplace Fengyu-AaronLi/fengyu-skills`.

3. Upload a zip to WorkBuddy, Doubao desktop or Coze (AI assistants for the Chinese market). Use `dist/workbuddy/<name>.zip` for WorkBuddy and `dist/generic/<name>.zip` for the others. On Doubao desktop, a skill uploaded from a personal account is available to that account only.

4. Chat-only assistants: paste the whole `SKILL.md` into the conversation. Every skill is written so that its main flow works with that one file and plain chat.

## License

Licenses differ per skill. The `LICENSE` file in each skill folder is authoritative, and the root `LICENSE` (MIT) covers only `tools/`, `demo/` and files outside the skill folders; the three adapted skills also have a `NOTICE` with attribution. `separating-facts-from-stories` and `breaking-identity-labels` are under CC BY-NC 4.0, free for non-commercial use only; the other four are under MIT.

## How the skills are tested

Each skill has at least four test cases in `evals/cases.json`, including at least one negative case where the skill should not trigger or should refer the user to a professional. Real run records are in each skill's `examples/` folder, with the raw output of an assistant without the skill and one with it. The model, host and date of each run are recorded in its `run` field. Skills that have not been run yet are marked NOT RUN. This section only says what was tested, where, and with what result; it does not claim that any skill is proven to work.

## Run the checks and build yourself

Python 3 standard library only, no extra packages. The script output is in Chinese.

```bash
python3 tools/check.py            # check every skill against STANDARD.md; exit code 1 if anything fails
python3 tools/check.py --skill <folder-name>   # check one skill (add --json for JSON output)
python3 tools/build.py            # build zips, demo pages, refresh tables
```
