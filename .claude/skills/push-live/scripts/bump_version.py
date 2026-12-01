"""把資料夾裡所有 ?v=YYYYMMDD[字母] 換成同一個新版本號，讓瀏覽器不會拿快取的舊 CSS／JS／iframe 頁。

規則（照 repo 慣例）：當天第一次是 YYYYMMDD，同一天再改就加字母 b、c、d…（沒有 a）。
只動 8 位數日期開頭的版本號，YouTube 的 ?v=影片ID 之類不會被改到。

用法（在 repo 根目錄）：
  .tool/.venv/Scripts/python.exe -I .claude/skills/push-live/scripts/bump_version.py spec/tsghb_commend [其他資料夾…] [--dry-run]
"""
import argparse
import datetime
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.stderr.reconfigure(encoding="utf-8")

VER = re.compile(r"(\?v=)(\d{8})([a-z]?)(?![0-9A-Za-z])")
EXTS = {".html", ".js", ".css"}
SKIP = {".git", "ref", "node_modules"}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folders", nargs="+")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--date", help="指定日期 YYYYMMDD（預設今天）")
    a = ap.parse_args()

    files = []
    for folder in a.folders:
        base = Path(folder)
        if not base.is_dir():
            sys.exit(f"不是資料夾：{folder}")
        files += [p for p in base.rglob("*") if p.suffix in EXTS and not SKIP & set(p.parts)]

    texts = {p: p.read_text(encoding="utf-8") for p in files}
    found = [(m.group(2), m.group(3)) for t in texts.values() for m in VER.finditer(t)]
    if not found:
        sys.exit("這些資料夾裡沒有 ?v=YYYYMMDD 版本號，不用換")

    today = a.date or datetime.date.today().strftime("%Y%m%d")
    letters = [ltr for d, ltr in found if d == today]
    if letters:
        top = max((ltr or "a") for ltr in letters)
        new = today + chr(ord(top) + 1)
    else:
        new = today
    old = sorted({d + ltr for d, ltr in found})
    print(f"原本的版本號：{', '.join(old)} → 新版本號：{new}")

    for p, t in texts.items():
        n = len(VER.findall(t))
        if not n:
            continue
        print(f"  {p.as_posix()}：{n} 處")
        if not a.dry_run:
            with open(p, "w", encoding="utf-8", newline="") as fh:
                fh.write(VER.sub(lambda m: m.group(1) + new, t))
    if a.dry_run:
        print("（--dry-run，沒有寫入）")


if __name__ == "__main__":
    main()
