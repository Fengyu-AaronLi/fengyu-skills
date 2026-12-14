"""check.py 和 build.py 共用的小工具。只用 Python 3 标准库。"""

import json
import os
import re
import sys

SKILL_SECTIONS = [
    "管什么",
    "什么时候用",
    "怎么做",
    "输出格式",
    "做不到时怎么说",
    "宿主差异",
    "例子",
]

ALLOWED_FRONTMATTER = ["name", "description", "license", "compatibility", "metadata", "allowed-tools"]

LISTING_FIELDS = [
    "display_name_zh", "display_name_en", "one_liner_zh", "description_zh",
    "description_en", "examples_zh", "examples_en", "version", "author",
    "license", "episode",
]

IGNORED_NAMES = {".DS_Store", "__pycache__", "Thumbs.db"}
IGNORED_SUFFIXES = (".pyc", ".pyo")

TEXT_SUFFIXES = {
    ".md", ".txt", ".json", ".yaml", ".yml", ".csv", ".tsv", ".py", ".html",
    ".htm", ".css", ".js", ".ts", ".sh", ".toml", ".ini", ".cfg", ".xml",
    ".svg", ".srt", ".vtt", "",
}

# Python 3.10 起有 sys.stdlib_module_names。旧版本用下面这份名单（取自 3.14，
# 另加了 3.12、3.13 删掉但旧版本还有的模块）。
_STDLIB_FALLBACK = """
__future__ _abc _aix_support _android_support _apple_support _ast
_ast_unparse _asyncio _bisect _blake2 _bz2 _codecs _codecs_cn _codecs_hk
_codecs_iso2022 _codecs_jp _codecs_kr _codecs_tw _collections
_collections_abc _colorize _compat_pickle _contextvars _csv _ctypes _curses
_curses_panel _datetime _dbm _decimal _elementtree _frozen_importlib
_frozen_importlib_external _functools _gdbm _hashlib _heapq _hmac _imp
_interpchannels _interpqueues _interpreters _io _ios_support _json _locale
_lsprof _lzma _markupbase _md5 _multibytecodec _multiprocessing _opcode
_opcode_metadata _operator _osx_support _overlapped _pickle _posixshmem
_posixsubprocess _py_abc _py_warnings _pydatetime _pydecimal _pyio _pylong
_pyrepl _queue _random _remote_debugging _scproxy _sha1 _sha2 _sha3 _signal
_sitebuiltins _socket _sqlite3 _sre _ssl _stat _statistics _string _strptime
_struct _suggestions _symtable _sysconfig _thread _threading_local _tkinter
_tokenize _tracemalloc _types _typing _uuid _warnings _weakref _weakrefset
_winapi _wmi _zoneinfo _zstd abc aifc annotationlib antigravity argparse
array ast asynchat asyncio asyncore atexit audioop base64 bdb binascii
bisect builtins bz2 cProfile calendar cgi cgitb chunk cmath cmd code codecs
codeop collections colorsys compileall compression concurrent configparser
contextlib contextvars copy copyreg crypt csv ctypes curses dataclasses
datetime dbm decimal difflib dis distutils doctest email encodings ensurepip
enum errno faulthandler fcntl filecmp fileinput fnmatch fractions ftplib
functools gc genericpath getopt getpass gettext glob graphlib grp gzip
hashlib heapq hmac html http idlelib imaplib imghdr imp importlib inspect io
ipaddress itertools json keyword lib2to3 linecache locale logging lzma
mailbox mailcap marshal math mimetypes mmap modulefinder msilib msvcrt
multiprocessing netrc nis nntplib nt ntpath nturl2path numbers opcode
operator optparse os ossaudiodev pathlib pdb pickle pickletools pipes
pkgutil platform plistlib poplib posix posixpath pprint profile pstats pty
pwd py_compile pyclbr pydoc pydoc_data pyexpat queue quopri random re
readline reprlib resource rlcompleter runpy sched secrets select selectors
shelve shlex shutil signal site smtpd smtplib sndhdr socket socketserver
spwd sqlite3 sre_compile sre_constants sre_parse ssl stat statistics string
stringprep struct subprocess sunau symtable sys sysconfig syslog tabnanny
tarfile telnetlib tempfile termios textwrap this threading time timeit
tkinter token tokenize tomllib trace traceback tracemalloc tty turtle
turtledemo types typing unicodedata unittest urllib uu uuid venv warnings
wave weakref webbrowser winreg winsound wsgiref xdrlib xml xmlrpc zipapp
zipfile zipimport zlib zoneinfo"""


def stdlib_names():
    names = set(_STDLIB_FALLBACK.split())
    names |= set(getattr(sys, "stdlib_module_names", ()))
    names |= set(sys.builtin_module_names)
    return names


def is_ignored(name):
    return name in IGNORED_NAMES or name.endswith(IGNORED_SUFFIXES)


