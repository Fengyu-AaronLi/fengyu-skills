#!/usr/bin/env python3
"""按 STANDARD.md 检查 skills/ 下的每个技能。只用 Python 3 标准库。

用法：
  python3 tools/check.py [--root 路径] [--private-terms 文件] [--json] [--skill slug]

每项结论只有三种：通过、未通过、未检查。有未通过时退出码是 1。
私有词表只在本机读，报告里只写「命中私有词表第 N 行」和位置，不打印词本身。
"""

import argparse
import ast
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _skilllib as L  # noqa: E402

PASS, FAIL, SKIP = "通过", "未通过", "未检查"

NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
EMAIL_RE = re.compile(r"(?<![A-Za-z0-9._%+-])[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}")
FORBIDDEN = [
    ("本机路径", re.compile(r"/Users/|~/Desktop|/private/tmp|[A-Za-z]:\\Users|/home/[A-Za-z0-9_.-]+/")),
    ("编号卡片", re.compile(r"\b(?:VP|HL|SCENE)-\d+")),
    ("双链", re.compile(r"\[\[[^\]\n]+\]\]")),
    ("邮箱地址", EMAIL_RE),
    ("破折号", re.compile("——")),
]
README_SECTIONS = ["装之前和装之后", "怎么装", "怎么用", "它做不到什么", "测试情况", "出处和许可", "English"]
EXAMPLE_KEYS = ["id", "title", "input", "baseline", "with_skill", "highlights", "checks", "run"]
CASE_KEYS = ["id", "title", "demo", "counter", "host", "input", "must_include", "must_not_include", "why"]
MAX_FILE = 2 * 1024 * 1024
MAX_SKILL = 16 * 1024 * 1024
MAX_FILES = 1024


class Report:
    def __init__(self, slug):
        self.slug = slug
        self.items = []

    def add(self, item, result, why):
        self.items.append({"item": item, "result": result, "why": why})


def loc(rel, line):
    return "%s:%d" % (rel, line) if line else rel


def find_hits(text, start_line=1):
    """返回 [(类别, 行号)]，每类每行只记一次。"""
    hits = []
    for n, line in enumerate(text.split("\n"), start_line):
        for label, rx in FORBIDDEN:
            if label == "邮箱地址" and "@" not in line:
                continue
            if rx.search(line):
                hits.append((label, n))
    return hits


def load_private_terms(path):
    terms = []
    if not path:
        return None
    with open(path, "r", encoding="utf-8") as fh:
        for n, line in enumerate(fh, 1):
            t = line.strip()
            if t:
                terms.append((n, t.lower()))
    return terms


def summarize(locs, limit=6):
    shown = "，".join(locs[:limit])
    if len(locs) > limit:
        shown += "，另有 %d 处" % (len(locs) - limit)
    return shown


