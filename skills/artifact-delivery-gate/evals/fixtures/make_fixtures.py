#!/usr/bin/env python3
"""生成验收用的样例文件。只用 Python 3 标准库。

内容全部虚构。生成四个文件，放在本脚本所在目录：

  report-with-issues.docx  作者是 python-docx，正文留着「待补充」，
                           有一个指向不存在域名的链接，有一条没删的批注
  report-clean.docx        对照：属性正常，没有上面这些问题
  deck-with-issues.pptx    五页：一页是空的，一页留着「单击此处添加标题」，
                           用了一个少见的字体名
  notes-with-issues.md     一个指向不存在文件的相对链接，一个没闭合的代码块，
                           一处紧贴汉字的 TODO

zip 里每个条目的时间固定，重复运行得到的文件逐字节相同。
用法：python3 make_fixtures.py [输出目录]
"""

import os
import sys
import zipfile

FIXED_TIME = (2026, 12, 1, 9, 0, 0)

CT_NS = "http://schemas.openxmlformats.org/package/2006/content-types"
REL_NS = "http://schemas.openxmlformats.org/package/2006/relationships"
R_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
A_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"
P_NS = "http://schemas.openxmlformats.org/presentationml/2006/main"
XML_HEAD = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'

REL_TYPES = {
    "officeDocument": R_NS + "/officeDocument",
    "core": "http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties",
    "app": R_NS + "/extended-properties",
    "styles": R_NS + "/styles",
    "comments": R_NS + "/comments",
    "hyperlink": R_NS + "/hyperlink",
    "slide": R_NS + "/slide",
    "slideMaster": R_NS + "/slideMaster",
    "slideLayout": R_NS + "/slideLayout",
    "theme": R_NS + "/theme",
    "presProps": R_NS + "/presProps",
    "viewProps": R_NS + "/viewProps",
    "tableStyles": R_NS + "/tableStyles",
}


def write_zip(path, parts):
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for name, text in parts:
            info = zipfile.ZipInfo(name, date_time=FIXED_TIME)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            z.writestr(info, text.encode("utf-8"))


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def content_types(defaults, overrides):
    out = [XML_HEAD, '<Types xmlns="%s">' % CT_NS]
    for ext, ct in defaults:
        out.append('<Default Extension="%s" ContentType="%s"/>' % (ext, ct))
    for part, ct in overrides:
        out.append('<Override PartName="%s" ContentType="%s"/>' % (part, ct))
    out.append("</Types>")
    return "".join(out)


def rels(items):
    out = [XML_HEAD, '<Relationships xmlns="%s">' % REL_NS]
    for rid, kind, target, external in items:
        mode = ' TargetMode="External"' if external else ""
        out.append('<Relationship Id="%s" Type="%s" Target="%s"%s/>' % (
            rid, REL_TYPES[kind], esc(target), mode))
    out.append("</Relationships>")
    return "".join(out)


def core_props(creator, last_by, title):
    return (XML_HEAD +
            '<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" '
            'xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" '
            'xmlns:dcmitype="http://purl.org/dc/dcmitype/" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">'
            "<dc:title>%s</dc:title><dc:creator>%s</dc:creator><cp:lastModifiedBy>%s</cp:lastModifiedBy>"
            '<dcterms:created xsi:type="dcterms:W3CDTF">2026-11-28T09:00:00Z</dcterms:created>'
            '<dcterms:modified xsi:type="dcterms:W3CDTF">2026-12-01T09:00:00Z</dcterms:modified>'
            "</cp:coreProperties>") % (esc(title), esc(creator), esc(last_by))


def app_props(application, extra=""):
    return (XML_HEAD +
            '<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties" '
            'xmlns:vt="http://schemas.openxmlformats.org/officeDocument/2006/docPropsVTypes">'
            "<Application>%s</Application>%s</Properties>") % (esc(application), extra)


CT_RELS = ("rels", "application/vnd.openxmlformats-package.relationships+xml")
CT_XML = ("xml", "application/xml")
CT_CORE = "application/vnd.openxmlformats-package.core-properties+xml"
CT_APP = "application/vnd.openxmlformats-officedocument.extended-properties+xml"

