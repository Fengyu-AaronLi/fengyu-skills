#!/usr/bin/env python3
"""交付物检查脚本：DOCX、PPTX、XLSX、PDF、Markdown。

只用 Python 3 标准库。Office 文件当 zip 解开读 XML。
PDF 在检测到 poppler 的 pdfinfo、pdffonts、pdftotext、pdftoppm 时调用它们，
没有就把相关项记「未检查」。

用法：
  python3 inspect_artifact.py <文件> [--offline] [--json] [--json-out 路径]
                                     [--render-dir 目录]

  --offline     不联网，外链记未检查
  --json        只打印 JSON
  --json-out    另外把 JSON 写到这个路径
  --render-dir  PDF 逐页转成 PNG 放到这里，方便逐页看图

退出码：0 没有未通过项；1 有未通过项；2 文件打不开或参数错误。
脚本只读，不改原文件。
"""

import argparse
import datetime
import hashlib
import json
import os
import posixpath
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import urllib.error
import urllib.parse
import urllib.request
import zipfile
import xml.etree.ElementTree as ET

PASS, FAIL, NOT_RUN = "PASS", "FAIL", "NOT RUN"
ZH = {PASS: "通过", FAIL: "未通过", NOT_RUN: "未检查"}

PLACEHOLDER_PATTERNS = [
    r"单击此处添加", r"点击此处添加", r"单击以添加", r"单击此处编辑",
    r"(?i:click to add)", r"(?i:click to edit)", r"(?i:click here to)",
    r"(?i:lorem ipsum)",
    # 不用 \b：Python 把汉字算成单词字符，「计划TODO」用 \b 抓不到
    r"(?<![A-Za-z])(?:TODO|TBD|FIXME)(?![A-Za-z])",
    # 单独的 XXX 或 XXX 加数字；不抓 XXXL 这类正常文字
    r"(?<![A-Za-z])XXX(?![A-Za-z])",
    r"待补充", r"待填写", r"待定稿", r"此处填写", r"(?i:\[placeholder\])",
    r"\{\{[^}]{0,40}\}\}",
]
PLACEHOLDER_RE = re.compile("|".join(PLACEHOLDER_PATTERNS))

# 生成库和转换工具的名字，不会是真人名，出现在哪个属性里都算留着工具名
TOOL_NAMES = [
    "python-docx", "python-pptx", "openpyxl", "xlsxwriter", "docx.js",
    "pptxgenjs", "libreoffice", "openoffice", "apache poi", "aspose",
    "un-named", "reportlab", "pandoc", "wkhtmltopdf",
]
# AI 产品名。出现在生成工具字段（Application、Creator、Producer）里算未通过；
# 出现在作者这类人名字段里，只有整个值就是产品名才算未通过，
# 只是包含（比如真人名字里正好有 Claude）只给提示。
AI_NAMES = ["claude", "openai", "chatgpt", "gpt-", "codex", "gemini",
            "copilot", "anthropic"]
AI_WHOLE_RE = re.compile(
    r"^(?:claude(?: code| ai)?|chatgpt|openai|codex|gemini(?: [\d.]+\w*)?|"
    r"(?:microsoft |github )?copilot|anthropic|gpt-?\d[\w.\-]*)$", re.I)


def tool_name_problem(field, value, generator_field):
    """返回 (问题, 提示)。都可能是 None。"""
    low = value.lower().strip()
    if not low:
        return None, None
    for t in TOOL_NAMES:
        if t in low:
            return "%s 是「%s」，留着工具名 %s" % (field, value, t), None
    for t in AI_NAMES:
        if t in low:
            if generator_field or AI_WHOLE_RE.match(low):
                return "%s 是「%s」，留着工具名 %s" % (field, value, t), None
            return None, "提示：%s 是「%s」，里面有 %s，可能是真人名字，请自己确认" % (
                field, value, t)
    return None, None

COMMON_FONTS = {
    "arial", "calibri", "calibri light", "cambria", "cambria math",
    "times new roman", "helvetica", "helvetica neue", "aptos", "aptos display",
    "segoe ui", "verdana", "tahoma", "georgia", "courier new", "consolas",
    "symbol", "wingdings", "simsun", "宋体", "nsimsun", "新宋体", "simhei", "黑体",
    "microsoft yahei", "微软雅黑", "dengxian", "等线", "dengxian light",
    "等线 light", "kaiti", "楷体", "fangsong", "仿宋", "pingfang sc",
    "pingfang tc", "songti sc", "heiti sc", "hiragino sans gb", "ms gothic",
    "ms mincho", "yu gothic", "malgun gothic", "noto sans", "noto serif",
    "noto sans cjk sc", "source han sans sc", "mingliu", "pmingliu",
    "microsoft jhenghei", "微軟正黑體", "新細明體",
}

NS = {
    "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "s": "http://schemas.openxmlformats.org/spreadsheetml/2006/main",
    "rel": "http://schemas.openxmlformats.org/package/2006/relationships",
    "cp": "http://schemas.openxmlformats.org/package/2006/metadata/core-properties",
    "dc": "http://purl.org/dc/elements/1.1/",
    "dcterms": "http://purl.org/dc/terms/",
    "ep": "http://schemas.openxmlformats.org/officeDocument/2006/extended-properties",
}


def q(prefix, tag):
    return "{%s}%s" % (NS[prefix], tag)


