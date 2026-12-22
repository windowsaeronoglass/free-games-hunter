---
name: free-games-hunter
description: 查询 Epic 和 Steam 当前限时免费游戏（Epic 假期每日免费、神秘游戏预告、Steam 限免候选），汇总标题、截止时间（北京时间）和领取链接，提醒用户及时领取。Use when the user asks about free games, Epic 免费游戏， Steam 限免， 今天有什么免费游戏， or wants a daily free-games check/reminder.
---

# free-games-hunter 🎁

帮用户盯住 Epic 和 Steam 的限时免费游戏，别让假期每日免费过期。

## 安装

```bash
npx skills add windowsaeronoglass/free-games-hunter
```

## 步骤

1. 运行本 skill 目录下的零依赖脚本（Python 3.9+，无需安装任何包）：

   ```bash
   python3 free_games.py            # Markdown 汇总
   python3 free_games.py --json     # 需要结构化数据时
   ```

   如果脚本不在本地，下载后运行：
   `curl -O https://raw.githubusercontent.com/windowsaeronoglass/free-games-hunter/main/free_games.py`

2. 把结果整理成简短提醒发给用户，重点突出：
   - Epic 当前免费游戏 + **北京时间截止时间** + 领取链接（最紧急，排第一）
   - Epic 即将免费 / 神秘游戏的开始时间
   - Steam 限免候选列表，并提醒用户点开确认是限免入库还是免费周末 / DLC

3. 如果用户想要每日自动检查，用去重模式避免重复打扰：

   ```bash
   python3 free_games.py --state ~/.free-games-state.json
   ```

   只报告没见过的新游戏；没有新游戏时简单说一句「今天没有新的免费游戏」即可。

## 注意

- 脚本只查询公开接口，不登录任何账号，也不能代替用户领取——领取需要用户自己点链接登录 Epic/Steam。
- Epic 神秘游戏揭晓前标题就是 "Mystery Game"，原价未公开属正常。
- 网络失败时脚本会在输出里标注哪个平台抓取失败，如实转告用户，不要编造游戏。