# ------------------------------------------------------------------ DOCX


def w_run(text, link=False):
    rpr = '<w:rPr><w:color w:val="0563C1"/><w:u w:val="single"/></w:rPr>' if link else ""
    return '<w:r>%s<w:t xml:space="preserve">%s</w:t></w:r>' % (rpr, esc(text))


def w_para(inner, bold=False, size=None):
    ppr = ""
    if bold or size:
        ppr = "<w:pPr><w:rPr>%s%s</w:rPr></w:pPr>" % (
            "<w:b/>" if bold else "", '<w:sz w:val="%d"/>' % size if size else "")
    return "<w:p>%s%s</w:p>" % (ppr, inner)


def docx_styles():
    return (XML_HEAD + '<w:styles xmlns:w="%s">' % W_NS +
            '<w:docDefaults><w:rPrDefault><w:rPr>'
            '<w:rFonts w:ascii="Calibri" w:hAnsi="Calibri" w:eastAsia="等线" w:cs="Arial"/>'
            '<w:sz w:val="22"/><w:lang w:val="en-US" w:eastAsia="zh-CN"/></w:rPr></w:rPrDefault>'
            '<w:pPrDefault><w:pPr><w:spacing w:after="160" w:line="259" w:lineRule="auto"/></w:pPr></w:pPrDefault>'
            '</w:docDefaults>'
            '<w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/><w:qFormat/></w:style>'
            '</w:styles>')


def docx_document(body_xml):
    return (XML_HEAD +
            '<w:document xmlns:w="%s" xmlns:r="%s"><w:body>%s'
            '<w:sectPr><w:pgSz w:w="11906" w:h="16838"/>'
            '<w:pgMar w:top="1440" w:right="1440" w:bottom="1440" w:left="1440" '
            'w:header="851" w:footer="992" w:gutter="0"/></w:sectPr>'
            '</w:body></w:document>') % (W_NS, R_NS, body_xml)


def make_docx(path, issues):
    title = "星河咖啡第三季度门店复盘（虚构样例）"
    paras = [w_para(w_run(title), bold=True, size=32),
             w_para(w_run("本文件为测试用虚构材料，公司、门店和数字均不真实。")),
             w_para(w_run("第三季度三家门店合计接待顾客 4 万 2 千人次，比上季度多 8%。"))]
    if issues:
        paras.append(w_para(w_run("新店选址的租金对比：待补充。")))
        paras.append(w_para(
            w_run("完整数据见 ") +
            '<w:hyperlink r:id="rId3">%s</w:hyperlink>' % w_run("季度数据看板", link=True)))
        paras.append(w_para(
            '<w:commentRangeStart w:id="0"/>' + w_run("下季度目标暂定为客流再增长 10%。") +
            '<w:commentRangeEnd w:id="0"/><w:r><w:commentReference w:id="0"/></w:r>'))
    else:
        paras.append(w_para(w_run("新店选址的租金对比：三处候选铺位的月租在 1.8 万到 2.4 万之间。")))
        paras.append(w_para(w_run("下季度目标定为客流再增长 10%。")))
    paras.append(w_para(w_run("负责人：门店运营组（虚构）")))

    overrides = [
        ("/word/document.xml", "application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"),
        ("/word/styles.xml", "application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"),
        ("/docProps/core.xml", CT_CORE),
        ("/docProps/app.xml", CT_APP),
    ]
    doc_rels = [("rId1", "styles", "styles.xml", False)]
    parts = []
    if issues:
        overrides.append(("/word/comments.xml",
                          "application/vnd.openxmlformats-officedocument.wordprocessingml.comments+xml"))
        doc_rels.append(("rId2", "comments", "comments.xml", False))
        doc_rels.append(("rId3", "hyperlink", "https://dashboard.xinghe-coffee-demo.invalid/q3", True))
        parts.append(("word/comments.xml", XML_HEAD +
                      '<w:comments xmlns:w="%s"><w:comment w:id="0" w:author="审稿人" '
                      'w:date="2026-11-30T10:00:00Z" w:initials="SG"><w:p>%s</w:p></w:comment>'
                      '</w:comments>' % (W_NS, w_run("这个数字老板还没认，发出去之前删掉这句。"))))
        creator = last_by = "python-docx"
    else:
        creator = last_by = "Demo Author"
    parts = [
        ("[Content_Types].xml", content_types([CT_RELS, CT_XML], overrides)),
        ("_rels/.rels", rels([("rId1", "officeDocument", "word/document.xml", False),
                              ("rId2", "core", "docProps/core.xml", False),
                              ("rId3", "app", "docProps/app.xml", False)])),
        ("word/document.xml", docx_document("".join(paras))),
        ("word/_rels/document.xml.rels", rels(doc_rels)),
        ("word/styles.xml", docx_styles()),
        ("docProps/core.xml", core_props(creator, last_by, title)),
        ("docProps/app.xml", app_props("Microsoft Office Word")),
    ] + parts
    write_zip(path, parts)