class Report(object):
    def __init__(self, path):
        self.path = path
        self.info = {}
        self.counts = {}
        self.checks = []

    def add(self, cid, name, status, evidence):
        if isinstance(evidence, str):
            evidence = [evidence]
        self.checks.append({"id": cid, "name": name, "status": status,
                            "evidence": evidence})

    def overall(self):
        sts = [c["status"] for c in self.checks]
        if FAIL in sts:
            return FAIL
        if NOT_RUN in sts:
            return NOT_RUN
        return PASS


def file_info(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    st = os.stat(path)
    mtime = datetime.datetime.fromtimestamp(st.st_mtime).astimezone()
    return {"path": os.path.abspath(path), "bytes": st.st_size,
            "sha256": h.hexdigest(), "modified_at": mtime.isoformat()}


def detect_format(path):
    ext = os.path.splitext(path)[1].lower().lstrip(".")
    if ext in ("docx", "docm", "dotx"):
        return "docx"
    if ext in ("pptx", "pptm", "potx"):
        return "pptx"
    if ext in ("xlsx", "xlsm", "xltx"):
        return "xlsx"
    if ext == "pdf":
        return "pdf"
    if ext in ("md", "markdown"):
        return "md"
    with open(path, "rb") as f:
        head = f.read(8)
    if head.startswith(b"%PDF"):
        return "pdf"
    if head.startswith(b"PK"):
        try:
            with zipfile.ZipFile(path) as z:
                names = set(z.namelist())
            if "word/document.xml" in names:
                return "docx"
            if "ppt/presentation.xml" in names:
                return "pptx"
            if "xl/workbook.xml" in names:
                return "xlsx"
        except zipfile.BadZipFile:
            pass
    return "unknown"


def find_placeholders(text):
    hits = []
    for m in PLACEHOLDER_RE.finditer(text):
        start = max(0, m.start() - 15)
        snippet = text[start:m.end() + 15].replace("\n", " ")
        hits.append((m.group(0), snippet))
    return hits


# ---------------------------------------------------------------- 外链

_net_state = {}


def network_available():
    if "ok" not in _net_state:
        try:
            socket.setdefaulttimeout(4)
            socket.getaddrinfo("example.com", 443)
            _net_state["ok"] = True
        except Exception:
            _net_state["ok"] = False
    return _net_state["ok"]


def check_url(url, timeout=6):
    """返回 (状态, 说明)。状态是 ok、dead、unknown。"""
    host = urllib.parse.urlparse(url).hostname
    if not host:
        return "dead", "网址没有主机名"
    try:
        socket.getaddrinfo(host, 443)
    except Exception:
        if network_available():
            return "dead", "域名解析不到"
        return "unknown", "没有网络"
    headers = {"User-Agent": "artifact-delivery-gate/1.0 (link check)"}
    for method in ("HEAD", "GET"):
        try:
            req = urllib.request.Request(url, method=method, headers=headers)
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return "ok", "%s %s" % (method, resp.status)
        except urllib.error.HTTPError as e:
            if e.code in (405, 403, 429, 501) and method == "HEAD":
                continue
            if e.code in (404, 410):
                return "dead", "%s 返回 %s" % (method, e.code)
            if e.code in (401, 403, 429):
                return "unknown", ("%s 返回 %s，站点拒绝脚本访问，请在浏览器点一次"
                                   % (method, e.code))
            if e.code >= 400:
                return "unknown", "%s 返回 %s，可能是临时故障，请在浏览器点一次" % (
                    method, e.code)
            return "ok", "%s %s" % (method, e.code)
        except Exception as e:  # 超时、证书、连接被拒
            return "unknown", "%s 失败：%s" % (method, type(e).__name__)
    return "unknown", "HEAD 和 GET 都没拿到结果"


def link_check(rep, urls, offline):
    urls = sorted(set(urls))
    rep.counts["external_links"] = len(urls)
    if not urls:
        rep.add("external_links", "外部链接", PASS, "文件里没有外部链接")
        return
    listing = ["链接：" + u for u in urls]
    if offline:
        rep.add("external_links", "外部链接", NOT_RUN,
                ["按 --offline 没有联网检查"] + listing)
        return
    dead, unknown, ok = [], [], []
    for u in urls:
        if not u.lower().startswith(("http://", "https://")):
            ok.append("%s（不是网页链接，没检查）" % u)
            continue
        st, why = check_url(u)
        {"ok": ok, "dead": dead, "unknown": unknown}[st].append("%s：%s" % (u, why))
    ev = ["死链 " + x for x in dead] + ["没查成 " + x for x in unknown] + \
         ["可访问 " + x for x in ok]
    if dead:
        rep.add("external_links", "外部链接", FAIL, ev)
    elif unknown:
        rep.add("external_links", "外部链接", NOT_RUN, ev)
    else:
        rep.add("external_links", "外部链接", PASS, ev)


# ---------------------------------------------------------------- OOXML 公共


def read_xml(z, name):
    return ET.fromstring(z.read(name))


def rels_path(part):
    d, b = posixpath.split(part)
    return posixpath.join(d, "_rels", b + ".rels")


def load_rels(z, part, names):
    rp = rels_path(part)
    out = []
    if rp not in names:
        return out
    root = read_xml(z, rp)
    base = posixpath.dirname(part)
    for r in root.findall(q("rel", "Relationship")):
        target = r.get("Target", "")
        external = r.get("TargetMode") == "External"
        if external:
            resolved = target
        elif target.startswith("/"):
            resolved = target.lstrip("/")
        else:
            resolved = posixpath.normpath(posixpath.join(base, target))
        out.append({"id": r.get("Id"), "type": r.get("Type", "").rsplit("/", 1)[-1],
                    "target": target, "resolved": resolved, "external": external})
    return out


def ooxml_common(rep, z, names, offline):
    # 1. 每个 XML 部件都能解析
    bad = []
    for n in names:
        if n.endswith(".xml") or n.endswith(".rels"):
            try:
                read_xml(z, n)
            except ET.ParseError as e:
                bad.append("%s：%s" % (n, e))
    if "[Content_Types].xml" not in names:
        bad.append("缺少 [Content_Types].xml")
    rep.add("parser_open", "解析打开", FAIL if bad else PASS,
            bad or ["zip 和全部 %d 个 XML 部件都能解析" % sum(
                1 for n in names if n.endswith((".xml", ".rels")))])
    if bad:
        return None

    # 2. 关系：内部目标在不在，外链收集
    all_rels = {}
    for n in names:
        if not n.endswith(".rels"):
            continue
        d, b = posixpath.split(n)
        if posixpath.basename(d) != "_rels":
            continue
        owner = posixpath.join(posixpath.dirname(d), b[:-5]) if b != ".rels" else ""
        all_rels[owner] = load_rels(z, owner, names) if owner else _root_rels(z)
    missing_img, missing_other, ext_links, ext_other = [], [], [], []
    image_count = 0
    for owner, rels in all_rels.items():
        for r in rels:
            if r["external"]:
                if r["type"] == "hyperlink":
                    ext_links.append(r["target"])
                else:
                    ext_other.append("%s 引用外部 %s：%s" % (owner, r["type"], r["target"]))
                continue
            if r["type"] == "image":
                image_count += 1
            if r["resolved"] not in names:
                (missing_img if r["type"] == "image" else missing_other).append(
                    "%s 的 %s 指向 %s，包里没有" % (owner or "包根", r["id"], r["resolved"]))
    rep.counts["images"] = image_count
    if missing_img:
        rep.add("images", "图片引用", FAIL, missing_img)
    else:
        rep.add("images", "图片引用", PASS,
                "%d 处图片引用都能在包里找到" % image_count if image_count else "没有图片")
    if missing_other:
        rep.add("package_rels", "包内引用", FAIL, missing_other)
    else:
        rep.add("package_rels", "包内引用", PASS, "全部内部关系都能解析到包里的部件")
    if ext_other:
        rep.info["external_dependencies"] = ext_other

    # 3. 文档属性
    props = {}
    if "docProps/core.xml" in names:
        core = read_xml(z, "docProps/core.xml")
        for key, tag in (("author", q("dc", "creator")),
                         ("last_modified_by", q("cp", "lastModifiedBy")),
                         ("title", q("dc", "title")),
                         ("description", q("dc", "description")),
                         ("created", q("dcterms", "created")),
                         ("modified", q("dcterms", "modified"))):
            el = core.find(tag)
            props[key] = (el.text or "").strip() if el is not None else ""
    if "docProps/app.xml" in names:
        app = read_xml(z, "docProps/app.xml")
        for key, tag in (("application", "Application"), ("company", "Company"),
                         ("pages_cached", "Pages"), ("slides_cached", "Slides")):
            el = app.find(q("ep", tag))
            props[key] = (el.text or "").strip() if el is not None else ""
    rep.info["properties"] = props
    problems, hints = [], []
    for key in ("author", "last_modified_by", "application", "description", "company"):
        prob, hint = tool_name_problem(key, props.get(key, ""), key == "application")
        if prob:
            problems.append(prob)
        if hint:
            hints.append(hint)
    if not props.get("author"):
        problems.append("作者（dc:creator）是空的")
    if props.get("created", "").startswith("2013-"):
        problems.append("创建时间是 %s，像是生成库自带模板的日期" % props["created"])
    shown = ["%s=%s" % (k, v) for k, v in props.items() if v and not k.endswith("cached")]
    rep.add("properties", "文档属性", FAIL if problems else PASS,
            problems + hints + (["属性：" + "；".join(shown)] if shown else ["没有读到属性"]))
    return ext_links


def _root_rels(z):
    root = read_xml(z, "_rels/.rels")
    out = []
    for r in root.findall(q("rel", "Relationship")):
        target = r.get("Target", "")
        external = r.get("TargetMode") == "External"
        out.append({"id": r.get("Id"), "type": r.get("Type", "").rsplit("/", 1)[-1],
                    "target": target, "resolved": target.lstrip("/"),
                    "external": external})
    return out


def font_check(rep, used, embedded, where_note):
    used = {f for f in used if f and not f.startswith("+")}
    embedded = {f.lower() for f in embedded}
    rep.info["fonts_used"] = sorted(used)
    not_emb = sorted(f for f in used if f.lower() not in embedded)
    rare = [f for f in not_emb if f.lower() not in COMMON_FONTS]
    ev = ["用到的字体：" + ("、".join(sorted(used)) if used else "没有显式写字体")]
    if embedded:
        ev.append("内嵌的字体：" + "、".join(sorted(embedded)))
    if not_emb:
        ev.append("用到但没内嵌：" + "、".join(not_emb) + "。换一台没装这些字体的电脑，版面可能变样")
    if rare:
        ev.insert(0, "少见字体没内嵌：" + "、".join(rare) + "，对方电脑大概率没有")
        rep.add("fonts", "字体", FAIL, ev)
    else:
        ev.append(where_note)
        rep.add("fonts", "字体", PASS, ev)


def placeholder_check(rep, located_texts):
    hits = []
    for loc, text in located_texts:
        for word, snip in find_placeholders(text):
            hits.append("%s：「%s」（上下文：%s）" % (loc, word, snip.strip()))
    if hits:
        rep.add("placeholders", "占位符残留", FAIL, hits)
    else:
        rep.add("placeholders", "占位符残留", PASS, "没找到占位符和待办字样")


def visual_not_run(rep, what):
    rep.add("visual", "逐页外观", NOT_RUN,
            "这个脚本不渲染 %s。文字溢出、错位、裁切这类问题这次没法确认；"
            "要确认，请用 Office、WPS 或 LibreOffice 导出 PDF 后再跑本脚本，或者逐页截图看。" % what)


# ---------------------------------------------------------------- DOCX


def para_texts(root, ns_prefix):
    out = []
    for p in root.iter(q(ns_prefix, "p")):
        t = "".join(x.text or "" for x in p.iter(q(ns_prefix, "t")))
        out.append(t)
    return out


def comment_anchors(doc):
    """按文档顺序读 commentRangeStart 和 commentRangeEnd 之间的文字。"""
    start_tag, end_tag = q("w", "commentRangeStart"), q("w", "commentRangeEnd")
    t_tag, id_attr = q("w", "t"), q("w", "id")
    open_ids, buf, done = [], {}, {}
    for el in doc.iter():
        if el.tag == start_tag:
            cid = el.get(id_attr)
            open_ids.append(cid)
            buf[cid] = []
        elif el.tag == end_tag:
            cid = el.get(id_attr)
            if cid in buf:
                done[cid] = "".join(buf.pop(cid)).strip()
                open_ids.remove(cid)
        elif el.tag == t_tag and open_ids:
            for cid in open_ids:
                buf[cid].append(el.text or "")
    return done


def inspect_docx(rep, z, names, offline):
    ext_links = ooxml_common(rep, z, names, offline)
    if ext_links is None:
        return
    doc = read_xml(z, "word/document.xml")
    paras = para_texts(doc, "w")
    body_text = [t for t in paras if t.strip()]
    rep.counts["paragraphs"] = len(paras)
    rep.counts["non_empty_paragraphs"] = len(body_text)
    rep.counts["tables"] = sum(1 for _ in doc.iter(q("w", "tbl")))
    pages_cached = rep.info.get("properties", {}).get("pages_cached")
    rep.counts["pages"] = "未知（页数要渲染后才能定；属性里缓存的是 %s）" % (
        pages_cached or "空")
    if not body_text:
        rep.add("empty", "空白内容", FAIL, "正文没有任何文字")
    else:
        rep.add("empty", "空白内容", PASS,
                "正文有 %d 个非空段落。空白页要渲染后才能确认" % len(body_text))

    located = [("正文第 %d 段" % (i + 1), t) for i, t in enumerate(paras) if t.strip()]
    for n in sorted(names):
        if re.match(r"word/(header|footer|footnotes|endnotes)\d*\.xml$", n):
            located += [(n, t) for t in para_texts(read_xml(z, n), "w") if t.strip()]
    placeholder_check(rep, located)

    # 批注、修订、隐藏文字
    found = []
    if "word/comments.xml" in names:
        anchors = comment_anchors(doc)
        cm = read_xml(z, "word/comments.xml")
        for c in cm.findall(q("w", "comment")):
            cid = c.get(q("w", "id"))
            txt = "".join(x.text or "" for x in c.iter(q("w", "t")))
            where = anchors.get(cid)
            found.append("批注 id=%s 作者=%s：%s（批注挂在：%s）" % (
                cid, c.get(q("w", "author")), txt,
                "「%s」" % where if where else "正文里没找到批注范围"))
    rev = {}
    for tag in ("ins", "del", "moveFrom", "moveTo", "rPrChange", "pPrChange"):
        k = sum(1 for _ in doc.iter(q("w", tag)))
        if k:
            rev[tag] = k
    if rev:
        found.append("修订痕迹：" + "、".join("%s %d 处" % kv for kv in rev.items()))
    vanish = sum(1 for _ in doc.iter(q("w", "vanish")))
    if vanish:
        found.append("隐藏文字 %d 处（w:vanish）" % vanish)
    rep.counts["comments"] = sum(1 for x in found if x.startswith("批注"))
    rep.add("leftovers", "批注、修订、隐藏内容", FAIL if found else PASS,
            found or "没有批注、修订痕迹和隐藏文字")

    # 字体
    used, embedded = set(), set()
    for part in ("word/document.xml", "word/styles.xml", "word/numbering.xml"):
        if part in names:
            for rf in read_xml(z, part).iter(q("w", "rFonts")):
                for attr in ("ascii", "hAnsi", "eastAsia", "cs"):
                    v = rf.get(q("w", attr))
                    if v:
                        used.add(v)
    if "word/fontTable.xml" in names:
        ft = read_xml(z, "word/fontTable.xml")
        for f in ft.findall(q("w", "font")):
            for tag in ("embedRegular", "embedBold", "embedItalic", "embedBoldItalic"):
                if f.find(q("w", tag)) is not None:
                    embedded.add(f.get(q("w", "name")))
    theme_fonts(z, names, "word/theme/theme1.xml", used)
    font_check(rep, used, embedded, "没有显式写字体的文字跟随主题或软件默认字体")
    link_check(rep, ext_links, offline)
    visual_not_run(rep, "DOCX")


def theme_fonts(z, names, part, used):
    if part not in names:
        return
    th = read_xml(z, part)
    for tag in ("latin", "ea"):
        for el in th.iter(q("a", tag)):
            v = el.get("typeface")
            if v:
                used.add(v)


# ---------------------------------------------------------------- PPTX


def inspect_pptx(rep, z, names, offline):
    ext_links = ooxml_common(rep, z, names, offline)
    if ext_links is None:
        return
    pres = read_xml(z, "ppt/presentation.xml")
    prels = {r["id"]: r for r in load_rels(z, "ppt/presentation.xml", names)}
    order = []
    lst = pres.find(q("p", "sldIdLst"))
    if lst is not None:
        for s in lst.findall(q("p", "sldId")):
            rid = s.get(q("r", "id"))
            if rid in prels:
                order.append(prels[rid]["resolved"])
    rep.counts["slides"] = len(order)
    if not order:
        rep.add("empty", "空幻灯片", FAIL, "演示文稿里没有幻灯片")
    empties, hidden, located, used = [], [], [], set()
    for i, part in enumerate(order, 1):
        sld = read_xml(z, part)
        texts = [t for t in para_texts(sld, "a") if t.strip()]
        pics = sum(1 for _ in sld.iter(q("p", "pic")))
        frames = sum(1 for _ in sld.iter(q("p", "graphicFrame")))
        if not texts and not pics and not frames:
            empties.append("第 %d 张（%s）没有文字、图片、表格或图表" % (i, part))
        if sld.get("show") == "0":
            hidden.append("第 %d 张是隐藏幻灯片" % i)
        located += [("第 %d 张幻灯片" % i, t) for t in texts]
        for tag in ("latin", "ea", "cs"):
            for el in sld.iter(q("a", tag)):
                if el.get("typeface"):
                    used.add(el.get("typeface"))
        notes = [r for r in load_rels(z, part, names) if r["type"] == "notesSlide"]
        for r in notes:
            if r["resolved"] in names:
                nt = [t for t in para_texts(read_xml(z, r["resolved"]), "a") if t.strip()]
                located += [("第 %d 张的备注" % i, t) for t in nt]
    if order:
        rep.add("empty", "空幻灯片", FAIL if empties else PASS,
                empties or "%d 张幻灯片都有内容" % len(order))
    placeholder_check(rep, located)

    found = list(hidden)
    comment_parts = [n for n in names if re.match(r"ppt/(comments|modernComment).*\.xml$", n)
                     or re.match(r"ppt/comments/.*\.xml$", n)]
    for n in sorted(comment_parts):
        texts = []
        try:
            for el in read_xml(z, n).iter():
                if el.tag.endswith("}text") or el.tag.endswith("}t"):
                    if el.text and el.text.strip():
                        texts.append(el.text.strip())
        except ET.ParseError:
            pass
        found.append("批注部件：%s%s" % (n, "，内容：" + "；".join(texts) if texts else ""))
    rep.add("leftovers", "批注、隐藏幻灯片", FAIL if found else PASS,
            found or "没有批注和隐藏幻灯片")

    for n in names:
        if re.match(r"ppt/(slideLayouts|slideMasters)/[^/]+\.xml$", n):
            for tag in ("latin", "ea"):
                for el in read_xml(z, n).iter(q("a", tag)):
                    if el.get("typeface"):
                        used.add(el.get("typeface"))
    for n in names:
        if re.match(r"ppt/theme/theme\d+\.xml$", n):
            theme_fonts(z, names, n, used)
    embedded = set()
    efl = pres.find(q("p", "embeddedFontLst"))
    if efl is not None:
        for ef in efl.findall(q("p", "embeddedFont")):
            f = ef.find(q("p", "font"))
            if f is not None and f.get("typeface"):
                embedded.add(f.get("typeface"))
    font_check(rep, used, embedded, "主题字体以 + 开头的引用已跳过")
    link_check(rep, ext_links, offline)
    visual_not_run(rep, "PPTX")


# ---------------------------------------------------------------- XLSX


def inspect_xlsx(rep, z, names, offline):
    ext_links = ooxml_common(rep, z, names, offline)
    if ext_links is None:
        return
    wb = read_xml(z, "xl/workbook.xml")
    wrels = {r["id"]: r for r in load_rels(z, "xl/workbook.xml", names)}
    shared = []
    if "xl/sharedStrings.xml" in names:
        ss = read_xml(z, "xl/sharedStrings.xml")
        for si in ss.findall(q("s", "si")):
            shared.append("".join(t.text or "" for t in si.iter(q("s", "t"))))
    sheets = wb.find(q("s", "sheets"))
    sheet_list = sheets.findall(q("s", "sheet")) if sheets is not None else []
    rep.counts["sheets"] = len(sheet_list)
    empties, hidden, located, formulas, errors = [], [], [], 0, []
    for sh in sheet_list:
        nm = sh.get("name")
        if sh.get("state") in ("hidden", "veryHidden"):
            hidden.append("工作表「%s」是 %s" % (nm, sh.get("state")))
        rid = sh.get(q("r", "id"))
        part = wrels.get(rid, {}).get("resolved")
        if not part or part not in names:
            empties.append("工作表「%s」找不到对应部件" % nm)
            continue
        root = read_xml(z, part)
        filled = 0
        for c in root.iter(q("s", "c")):
            v = c.find(q("s", "v"))
            f = c.find(q("s", "f"))
            isel = c.find(q("s", "is"))
            if f is not None:
                formulas += 1
            if v is None and isel is None:
                continue
            filled += 1
            txt = ""
            if c.get("t") == "s" and v is not None:
                try:
                    txt = shared[int(v.text)]
                except (ValueError, IndexError):
                    txt = ""
            elif isel is not None:
                txt = "".join(t.text or "" for t in isel.iter(q("s", "t")))
            elif c.get("t") == "e" and v is not None:
                errors.append("「%s」%s 是错误值 %s" % (nm, c.get("r"), v.text))
            if txt:
                located.append(("工作表「%s」%s" % (nm, c.get("r")), txt))
        if filled == 0:
            empties.append("工作表「%s」没有任何有值的单元格" % nm)
    rep.counts["formulas"] = formulas
    rep.add("empty", "空表", FAIL if empties else PASS,
            empties or "%d 个工作表都有内容" % len(sheet_list))
    placeholder_check(rep, located)
    if errors:
        rep.add("formula_errors", "公式错误值", FAIL, errors)
    else:
        rep.add("formula_errors", "公式错误值", PASS,
                "缓存值里没有 #REF!、#DIV/0! 这类错误值。公式没有重新计算")
    found = list(hidden)
    for n in names:
        if re.match(r"xl/(comments\d*|threadedComments/.*)\.xml$", n):
            found.append("批注部件：%s" % n)
        if n.startswith("xl/externalLinks/"):
            found.append("外部工作簿链接：%s" % n)
    rep.add("leftovers", "批注、隐藏表、外部链接", FAIL if found else PASS,
            found or "没有批注、隐藏工作表和外部工作簿链接")
    used = set()
    if "xl/styles.xml" in names:
        for f in read_xml(z, "xl/styles.xml").iter(q("s", "name")):
            if f.get("val"):
                used.add(f.get("val"))
    font_check(rep, used, set(), "Excel 文件一般不内嵌字体，换电脑会用对方的同名字体或替代字体")
    link_check(rep, ext_links, offline)
    visual_not_run(rep, "XLSX")


# ---------------------------------------------------------------- PDF


def run(cmd, timeout=60):
    try:
        p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                           timeout=timeout)
        return p.returncode, p.stdout.decode("utf-8", "replace"), \
            p.stderr.decode("utf-8", "replace")
    except Exception as e:
        return -1, "", str(e)


