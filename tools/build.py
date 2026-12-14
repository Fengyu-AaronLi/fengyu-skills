#!/usr/bin/env python3
"""把 skills/ 下的技能打成安装包，并刷新首页表格、演示页和插件市场清单。只用 Python 3 标准库。

用法：
  python3 tools/build.py [--root 路径] [--steps zip,demo,readme,marketplace]

产出：
  dist/generic/<slug>.zip     通用包，顶层是 <slug>/，{{REPO}} 和 {{REPO_FULL}} 已替换
  dist/workbuddy/<slug>.zip   WorkBuddy 包，SKILL.md 文件头按 WorkBuddy 开放平台的字段改写
  demo/<slug>.html            演示回放页（有模板、有 demo 记录时才生成）
  README.md                   <!-- SKILLS --> 和 <!-- LICENSES --> 之间重新生成
  skills/<slug>/README.md     <!-- EXAMPLES --> 换成装前装后对照（有 demo 记录时）
  .claude-plugin/marketplace.json  插件条目按 skills/ 重新生成

zip 用固定时间戳和固定顺序，同样的输入打出同样的包。
"""

import argparse
import io
import json
import os
import re
import sys
import zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _skilllib as L  # noqa: E402

FIXED_TIME = (1980, 1, 1, 0, 0, 0)
ALL_STEPS = ["zip", "demo", "readme", "marketplace"]


def say(msg):
    print(msg)


def substitute(data, cfg):
    """文本文件里替换 {{REPO}} 和 {{REPO_FULL}}。二进制原样返回。"""
    if b"\x00" in data:
        return data
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        return data
    text = text.replace("{{REPO_FULL}}", cfg.get("repo_full", "{{REPO_FULL}}"))
    text = text.replace("{{REPO}}", cfg.get("repo", "{{REPO}}"))
    return text.encode("utf-8")


def write_zip(path, entries):
    """entries: [(压缩包里的路径, 字节, 是否可执行)]，按路径排序写入。"""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for arc, data, exe in sorted(entries, key=lambda e: e[0]):
            zi = zipfile.ZipInfo(arc, date_time=FIXED_TIME)
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.create_system = 3
            zi.external_attr = ((0o100755 if exe else 0o100644) & 0xFFFF) << 16
            zf.writestr(zi, data)
    with open(path, "wb") as fh:
        fh.write(buf.getvalue())


def yq(value):
    """写成 YAML 双引号字符串。JSON 字符串本身就是合法的 YAML 双引号写法。"""
    return json.dumps(str(value), ensure_ascii=False)


def workbuddy_frontmatter(fields, raw, listing):
    """按 WorkBuddy 开放平台的字段表写文件头。

    依据 https://open.workbuddy.cn/docs/skill 的「Frontmatter 字段」：
    name、display_name、display_name_en、description、description_zh、description_en、
    version、author 必填；examples_zh、examples_en、allowed-tools 可选。
    license、metadata、compatibility 不在它的字段表里，去掉。
    """
    out = ["---"]
    out.append("name: " + yq(fields.get("name", "")))
    out.append("display_name: " + yq(listing.get("display_name_zh", "")))
    out.append("display_name_en: " + yq(listing.get("display_name_en", "")))
    out.append("description: " + yq(fields.get("description", "")))
    out.append("description_zh: " + yq(listing.get("description_zh", "")))
    out.append("description_en: " + yq(listing.get("description_en", "")))
    for key in ("examples_zh", "examples_en"):
        items = listing.get(key) or []
        if items:
            out.append(key + ":")
            out.extend("  - " + yq(x) for x in items)
    out.append("version: " + yq(listing.get("version", "")))
    out.append("author: " + yq(listing.get("author", "")))
    if "allowed-tools" in raw:
        out.extend(raw["allowed-tools"])
    out.append("---")
    return "\n".join(out) + "\n"


