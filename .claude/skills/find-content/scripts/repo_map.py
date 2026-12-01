"""即時列出 repo 裡每一個頁面（index.html）：大小、標題、技術、規格文件、總覽頁有沒有連到、git 狀態。
給關鍵字時只列相關的頁面，並列出各份 CLAUDE.md／README.md 裡提到關鍵字的行。

用法（在 repo 根目錄）：
  .tool/.venv/Scripts/python.exe -I .claude/skills/find-content/scripts/repo_map.py            全部頁面
  .tool/.venv/Scripts/python.exe -I .claude/skills/find-content/scripts/repo_map.py 備註 sessionStorage

欄位：路徑｜KB｜總覽（根目錄 index.html 有連到＝✓）｜git（新＝未追蹤、略＝.gitignore）｜技術｜<title>｜最近的規格文件
"""
import html
import re
import subprocess
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.stderr.reconfigure(encoding="utf-8")

SKIP_DIRS = {".git", ".tool", ".claude", "node_modules", "__pycache__"}
TECH = [
    ("dc-runtime", re.compile(r"<x-dc\b|dc-runtime\.js", re.I)),
    ("React", re.compile(r"react(?:-dom)?(?:\.production)?(?:\.min)?\.js|unpkg\.com/react|npm/react@", re.I)),
    ("htm", re.compile(r"npm/htm@", re.I)),
    ("Recharts", re.compile(r"recharts", re.I)),
    ("D3", re.compile(r"npm/d3@|d3\.v\d|d3\.min\.js", re.I)),
    ("topojson", re.compile(r"topojson", re.I)),
    ("Leaflet", re.compile(r"leaflet", re.I)),
    ("FontAwesome", re.compile(r"fontawesome|font-awesome", re.I)),
    ("iframe", re.compile(r"<iframe\b", re.I)),
]


def repo_root():
    here = Path.cwd().resolve()
    for p in [here, *here.parents]:
        if (p / ".git").exists():
            return p
    return Path(__file__).resolve().parents[4]


def git_lines(root, *args):
    try:
        r = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True, encoding="utf-8")
        return r.stdout.splitlines()
    except OSError:
        return []


def nearest_doc(root, d):
    for p in [d, *d.parents]:
        if p == root:
            break
        for name in ("CLAUDE.md", "README.md"):
            if (p / name).exists():
                return (p / name).relative_to(root).as_posix()
    return ""


def main():
    root = repo_root()
    keywords = [k for k in sys.argv[1:] if k.strip()]

    pages = sorted(
        p for p in root.rglob("index.html") if not any(part in SKIP_DIRS for part in p.relative_to(root).parts)
    )
    overview = (root / "index.html").read_text(encoding="utf-8", errors="replace")
    linked = set(re.findall(r'href="\./([^"#?]*)', overview))

    status = {}
    for line in git_lines(root, "status", "--porcelain", "--ignored", "-uall"):
        code, path = line[:2], line[3:].strip('"')
        status[path] = "新" if code == "??" else "略" if code == "!!" else "改"

    def git_state(rel_file):
        if rel_file in status:
            return status[rel_file]
        for path, st in status.items():
            if path.endswith("/") and rel_file.startswith(path):
                return st
        return ""

    rows = []
    for p in pages:
        rel_dir = p.parent.relative_to(root).as_posix()
        rel_dir = "" if rel_dir == "." else rel_dir + "/"
        text = p.read_text(encoding="utf-8", errors="replace")
        m = re.search(r"<title[^>]*>(.*?)</title>", text, re.I | re.S)
        title = html.unescape(re.sub(r"\s+", " ", m.group(1)).strip()) if m else ""
        tech = ",".join(name for name, rx in TECH if rx.search(text[:400000] + text[-200000:]))
        in_overview = "✓" if (rel_dir in linked or rel_dir + "index.html" in linked or rel_dir == "") else ""
        doc = nearest_doc(root, p.parent)
        rows.append((rel_dir or "(根目錄)", p.stat().st_size // 1024, in_overview,
                     git_state(p.relative_to(root).as_posix()), tech, title, doc))

    if keywords:
        low = [k.lower() for k in keywords]
        rows = [r for r in rows if any(k in " ".join(map(str, r)).lower() for k in low)] or rows

    print("路徑 | KB | 總覽 | git | 技術 | 標題 | 文件")
    for r in rows:
        print(" | ".join(str(x) for x in r))

    if keywords:
        docs = sorted(
            p for p in root.rglob("*.md")
            if p.name in ("CLAUDE.md", "README.md") and not any(part in SKIP_DIRS for part in p.relative_to(root).parts)
        )
        rx = re.compile("|".join(re.escape(k) for k in keywords), re.I)
        print(f"\n規格文件裡提到 {' / '.join(keywords)} 的行：")
        hits = 0
        for d in docs:
            for no, line in enumerate(d.read_text(encoding="utf-8", errors="replace").split("\n"), 1):
                if rx.search(line):
                    hits += 1
                    if hits <= 80:
                        s = re.sub(r"\s+", " ", line).strip()
                        print(f"{d.relative_to(root).as_posix()}:{no}  {s[:150]}")
        if hits > 80:
            print(f"…共 {hits} 行，只列前 80 行；關鍵字再具體一點")


if __name__ == "__main__":
    main()