def pgm_is_blank(path):
    with open(path, "rb") as f:
        data = f.read()
    parts = data.split(None, 4)
    if len(parts) < 5 or parts[0] not in (b"P5", b"P6"):
        return None
    pixels = parts[4]
    if not pixels:
        return None
    return min(pixels) >= 245


def inspect_pdf(rep, path, offline, render_dir):
    with open(path, "rb") as f:
        raw = f.read()
    if not raw.startswith(b"%PDF"):
        rep.add("parser_open", "解析打开", FAIL, "文件头不是 %PDF")
        return
    pdfinfo = shutil.which("pdfinfo")
    pages = None
    if pdfinfo:
        code, out, err = run([pdfinfo, path])
        if code != 0:
            rep.add("parser_open", "解析打开", FAIL, "pdfinfo 打不开：" + err.strip()[:200])
            return
        info = {}
        for line in out.splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                info[k.strip()] = v.strip()
        pages = int(info.get("Pages", "0") or 0)
        rep.info["properties"] = {k: info.get(k, "") for k in
                                  ("Title", "Author", "Creator", "Producer", "Encrypted",
                                   "Page size")}
        rep.add("parser_open", "解析打开", PASS, "pdfinfo 能打开，%d 页" % pages)
        props = rep.info["properties"]
        problems, hints = [], []
        for key in ("Author", "Creator", "Producer"):
            prob, hint = tool_name_problem(key, props.get(key, ""), key != "Author")
            if prob:
                problems.append(prob)
            if hint:
                hints.append(hint)
        if not props.get("Author"):
            problems.append("作者（Author）是空的")
        rep.add("properties", "文档属性", FAIL if problems else PASS,
                problems + hints + ["属性：" + "；".join("%s=%s" % kv for kv in props.items() if kv[1])])
    else:
        pages = len(re.findall(rb"/Type\s*/Page(?!s)", raw))
        rep.add("parser_open", "解析打开", NOT_RUN,
                "没有 pdfinfo，只按原始字节粗数出 %d 页，不算真正打开" % pages)
        rep.add("properties", "文档属性", NOT_RUN, "没有 pdfinfo，读不到属性")
    rep.counts["pages"] = pages

    pdffonts = shutil.which("pdffonts")
    if pdffonts:
        code, out, err = run([pdffonts, path])
        lines = out.splitlines()[2:]
        used, not_emb = [], []
        for line in lines:
            cols = line.split()
            if len(cols) < 5:
                continue
            # 末尾固定是 emb sub uni object ID（object ID 占两列）
            name = cols[0]
            emb = cols[-5] if len(cols) >= 7 else "?"
            used.append(name)
            if emb == "no":
                not_emb.append(name)
        rep.info["fonts_used"] = used
        if code != 0:
            rep.add("fonts", "字体", NOT_RUN, "pdffonts 出错：" + err.strip()[:200])
        elif not_emb:
            rep.add("fonts", "字体", FAIL, ["没有嵌入的字体：" + "、".join(not_emb),
                                         "全部字体：" + "、".join(used)])
        else:
            rep.add("fonts", "字体", PASS,
                    "全部 %d 个字体都已嵌入" % len(used) if used else "没有文字字体")
    else:
        rep.add("fonts", "字体", NOT_RUN, "本机没有 pdffonts，字体嵌入情况没查")

    pdftotext = shutil.which("pdftotext")
    page_texts = []
    if pdftotext and pages:
        for i in range(1, pages + 1):
            code, out, err = run([pdftotext, "-f", str(i), "-l", str(i), "-layout", path, "-"])
            page_texts.append(out if code == 0 else "")
        placeholder_check(rep, [("第 %d 页" % (i + 1), t) for i, t in enumerate(page_texts)])
    else:
        rep.add("placeholders", "占位符残留", NOT_RUN, "本机没有 pdftotext，抽不出文字")

    pdftoppm = shutil.which("pdftoppm")
    if pdftoppm and pages:
        tmp = tempfile.mkdtemp(prefix="adg-")
        code, out, err = run([pdftoppm, "-r", "20", "-gray", path,
                              os.path.join(tmp, "p")], timeout=300)
        blanks = []
        files = sorted(f for f in os.listdir(tmp) if f.endswith(".pgm"))
        for idx, fn in enumerate(files, 1):
            if pgm_is_blank(os.path.join(tmp, fn)):
                blanks.append("第 %d 页渲染出来是全白" % idx)
        shutil.rmtree(tmp, ignore_errors=True)
        if code != 0 or not files:
            rep.add("empty", "空白页", NOT_RUN, "pdftoppm 没有渲染成功：" + err.strip()[:200])
        else:
            rep.add("empty", "空白页", FAIL if blanks else PASS,
                    blanks or "%d 页渲染后都不是全白" % len(files))
        if render_dir:
            os.makedirs(render_dir, exist_ok=True)
            code, out, err = run([pdftoppm, "-r", "80", "-png", path,
                                  os.path.join(render_dir, "page")], timeout=600)
            if code == 0:
                rep.add("visual", "逐页外观", NOT_RUN,
                        "已把每页转成 PNG 放在 %s。脚本不判断外观，要人或能看图的助手逐页看完才能改成通过" % render_dir)
            else:
                rep.add("visual", "逐页外观", NOT_RUN, "转 PNG 失败：" + err.strip()[:200])
        else:
            rep.add("visual", "逐页外观", NOT_RUN,
                    "脚本不判断外观。加 --render-dir 把每页转成图，再逐页看")
    else:
        rep.add("empty", "空白页", NOT_RUN, "本机没有 pdftoppm，空白页没查")
        rep.add("visual", "逐页外观", NOT_RUN, "本机没有 pdftoppm，没法逐页转图")

    uris = [u.decode("latin-1") for u in re.findall(rb"/URI\s*\(([^)]*)\)", raw)]
    rep.info["link_note"] = "PDF 外链从未压缩的对象里找；压缩在对象流里的链接可能漏掉"
    link_check(rep, uris, offline)