def build_zips(root, slug, cfg):
    sdir = os.path.join(root, "skills", slug)
    files = L.walk_files(sdir)
    entries = []
    for rel in files:
        full = os.path.join(sdir, rel)
        with open(full, "rb") as fh:
            data = fh.read()
        exe = os.access(full, os.X_OK) and not rel.endswith((".md", ".json", ".txt"))
        entries.append((slug + "/" + rel, substitute(data, cfg), exe))
    gen = os.path.join(root, "dist", "generic", slug + ".zip")
    write_zip(gen, entries)
    say("  通用包：dist/generic/%s.zip（%d 个文件）" % (slug, len(entries)))

    lp = os.path.join(sdir, "listing.json")
    if not os.path.isfile(lp):
        say("  跳过 WorkBuddy 包：没有 listing.json")
        return
    listing = L.load_json(lp)
    skill = L.read_text(os.path.join(sdir, "SKILL.md")) or ""
    fm, body, _ = L.split_frontmatter(skill)
    if fm is None:
        say("  跳过 WorkBuddy 包：SKILL.md 没有文件头")
        return
    fields, _, raw = L.parse_frontmatter(fm)
    new_skill = workbuddy_frontmatter(fields, raw, listing) + body
    wb = []
    for arc, data, exe in entries:
        if arc == slug + "/SKILL.md":
            data = substitute(new_skill.encode("utf-8"), cfg)
        wb.append((arc, data, exe))
    write_zip(os.path.join(root, "dist", "workbuddy", slug + ".zip"), wb)
    say("  WorkBuddy 包：dist/workbuddy/%s.zip（文件头改成 WorkBuddy 字段）" % slug)


def demo_records(root, slug):
    """返回 (listing, [demo 用例的运行记录])，按用例在 cases.json 里的顺序。"""
    sdir = os.path.join(root, "skills", slug)
    cp = os.path.join(sdir, "evals", "cases.json")
    if not os.path.isfile(cp):
        return []
    try:
        cases = L.load_json(cp).get("cases", [])
    except ValueError:
        return []
    demo_ids = [c.get("id") for c in cases if isinstance(c, dict) and c.get("demo") is True]
    by_id = {}
    exdir = os.path.join(sdir, "examples")
    if os.path.isdir(exdir):
        for f in sorted(os.listdir(exdir)):
            if f.endswith(".json"):
                try:
                    ex = L.load_json(os.path.join(exdir, f))
                except ValueError:
                    continue
                if isinstance(ex, dict) and ex.get("id") in demo_ids and ex.get("id") not in by_id:
                    by_id[ex["id"]] = (f, ex)
    return [by_id[i] for i in demo_ids if i in by_id]


def build_demo(root, slug, cfg):
    tpl = os.path.join(root, "demo", "template.html")
    if not os.path.isfile(tpl):
        say("  跳过演示页：没有 demo/template.html")
        return
    recs = demo_records(root, slug)
    if not recs:
        say("  跳过演示页：examples/ 里还没有 demo 用例的记录")
        return
    html = L.read_text(tpl) or ""
    marker = "/*__DEMO_DATA__*/null"
    if marker not in html:
        say("  跳过演示页：模板里找不到 %s" % marker)
        return
    listing = L.load_json(os.path.join(root, "skills", slug, "listing.json"))
    data = {
        "series": cfg.get("series", ""),
        "episode": listing.get("episode"),
        "slug": slug,
        "display_name_zh": listing.get("display_name_zh", ""),
        "display_name_en": listing.get("display_name_en", ""),
        "one_liner_zh": listing.get("one_liner_zh", ""),
        "install": "npx skills add " + cfg.get("repo", "{{REPO}}"),
        "published": bool(cfg.get("published", False)),
        "cases": [ex for _, ex in recs],
    }
    js = json.dumps(data, ensure_ascii=False, indent=2)
    js = js.replace("</", "<\\/").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
    out = html.replace(marker, js, 1)
    # 模板里的兜底安装命令也换成真地址。
    out = substitute(out.encode("utf-8"), cfg).decode("utf-8")
    path = os.path.join(root, "demo", slug + ".html")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(out)
    say("  演示页：demo/%s.html（%d 个 demo 用例）" % (slug, len(recs)))


def clip(text, rel, limit=12):
    lines = text.rstrip("\n").split("\n")
    head = lines[:limit]
    longest = max([len(m) for m in re.findall(r"`+", "\n".join(head))] + [2])
    fence = "`" * (longest + 1)
    block = [fence + "text"] + head + [fence]
    if len(lines) > limit:
        block.append("（下略，全文见 %s）" % rel)
    return block