# ------------------------------------------------------------------ PPTX

RARE_FONT = "Qingshan Brush Rare"


def p_textbox(sid, text, y, size, font=None):
    fonts = ""
    if font:
        fonts = '<a:latin typeface="%s"/><a:ea typeface="%s"/>' % (font, font)
    return ('<p:sp><p:nvSpPr><p:cNvPr id="%d" name="TextBox %d"/><p:cNvSpPr txBox="1"/><p:nvPr/></p:nvSpPr>'
            '<p:spPr><a:xfrm><a:off x="838200" y="%d"/><a:ext cx="10515600" cy="1200000"/></a:xfrm>'
            '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr>'
            '<p:txBody><a:bodyPr wrap="square" rtlCol="0"><a:spAutoFit/></a:bodyPr><a:lstStyle/>'
            '<a:p><a:r><a:rPr lang="zh-CN" altLang="en-US" sz="%d" dirty="0">%s</a:rPr>'
            '<a:t>%s</a:t></a:r></a:p></p:txBody></p:sp>') % (sid, sid, y, size, fonts, esc(text))


SP_TREE_HEAD = ('<p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>'
                '<p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/>'
                '<a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>')
PML = 'xmlns:a="%s" xmlns:r="%s" xmlns:p="%s"' % (A_NS, R_NS, P_NS)


def p_slide(shapes):
    return (XML_HEAD + '<p:sld %s><p:cSld><p:spTree>%s%s</p:spTree></p:cSld>'
            '<p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sld>') % (PML, SP_TREE_HEAD, shapes)


def theme_xml():
    colors = [("dk1", '<a:sysClr val="windowText" lastClr="000000"/>'),
              ("lt1", '<a:sysClr val="window" lastClr="FFFFFF"/>'),
              ("dk2", '<a:srgbClr val="44546A"/>'), ("lt2", '<a:srgbClr val="E7E6E6"/>'),
              ("accent1", '<a:srgbClr val="4472C4"/>'), ("accent2", '<a:srgbClr val="ED7D31"/>'),
              ("accent3", '<a:srgbClr val="A5A5A5"/>'), ("accent4", '<a:srgbClr val="FFC000"/>'),
              ("accent5", '<a:srgbClr val="5B9BD5"/>'), ("accent6", '<a:srgbClr val="70AD47"/>'),
              ("hlink", '<a:srgbClr val="0563C1"/>'), ("folHlink", '<a:srgbClr val="954F72"/>')]
    clr = "".join("<a:%s>%s</a:%s>" % (n, v, n) for n, v in colors)
    fill = '<a:solidFill><a:schemeClr val="phClr"/></a:solidFill>'
    line = '<a:ln w="6350" cap="flat" cmpd="sng" algn="ctr"><a:solidFill><a:schemeClr val="phClr"/></a:solidFill><a:prstDash val="solid"/><a:miter lim="800000"/></a:ln>'
    eff = "<a:effectStyle><a:effectLst/></a:effectStyle>"
    return (XML_HEAD + '<a:theme xmlns:a="%s" name="Office Theme"><a:themeElements>'
            '<a:clrScheme name="Office">%s</a:clrScheme>'
            '<a:fontScheme name="Office"><a:majorFont><a:latin typeface="Calibri Light"/><a:ea typeface=""/><a:cs typeface=""/></a:majorFont>'
            '<a:minorFont><a:latin typeface="Calibri"/><a:ea typeface=""/><a:cs typeface=""/></a:minorFont></a:fontScheme>'
            '<a:fmtScheme name="Office"><a:fillStyleLst>%s</a:fillStyleLst><a:lnStyleLst>%s</a:lnStyleLst>'
            '<a:effectStyleLst>%s</a:effectStyleLst><a:bgFillStyleLst>%s</a:bgFillStyleLst></a:fmtScheme>'
            '</a:themeElements><a:objectDefaults/><a:extraClrSchemeLst/></a:theme>') % (
        A_NS, clr, fill * 3, line * 3, eff * 3, fill * 3)