# ---------------------------------------------------------------- Markdown

MD_LINK_RE = re.compile(r"(!?)\[([^\]]*)\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)")


def inspect_md(rep, path, offline):
    try:
        with open(path, "r", encoding="utf-8") as f:
            lines = f.read().splitlines()
    except UnicodeDecodeError as e:
        rep.add("parser_open", "解析打开", FAIL, "不是 UTF-8 文本：%s" % e)
        return
    rep.add("parser_open", "解析打开", PASS, "UTF-8 文本，%d 行" % len(lines))
    base = os.path.dirname(os.path.abspath(path))
    fence = None
    fence_line = 0
    headings, located, links, missing, ext = [], [], 0, [], []
    jumps = []
    last_level = 0
    for no, line in enumerate(lines, 1):
        m = re.match(r"^\s{0,3}(`{3,}|~{3,})", line)
        if m:
            mark = m.group(1)
            if fence is None:
                fence, fence_line = mark, no
            elif mark[0] == fence[0] and len(mark) >= len(fence) and \
                    line.strip() == mark:
                fence = None
            continue
        if fence is not None:
            continue
        h = re.match(r"^(#{1,6})\s+(.*)", line)
        if h:
            level = len(h.group(1))
            headings.append(level)
            if last_level and level > last_level + 1:
                jumps.append("第 %d 行从 %d 级标题跳到 %d 级：%s" % (
                    no, last_level, level, h.group(2).strip()))
            last_level = level
        located.append(("第 %d 行" % no, line))
        for m2 in MD_LINK_RE.finditer(line):
            links += 1
            target = m2.group(3)
            low = target.lower()
            if low.startswith(("http://", "https://")):
                ext.append(target)
            elif low.startswith(("mailto:", "tel:", "#")):
                continue
            else:
                rel = urllib.parse.unquote(target.split("#", 1)[0].split("?", 1)[0])
                if rel and not os.path.exists(os.path.join(base, rel)):
                    kind = "图片" if m2.group(1) else "链接"
                    missing.append("第 %d 行的%s指向 %s，文件不存在" % (no, kind, target))
    rep.counts["lines"] = len(lines)
    rep.counts["headings"] = len(headings)
    rep.counts["links_and_images"] = links
    if fence is not None:
        rep.add("code_fences", "代码块闭合", FAIL,
                "第 %d 行开始的代码块（%s）到文件末尾都没有闭合" % (fence_line, fence))
    else:
        rep.add("code_fences", "代码块闭合", PASS, "代码块都闭合了")
    rep.add("local_links", "相对链接和图片", FAIL if missing else PASS,
            missing or "相对链接和图片指向的文件都在")
    rep.add("headings", "标题层级", FAIL if jumps else PASS,
            jumps or "标题没有跳级（共 %d 个标题）" % len(headings))
    placeholder_check(rep, located)
    if not any(t.strip() for t in lines):
        rep.add("empty", "空白内容", FAIL, "文件没有内容")
    link_check(rep, ext, offline)
    rep.add("visual", "渲染外观", NOT_RUN,
            "脚本只读源码。要确认在目标平台（GitHub、网页、笔记软件）的显示效果，需要在那里打开看")


