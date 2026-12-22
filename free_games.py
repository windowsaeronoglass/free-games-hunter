#!/usr/bin/env python3
"""free-games-hunter: Epic + Steam 限时免费游戏，一条命令全盯住。🎁

零依赖，Python 3.9+，纯标准库。

用法:
  python3 free_games.py                 # Markdown 输出
  python3 free_games.py --json          # JSON 输出
  python3 free_games.py --state state.json   # 只报没见过的新游戏（去重）
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

EPIC_URL = ("https://store-site-backend-static.ak.epicgames.com/"
            "freeGamesPromotions?locale=zh-CN&country=CN&allowCountries=CN")
STEAM_URL = ("https://store.steampowered.com/search/results/?query&start=0"
             "&count=25&dynamic_data=&sort_by=_ASC&maxprice=free&specials=1&json=1")
BEIJING = timezone(timedelta(hours=8))
HEADERS = {"User-Agent": "Mozilla/5.0 (free-games-hunter)"}


def fetch_json(url: str) -> dict:
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.load(resp)


def to_beijing(iso: str) -> str:
    dt = datetime.fromisoformat(iso.replace("Z", "+00:00"))
    return dt.astimezone(BEIJING).strftime("%Y-%m-%d %H:%M")


def _offers(element: dict, key: str) -> list[dict]:
    promos = element.get("promotions") or {}
    out = []
    for group in promos.get(key) or []:
        out.extend(group.get("promotionalOffers") or [])
    return out


def parse_epic(data: dict) -> list[dict]:
    """解析 Epic freeGamesPromotions，返回当前免费 + 即将免费。"""
    elements = (data.get("data", {}).get("Catalog", {})
                .get("searchStore", {}).get("elements", []))
    games = []
    for e in elements:
        current = [o for o in _offers(e, "promotionalOffers")
                   if o.get("discountSetting", {}).get("discountPercentage") == 0]
        upcoming = [o for o in _offers(e, "upcomingPromotionalOffers")
                    if o.get("discountSetting", {}).get("discountPercentage") == 0]
        if not current and not upcoming:
            continue
        offer = (current or upcoming)[0]
        slug = e.get("productSlug") or ""
        if slug and slug != "[]":
            link = f"https://store.epicgames.com/zh-CN/p/{slug}"
        else:  # 神秘游戏还没揭晓，链到免费游戏页
            link = "https://store.epicgames.com/zh-CN/free-games"
        price = (e.get("price") or {}).get("totalPrice") or {}
        fmt = (price.get("fmtPrice") or {}).get("originalPrice")
        games.append({
            "platform": "Epic",
            "title": e.get("title", "未知游戏"),
            "status": "current" if current else "upcoming",
            "original_price": fmt if fmt not in (None, "0") else None,
            "currency": price.get("currencyCode"),
            "start_beijing": to_beijing(offer["startDate"]),
            "end_beijing": to_beijing(offer["endDate"]),
            "link": link,
            "id": f"epic:{e.get('urlSlug') or slug or e.get('title')}",
        })
    games.sort(key=lambda g: (g["status"] != "current", g["end_beijing"]))
    return games


def parse_steam(data: dict) -> list[dict]:
    """解析 Steam 搜索 JSON（maxprice=free & specials=1）。"""
    games = []
    for item in data.get("items", []):
        logo = item.get("logo", "")
        m = re.search(r"/apps/(\d+)/", logo)
        appid = m.group(1) if m else None
        games.append({
            "platform": "Steam",
            "title": item.get("name", "未知游戏"),
            "status": "current",
            "appid": appid,
            "link": (f"https://store.steampowered.com/app/{appid}/"
                     if appid else "https://store.steampowered.com/"),
            "note": "需点开确认：限免入库 / 免费周末 / 免费 DLC",
            "id": f"steam:{appid or item.get('name')}",
        })
    return games


def filter_new(games: list[dict], state_path: str) -> list[dict]:
    """--state 去重：只返回 state 文件里没记录过的游戏，并更新 state。"""
    path = Path(state_path)
    seen = set()
    if path.exists():
        try:
            seen = set(json.loads(path.read_text(encoding="utf-8")))
        except (ValueError, OSError):
            seen = set()
    new = [g for g in games if g["id"] not in seen]
    seen.update(g["id"] for g in games)
    path.write_text(json.dumps(sorted(seen), ensure_ascii=False, indent=1),
                    encoding="utf-8")
    return new


def render_markdown(epic: list[dict], steam: list[dict], errors: list[str]) -> str:
    today = datetime.now(BEIJING).strftime("%Y-%m-%d")
    lines = [f"# 🎁 今日免费游戏（{today} 北京时间）", ""]
    current = [g for g in epic if g["status"] == "current"]
    upcoming = [g for g in epic if g["status"] == "upcoming"]
    lines.append("## Epic")
    if current:
        for g in current:
            price = (f"（原价 {g['original_price']} {g['currency'] or ''}）"
                     if g["original_price"] else "")
            lines.append(f"- **{g['title']}**{price} — 免费领取截止 "
                         f"**{g['end_beijing']}**（北京时间）")
            lines.append(f"  👉 {g['link']}")
    else:
        lines.append("- 当前没有可领取的免费游戏")
    if upcoming:
        lines.append("")
        lines.append("即将免费：")
        for g in upcoming:
            lines.append(f"- {g['title']} — {g['start_beijing']} 开始，"
                         f"{g['end_beijing']} 截止（北京时间）")
            lines.append(f"  👉 {g['link']}")
    lines += ["", "## Steam 限时免费（候选）"]
    if steam:
        for g in steam:
            lines.append(f"- **{g['title']}** — {g['link']}")
        lines.append("")
        lines.append("> ⚠️ Steam 列表来自商店搜索（免费+特惠筛选），"
                     "请点开逐个确认是「限免入库」还是免费周末 / 免费 DLC，"
                     "别错过真正的限免，也别白高兴。")
    else:
        lines.append("- 当前没有搜到限时免费条目")
    for err in errors:
        lines += ["", f"> ⚠️ {err}"]
    lines += ["", "---", "由 [free-games-hunter](https://github.com/windowsaeronoglass/free-games-hunter) 生成"]
    return "\n".join(lines) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="free-games-hunter",
                                 description="Epic + Steam 限时免费游戏汇总")
    ap.add_argument("--json", action="store_true", help="输出 JSON")
    ap.add_argument("--state", metavar="FILE",
                    help="去重状态文件，只报告没见过的新游戏")
    args = ap.parse_args(argv)

    epic, steam, errors = [], [], []
    try:
        epic = parse_epic(fetch_json(EPIC_URL))
    except (urllib.error.URLError, TimeoutError, ValueError, KeyError) as e:
        errors.append(f"Epic 接口抓取失败：{e}")
    try:
        steam = parse_steam(fetch_json(STEAM_URL))
    except (urllib.error.URLError, TimeoutError, ValueError, KeyError) as e:
        errors.append(f"Steam 接口抓取失败：{e}")

    if args.state:
        kept = {g["id"] for g in filter_new(epic + steam, args.state)}
        epic = [g for g in epic if g["id"] in kept]
        steam = [g for g in steam if g["id"] in kept]

    if args.json:
        print(json.dumps({"epic": epic, "steam": steam, "errors": errors},
                         ensure_ascii=False, indent=2))
    else:
        print(render_markdown(epic, steam, errors), end="")
    return 1 if len(errors) == 2 else 0


if __name__ == "__main__":
    sys.exit(main())
