# 🎁 free-games-hunter

**Epic 假期每日免费 + Steam 限免，一条命令全盯住，再也不错过白嫖。**

> *Free games hunter for Epic & Steam: one zero-dependency Python command
> (or one sentence to your AI agent) lists today's free games with Beijing-time
> deadlines and claim links.*

Epic 假期特卖期间每天送一款神秘游戏，**过期不补**；Steam 也时不时有限免入库。
这个小工具把两边一起查好：游戏名、原价（接口公开时）、北京时间截止时间、领取链接，
直接生成 Markdown 或 JSON。零依赖，只要 Python 3.9+。

## 真实示例（2026-12-22 实测输出）

```markdown
# 🎁 今日免费游戏（2026-12-22 北京时间）

## Epic
- **Demonic Mahjong** — 免费领取截止 **2026-12-23 00:00**（北京时间）
  👉 https://store.epicgames.com/zh-CN/p/demonic-mahjong-b2778d

即将免费：
- Mystery Game 7 - Holiday Sale 2026 — 2026-12-23 00:00 开始，2026-12-24 00:00 截止（北京时间）
  👉 https://store.epicgames.com/zh-CN/free-games

## Steam 限时免费（候选）
- **Train Simulator Classic** — https://store.steampowered.com/app/24010/
- **The Holiday Express** — https://store.steampowered.com/app/222621/
- ……（完整输出见 examples/today.md）
```

## 用法一：一条命令

```bash
curl -O https://raw.githubusercontent.com/windowsaeronoglass/free-games-hunter/main/free_games.py
python3 free_games.py                  # Markdown 汇总
python3 free_games.py --json           # JSON，给脚本/机器人用
python3 free_games.py --state state.json   # 去重：只报没见过的新游戏
```

## 用法二：一句话让 AI agent 帮你盯（Skill）

本仓库自带 `SKILL.md`，装进 Claude Code / Codex 后说一句
「今天有什么免费游戏」就行：

```bash
npx skills add windowsaeronoglass/free-games-hunter
```

## 用法三：GitHub Actions 每日自动检查

把下面存成你仓库的 `.github/workflows/free-games.yml`，
每天北京时间 09:00 自动查一次，结果写进 Actions 摘要：

```yaml
name: free-games
on:
  schedule:
    - cron: "0 1 * * *"   # UTC 01:00 = 北京时间 09:00
  workflow_dispatch:
jobs:
  check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: |
          curl -O https://raw.githubusercontent.com/windowsaeronoglass/free-games-hunter/main/free_games.py
          python3 free_games.py >> "$GITHUB_STEP_SUMMARY"
```

## 说明

- 数据来自 Epic 官方公开接口 `freeGamesPromotions`（zh-CN / CN 区）
  和 Steam 商店搜索接口，不登录账号、不抓取需授权内容。
- Steam 列表是「免费 + 特惠」筛选结果，包含限免入库、免费周末和免费 DLC，
  输出里会明确提醒点开确认，不冒充全部是限免。
- 领取仍需自己点链接登录平台——本工具负责**提醒你别错过**。

## License

MIT。如果它帮你白嫖到一款游戏，点个 ⭐ 就是最好的回礼。
