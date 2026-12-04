#!/usr/bin/env python3
"""Regression checks for data/books.json validation and bundle generation."""
from __future__ import annotations

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("build_data_under_test", ROOT / "scripts" / "build_data.py")
build_data = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(build_data)


class BuildDataTests(unittest.TestCase):
    def test_isbn13_checksum(self) -> None:
        self.assertTrue(build_data.valid_isbn13("9787533256739"))
        self.assertTrue(build_data.valid_isbn13("9787543464582"))
        self.assertFalse(build_data.valid_isbn13("9780763642641"))
        self.assertTrue(build_data.valid_isbn13("9780805017908"))  # valid checksum, wrong book; excluded by data test
        self.assertFalse(build_data.valid_isbn13("123456789012"))
        self.assertFalse(build_data.valid_isbn13("978753325673x"))

    def test_current_library_and_bundle(self) -> None:
        data = json.loads((ROOT / "data" / "books.json").read_text(encoding="utf-8"))
        books = data["books"]
        self.assertGreaterEqual(len(books), 18)
        ids = [book["id"] for book in books]
        self.assertEqual(len(ids), len(set(ids)))
        approved = [book for book in books if book["review_status"] == "approved"]
        pending = {book["id"] for book in books if book["review_status"] == "pending"}
        self.assertEqual(pending, set())
        self.assertEqual(len(approved), 95)
        reopened = {
            "a3-farm-sounds": "9787544857796",
            "a3-i-like-myself": "9787556207121",
            "a3-i-am-a-cat": "9787551155960",
            "a3-my-lucky-day": "9787534640117",
            "a3-where-is-my-tooth": "9787570720286",
        }
        by_id = {book["id"]: book for book in approved}
        for book_id, isbn in reopened.items():
            self.assertIn(book_id, by_id)
            self.assertEqual(by_id[book_id]["isbn"], isbn)
            self.assertTrue(by_id[book_id]["evidence_scope"])
            self.assertIsInstance(by_id[book_id]["unresolved_fields"], list)
            self.assertNotIn("edition_number", by_id[book_id])
        self.assertEqual(by_id["a3-farm-sounds"]["title"], "农场里边谁在吵")
        self.assertEqual(by_id["a3-farm-sounds"]["aliases"], ["农场里面谁在吵"])
        # Group-1 external audit corrections: identity fixes, not cosmetic edits.
        hiding = by_id["who-is-hiding"]
        self.assertEqual((hiding["author"], hiding["illustrator"], hiding["translator"]), ("大西悟", "大西悟", "蒲蒲兰"))
        self.assertEqual((hiding["isbn"], hiding["published_year"]), ("9787539130507", 2005))
        self.assertEqual(hiding["original_title"], "かくれているのだあれ?")
        pupu = by_id["pu-pu-pu"]
        self.assertEqual((pupu["author"], pupu["illustrator"], pupu["translator"]), ("谷川俊太郎", "元永定正", "猿渡静子"))
        self.assertEqual(pupu["original_title"], "もこもこもこ")
        self.assertIn("抽象图画", pupu["tags"])
        self.assertNotIn("无字书", pupu["tags"])
        self.assertEqual(by_id["frederick"]["original_title"], "Frederick")
        self.assertEqual(by_id["beng-beng-beng"]["original_title"], "ぴょーん")
        self.assertEqual(by_id["grandfather-has-a-plan"]["original_title"], "Something from Nothing")
        all_by_id = {book["id"]: book for book in books}
        self.assertEqual(all_by_id["frog-and-toad"]["original_title"], "Frog and Toad")
        self.assertEqual(len(all_by_id["frog-and-toad"]["volumes"]), 4)
        self.assertEqual(all_by_id["frog-and-toad"]["isbn"], "9787533260897")
        self.assertEqual(all_by_id["pat-the-bunny"]["publisher"], "Golden Books")
        self.assertEqual(all_by_id["where-is-baby-bear"]["review_status"], "rejected")
        xiaobu = all_by_id["baby-touch-peekaboo"]
        self.assertEqual(xiaobu["title"], "猜猜我是谁洞洞游戏书")
        self.assertEqual(xiaobu["isbn"], "9787534463839")
        self.assertEqual(xiaobu["source_urls"], [])
        self.assertEqual(xiaobu["source_note"], "站长亲自查找（2026-12-04）")
        self.assertNotIn("纸板书", all_by_id["where-is-baby-bear"]["tags"])
        # Group-2 external audit: filled years, institution translator, visible edition wording.
        self.assertEqual(all_by_id["a2-36242679"]["published_year"], 2023)
        self.assertEqual(all_by_id["a2-36242680"]["published_year"], 2023)
        self.assertEqual(all_by_id["who-is-crying"]["translator"], "蒲蒲兰（机构）")
        self.assertEqual(all_by_id["a2-10546116"]["translator"], "蒲蒲兰（机构）")
        self.assertEqual(all_by_id["play-together"]["edition"], "2018 平装；信谊宝宝起步走；单册")
        self.assertNotIn("装帧", all_by_id["a2-36242680"]["edition"])
        self.assertIn("精装", all_by_id["a2-6785991"]["edition"])
        # Platform read-alouds live in content_sources, never in bibliographic source_urls.
        platform_marks = ("douyin.com", "xiaohongshu.com", "bilibili.com", "baike.baidu.com")
        for book_id in ("a3-farm-sounds", "a3-i-like-myself", "a3-i-am-a-cat", "a3-my-lucky-day", "a3-where-is-my-tooth"):
            record = all_by_id[book_id]
            self.assertTrue(record["content_sources"], book_id)
            self.assertFalse(any(mark in url for url in record["source_urls"] for mark in platform_marks), book_id)
            self.assertFalse(any(mark in url for url in record["content_sources"] for mark in ("sanmin.com.tw", "openlibrary.org")), book_id)
        # Group-3 external audit: plot summaries re-anchored to the same-ISBN page text,
        # binding claims dropped where a single bookstore page disagreed.
        self.assertEqual(all_by_id["a2-21318865"]["edition"], "2013；100层童书馆；单册")
        self.assertEqual(all_by_id["a2-14267763"]["edition"], "2012-08；麦田绘本馆；单册")
        self.assertEqual(all_by_id["a2-1436584"]["edition"], "2005-08；蒲蒲兰绘本馆；32页；单册")
        self.assertEqual(all_by_id["a2-4265920"]["edition"], "2010 精装；启发精选国际大师名作绘本；单册")
        self.assertEqual(all_by_id["a2-30437115"]["edition"], "2018-09 精装；启发精选华语原创优秀绘本；44页；单册")
        self.assertEqual(all_by_id["a2-34494132"]["edition"], "2019 精装；快乐的力量大师经典绘本")
        self.assertNotIn("单册", all_by_id["a2-34494132"]["edition"])
        self.assertNotIn("启发精选", all_by_id["a2-27000118"]["edition"])
        self.assertIn("装饭盒", all_by_id["a2-24847432"]["summary"])
        self.assertNotIn("看蚂蚁", all_by_id["a2-24847432"]["summary"])
        self.assertIn("美术馆", all_by_id["a2-4265920"]["summary"])
        self.assertIn("又哭又笑", all_by_id["a2-27000118"]["why_read"])
        self.assertTrue(all_by_id["a2-10809718"]["source_urls"][0].startswith("https://www.sanmin.com.tw/"))
        # Group-4 external audit: 20 summaries re-anchored to the same-ISBN page text,
        # three single-source binding claims dropped, one same-ISBN reissue recorded.
        self.assertIn("健忘", all_by_id["a2-35726015"]["summary"])
        self.assertNotIn("小时候", all_by_id["a2-35726015"]["summary"])
        self.assertIn("巧克力布丁", all_by_id["a2-2340081"]["summary"])
        self.assertIn("小老虎", all_by_id["a2-30206661"]["summary"])
        self.assertIn("小裤衩", all_by_id["a2-30206661"]["why_read"])
        self.assertIn("沙丘", all_by_id["a2-3211056"]["summary"])
        self.assertIn("无齿翼龙", all_by_id["a2-34840225"]["summary"])
        self.assertIn("大灰狼镇", all_by_id["a2-25962540"]["summary"])
        self.assertIn("拖拉机一路开向镇上", all_by_id["a2-27125527"]["summary"])
        self.assertEqual(all_by_id["a2-3210727"]["edition"], "2008-09；新经典文库·福音馆杰出绘本选；单册")
        self.assertEqual(all_by_id["a2-3211056"]["edition"], "2008-09；新经典文库·福音馆杰出绘本选；单册")
        self.assertEqual(all_by_id["a2-34840225"]["edition"], "2019-09；宫西达也恐龙系列第二季；单册")
        self.assertEqual(all_by_id["a2-2193721"]["edition"], "2018-11 精装；蒲公英童书馆；48页；单册")
        self.assertEqual(all_by_id["a2-1959287"]["edition"], "2007 精装；单册")
        self.assertEqual(all_by_id["a2-21340176"]["edition"], "2013 精装；启发精选世界优秀畅销绘本；单册")
        self.assertEqual(all_by_id["a2-26666261"]["edition"], "2016 精装；青豆书坊；31页；单册")
        self.assertEqual(all_by_id["a2-25835053"]["edition"], "2014 精装；林明子经典绘本；31页；单册")
        self.assertEqual(all_by_id["a2-30206661"]["edition"], "2017 精装；小贝壳绘本馆；25页；单册")
        self.assertEqual(all_by_id["a2-2340081"]["edition"], "2007-11 精装；启发精选国际大师名作绘本；26页；单册")
        self.assertEqual(all_by_id["a2-26933643"]["edition"], "2016-11 精装；启发精选华语原创优秀绘本；单册")
        for group4_id in (
            "a2-3210727", "a2-35599609", "a2-30156169", "a2-26678937", "a2-30206661",
            "a2-2340081", "a2-1959287", "a2-34840225", "a2-26933643", "a2-21340176",
            "a2-35726015", "a2-6127333", "a2-26666261", "a2-26933649", "a2-36328334",
            "a2-25962540", "a2-25835053", "a2-35283087", "a2-3211056", "a2-2193721",
            "a2-27125527", "a3-ol27120705m",
        ):
            book = all_by_id[group4_id]
            for field in ("edition", "summary", "why_read", "reading_tip"):
                self.assertNotIn("待核", book[field])
                self.assertNotIn("两说", book[field])
        # A3 platform-content review: summaries re-anchored to parent-account read-alouds
        # on Douyin / Xiaohongshu (two or more posts agreeing per plot beat).
        self.assertIn("马厩", all_by_id["a3-farm-sounds"]["summary"])
        self.assertIn("公鸡在篱笆上打鸣", all_by_id["a3-farm-sounds"]["summary"])
        self.assertIn("一无是处", all_by_id["a3-i-like-myself"]["summary"])
        self.assertIn("野兔", all_by_id["a3-i-like-myself"]["summary"])
        self.assertNotIn("模仿失败", all_by_id["a3-i-like-myself"]["why_read"])
        self.assertIn("鬃毛", all_by_id["a3-i-am-a-cat"]["summary"])
        self.assertIn("夜视", all_by_id["a3-i-am-a-cat"]["summary"])
        self.assertIn("自己也是猫", all_by_id["a3-i-am-a-cat"]["summary"])
        self.assertIn("小甜饼", all_by_id["a3-my-lucky-day"]["summary"])
        self.assertIn("误闯", all_by_id["a3-my-lucky-day"]["summary"])
        self.assertIn("累倒", all_by_id["a3-my-lucky-day"]["summary"])
        self.assertIn("门牙", all_by_id["a3-where-is-my-tooth"]["summary"])
        self.assertIn("新牙", all_by_id["a3-where-is-my-tooth"]["summary"])
        for platform_id in (
            "a3-farm-sounds", "a3-i-like-myself", "a3-i-am-a-cat",
            "a3-my-lucky-day", "a3-where-is-my-tooth",
        ):
            book = all_by_id[platform_id]
            self.assertIn("2026-12-04 内容复核", book["notes"])
            urls = " ".join(book["content_sources"])
            self.assertTrue("douyin.com" in urls or "xiaohongshu.com" in urls)
        a3 = next(book for book in approved if book["id"] == "a3-ol27120705m")
        self.assertEqual(a3["isbn"], "9787543464612")
        self.assertEqual(a3["published_year"], 2007)
        self.assertEqual(a3["translator"], "方素珍")
        self.assertTrue(all("9780805017908" not in u for book in books for u in book["source_urls"]))
        cross_ids = {"hug", "guess-how-much-i-love-you", "the-very-hungry-caterpillar", "my-dad", "my-mum", "tales-from-oak-forest"}
        self.assertTrue(cross_ids <= {book["id"] for book in approved})
        oak = next(book for book in approved if book["id"] == "tales-from-oak-forest")
        self.assertEqual(len(oak["volumes"]), 8)
        self.assertEqual(oak["volumes"][5], "小兔子睡午觉")
        self.assertTrue(all(not book["cover_url"] for book in books))
        self.assertTrue(all(book["source_urls"] or book.get("source_note") for book in approved))
        self.assertTrue(all((book["age_min"], book["age_max"]) in build_data.AGE_BANDS for book in approved))
        isbns = [book["isbn"] for book in books if book["isbn"]]
        self.assertEqual(len(isbns), len(set(isbns)))
        self.assertNotIn("9780763642641", isbns)
        self.assertNotIn("9780805017908", isbns)
        self.assertNotIn("9780399226908", isbns)
        bundle = (ROOT / "data" / "books.js").read_text(encoding="utf-8")
        prefix = "window.LITTLE_SHELF_BOOKS = "
        self.assertTrue(bundle.startswith(prefix) and bundle.endswith(";\n"))
        payload = json.loads(bundle[len(prefix):-2])
        self.assertEqual(payload, approved)
        self.assertEqual(len(payload), len(approved))

    def test_rejects_bad_isbn_age_and_missing_source(self) -> None:
        source = (ROOT / "data" / "books.json").read_text(encoding="utf-8")
        base = next(book for book in json.loads(source)["books"] if book["review_status"] == "approved")
        cases = []
        bad = dict(base, isbn="9780763642641")
        cases.append(bad)
        bad = dict(base, age_min=0, age_max=2)
        cases.append(bad)
        bad = dict(base, source_urls=[])
        bad.pop("source_note", None)
        cases.append(bad)
        bad = dict(base, author=" Leading space")
        cases.append(bad)
        cases.extend([
            dict(base, review_status="aproved"),
            dict(base, isbn=9787533256739),
            dict(base, id=""),
            dict(base, source_urls=["not-a-url"]),
            dict(base, featured=1),
        ])
        missing_year = dict(base)
        del missing_year["published_year"]
        cases.append(missing_year)
        for index, book in enumerate(cases):
            with self.subTest(case=index), tempfile.TemporaryDirectory() as directory:
                case_root = Path(directory)
                (case_root / "data").mkdir()
                (case_root / "data" / "books.json").write_text(json.dumps({"schema_version": 1, "books": [book]}, ensure_ascii=False), encoding="utf-8")
                old_paths = build_data.ROOT, build_data.SOURCE, build_data.TARGET
                build_data.ROOT = case_root
                build_data.SOURCE = case_root / "data" / "books.json"
                build_data.TARGET = case_root / "data" / "books.js"
                try:
                    with self.assertRaises(SystemExit):
                        build_data.main()
                finally:
                    build_data.ROOT, build_data.SOURCE, build_data.TARGET = old_paths


if __name__ == "__main__":
    unittest.main()