def make_pptx(path):
    slides = [
        p_textbox(2, "星河咖啡第三季度复盘（虚构样例）", 2400000, 4000),
        p_textbox(2, "单击此处添加标题", 365125, 4400),
        "",
        p_textbox(2, "客流比上季度多 8%，新店选址还在比较三处铺位。", 1800000, 2800, RARE_FONT),
        p_textbox(2, "谢谢", 2800000, 4400),
    ]
    n = len(slides)
    overrides = [
        ("/ppt/presentation.xml", "application/vnd.openxmlformats-officedocument.presentationml.presentation.main+xml"),
        ("/ppt/slideMasters/slideMaster1.xml", "application/vnd.openxmlformats-officedocument.presentationml.slideMaster+xml"),
        ("/ppt/slideLayouts/slideLayout1.xml", "application/vnd.openxmlformats-officedocument.presentationml.slideLayout+xml"),
        ("/ppt/theme/theme1.xml", "application/vnd.openxmlformats-officedocument.theme+xml"),
        ("/ppt/presProps.xml", "application/vnd.openxmlformats-officedocument.presentationml.presProps+xml"),
        ("/ppt/viewProps.xml", "application/vnd.openxmlformats-officedocument.presentationml.viewProps+xml"),
        ("/ppt/tableStyles.xml", "application/vnd.openxmlformats-officedocument.presentationml.tableStyles+xml"),
        ("/docProps/core.xml", CT_CORE), ("/docProps/app.xml", CT_APP),
    ] + [("/ppt/slides/slide%d.xml" % i,
          "application/vnd.openxmlformats-officedocument.presentationml.slide+xml") for i in range(1, n + 1)]
    pres_rels = [("rId1", "slideMaster", "slideMasters/slideMaster1.xml", False)]
    pres_rels += [("rId%d" % (i + 1), "slide", "slides/slide%d.xml" % i, False) for i in range(1, n + 1)]
    pres_rels.append(("rId%d" % (n + 2), "theme", "theme/theme1.xml", False))
    pres_rels.append(("rId%d" % (n + 3), "presProps", "presProps.xml", False))
    pres_rels.append(("rId%d" % (n + 4), "viewProps", "viewProps.xml", False))
    pres_rels.append(("rId%d" % (n + 5), "tableStyles", "tableStyles.xml", False))
    sld_ids = "".join('<p:sldId id="%d" r:id="rId%d"/>' % (255 + i, i + 1) for i in range(1, n + 1))
    presentation = (XML_HEAD + '<p:presentation %s saveSubsetFonts="1">'
                    '<p:sldMasterIdLst><p:sldMasterId id="2147483648" r:id="rId1"/></p:sldMasterIdLst>'
                    '<p:sldIdLst>%s</p:sldIdLst>'
                    '<p:sldSz cx="12192000" cy="6858000"/><p:notesSz cx="6858000" cy="9144000"/>'
                    '</p:presentation>') % (PML, sld_ids)
    master = (XML_HEAD + '<p:sldMaster %s><p:cSld><p:bg><p:bgRef idx="1001"><a:schemeClr val="bg1"/></p:bgRef></p:bg>'
              '<p:spTree>%s</p:spTree></p:cSld>'
              '<p:clrMap bg1="lt1" tx1="dk1" bg2="lt2" tx2="dk2" accent1="accent1" accent2="accent2" '
              'accent3="accent3" accent4="accent4" accent5="accent5" accent6="accent6" hlink="hlink" folHlink="folHlink"/>'
              '<p:sldLayoutIdLst><p:sldLayoutId id="2147483649" r:id="rId1"/></p:sldLayoutIdLst>'
              '</p:sldMaster>') % (PML, SP_TREE_HEAD)
    layout = (XML_HEAD + '<p:sldLayout %s type="blank" preserve="1"><p:cSld name="Blank"><p:spTree>%s</p:spTree></p:cSld>'
              '<p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sldLayout>') % (PML, SP_TREE_HEAD)
    parts = [
        ("[Content_Types].xml", content_types([CT_RELS, CT_XML], overrides)),
        ("_rels/.rels", rels([("rId1", "officeDocument", "ppt/presentation.xml", False),
                              ("rId2", "core", "docProps/core.xml", False),
                              ("rId3", "app", "docProps/app.xml", False)])),
        ("ppt/presentation.xml", presentation),
        ("ppt/_rels/presentation.xml.rels", rels(pres_rels)),
        ("ppt/slideMasters/slideMaster1.xml", master),
        ("ppt/slideMasters/_rels/slideMaster1.xml.rels",
         rels([("rId1", "slideLayout", "../slideLayouts/slideLayout1.xml", False),
               ("rId2", "theme", "../theme/theme1.xml", False)])),
        ("ppt/slideLayouts/slideLayout1.xml", layout),
        ("ppt/slideLayouts/_rels/slideLayout1.xml.rels",
         rels([("rId1", "slideMaster", "../slideMasters/slideMaster1.xml", False)])),
        ("ppt/theme/theme1.xml", theme_xml()),
        # PowerPoint 自己存的文件都带这三个部件，缺了有的版本会提示修复
        ("ppt/presProps.xml", XML_HEAD + '<p:presentationPr %s/>' % PML),
        ("ppt/viewProps.xml", XML_HEAD + '<p:viewPr %s><p:gridSpacing cx="76200" cy="76200"/></p:viewPr>' % PML),
        ("ppt/tableStyles.xml", XML_HEAD + '<a:tblStyleLst xmlns:a="%s" '
         'def="{5C22544A-7EE6-4342-B048-85BDC9FD1C3A}"/>' % A_NS),
        ("docProps/core.xml", core_props("Demo Author", "Demo Author", "星河咖啡第三季度复盘（虚构样例）")),
        ("docProps/app.xml", app_props("Microsoft Office PowerPoint", "<Slides>%d</Slides>" % n)),
    ]
    for i, shapes in enumerate(slides, 1):
        parts.append(("ppt/slides/slide%d.xml" % i, p_slide(shapes)))
        parts.append(("ppt/slides/_rels/slide%d.xml.rels" % i,
                      rels([("rId1", "slideLayout", "../slideLayouts/slideLayout1.xml", False)])))
    write_zip(path, parts)


# ------------------------------------------------------------------ Markdown

MD_TEXT = """# 新店开业清单（虚构样例）

本文件为测试用虚构材料。

## 开业前一周

- 设备验收，记录见 [设备验收表](./equipment-check.md)
- 员工排班，细节见附件
- 试营业日期TODO

## 收银系统配置

```text
门店编号：DEMO-003
收银机数量：2
"""


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
    os.makedirs(out, exist_ok=True)
    make_docx(os.path.join(out, "report-with-issues.docx"), issues=True)
    make_docx(os.path.join(out, "report-clean.docx"), issues=False)
    make_pptx(os.path.join(out, "deck-with-issues.pptx"))
    with open(os.path.join(out, "notes-with-issues.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write(MD_TEXT)
    for name in ("report-with-issues.docx", "report-clean.docx", "deck-with-issues.pptx",
                 "notes-with-issues.md"):
        print("已生成", os.path.join(out, name))


if __name__ == "__main__":
    main()
