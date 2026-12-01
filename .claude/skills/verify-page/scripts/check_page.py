"""用 Playwright（系統 Chrome）開頁面，依各寬度截圖，並回報 console 錯誤、頁面例外、載入失敗與左右捲（爆版）。

用法（在 repo 根目錄）：
  .tool/.venv/Scripts/python.exe -I .claude/skills/verify-page/scripts/check_page.py <repo 內路徑或網址> [選項]

  <repo 內路徑>  例如 spec/flow_que/ 或 spec/tsghb_commend/back/index.html#note。
                 預設自己起一個本機 http 伺服器（根目錄＝repo），跟 GitHub Pages 一樣走 http；
                 加 --file 改用 file:// 開（repo 規則要求 file:// 也能用）。
  <網址>         http(s):// 或 file:// 直接開，例如線上版 https://arthurhsuadvmeds.github.io/advmeds-prototype/spec/flow_que/

選項：
  --widths 1920,1440,390   要檢查的寬度（預設這三個）；高度 --height 900（手機寬度自動用 844）
  --out DIR                截圖資料夾（預設系統暫存資料夾下的 advmeds-check）
  --full                   另存整頁截圖
  --eval "JS"              載入後依序執行（可給多次），例如 --eval "document.querySelector('[data-page=back]').click()"
  --wait 1200              每次載入／執行後等待的毫秒數
  --touch                  760 以下的寬度模擬觸控手機（pointer: coarse）
  --clip                   另外列出文字被 overflow:hidden 切掉的元素（儀表板查爆版用）

結束碼：有錯誤或左右捲時為 1，其餘為 0。本機伺服器的 /favicon.ico 404 不算錯誤。
"""
import argparse
import functools
import http.server
import os
import sys
import tempfile
import threading
from pathlib import Path
from urllib.parse import quote

from playwright.sync_api import sync_playwright

sys.stdout.reconfigure(encoding="utf-8")
sys.stderr.reconfigure(encoding="utf-8")

OVERFLOW_JS = """() => {
  const vw = document.documentElement.clientWidth;
  const sw = document.documentElement.scrollWidth;
  const out = [];
  if (sw > vw + 1) {
    for (const e of document.querySelectorAll('body *')) {
      const r = e.getBoundingClientRect();
      if (r.width === 0 || r.right <= vw + 1) continue;
      if ([...e.children].some(c => c.getBoundingClientRect().right > vw + 1)) continue;
      let p = e.parentElement, clipped = false;
      while (p && p !== document.body) {
        const ox = getComputedStyle(p).overflowX;
        if (ox !== 'visible') { clipped = true; break; }
        p = p.parentElement;
      }
      if (clipped) continue;
      const cls = typeof e.className === 'string' && e.className ? '.' + e.className.trim().split(/\\s+/).join('.') : '';
      out.push(`${e.tagName.toLowerCase()}${e.id ? '#' + e.id : ''}${cls} right=${Math.round(r.right)} w=${Math.round(r.width)} 「${(e.textContent || '').trim().slice(0, 24)}」`);
      if (out.length >= 12) break;
    }
  }
  return { vw, sw, out };
}"""

CLIP_JS = """() => {
  const out = [];
  for (const e of document.querySelectorAll('body *')) {
    const cs = getComputedStyle(e);
    if (cs.display === 'none' || cs.visibility === 'hidden') continue;
    const hidX = cs.overflowX === 'hidden' || cs.overflowX === 'clip';
    const hidY = cs.overflowY === 'hidden' || cs.overflowY === 'clip';
    if (!hidX && !hidY) continue;
    const txt = (e.innerText || '').trim();
    if (!txt || e.getBoundingClientRect().width === 0) continue;
    if (cs.textOverflow === 'ellipsis') continue;
    const cutX = hidX && e.scrollWidth > e.clientWidth + 2;
    const cutY = hidY && e.scrollHeight > e.clientHeight + 2;
    if (!cutX && !cutY) continue;
    const cls = typeof e.className === 'string' && e.className ? '.' + e.className.trim().split(/\\s+/).slice(0, 3).join('.') : '';
    out.push(`${e.tagName.toLowerCase()}${e.id ? '#' + e.id : ''}${cls} ${cutX ? '寬' : ''}${cutY ? '高' : ''}被切 「${txt.slice(0, 24).replace(/\\s+/g, ' ')}」`);
    if (out.length >= 15) break;
  }
  return out;
}"""


def repo_root():
    here = Path.cwd().resolve()
    for p in [here, *here.parents]:
        if (p / ".git").exists():
            return p
    return Path(__file__).resolve().parents[4]


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()