# ---------------------------------------------------------------- 主流程


def inspect(path, offline=False, render_dir=None):
    rep = Report(path)
    rep.info.update(file_info(path))
    fmt = detect_format(path)
    rep.info["format"] = fmt
    rep.info["checked_at"] = datetime.datetime.now().astimezone().isoformat()
    rep.info["tools"] = {t: bool(shutil.which(t)) for t in
                         ("pdfinfo", "pdffonts", "pdftotext", "pdftoppm", "soffice")}
    if fmt in ("docx", "pptx", "xlsx"):
        try:
            z = zipfile.ZipFile(path)
        except zipfile.BadZipFile as e:
            rep.add("parser_open", "解析打开", FAIL, "不是合法的 zip 包：%s" % e)
            return rep
        with z:
            names = set(z.namelist())
            if any(n.startswith("EncryptedPackage") for n in names):
                rep.add("parser_open", "解析打开", NOT_RUN, "文件加了密码，打不开")
                return rep
            {"docx": inspect_docx, "pptx": inspect_pptx, "xlsx": inspect_xlsx}[fmt](
                rep, z, names, offline)
    elif fmt == "pdf":
        inspect_pdf(rep, path, offline, render_dir)
    elif fmt == "md":
        inspect_md(rep, path, offline)
    else:
        rep.add("parser_open", "解析打开", NOT_RUN, "认不出格式，只支持 docx、pptx、xlsx、pdf、md")
    return rep