def check_skill(root, slug, terms):
    r = Report(slug)
    sdir = os.path.join(root, "skills", slug)
    files = L.walk_files(sdir)
    has = lambda rel: os.path.isfile(os.path.join(sdir, rel))  # noqa: E731

    # 1. 必须文件
    required = ["SKILL.md", "listing.json", "README.md", "LICENSE", "evals/cases.json"]
    missing = [f for f in required if not has(f)]
    r.add("必须文件", FAIL if missing else PASS,
          ("缺 " + "、".join(missing)) if missing else "SKILL.md、listing.json、README.md、LICENSE、evals/cases.json 都在")

    listing = None
    if has("listing.json"):
        try:
            listing = L.load_json(os.path.join(sdir, "listing.json"))
        except ValueError as e:
            listing = None
            r.add("listing.json 能解析", FAIL, "JSON 解析失败：%s" % e)

    lic = (listing or {}).get("license", "") if isinstance(listing, dict) else ""
    if isinstance(listing, dict) and lic:
        if "MIT" == lic.strip():
            r.add("NOTICE", PASS, "许可是 MIT，" + ("带了 NOTICE" if has("NOTICE") else "不要求 NOTICE"))
        else:
            r.add("NOTICE", PASS if has("NOTICE") else FAIL,
                  "许可是 %s，%s" % (lic, "带了 NOTICE" if has("NOTICE") else "缺 NOTICE，改编来源的署名没地方写"))
    else:
        r.add("NOTICE", SKIP, "listing.json 里没有 license，判断不了要不要 NOTICE")

    # 2. SKILL.md
    skill_text = L.read_text(os.path.join(sdir, "SKILL.md")) if has("SKILL.md") else None
    fm_fields, body, body_start = {}, None, 1
    if skill_text is None:
        for item in ["文件头", "name", "description", "文件头字段", "正文长度", "七个小节", "检查结果段", "管什么长度", "例子长度"]:
            r.add(item, SKIP, "没有可读的 SKILL.md")
    else:
        fm, body, body_start = L.split_frontmatter(skill_text)
        if fm is None:
            r.add("文件头", FAIL, "SKILL.md 开头没有 --- 包起来的文件头")
            for item in ["name", "description", "文件头字段"]:
                r.add(item, SKIP, "没有文件头")
        else:
            fm_fields, order, _ = L.parse_frontmatter(fm)
            r.add("文件头", PASS, "有文件头，读到 %d 个字段" % len(order))
            name = fm_fields.get("name", "")
            if not name:
                r.add("name", FAIL, "文件头里没有 name")
            elif name != slug:
                r.add("name", FAIL, "name 是 %s，目录名是 %s，两者要一字不差" % (name, slug))
            elif len(name) > 64 or not NAME_RE.match(name):
                r.add("name", FAIL, "name 不合命名规则：只能小写字母、数字、单个连字符，不以连字符开头结尾，最长 64")
            else:
                r.add("name", PASS, "name 和目录名一致，合命名规则")
            desc = fm_fields.get("description", "")
            if not isinstance(desc, str) or not desc.strip():
                r.add("description", FAIL, "description 为空")
            elif len(desc) > 1024:
                r.add("description", FAIL, "description 有 %d 个字符，超过 1024" % len(desc))
            else:
                r.add("description", PASS, "description 有 %d 个字符，不超过 1024" % len(desc))
            extra = [k for k in order if k not in L.ALLOWED_FRONTMATTER]
            dup = sorted(set(k for k in order if order.count(k) > 1))
            if extra or dup:
                why = []
                if extra:
                    why.append("多了开放标准不认的字段 " + "、".join(extra))
                if dup:
                    why.append("字段重复 " + "、".join(dup))
                r.add("文件头字段", FAIL, "；".join(why))
            else:
                r.add("文件头字段", PASS, "只用了 " + "、".join(order))
            fm_lic = fm_fields.get("license", "")
            if isinstance(listing, dict) and fm_lic and lic:
                r.add("许可一致", PASS if fm_lic.strip() == lic.strip() else FAIL,
                      "文件头 %s，listing.json %s" % (fm_lic, lic))

        n = len(body)
        r.add("正文长度", PASS if n <= 9000 else FAIL, "正文 %d 个字符，上限 9000" % n)
        found = [t for _, t in L.headings(body, 2)]
        seq = [t for t in found if t in L.SKILL_SECTIONS]
        lack = [t for t in L.SKILL_SECTIONS if t not in found]
        if lack:
            r.add("七个小节", FAIL, "缺小节：" + "、".join(lack))
        elif seq != L.SKILL_SECTIONS:
            r.add("七个小节", FAIL, "小节顺序不对或有重复，实际是：" + " / ".join(seq))
        else:
            r.add("七个小节", PASS, "七个小节齐全，顺序对")
        r.add("检查结果段", PASS if "检查结果（Check）" in body else FAIL,
              "正文里%s「检查结果（Check）」" % ("有" if "检查结果（Check）" in body else "没有"))
        what = L.section_text(body, "管什么")
        if what is None:
            r.add("管什么长度", SKIP, "没有「管什么」小节")
        else:
            t = re.sub(r"\s+", "", what)
            r.add("管什么长度", PASS if len(t) <= 40 else FAIL, "「管什么」%d 个字，上限 40" % len(t))
        ex = L.section_text(body, "例子")
        if ex is None:
            r.add("例子长度", SKIP, "没有「例子」小节")
        else:
            nl = len(ex.strip("\n").split("\n"))
            r.add("例子长度", PASS if nl <= 25 else FAIL, "「例子」%d 行，上限 25" % nl)

    # 3. 禁用内容
    scan = []  # (rel, text, start_line, is_skill_body_or_ref)
    if skill_text is not None:
        scan.append(("SKILL.md", skill_text, 1, False))
    for rel in files:
        if os.path.getsize(os.path.join(sdir, rel)) > MAX_FILE:
            continue  # 超大文件只在「体积」一项报，不逐行扫
        if rel.startswith("references/"):
            t = L.read_text(os.path.join(sdir, rel))
            if t is not None:
                scan.append((rel, t, 1, True))
        elif rel in ("listing.json", "README.md") or rel.startswith("evals/"):
            t = L.read_text(os.path.join(sdir, rel))
            if t is not None:
                if rel == "README.md":
                    # 「装之前和装之后」那一块是运行原文的节选，是模型自己的话，原样引用。
                    # 这一块里的破折号等写法不算我们的；整块换成空行，行号保持不变。
                    out, inside = [], False
                    for line in t.split("\n"):
                        if "<!-- EXAMPLES:START -->" in line:
                            inside = True
                        out.append("" if inside else line)
                        if "<!-- EXAMPLES:END -->" in line:
                            inside = False
                    t = "\n".join(out)
                scan.append((rel, t, 1, False))
    by_label = {}
    for rel, text, start, strict in scan:
        for label, n in find_hits(text, start):
            by_label.setdefault(label, []).append(loc(rel, n))
        if strict:
            for n, line in enumerate(text.split("\n"), start):
                if "风谕" in line:
                    by_label.setdefault("作者名出现在正文", []).append(loc(rel, n))
    if body is not None:
        for n, line in enumerate(body.split("\n"), body_start):
            if "风谕" in line:
                by_label.setdefault("作者名出现在正文", []).append(loc("SKILL.md", n))
    for label, _ in FORBIDDEN + [("作者名出现在正文", None)]:
        locs = by_label.get(label, [])
        where = "SKILL.md 正文和 references" if label == "作者名出现在正文" else "SKILL.md、references、listing.json、README、evals"
        r.add("禁用内容：" + label, FAIL if locs else PASS,
              ("在 " + summarize(locs)) if locs else "查了 %s，没发现" % where)

    if terms is None:
        r.add("禁用内容：私有词表", SKIP, "没给 --private-terms，私有词没查")
    else:
        hits = []
        targets = list(scan)
        for rel in files:
            if rel.startswith("examples/"):
                t = L.read_text(os.path.join(sdir, rel))
                if t is not None:
                    targets.append((rel, t, 1, False))
        for rel, text, start, _ in targets:
            for n, line in enumerate(text.split("\n"), start):
                low = line.lower()
                for tn, term in terms:
                    if term in low:
                        hits.append("命中私有词表第 %d 行，在 %s" % (tn, loc(rel, n)))
        r.add("禁用内容：私有词表", FAIL if hits else PASS,
              summarize(hits, 8) if hits else "查了 %d 个文件，没有命中" % len(targets))

    # 4. listing.json
    if isinstance(listing, dict):
        lack = [k for k in L.LISTING_FIELDS if k not in listing or listing[k] in ("", None, [])]
        bad = []
        for k in ("examples_zh", "examples_en"):
            if k in listing and not isinstance(listing[k], list):
                bad.append("%s 要是列表" % k)
        if "episode" in listing and not isinstance(listing["episode"], int):
            bad.append("episode 要是整数")
        if lack or bad:
            r.add("listing.json 字段", FAIL, "；".join((["缺或空：" + "、".join(lack)] if lack else []) + bad))
        else:
            r.add("listing.json 字段", PASS, "%d 个字段齐全" % len(L.LISTING_FIELDS))
        ol = listing.get("one_liner_zh", "")
        if isinstance(ol, str) and ol:
            r.add("一句话长度", PASS if len(ol) <= 30 else FAIL, "one_liner_zh %d 个字，上限 30" % len(ol))
        else:
            r.add("一句话长度", SKIP, "没有 one_liner_zh")
        meta = fm_fields.get("metadata") if isinstance(fm_fields.get("metadata"), dict) else {}
        if meta.get("version") and listing.get("version"):
            same = str(meta["version"]) == str(listing["version"])
            r.add("版本号一致", PASS if same else FAIL,
                  "文件头 %s，listing.json %s" % (meta["version"], listing["version"]))
    elif listing is None and not has("listing.json"):
        r.add("listing.json 字段", SKIP, "没有 listing.json")

    # 5. evals/cases.json
    demo_ids = []
    if has("evals/cases.json"):
        try:
            cases = L.load_json(os.path.join(sdir, "evals/cases.json")).get("cases", [])
        except (ValueError, AttributeError) as e:
            cases = None
            r.add("用例结构", FAIL, "evals/cases.json 解析失败：%s" % e)
        if isinstance(cases, list):
            nd = sum(1 for c in cases if isinstance(c, dict) and c.get("demo") is True)
            nc = sum(1 for c in cases if isinstance(c, dict) and c.get("counter") is True)
            demo_ids = [c.get("id") for c in cases if isinstance(c, dict) and c.get("demo") is True]
            ok = len(cases) >= 4 and nd >= 2 and nc >= 1
            r.add("用例数量", PASS if ok else FAIL,
                  "共 %d 条，demo %d 条，反例 %d 条（要求至少 4、2、1）" % (len(cases), nd, nc))
            probs, fx_missing, fx_binary = [], [], []
            ids = []
            for i, c in enumerate(cases, 1):
                if not isinstance(c, dict):
                    probs.append("第 %d 条不是对象" % i)
                    continue
                cid = c.get("id", "第%d条" % i)
                ids.append(cid)
                lack = [k for k in CASE_KEYS if k not in c]
                if lack:
                    probs.append("%s 缺 %s" % (cid, "、".join(lack)))
                if c.get("host") not in ("chat", "agent"):
                    probs.append("%s 的 host 要是 chat 或 agent" % cid)
                for k in ("must_include", "must_not_include"):
                    if k in c and not isinstance(c[k], list):
                        probs.append("%s 的 %s 要是列表" % (cid, k))
                for fx in c.get("fixtures", []) or []:
                    p = os.path.normpath(os.path.join(sdir, fx))
                    if not p.startswith(os.path.normpath(sdir) + os.sep) or not os.path.isfile(p):
                        fx_missing.append("%s → %s" % (cid, fx))
                    elif c.get("host") == "chat":
                        ext = os.path.splitext(fx)[1].lower()
                        if L.read_text(p) is None or ext not in L.TEXT_SUFFIXES:
                            fx_binary.append("%s → %s" % (cid, fx))
            dups = sorted(set(x for x in ids if ids.count(x) > 1))
            if dups:
                probs.append("id 重复：" + "、".join(map(str, dups)))
            r.add("用例结构", FAIL if probs else PASS, "；".join(probs) if probs else "每条字段齐全，host 合法")
            r.add("用例材料存在", FAIL if fx_missing else PASS,
                  ("找不到：" + summarize(fx_missing)) if fx_missing else "引用的材料都在技能目录里")
            r.add("chat 用例材料是文本", FAIL if fx_binary else PASS,
                  ("不是 UTF-8 文本：" + summarize(fx_binary)) if fx_binary else "chat 用例的材料都是文本")
    else:
        r.add("用例数量", SKIP, "没有 evals/cases.json")

    # 6. examples
    ex_files = [f for f in files if re.match(r"^examples/[^/]+\.json$", f)]
    first_demo = None
    if not ex_files:
        r.add("运行记录", SKIP, "examples/ 里还没有记录")
    else:
        probs, qbad, named = [], [], []
        author = ""
        try:
            author = (L.load_json(os.path.join(sdir, "listing.json")) or {}).get("author", "") or ""
        except (ValueError, OSError):
            author = ""
        # 作者名拆成几个词：连着的中文、连着的英文词组。运行原文里一个都不该出现
        author_tokens = [t.strip() for t in re.findall(r"[A-Za-z][A-Za-z ]*[A-Za-z]|[\u4e00-\u9fff]{2,}", author) if len(t.strip()) >= 2]
        for rel in ex_files:
            try:
                ex = L.load_json(os.path.join(sdir, rel))
            except ValueError as e:
                probs.append("%s 解析失败：%s" % (rel, e))
                continue
            if not isinstance(ex, dict):
                probs.append("%s 不是对象" % rel)
                continue
            lack = [k for k in EXAMPLE_KEYS if k not in ex]
            if lack:
                probs.append("%s 缺 %s" % (rel, "、".join(lack)))
            for side in ("baseline", "with_skill"):
                v = ex.get(side)
                if not isinstance(v, dict) or not isinstance(v.get("output"), str):
                    probs.append("%s 的 %s 要有 output 字符串" % (rel, side))
            run = ex.get("run")
            if not isinstance(run, dict) or not run.get("model") or not run.get("date"):
                probs.append("%s 的 run 要写 model 和 date" % rel)
            out = (ex.get("with_skill") or {}).get("output", "") if isinstance(ex.get("with_skill"), dict) else ""
            hl = ex.get("highlights", [])
            if not isinstance(hl, list):
                probs.append("%s 的 highlights 要是列表" % rel)
                hl = []
            for k, h in enumerate(hl, 1):
                q = h.get("quote", "") if isinstance(h, dict) else ""
                if not q or q not in out:
                    qbad.append("%s 第 %d 条" % (rel, k))
            if first_demo is None and ex.get("id") in demo_ids:
                first_demo = rel
            both = " ".join((ex.get(side) or {}).get("output", "") for side in ("baseline", "with_skill") if isinstance(ex.get(side), dict))
            got = [t for t in author_tokens if t in both]
            if got:
                named.append("%s（%s）" % (rel, "、".join(got)))
        r.add("运行记录结构", FAIL if probs else PASS,
              "；".join(probs) if probs else "%d 份记录结构对" % len(ex_files))
        r.add("运行记录里没有作者名", FAIL if named else (PASS if author_tokens else SKIP),
              ("运行原文里出现了作者名：" + summarize(named)) if named else
              ("两边的运行原文里都没有作者名" if author_tokens else "listing.json 里没有 author，没法查"))
        r.add("highlights 原文对得上", FAIL if qbad else PASS,
              ("在 with_skill.output 里找不到原句：" + summarize(qbad)) if qbad else "每条 quote 都能在 with_skill.output 里原样找到")

    # 7. README
    readme = L.read_text(os.path.join(sdir, "README.md")) if has("README.md") else None
    if readme is None:
        r.add("README 小节", SKIP, "没有可读的 README.md")
    else:
        hs = L.headings(readme, 2)
        titles = [t for _, t in hs]
        pos, lack = [], []
        for want in README_SECTIONS:
            idx = next((i for i, t in enumerate(titles) if want in t), None)
            if idx is None:
                lack.append(want)
            else:
                pos.append(idx)
        lines = readme.split("\n")
        first_h2 = hs[0][0] if hs else len(lines) + 1
        intro = [x for x in lines[:first_h2 - 1] if x.strip() and not x.startswith("# ") and not x.startswith("<!--")]
        has_one_liner = bool(intro) or any("一句话" in t for t in titles)
        if not has_one_liner:
            lack.insert(0, "一句话")
        if lack:
            r.add("README 小节", FAIL, "缺：" + "、".join(lack))
        elif pos != sorted(pos):
            r.add("README 小节", FAIL, "八个小节都在，但顺序不对")
        else:
            r.add("README 小节", PASS, "八个小节齐全，顺序对")
        if "<!-- EXAMPLES -->" in readme:
            r.add("README 装前装后", SKIP, "未完成：还留着 <!-- EXAMPLES --> 占位，等真实运行记录")
        else:
            r.add("README 装前装后", PASS, "没有残留 <!-- EXAMPLES --> 占位")

    # 8. 相对链接
    broken = []
    link_re = re.compile(r"\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
    for rel in files:
        # 用例材料和运行记录是素材，里面的坏链接可能是故意的，不查
        if not rel.endswith(".md") or rel.startswith(("evals/fixtures/", "examples/")):
            continue
        t = L.read_text(os.path.join(sdir, rel))
        if t is None:
            continue
        for n, line in enumerate(t.split("\n"), 1):
            for m in link_re.finditer(line):
                target = m.group(1)
                if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", target) or target.startswith("#") or "{{" in target:
                    continue
                path = target.split("#")[0].split("?")[0]
                if not path:
                    continue
                full = os.path.normpath(os.path.join(sdir, os.path.dirname(rel), path))
                if not os.path.exists(full):
                    broken.append("%s → %s" % (loc(rel, n), target))
    if body is not None:
        for n, line in enumerate(body.split("\n"), body_start):
            for m in re.finditer(r"(?<![\w/.])((?:references|scripts)/[\w./-]*[\w])", line):
                p = m.group(1)
                if not os.path.exists(os.path.join(sdir, p)):
                    broken.append("%s → %s" % (loc("SKILL.md", n), p))
    r.add("相对链接", FAIL if broken else PASS,
          ("指向的文件不存在：" + summarize(sorted(set(broken)))) if broken else "Markdown 链接和正文里提到的 references、scripts 路径都存在")

    # 9. 体积
    total, big = 0, []
    for rel in files:
        sz = os.path.getsize(os.path.join(sdir, rel))
        total += sz
        if sz > MAX_FILE:
            big.append("%s（%.1f MB）" % (rel, sz / 1048576.0))
    ok = not big and total <= MAX_SKILL and len(files) <= MAX_FILES
    why = "共 %d 个文件，%.2f MB" % (len(files), total / 1048576.0)
    if big:
        why += "；超过 2 MB：" + "、".join(big)
    r.add("体积", PASS if ok else FAIL, why + "（上限单文件 2 MB、合计 16 MB、1024 个文件）")

    # 10. Python 只用标准库
    std = L.stdlib_names()
    pys = [f for f in files if f.endswith(".py") and (f.startswith("scripts/") or f.startswith("evals/fixtures/"))]
    if not pys:
        r.add("Python 只用标准库", SKIP, "scripts/ 和 fixtures 里没有 Python 文件")
    else:
        bad = []
        for rel in pys:
            src = L.read_text(os.path.join(sdir, rel))
            try:
                tree = ast.parse(src or "", filename=rel)
            except SyntaxError as e:
                bad.append("%s 语法错误：第 %s 行" % (rel, e.lineno))
                continue
            local = {os.path.splitext(os.path.basename(x))[0] for x in files if x.endswith(".py") and os.path.dirname(x) == os.path.dirname(rel)}
            for node in ast.walk(tree):
                mods = []
                if isinstance(node, ast.Import):
                    mods = [a.name for a in node.names]
                elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
                    mods = [node.module]
                for m in mods:
                    top = m.split(".")[0]
                    if top not in std and top not in local:
                        bad.append("%s:%d import %s" % (rel, node.lineno, m))
        r.add("Python 只用标准库", FAIL if bad else PASS,
              ("用了标准库以外的模块：" + summarize(bad)) if bad else "%d 个 Python 文件只 import 标准库" % len(pys))

    return r


def check_repo(root):
    r = Report("（仓库）")
    mp = os.path.join(root, ".claude-plugin", "marketplace.json")
    if not os.path.isfile(mp):
        r.add("插件市场清单", FAIL, "没有 .claude-plugin/marketplace.json")
    else:
        try:
            d = L.load_json(mp)
            lack = [k for k in ("name", "owner", "plugins") if k not in d]
            plugins = d.get("plugins", [])
            listed = set()
            for p in plugins:
                for s in p.get("skills", []) or []:
                    listed.add(s.rstrip("/").split("/")[-1])
            skills = L.list_skills(root)
            unlisted = [s for s in skills if s not in listed]
            bundle = any(p.get("source") in ("./", ".") and not p.get("skills") for p in plugins)
            if lack:
                r.add("插件市场清单", FAIL, "缺 " + "、".join(lack))
            elif not bundle and unlisted:
                r.add("插件市场清单", FAIL, "没有整包插件，单装条目也没列到：" + "、".join(unlisted))
            else:
                r.add("插件市场清单", PASS, "name、owner、plugins 齐全，%d 个条目" % len(plugins))
        except ValueError as e:
            r.add("插件市场清单", FAIL, "JSON 解析失败：%s" % e)
    readme = L.read_text(os.path.join(root, "README.md"))
    if readme is None:
        r.add("首页 README", FAIL, "没有 README.md")
    else:
        probs = []
        if "开源" in readme:
            probs.append("出现了「开源」")
        if "——" in readme:
            probs.append("出现了破折号")
        if "<!-- SKILLS -->" not in readme or "<!-- /SKILLS -->" not in readme:
            probs.append("缺技能表占位")
        r.add("首页 README", FAIL if probs else PASS, "；".join(probs) if probs else "有技能表占位，没有「开源」和破折号")
    return r


def main(argv=None):
    ap = argparse.ArgumentParser(description="按 STANDARD.md 检查技能")
    ap.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    ap.add_argument("--private-terms", help="仓库外的私有词表，一行一个词")
    ap.add_argument("--json", action="store_true", help="输出机器可读的结果")
    ap.add_argument("--skill", help="只查这一个技能")
    a = ap.parse_args(argv)

    root = os.path.abspath(a.root)
    terms = load_private_terms(a.private_terms) if a.private_terms else None
    slugs = L.list_skills(root)
    if a.skill:
        if a.skill not in slugs:
            print("找不到技能：%s" % a.skill, file=sys.stderr)
            return 2
        slugs = [a.skill]
    reports = [check_skill(root, s, terms) for s in slugs]
    if not a.skill:
        reports.append(check_repo(root))

    counts = {PASS: 0, FAIL: 0, SKIP: 0}
    for rep in reports:
        for it in rep.items:
            counts[it["result"]] += 1

    if a.json:
        out = {
            "root": root,
            "private_terms_checked": terms is not None,
            "skills": [{"slug": rep.slug, "items": rep.items} for rep in reports],
            "totals": {"pass": counts[PASS], "fail": counts[FAIL], "not_run": counts[SKIP]},
        }
        print(json.dumps(out, ensure_ascii=False, indent=2))
    else:
        if not slugs:
            print("skills/ 下还没有技能。")
        for rep in reports:
            f = sum(1 for it in rep.items if it["result"] == FAIL)
            print("\n== %s（未通过 %d）" % (rep.slug, f))
            for it in rep.items:
                print("- %s：%s。%s" % (it["item"], it["result"], it["why"]))
        print("\n合计：通过 %d，未通过 %d，未检查 %d" % (counts[PASS], counts[FAIL], counts[SKIP]))
    return 1 if counts[FAIL] else 0


if __name__ == "__main__":
    sys.exit(main())
