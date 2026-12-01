"""列出大型單檔 HTML 的區塊大綱與行號，之後用 Read 的 offset/limit 只讀需要的那段。

用法（在 repo 根目錄）：
  .tool/.venv/Scripts/python.exe -I .claude/skills/find-content/scripts/outline.py <檔案> [--js] [--ids] [--find 正規式]

預設列出：<style>／<script> 區塊（起訖行、行數、id／src／type）、<x-dc>、<helmet>、
<section>／<dialog>／<template> 等帶 id 的區塊、註解分隔標題（----、====、①②…）、全大寫常數宣告。
  --js     另列縮排 4 格以內的 function／class 宣告與 dc-runtime 元件的方法
  --ids    另列所有帶 id 的元素（很多，儀表板上千個）
  --find   另列符合正規式的行（最多 60 行），例如 --find "USAGE_UNITS|platform-usage"
"""
import argparse
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")
sys.stderr.reconfigure(encoding="utf-8")

BLOCK_OPEN = re.compile(r"<(style|script)\b([^>]*)>", re.I)
BLOCK_CLOSE = re.compile(r"</(style|script)\s*>", re.I)
ATTR = re.compile(r'\b(id|src|type|class|data-[\w-]+)\s*=\s*"([^"]*)"', re.I)
STRUCT = re.compile(r"<(section|dialog|template|main|header|footer|nav|aside|x-dc|helmet)\b([^>]*)>", re.I)
ANY_ID = re.compile(r'<([a-z][\w-]*)\b[^>]*\bid\s*=\s*"([^"]+)"', re.I)
BANNER = re.compile(
    r"(?:/\*|//|<!--)\s*(?:[-=]{3,}|[①-⑳❶-❿])\s*(.*?)\s*(?:[-=]{3,}\s*)?(?:\*/|-->)?\s*$"
)
CIRCLED_HEAD = re.compile(r"^\s*(?:/\*|//)\s*([①-⑳❶-❿].{0,80})")
CONST = re.compile(r"^\s{0,4}(?:const|let|var)\s+([A-Z][A-Z0-9_]{2,})\s*=")
FUNC = re.compile(r"^(\s{0,4})(?:async\s+)?(?:function\s*\*?\s*([A-Za-z_$][\w$]*)|class\s+([A-Za-z_$][\w$]*))")
METHOD = re.compile(
    r"^\s{2,4}(?:async\s+)?([a-z_$][\w$]*)\s*(?:\([^)]*\)\s*\{|=\s*(?:async\s*)?(?:\([^)]*\)|[a-zA-Z_$][\w$]*)\s*=>)"
)
KEYWORDS = {"if", "for", "while", "switch", "catch", "function", "return", "else"}


def short(text, n=110):
    text = re.sub(r"\s+", " ", text).strip()
    return text if len(text) <= n else text[: n - 1] + "…"


def attrs_of(raw):
    keep = []
    for k, v in ATTR.findall(raw):
        k = k.lower()
        if k == "class" and len(v) > 40:
            v = v[:39] + "…"
        keep.append(f'{k}="{v}"')
    return " ".join(keep)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file")
    ap.add_argument("--js", action="store_true")
    ap.add_argument("--ids", action="store_true")
    ap.add_argument("--find")
    a = ap.parse_args()

    with open(a.file, encoding="utf-8", errors="replace") as fh:
        lines = fh.read().split("\n")

    out = []          # (line_no, text)
    open_block = None  # (tag, start_line, attrs)
    in_dc_logic = False
    find_re = re.compile(a.find) if a.find else None
    found = []

    for no, line in enumerate(lines, 1):
        if find_re and len(found) < 60 and find_re.search(line):
            found.append((no, short(line, 150)))

        # <style>/<script> 區塊（同一行開關的外部 script 也列出）
        for m in BLOCK_OPEN.finditer(line):
            tag, raw = m.group(1).lower(), m.group(2)
            rest = line[m.end():]
            closes_here = re.search(rf"</{tag}\s*>", rest, re.I)
            if closes_here and len(rest[: closes_here.start()].strip()) < 200:
                out.append((no, f"<{tag} {attrs_of(raw)}>（同一行）".replace(" >", ">")))
            elif open_block is None:
                open_block = (tag, no, attrs_of(raw))
                in_dc_logic = 'text/x-dc' in raw
        if open_block and BLOCK_CLOSE.search(line) and (no > open_block[1] or line.count("<" + open_block[0]) == 0):
            tag, start, at = open_block
            label = f"<{tag}{(' ' + at) if at else ''}>"
            out.append((start, f"{label}  L{start}–L{no}（{no - start + 1} 行）"))
            open_block = None
            in_dc_logic = False

        # script 區塊裡的 HTML 字串（樣板字面值）不算版面結構
        for m in ([] if open_block and open_block[0] == "script" else STRUCT.finditer(line)):
            tag, raw = m.group(1).lower(), m.group(2)
            at = attrs_of(raw)
            if tag in ("x-dc", "helmet") or "id=" in at or (tag == "section" and at):
                out.append((no, f"<{tag}{(' ' + at) if at else ''}>"))

        b = BANNER.search(line) or CIRCLED_HEAD.search(line)
        if b and b.group(1).strip(" -=*/"):
            out.append((no, "§ " + short(b.group(1).strip(" -=*/"), 90)))

        c = CONST.match(line)
        if c:
            out.append((no, f"const {c.group(1)}"))

        if a.js:
            f = FUNC.match(line)
            if f and (f.group(2) or f.group(3)):
                kind = "class" if f.group(3) else "function"
                out.append((no, f"{'  ' if len(f.group(1)) > 2 else ''}{kind} {f.group(2) or f.group(3)}"))
            elif in_dc_logic:
                mm = METHOD.match(line)
                if mm and mm.group(1) not in KEYWORDS:
                    out.append((no, f"  method {mm.group(1)}()"))

        if a.ids:
            for tag, ident in ANY_ID.findall(line):
                if tag.lower() not in ("style", "script", "section", "dialog", "template"):
                    out.append((no, f"  #{ident} <{tag.lower()}>"))

    out.sort(key=lambda r: r[0])
    seen = set()
    print(f"{a.file}：{len(lines)} 行")
    for no, text in out:
        if (no, text) in seen:
            continue
        seen.add((no, text))
        print(f"L{no:<6} {text}")
    if find_re:
        print(f"\n--find {a.find}：{len(found)} 行" + ("（只列前 60）" if len(found) >= 60 else ""))
        for no, text in found:
            print(f"L{no:<6} {text}")


if __name__ == "__main__":
    main()