def clip_around(text, rel, quotes, limit=14):
    """装了技能那一段：从第一处高亮往前两行开始截。没有高亮就截开头。"""
    lines = text.rstrip("\n").split("\n")
    pos = [text.find(q) for q in quotes if q and text.find(q) >= 0]
    start = 0
    if pos:
        start = max(0, text.count("\n", 0, min(pos)) - 2)
        if start + limit > len(lines):
            start = max(0, len(lines) - limit)
    head = lines[start:start + limit]
    longest = max([len(m) for m in re.findall(r"`+", "\n".join(head))] + [2])
    fence = "`" * (longest + 1)
    block = []
    if start > 0:
        block += ["（上略，全文见 %s）" % rel, ""]
    block += [fence + "text"] + head + [fence]
    if start + limit < len(lines):
        block.append("（下略，全文见 %s）" % rel)
    return block


def examples_snippet(fname, ex):
    rel = "examples/" + fname
    run = ex.get("run") or {}
    base = ex.get("baseline") or {}
    withs = ex.get("with_skill") or {}
    lines = ["<!-- EXAMPLES:START -->"]
    note = "下面两段是 `%s` 的真实运行原文，模型：%s，日期：%s" % (rel, run.get("model") or "未记录", run.get("date") or "未记录")
    if run.get("host"):
        note += "，宿主：%s" % run["host"]
    lines.append(note + "。")
    lines.append("")
    lines.append("**%s**" % (base.get("label") or "没装技能"))
    lines.append("")
    lines += clip(base.get("output", ""), rel)
    lines.append("")
    lines.append("**%s**" % (withs.get("label") or "装了技能"))
    lines.append("")
    quotes = [h.get("quote") for h in (ex.get("highlights") or []) if isinstance(h, dict)]
    lines += clip_around(withs.get("output", ""), rel, quotes)
    lines.append("<!-- EXAMPLES:END -->")
    return "\n".join(lines)


def update_skill_readme(root, slug):
    path = os.path.join(root, "skills", slug, "README.md")
    text = L.read_text(path)
    if text is None:
        say("  跳过技能 README：没有 README.md")
        return
    recs = demo_records(root, slug)
    if not recs:
        say("  技能 README 不动：还没有 demo 记录")
        return
    snippet = examples_snippet(*recs[0])
    block_re = re.compile(r"<!-- EXAMPLES:START -->.*?<!-- EXAMPLES:END -->", re.S)
    if "<!-- EXAMPLES -->" in text:
        new = text.replace("<!-- EXAMPLES -->", snippet, 1)
    elif block_re.search(text):
        new = block_re.sub(lambda m: snippet, text, count=1)
    else:
        say("  技能 README 不动：没有 EXAMPLES 占位")
        return
    if new != text:
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(new)
        say("  技能 README：装前装后换成 examples/%s 的片段" % recs[0][0])
    else:
        say("  技能 README：装前装后已是最新")


def md_cell(s):
    return str(s).replace("|", "\\|").replace("\n", " ")


def collect_listings(root):
    rows = []
    for slug in L.list_skills(root):
        lp = os.path.join(root, "skills", slug, "listing.json")
        if os.path.isfile(lp):
            try:
                rows.append((slug, L.load_json(lp)))
            except ValueError:
                say("  %s 的 listing.json 解析失败，表里跳过" % slug)
    rows.sort(key=lambda r: (r[1].get("episode") if isinstance(r[1].get("episode"), int) else 10 ** 6, r[0]))
    return rows


def replace_between(text, start, end, inner):
    i, j = text.find(start), text.find(end)
    if i < 0 or j < 0 or j < i:
        return None
    return text[: i + len(start)] + "\n" + inner + "\n" + text[j:]


