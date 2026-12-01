"""照截圖量尺寸、取色、放大細節、比對原型與截圖。只用 Pillow。

用法（在 repo 根目錄；py＝.tool/.venv/Scripts/python.exe -I）：
  py img_tool.py info IMG [--zoom 1.25]
  py img_tool.py pick IMG X,Y [X,Y ...] [--zoom 1.25]          取色（#RRGGBB）
  py img_tool.py scan IMG --row Y | --col X [--from A] [--to B] [--tol 10] [--min 2] [--zoom 1.25]
                                                                沿一列／一行找同色區段 → 量高度、寬度、間距
  py img_tool.py crop IMG X Y W H [--scale 3] [--out 檔名]       裁一塊放大（最近鄰），再用 Read 看
  py img_tool.py diff A B [--out 資料夾] [--tol 16]               兩張圖左上對齊比對，輸出差異圖與疊圖

--zoom：截圖時瀏覽器的縮放比例。輸出會另外換算成 CSS px（截圖 px ÷ zoom）。
例：2420 寬的截圖是 1936 寬的瀏覽器開 125% → --zoom 1.25；Retina／2 倍設計稿 → --zoom 2。
"""
import argparse
import os
import sys
import tempfile

from PIL import Image, ImageChops

sys.stdout.reconfigure(encoding="utf-8")
sys.stderr.reconfigure(encoding="utf-8")


def hexc(px):
    return "#{:02X}{:02X}{:02X}".format(*px[:3])


def css(v, zoom):
    if zoom == 1:
        return ""
    r = v / zoom
    return f"（CSS {r:.1f}）" if abs(r - round(r)) > 0.05 else f"（CSS {round(r)}）"


def near(a, b, tol):
    return max(abs(a[i] - b[i]) for i in range(3)) <= tol


def cmd_info(a):
    im = Image.open(a.img)
    w, h = im.size
    print(f"{a.img}：{w}×{h} {im.mode}" + (f"，換算 CSS {w / a.zoom:.0f}×{h / a.zoom:.0f}" if a.zoom != 1 else ""))


def cmd_pick(a):
    im = Image.open(a.img).convert("RGB")
    for p in a.points:
        x, y = (int(v) for v in p.split(","))
        print(f"({x},{y}){css(x, a.zoom)}{css(y, a.zoom)} → {hexc(im.getpixel((x, y)))}")


def cmd_scan(a):
    im = Image.open(a.img).convert("RGB")
    w, h = im.size
    if (a.row is None) == (a.col is None):
        sys.exit("--row 和 --col 要給其中一個")
    if a.row is not None:
        n, get, label = w, (lambda i: im.getpixel((i, a.row))), f"第 {a.row} 列（橫向，x 座標）"
    else:
        n, get, label = h, (lambda i: im.getpixel((a.col, i))), f"第 {a.col} 行（直向，y 座標）"
    lo, hi = a.start or 0, min(a.end or n, n)
    print(label)
    i = lo
    while i < hi:
        c = get(i)
        j = i + 1
        while j < hi and near(get(j), c, a.tol):
            j += 1
        if j - i >= a.min:
            start = f"  起點 CSS {i / a.zoom:.1f}" if a.zoom != 1 else ""
            print(f"  {i}–{j - 1}  長 {j - i}{css(j - i, a.zoom)}{start}  {hexc(c)}")
        i = j


def cmd_crop(a):
    im = Image.open(a.img)
    box = im.crop((a.x, a.y, a.x + a.w, a.y + a.h))
    if a.scale != 1:
        box = box.resize((a.w * a.scale, a.h * a.scale), Image.NEAREST)
    out = a.out or os.path.join(tempfile.gettempdir(), f"crop-{a.x}-{a.y}-{a.w}x{a.h}.png")
    box.save(out)
    print(out)


def cmd_diff(a):
    A = Image.open(a.a).convert("RGB")
    B = Image.open(a.b).convert("RGB")
    w, h = min(A.width, B.width), min(A.height, B.height)
    if A.size != B.size:
        print(f"尺寸不同：A {A.width}×{A.height}、B {B.width}×{B.height}，只比左上角 {w}×{h}")
    A, B = A.crop((0, 0, w, h)), B.crop((0, 0, w, h))
    d = ImageChops.difference(A, B).convert("L").point(lambda v: 255 if v > a.tol else 0)
    count = d.histogram()[255]
    bbox = d.getbbox()
    print(f"差異像素 {count}／{w * h}（{count / (w * h):.2%}），容許 {a.tol}")
    print(f"差異範圍 {bbox}" if bbox else "完全相同")
    os.makedirs(a.out, exist_ok=True)
    dim = Image.blend(A, Image.new("RGB", A.size, (255, 255, 255)), 0.6)
    red = Image.new("RGB", A.size, (230, 0, 0))
    Image.composite(red, dim, d).save(os.path.join(a.out, "diff.png"))
    Image.blend(A, B, 0.5).save(os.path.join(a.out, "overlay.png"))
    # 每 50px 一格，列出差異最多的橫條，方便知道要看哪一段
    bands = []
    for y0 in range(0, h, 50):
        n = d.crop((0, y0, w, min(y0 + 50, h))).histogram()[255]
        if n:
            bands.append((n, y0))
    for n, y0 in sorted(bands, reverse=True)[:5]:
        print(f"  y {y0}–{min(y0 + 49, h - 1)}：{n} px 不同")
    print(f"差異圖 {os.path.join(a.out, 'diff.png')}（紅＝不同）")
    print(f"疊圖   {os.path.join(a.out, 'overlay.png')}（A、B 各半透明，錯位會出現重影）")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("info"); p.add_argument("img"); p.add_argument("--zoom", type=float, default=1)
    p.set_defaults(fn=cmd_info)
    p = sub.add_parser("pick"); p.add_argument("img"); p.add_argument("points", nargs="+")
    p.add_argument("--zoom", type=float, default=1); p.set_defaults(fn=cmd_pick)
    p = sub.add_parser("scan"); p.add_argument("img")
    p.add_argument("--row", type=int); p.add_argument("--col", type=int)
    p.add_argument("--from", dest="start", type=int); p.add_argument("--to", dest="end", type=int)
    p.add_argument("--tol", type=int, default=10); p.add_argument("--min", type=int, default=2)
    p.add_argument("--zoom", type=float, default=1); p.set_defaults(fn=cmd_scan)
    p = sub.add_parser("crop"); p.add_argument("img")
    for k in ("x", "y", "w", "h"):
        p.add_argument(k, type=int)
    p.add_argument("--scale", type=int, default=3); p.add_argument("--out"); p.set_defaults(fn=cmd_crop)
    p = sub.add_parser("diff"); p.add_argument("a"); p.add_argument("b")
    p.add_argument("--out", default=os.path.join(tempfile.gettempdir(), "advmeds-diff"))
    p.add_argument("--tol", type=int, default=16); p.set_defaults(fn=cmd_diff)

    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
