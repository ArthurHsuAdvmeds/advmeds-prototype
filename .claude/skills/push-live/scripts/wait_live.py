"""push 之後：等這個 commit 的「Deploy GitHub Pages」跑完，再到線上確認新內容真的出來了。

用法（在 repo 根目錄，push 完馬上跑）：
  .tool/.venv/Scripts/python.exe -I .claude/skills/push-live/scripts/wait_live.py --path spec/flow_que/ --expect "這次改的一段文字"

  --path    要確認的頁面（repo 內路徑，資料夾結尾加 /）；可給多次
  --expect  線上檔案裡必須出現的文字（挑這次新加、舊版沒有的字串）；可給多次。
            個數和 --path 相同時依序配對（第 1 個 --expect 對第 1 個 --path），否則每一頁都要找到全部 --expect
  --sha     要等的 commit（預設 HEAD）
  --timeout 最多等幾秒（預設 600）

先用 gh（已登入）；沒有 gh 時改用 GitHub 公開 API。連續 push 時舊的部署會被取消
（cancel-in-progress），這時改等包含這個 commit 的較新部署。
"""
import argparse
import json
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request

sys.stdout.reconfigure(encoding="utf-8")
sys.stderr.reconfigure(encoding="utf-8")


def git(*args):
    r = subprocess.run(["git", *args], capture_output=True, text=True, encoding="utf-8")
    return r.stdout.strip(), r.returncode


def owner_repo():
    url, _ = git("remote", "get-url", "origin")
    m = re.search(r"github\.com[:/]([^/]+)/([^/]+?)(?:\.git)?$", url)
    if not m:
        sys.exit(f"看不懂 origin 網址：{url}")
    return m.group(1), m.group(2)


def list_runs(owner, repo):
    try:
        r = subprocess.run(
            ["gh", "run", "list", "--workflow", "pages.yml", "--branch", "main", "--limit", "10",
             "--json", "databaseId,headSha,status,conclusion,createdAt,url"],
            capture_output=True, text=True, encoding="utf-8")
        if r.returncode == 0:
            return [{"sha": x["headSha"], "status": x["status"], "conclusion": x["conclusion"] or "",
                     "created": x["createdAt"], "url": x["url"]} for x in json.loads(r.stdout)]
    except OSError:
        pass
    api = f"https://api.github.com/repos/{owner}/{repo}/actions/runs?branch=main&per_page=10"
    with urllib.request.urlopen(urllib.request.Request(api, headers={"User-Agent": "pages-check"}), timeout=20) as resp:
        data = json.load(resp)
    return [{"sha": x["head_sha"], "status": x["status"], "conclusion": x["conclusion"] or "",
             "created": x["created_at"], "url": x["html_url"]}
            for x in data["workflow_runs"] if x.get("path", "").endswith("pages.yml")]


def contains(newer_sha, sha):
    git("fetch", "origin", "main", "--quiet")
    _, code = git("merge-base", "--is-ancestor", sha, newer_sha)
    return code == 0


def wait_deploy(owner, repo, sha, deadline):
    print(f"等待 commit {sha[:7]} 的部署…")
    mine = None
    while time.time() < deadline:
        runs = list_runs(owner, repo)
        mine = next((r for r in runs if r["sha"] == sha), None) or mine
        if mine:
            if mine["status"] == "completed" and mine["conclusion"] == "success":
                print(f"✓ 部署成功 {mine['url']}")
                return True
            later = [r for r in runs if r["created"] > mine["created"]]
            ok = [r for r in later if r["status"] == "completed" and r["conclusion"] == "success"
                  and contains(r["sha"], sha)]
            if ok:
                print(f"✓ 由較新的部署一併上線（{ok[0]['sha'][:7]}）{ok[0]['url']}")
                return True
            if mine["status"] == "completed":
                if mine["conclusion"] != "cancelled":
                    print(f"✗ 部署失敗（{mine['conclusion']}）{mine['url']}")
                    return False
                if not later:
                    print(f"✗ 部署被取消、也沒有較新的部署 {mine['url']}")
                    return False
                print("  被較新的 push 取消，改等較新的部署…")
        time.sleep(10)
    print("✗ 等太久了，到 Actions 頁看狀態")
    return False


def check_live(owner, repo, path, expects, deadline):
    url = f"https://{owner.lower()}.github.io/{repo}/{path.lstrip('/')}"
    sep = "&" if "?" in url else "?"
    print(f"確認線上 {url}")
    last = ""
    while time.time() < deadline:
        req = urllib.request.Request(f"{url}{sep}_cb={int(time.time())}",
                                     headers={"Cache-Control": "no-cache", "Pragma": "no-cache",
                                              "User-Agent": "pages-check"})
        try:
            with urllib.request.urlopen(req, timeout=20) as resp:
                body = resp.read().decode("utf-8", "replace")
            missing = [e for e in expects if e not in body]
            if not missing:
                print(f"  ✓ 200，新內容已上線" + (f"（找到 {len(expects)} 段指定文字）" if expects else ""))
                return True
            last = f"還沒看到：{missing[0][:40]}"
        except urllib.error.HTTPError as e:
            last = f"HTTP {e.code}"
        except (urllib.error.URLError, ConnectionError, TimeoutError) as e:
            last = f"連線錯誤 {e}"
            if "reset" in str(e).lower() or "10054" in str(e):
                print("  ! 連線被重設：先別懷疑內容。曾遇過部分 GitHub Pages IP 的 HTTPS 被重設，"
                      "用 curl --resolve 主機:443:IP 逐個 IP 測（見 tsghb-dashboard/CLAUDE.md §9）")
        print(f"  … {last}，10 秒後再試")
        time.sleep(10)
    print(f"  ✗ 線上確認逾時：{last}")
    return False


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--path", action="append", default=[])
    ap.add_argument("--expect", action="append", default=[])
    ap.add_argument("--sha")
    ap.add_argument("--timeout", type=int, default=600)
    a = ap.parse_args()

    sha, code = git("rev-parse", "--verify", (a.sha or "HEAD") + "^{commit}")  # 短 SHA 也展開成完整的，才比對得到
    if code != 0:
        sys.exit(f"找不到 commit：{a.sha}")
    remote_has, _ = git("branch", "-r", "--contains", sha)
    if "origin/main" not in remote_has:
        sys.exit(f"origin/main 還沒有 {sha[:7]}：先 git push origin main")
    owner, repo = owner_repo()
    deadline = time.time() + a.timeout
    ok = wait_deploy(owner, repo, sha, deadline)
    if a.expect and len(a.expect) == len(a.path):
        checks = [(p, [e]) for p, e in zip(a.path, a.expect)]
    else:
        checks = [(p, a.expect) for p in a.path]
    for path, expects in checks if ok else []:
        ok = check_live(owner, repo, path, expects, min(deadline, time.time() + 120)) and ok
    if ok and a.path:
        print("瀏覽器還看到舊畫面多半是快取（Pages 快取 10 分鐘）：Ctrl+F5；載入共用 CSS／JS 的頁面記得換 ?v=")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