def update_root_readme(root):
    path = os.path.join(root, "README.md")
    text = L.read_text(path)
    if text is None:
        say("跳过首页 README：没有 README.md")
        return
    rows = collect_listings(root)
    table = ["| 期数 Ep. | 中文名 | English | 一句话 | 许可 License |", "| --- | --- | --- | --- | --- |"]
    for slug, li in rows:
        table.append("| %s | [%s](skills/%s/) | %s | %s | %s |" % (
            md_cell(li.get("episode", "")), md_cell(li.get("display_name_zh", slug)), slug,
            md_cell(li.get("display_name_en", "")), md_cell(li.get("one_liner_zh", "")), md_cell(li.get("license", ""))))
    if not rows:
        table.append("| | 还没有技能 | | | |")
    new = replace_between(text, "<!-- SKILLS -->", "<!-- /SKILLS -->", "\n".join(table))
    if new is None:
        say("首页 README：找不到 <!-- SKILLS --> 占位，表格没生成")
        new = text
    else:
        say("首页 README：技能表重新生成（%d 个技能）" % len(rows))

    groups = {}
    for slug, li in rows:
        groups.setdefault(li.get("license", "未写许可"), []).append("`%s`" % slug)
    lic_lines = []
    for lic in sorted(groups):
        note = ""
        if lic.upper().replace("-", " ").startswith("CC BY NC"):
            note = "（公开免费，非商用。署名见各自的 NOTICE）"
        lic_lines.append("- %s%s：%s" % (lic, note, "、".join(groups[lic])))
    if not lic_lines:
        lic_lines.append("- 还没有技能。")
    new2 = replace_between(new, "<!-- LICENSES -->", "<!-- /LICENSES -->", "\n".join(lic_lines))
    if new2 is not None:
        new = new2
        say("首页 README：许可清单重新生成")
    if new != text:
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(new)


def update_marketplace(root, cfg):
    """按 skills/ 重新生成 .claude-plugin/marketplace.json 的插件条目。

    一个整包插件（source 是仓库根，默认扫描 skills/），加上每个技能一个单装插件
    （source 是仓库根，skills 只列这一个目录）。都不带 plugin.json，条目本身就是清单。
    """
    path = os.path.join(root, ".claude-plugin", "marketplace.json")
    if os.path.isfile(path):
        data = L.load_json(path)
    else:
        data = {}
    mp = cfg.get("marketplace", {})
    data.setdefault("name", mp.get("name", "fengyu-skills"))
    # 作者名以 tools/config.json 为准，每次打包都覆盖，免得清单里留着旧署名。
    owner = dict(data.get("owner") or {})
    owner["name"] = mp.get("owner", owner.get("name", "Aaron Li"))
    data["owner"] = owner
    data.setdefault("description", mp.get("description", ""))
    bundle_name = mp.get("bundle", "fengyu-skills-all")
    plugins = [{
        "name": bundle_name,
        "source": "./",
        "description": mp.get("bundle_description", "全部技能 All skills"),
    }]
    for slug, li in collect_listings(root):
        plugins.append({
            "name": slug,
            "source": "./",
            "description": ("%s %s" % (li.get("one_liner_zh", ""), li.get("description_en", ""))).strip(),
            "license": li.get("license", ""),
            "skills": ["./skills/" + slug],
        })
    data["plugins"] = plugins
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=2)
        fh.write("\n")
    say("插件市场清单：.claude-plugin/marketplace.json（整包 1 个，单装 %d 个）" % (len(plugins) - 1))


def main(argv=None):
    ap = argparse.ArgumentParser(description="打包技能、刷新首页和演示页")
    ap.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    ap.add_argument("--steps", default=",".join(ALL_STEPS), help="逗号分隔：" + ",".join(ALL_STEPS))
    a = ap.parse_args(argv)
    root = os.path.abspath(a.root)
    steps = [s.strip() for s in a.steps.split(",") if s.strip()]
    unknown = [s for s in steps if s not in ALL_STEPS]
    if unknown:
        print("不认识的步骤：" + "、".join(unknown), file=sys.stderr)
        return 2
    cfg = L.load_config(root)
    if not cfg:
        say("没有 tools/config.json，{{REPO}} 不替换")
    slugs = [s for s in L.list_skills(root) if os.path.isfile(os.path.join(root, "skills", s, "SKILL.md"))]
    skipped = [s for s in L.list_skills(root) if s not in slugs]
    for s in skipped:
        say("跳过 %s：没有 SKILL.md" % s)
    for slug in slugs:
        say("== %s" % slug)
        # 先改 README 再打包，包里装的是改好的 README。
        if "readme" in steps:
            update_skill_readme(root, slug)
        if "demo" in steps:
            build_demo(root, slug, cfg)
        if "zip" in steps:
            build_zips(root, slug, cfg)
    if "readme" in steps:
        update_root_readme(root)
    if "marketplace" in steps:
        update_marketplace(root, cfg)
    say("完成。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