def build_url(target, use_file):
    if "://" in target:
        return target, None
    root = repo_root()
    path, frag = (target.split("#", 1) + [""])[:2]
    path, query = (path.split("?", 1) + [""])[:2]
    local = (root / path).resolve()
    if not local.exists():
        sys.exit(f"找不到 {local}")
    if local.is_dir():
        local = local / "index.html"
    suffix = (("?" + query) if query else "") + (("#" + frag) if frag else "")
    if use_file:
        return local.as_uri() + suffix, None
    handler = functools.partial(QuietHandler, directory=str(root))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    rel = local.relative_to(root).as_posix()
    if rel.endswith("index.html"):
        rel = rel[: -len("index.html")]
    return f"http://127.0.0.1:{server.server_port}/{quote(rel)}{suffix}", server


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("target")
    ap.add_argument("--widths", default="1920,1440,390")
    ap.add_argument("--height", type=int, default=900)
    ap.add_argument("--out", default=os.path.join(tempfile.gettempdir(), "advmeds-check"))
    ap.add_argument("--full", action="store_true")
    ap.add_argument("--eval", action="append", default=[])
    ap.add_argument("--wait", type=int, default=1200)
    ap.add_argument("--file", action="store_true")
    ap.add_argument("--touch", action="store_true")
    ap.add_argument("--clip", action="store_true")
    a = ap.parse_args()

    url, server = build_url(a.target, a.file)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    widths = [int(w) for w in a.widths.split(",") if w.strip()]
    print(f"開啟 {url}")
    bad = False

    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=True)
        for w in widths:
            h = 844 if w <= 480 else a.height
            touch = a.touch and w <= 760
            ctx = browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=1,
                                      reduced_motion="reduce", is_mobile=touch, has_touch=touch)
            page = ctx.new_page()
            errors, warnings, failed = [], [], []

            def on_console(m, errors=errors, warnings=warnings):
                where = (m.location or {}).get("url", "")
                if where.endswith("/favicon.ico"):
                    return
                text = m.text + (f"（{where}）" if where and m.type == "error" else "")
                (errors if m.type == "error" else warnings if m.type == "warning" else []).append(text)

            def on_failed(r, failed=failed, warnings=warnings):
                # ERR_ABORTED 多半是被新的導覽取代（例如切換頁換 iframe），只當警告
                (warnings if "ERR_ABORTED" in str(r.failure) else failed).append(f"{r.failure} {r.url}")

            page.on("console", on_console)
            page.on("pageerror", lambda e: errors.append(f"[例外] {e}"))
            page.on("requestfailed", on_failed)
            page.on("response", lambda r: r.status >= 400 and not r.url.endswith("/favicon.ico")
                    and failed.append(f"HTTP {r.status} {r.url}"))
            try:
                page.goto(url, wait_until="load", timeout=60000)
            except Exception as e:  # noqa: BLE001
                errors.append(f"[載入失敗] {e}")
            page.wait_for_timeout(a.wait)
            results = []
            for js in a.eval:
                try:
                    value = page.evaluate(js)
                    if value is not None:
                        results.append(f"{js[:60]} → {str(value)[:200]}")
                except Exception as e:  # noqa: BLE001
                    errors.append(f"[--eval 失敗] {js[:60]}：{e}")
                page.wait_for_timeout(a.wait)
            ov = page.evaluate(OVERFLOW_JS)
            shot = out / f"check-{w}.png"
            page.screenshot(path=str(shot))
            full = ""
            if a.full:
                full_path = out / f"check-{w}-full.png"
                page.screenshot(path=str(full_path), full_page=True)
                full = f"、整頁 {full_path}"

            print(f"\n== {w}×{h}{'（觸控）' if touch else ''}")
            print(f"   console 錯誤 {len(errors)}、警告 {len(warnings)}、載入失敗 {len(failed)}")
            for r in results:
                print(f"   = {r}")
            for e in errors[:10]:
                print(f"   ✗ {e[:300]}")
            for f in failed[:10]:
                print(f"   ✗ {f[:300]}")
            for wv in warnings[:5]:
                print(f"   ! {wv[:200]}")
            if ov["sw"] > ov["vw"] + 1:
                print(f"   ✗ 左右捲：內容寬 {ov['sw']} > 視窗 {ov['vw']}，超出的元素：")
                for line in ov["out"]:
                    print(f"     - {line}")
            else:
                print(f"   ✓ 沒有左右捲（{ov['sw']}）")
            if a.clip:
                cut = page.evaluate(CLIP_JS)
                print(f"   被切掉的文字：{len(cut)} 處" + ("" if cut else "（無）"))
                for line in cut:
                    print(f"     - {line}")
            print(f"   截圖 {shot}{full}")
            bad = bad or bool(errors or failed or ov["sw"] > ov["vw"] + 1)
            ctx.close()
        browser.close()
    if server:
        server.shutdown()
    print("\n結果：" + ("有問題，見上面 ✗" if bad else "通過"))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
