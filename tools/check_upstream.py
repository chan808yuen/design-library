#!/usr/bin/env python3
"""每日檢查上游 VoltAgent/awesome-design-md 的品牌清單有否增刪。

- 新增品牌：加入 品牌地址.md，並在 分類附錄.md 的「待分類」一節列出（待日後歸類）。
- 移除品牌：自 品牌地址.md 與 分類附錄.md 同步刪除。
- 分類附錄各節數目與總數自動重算。
- 基準狀態存於 tools/upstream-state.json。

只用 Python 標準庫。GitHub API 以環境變數 GITHUB_TOKEN 認證（Actions 內自動提供）。
測試模式：環境變數 FAKE_UPSTREAM 為逗號分隔的品牌 slug 清單時，不呼叫 API，直接以該清單作上游現況。
"""
import json
import os
import re
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ADDR_FILE = os.path.join(ROOT, "品牌地址.md")
APPENDIX_FILE = os.path.join(ROOT, "分類附錄.md")
STATE_FILE = os.path.join(ROOT, "tools", "upstream-state.json")
UPSTREAM_API = "https://api.github.com/repos/VoltAgent/awesome-design-md/contents/design-md"
URL_TMPL = "https://github.com/VoltAgent/awesome-design-md/blob/main/design-md/{slug}/DESIGN.md"
PENDING_HEADING = "待分類"


def fetch_upstream():
    fake = os.environ.get("FAKE_UPSTREAM")
    if fake is not None:
        return sorted(s.strip() for s in fake.split(",") if s.strip())
    req = urllib.request.Request(UPSTREAM_API, headers={"Accept": "application/vnd.github+json"})
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=60) as resp:
        items = json.load(resp)
    return sorted(i["name"] for i in items if i.get("type") == "dir")


def brand_line(slug):
    return f"- {slug}：{URL_TMPL.format(slug=slug)}"


def remove_brand_lines(text, slugs):
    for slug in slugs:
        text = re.sub(rf"^- {re.escape(slug)}：.*\n", "", text, flags=re.M)
    return text


def recount_appendix(text):
    lines = text.split("\n")
    out = []
    i = 0
    total = 0
    while i < len(lines):
        line = lines[i]
        m = re.match(r"^## (.+)（\d+）$", line)
        if m:
            j = i + 1
            count = 0
            while j < len(lines) and not lines[j].startswith("## "):
                if lines[j].startswith("- "):
                    count += 1
                j += 1
            total += count
            out.append(f"## {m.group(1)}（{count}）")
        else:
            out.append(line)
        i += 1
    text = "\n".join(out)
    text = re.sub(r"^\d+ 份品牌 DESIGN\.md", f"{total} 份品牌 DESIGN.md", text, flags=re.M)
    return text


def main():
    upstream = fetch_upstream()
    with open(STATE_FILE, encoding="utf-8") as f:
        state = json.load(f)["brands"]
    added = [s for s in upstream if s not in state]
    removed = [s for s in state if s not in upstream]
    if not added and not removed:
        print("上游品牌清單無增刪，無須更新。")
        return 0

    with open(ADDR_FILE, encoding="utf-8") as f:
        addr = f.read()
    addr = remove_brand_lines(addr, removed)
    if added:
        if not addr.endswith("\n"):
            addr += "\n"
        addr += "\n".join(brand_line(s) for s in added) + "\n"
    with open(ADDR_FILE, "w", encoding="utf-8") as f:
        f.write(addr)

    with open(APPENDIX_FILE, encoding="utf-8") as f:
        appx = f.read()
    appx = remove_brand_lines(appx, removed)
    if added:
        new_lines = "\n".join(brand_line(s) for s in added)
        m = re.search(rf"^## {PENDING_HEADING}（\d+）$", appx, flags=re.M)
        if m:
            # 插入到「待分類」一節之末（下一節標題之前，或檔案之末）
            nxt = appx.find("\n## ", m.end())
            if nxt == -1:
                appx = appx.rstrip("\n") + "\n" + new_lines + "\n"
            else:
                appx = appx[:nxt].rstrip("\n") + "\n" + new_lines + "\n" + appx[nxt:]
        else:
            if not appx.endswith("\n"):
                appx += "\n"
            appx += f"\n## {PENDING_HEADING}（0）\n\n{new_lines}\n"
    appx = recount_appendix(appx)
    with open(APPENDIX_FILE, "w", encoding="utf-8") as f:
        f.write(appx)

    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump({"brands": upstream}, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print(f"已更新：新增 {len(added)} 個品牌 {added}；移除 {len(removed)} 個品牌 {removed}。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