def walk_files(base):
    """按固定顺序列出 base 下的文件，返回相对路径（用 / 分隔）。跳过 .DS_Store、__pycache__。"""
    out = []
    for dirpath, dirnames, filenames in os.walk(base):
        dirnames[:] = sorted(d for d in dirnames if not is_ignored(d) and d != ".git")
        for f in sorted(filenames):
            if is_ignored(f):
                continue
            full = os.path.join(dirpath, f)
            rel = os.path.relpath(full, base).replace(os.sep, "/")
            out.append(rel)
    return sorted(out)


def read_text(path):
    """能当 UTF-8 文本读就返回字符串，否则返回 None。"""
    try:
        with open(path, "rb") as fh:
            data = fh.read()
    except OSError:
        return None
    if b"\x00" in data:
        return None
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        return None


def load_json(path):
    with open(path, "r", encoding="utf-8") as fh:
        return json.load(fh)


def split_frontmatter(text):
    """拆出文件头。返回 (文件头原文, 正文, 正文起始行号)。没有文件头时文件头为 None。"""
    if text.startswith("﻿"):
        text = text[1:]
    lines = text.split("\n")
    if not lines or lines[0].strip() != "---":
        return None, text, 1
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            return "\n".join(lines[1:i]), "\n".join(lines[i + 1:]), i + 2
    return None, text, 1


def _unquote(value):
    v = value.strip()
    if len(v) >= 2 and v[0] == '"' and v[-1] == '"':
        try:
            return json.loads(v)
        except ValueError:
            return v[1:-1]
    if len(v) >= 2 and v[0] == "'" and v[-1] == "'":
        return v[1:-1].replace("''", "'")
    return v


def parse_frontmatter(fm):
    """够用的 YAML 文件头解析：顶层键、标量值、块标量、一层嵌套的键值。

    返回 (fields, order, raw)：fields 是 {键: 值}，嵌套的值是 dict；
    order 是顶层键出现的顺序；raw 是 {键: 原文行列表}，打包时原样搬运用。
    """
    fields, order, raw = {}, [], {}
    lines = fm.split("\n")
    i = 0
    key_re = re.compile(r"^([A-Za-z0-9_.-]+)\s*:(.*)$")
    while i < len(lines):
        line = lines[i]
        if not line.strip() or line.lstrip().startswith("#"):
            i += 1
            continue
        m = key_re.match(line)
        if not m or line[0] in " \t":
            i += 1
            continue
        key, rest = m.group(1), m.group(2).strip()
        block = [line]
        j = i + 1
        while j < len(lines) and (lines[j].startswith((" ", "\t")) or not lines[j].strip()):
            block.append(lines[j])
            j += 1
        while block and not block[-1].strip():
            block.pop()
        order.append(key)
        raw[key] = block
        children = block[1:]
        if rest and rest[0] in "|>":
            texts = [c.strip() for c in children]
            joiner = "\n" if rest[0] == "|" else " "
            fields[key] = joiner.join(t for t in texts if t) if joiner == " " else "\n".join(texts).strip("\n")
        elif rest:
            if rest.startswith("[") or rest.startswith("{"):
                try:
                    fields[key] = json.loads(rest)
                except ValueError:
                    fields[key] = rest
            else:
                fields[key] = _unquote(rest)
        elif children:
            sub, items = {}, []
            for c in children:
                cs = c.strip()
                if not cs:
                    continue
                if cs.startswith("- "):
                    items.append(_unquote(cs[2:]))
                    continue
                sm = key_re.match(cs)
                if sm:
                    sub[sm.group(1)] = _unquote(sm.group(2))
            fields[key] = items if items and not sub else sub
        else:
            fields[key] = ""
        i = j
    return fields, order, raw


def list_skills(root):
    base = os.path.join(root, "skills")
    if not os.path.isdir(base):
        return []
    return sorted(d for d in os.listdir(base)
                  if os.path.isdir(os.path.join(base, d)) and not is_ignored(d) and not d.startswith("."))


def headings(text, level=2):
    """返回 [(行号, 标题文字)]，跳过代码块里的行。"""
    out, fence = [], None
    prefix = "#" * level + " "
    for n, line in enumerate(text.split("\n"), 1):
        s = line.strip()
        if s.startswith("```") or s.startswith("~~~"):
            mark = s[:3]
            if fence is None:
                fence = mark
            elif fence == mark:
                fence = None
            continue
        if fence is None and line.startswith(prefix):
            out.append((n, line[len(prefix):].strip()))
    return out


def section_text(text, title, level=2):
    """取某个二级标题下的正文，到下一个同级标题为止。"""
    lines = text.split("\n")
    hs = headings(text, level)
    for idx, (n, t) in enumerate(hs):
        if t == title:
            end = hs[idx + 1][0] - 1 if idx + 1 < len(hs) else len(lines)
            return "\n".join(lines[n:end])
    return None


def load_config(root):
    path = os.path.join(root, "tools", "config.json")
    if os.path.isfile(path):
        return load_json(path)
    return {}
