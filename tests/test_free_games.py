import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from free_games import filter_new, parse_epic, parse_steam, render_markdown

EPIC_SAMPLE = {
    "data": {"Catalog": {"searchStore": {"elements": [
        {
            "title": "Demonic Mahjong",
            "productSlug": "demonic-mahjong-b2778d",
            "urlSlug": "holidaysale-mysterygame6-2026",
            "price": {"totalPrice": {"currencyCode": "CNY",
                                     "fmtPrice": {"originalPrice": "¥45.00"}}},
            "promotions": {
                "promotionalOffers": [{"promotionalOffers": [{
                    "startDate": "2026-12-21T16:00:00.000Z",
                    "endDate": "2026-12-22T16:00:00.000Z",
                    "discountSetting": {"discountPercentage": 0}}]}],
                "upcomingPromotionalOffers": []},
        },
        {
            "title": "Mystery Game 7 - Holiday Sale 2026",
            "productSlug": "[]",
            "urlSlug": "holidaysale-mysterygame7-2026",
            "price": {"totalPrice": {"currencyCode": "CNY",
                                     "fmtPrice": {"originalPrice": "0"}}},
            "promotions": {
                "promotionalOffers": [],
                "upcomingPromotionalOffers": [{"promotionalOffers": [{
                    "startDate": "2026-12-22T16:00:00.000Z",
                    "endDate": "2026-12-23T16:00:00.000Z",
                    "discountSetting": {"discountPercentage": 0}}]}]},
        },
        {  # 只是打折、不是免费，应被过滤
            "title": "Half Price Game",
            "productSlug": "half-price",
            "urlSlug": "half-price",
            "price": {"totalPrice": {"currencyCode": "CNY",
                                     "fmtPrice": {"originalPrice": "¥90.00"}}},
            "promotions": {
                "promotionalOffers": [{"promotionalOffers": [{
                    "startDate": "2026-12-21T16:00:00.000Z",
                    "endDate": "2026-12-28T16:00:00.000Z",
                    "discountSetting": {"discountPercentage": 50}}]}],
                "upcomingPromotionalOffers": []},
        },
    ]}}}
}

STEAM_SAMPLE = {"items": [
    {"name": "Train Simulator Classic",
     "logo": "https://shared.fastly.steamstatic.com/store_item_assets/steam/apps/24010/capsule.jpg"},
    {"name": "No Logo Game", "logo": ""},
]}


class TestEpic(unittest.TestCase):
    def test_parse_current_and_upcoming(self):
        games = parse_epic(EPIC_SAMPLE)
        self.assertEqual(len(games), 2)  # 半价游戏被过滤
        current, upcoming = games
        self.assertEqual(current["title"], "Demonic Mahjong")
        self.assertEqual(current["status"], "current")
        self.assertEqual(current["end_beijing"], "2026-12-23 00:00")  # UTC+8
        self.assertEqual(current["original_price"], "¥45.00")
        self.assertEqual(current["link"],
                         "https://store.epicgames.com/zh-CN/p/demonic-mahjong-b2778d")
        self.assertEqual(upcoming["status"], "upcoming")
        self.assertIsNone(upcoming["original_price"])  # 神秘游戏原价未公开
        self.assertEqual(upcoming["link"],
                         "https://store.epicgames.com/zh-CN/free-games")


class TestSteam(unittest.TestCase):
    def test_parse_appid_from_logo(self):
        games = parse_steam(STEAM_SAMPLE)
        self.assertEqual(games[0]["appid"], "24010")
        self.assertEqual(games[0]["link"],
                         "https://store.steampowered.com/app/24010/")
        self.assertIn("确认", games[0]["note"])
        self.assertIsNone(games[1]["appid"])


class TestDedup(unittest.TestCase):
    def test_filter_new(self):
        games = [{"id": "epic:a"}, {"id": "steam:1"}]
        with tempfile.TemporaryDirectory() as d:
            state = str(Path(d) / "state.json")
            self.assertEqual(len(filter_new(games, state)), 2)
            self.assertEqual(filter_new(games, state), [])  # 第二次全是旧的
            new = filter_new(games + [{"id": "epic:b"}], state)
            self.assertEqual([g["id"] for g in new], ["epic:b"])
            saved = json.loads(Path(state).read_text())
            self.assertEqual(sorted(saved), ["epic:a", "epic:b", "steam:1"])


class TestRender(unittest.TestCase):
    def test_markdown(self):
        md = render_markdown(parse_epic(EPIC_SAMPLE),
                             parse_steam(STEAM_SAMPLE), [])
        self.assertIn("Demonic Mahjong", md)
        self.assertIn("2026-12-23 00:00", md)
        self.assertIn("免费周末", md)


if __name__ == "__main__":
    unittest.main()