def verdict(overall):
    return {PASS: "可以交", FAIL: "不能交", NOT_RUN: "还缺检查"}[overall]


def to_json(rep):
    overall = rep.overall()
    return {"file": rep.info, "counts": rep.counts, "checks": rep.checks,
            "overall": overall, "verdict_zh": verdict(overall),
            "note": "脚本结论只覆盖这一个哈希的文件和上面列出的检查。未发送、未上传、未提交。"}


def to_text(rep):
    d = to_json(rep)
    f = d["file"]
    out = ["验收清单（Delivery check）",
           "文件：%s" % f["path"],
           "格式：%s  大小：%s 字节  sha256：%s" % (f["format"], f["bytes"], f["sha256"][:16]),
           "计数：" + "；".join("%s=%s" % kv for kv in d["counts"].items()), ""]
    for c in d["checks"]:
        out.append("- [%s] %s（%s）" % (ZH[c["status"]], c["name"], c["id"]))
        for e in c["evidence"]:
            out.append("    %s" % e)
    out += ["", "总结论：%s（%s）" % (d["verdict_zh"], d["overall"]), d["note"]]
    return "\n".join(out)


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except Exception:
            pass
    ap = argparse.ArgumentParser(description="交付物检查：DOCX、PPTX、XLSX、PDF、Markdown")
    ap.add_argument("file")
    ap.add_argument("--offline", action="store_true", help="不联网，外链记未检查")
    ap.add_argument("--json", action="store_true", help="只打印 JSON")
    ap.add_argument("--json-out", help="另外把 JSON 写到这个路径")
    ap.add_argument("--render-dir", help="PDF 每页转成 PNG 放到这里")
    a = ap.parse_args(argv)
    if not os.path.isfile(a.file):
        print("找不到文件：%s" % a.file, file=sys.stderr)
        return 2
    rep = inspect(a.file, offline=a.offline, render_dir=a.render_dir)
    data = to_json(rep)
    if a.json_out:
        with open(a.json_out, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    if a.json:
        print(json.dumps(data, ensure_ascii=False, indent=2))
    else:
        print(to_text(rep))
    if any(c["id"] == "parser_open" and c["status"] == FAIL for c in rep.checks):
        return 2
    return 1 if data["overall"] == FAIL else 0


if __name__ == "__main__":
    sys.exit(main())
