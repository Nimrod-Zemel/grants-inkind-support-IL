"""The feed lane: it collects and sorts. It judges nothing, cuts nothing, and trusts no headline."""

import datetime as dt
import json
import os
import unittest
from unittest import mock

import _util
import kb
import watch_fetch as wf

FIX = _util.FIXTURE_KB
TODAY = dt.date(2026, 11, 29)


def feed(name):
    with open(os.path.join(_util.FEEDS, name), "rb") as handle:
        return handle.read()


def run(out, *extra):
    return _util.run(wf, ["--root", FIX, "--out", out, "--from-dir", _util.FEEDS, "--today", "2026-11-29"] + list(extra))


class FeedParsingTest(unittest.TestCase):
    def test_a_feed_becomes_items(self):
        items = wf.parse_rss(feed("he_iia.xml"), "he_iia")
        self.assertEqual(len(items), 2)
        first = items[0]
        self.assertEqual((first["query"], first["published"], first["source"]), ("he_iia", "2026-11-26", "כלכליסט"))
        self.assertTrue(first["url"].startswith("https://news.google.com/rss/articles/"))

    def test_a_summary_keeps_only_what_it_adds_to_the_headline(self):
        items = wf.parse_rss(feed("he_iia.xml"), "he_iia")
        self.assertEqual(items[0]["summary"], "")
        self.assertIn("call for proposals", wf.parse_rss(feed("en_bird.xml"), "en_bird")[1]["summary"])

    def test_a_bad_date_becomes_no_date_and_a_bad_link_becomes_no_link(self):
        item = wf.parse_rss(feed("en_bird.xml"), "en_bird")[1]
        self.assertEqual(item["published"], "")
        self.assertNotIn("javascript", wf.link(item["title"], item["url"]))

    def test_html_in_a_headline_is_flattened_to_text(self):
        self.assertNotIn("<b>", wf.parse_rss(feed("en_bird.xml"), "en_bird")[1]["title"])

    def test_a_feed_that_declares_an_entity_is_refused(self):
        with self.assertRaises(wf.FetchError) as caught:
            wf.parse_rss(feed("en_eic.xml"), "en_eic")
        self.assertIn("DOCTYPE or an entity", str(caught.exception))

    def test_broken_xml_is_a_failure_not_a_crash(self):
        with self.assertRaises(wf.FetchError):
            wf.parse_rss(b"<rss><channel><item>", "x")

    def test_the_supplier_list_keeps_only_the_fields_it_needs(self):
        records, total = wf.parse_suppliers(feed("ica_supplier_list.json"))
        self.assertEqual((len(records), total), (187, 187))
        self.assertEqual(sorted(records[0]), ["branch", "company_name", "country"])
        with self.assertRaises(wf.FetchError):
            wf.parse_suppliers(b"<html>maintenance</html>")


class FetchGuardTest(unittest.TestCase):
    def setUp(self):
        patch = mock.patch.object(wf._paths, "KNOWLEDGE", FIX)
        patch.start()
        self.addCleanup(patch.stop)

    def test_the_allowed_hosts_are_the_two_the_settings_name(self):
        self.assertEqual(wf.allowed_hosts(), {"news.google.com", "data.gov.il"})

    def test_any_other_address_is_refused_before_a_connection_is_opened(self):
        with mock.patch.object(wf.urllib.request, "build_opener", side_effect=AssertionError("a connection was about to be opened")):
            for address in ("https://example.org/feed", "http://news.google.com/rss/search?q=x", "file:///etc/passwd", "https://news.google.com.evil.example/rss"):
                with self.assertRaises(wf.FetchError):
                    wf.fetch(address, 5)

    def test_every_address_in_the_plan_is_one_the_runner_may_fetch(self):
        todo = wf.plan(FIX)
        self.assertEqual([row["id"] for row in todo["queries"]], ["he_iia", "en_bird", "en_eic"], "news rows only: the open-web searches are the agent's")
        for row in todo["queries"]:
            self.assertTrue(row["url"].startswith("https://news.google.com/rss/search?q="), row["url"])
            self.assertIn("when:8d", row["url"])
            self.assertNotIn(" ", row["url"])
            self.assertNotIn('"', row["url"])
        self.assertTrue(todo["queries"][0]["url"].endswith("hl=he&gl=IL&ceid=IL:he"))

    def test_a_query_is_encoded_and_never_pasted(self):
        self.assertEqual(wf.encode('"BIRD Foundation" call&x=1'), "%22BIRD+Foundation%22+call%26x%3D1")
        self.assertEqual(wf.encode("מענק"), "%D7%9E%D7%A2%D7%A0%D7%A7")

    def test_a_redirect_to_another_host_is_refused(self):
        handler = wf._SameHost()
        request = wf.urllib.request.Request("https://news.google.com/rss/search?q=x")
        for target in ("https://example.org/elsewhere", "http://news.google.com/rss/search?q=x", "https://news.google.com.evil.example/x"):
            with self.assertRaises(wf.FetchError):
                handler.redirect_request(request, None, 302, "Found", {}, target)
        self.assertIsNotNone(handler.redirect_request(request, None, 302, "Found", {}, "https://news.google.com/rss/search?q=y"))


class SortingTest(unittest.TestCase):
    """Three piles, and nothing thrown away where nobody can see it."""

    def setUp(self):
        self.table = wf.watch_table(FIX)
        self.limit = kb.settings(FIX)

    def item(self, title, source="", summary="", published="2026-11-27", url="https://example.org/x"):
        return {"title": title, "source": source, "summary": summary, "published": published, "url": url, "query": "q"}

    def sort(self, items, state=None, today=TODAY):
        return wf.sort_items(items, self.table, state or {}, today, self.limit)

    def test_the_publisher_is_not_part_of_what_was_said(self):
        self.assertEqual(wf.bare_title("A new road opens - Grant Thornton", "Grant Thornton"), "A new road opens")
        marks = wf.marks(self.item("A new road opens - Grant Thornton", "Grant Thornton"), self.table)
        self.assertEqual((marks["tags"], marks["cards"]), ([], []), "a publisher's name must not make a headline look like a grant")
        self.assertEqual(wf.marks(self.item("A new grant opens - Daily News", "Daily News"), self.table)["tags"], ["grant"])

    def test_the_same_headline_from_two_publishers_is_one_headline(self):
        self.assertEqual(wf.title_key("Alpha Grant opens! - Site A", "Site A"), wf.title_key("alpha grant opens - Site B", "Site B"))
        self.assertNotEqual(wf.title_key("Alpha Grant opens"), wf.title_key("Alpha Grant closes"))

    def test_latin_words_are_whole_words_and_hebrew_may_carry_a_prefix(self):
        self.assertEqual(wf.marks(self.item("Immigrants and emigrants meet"), self.table)["tags"], [])
        self.assertEqual(wf.marks(self.item("והמענק החדש לחברות הזנק"), self.table)["tags"], ["audience", "grant"])

    def test_a_headline_that_names_a_card_goes_first(self):
        piles, counts, _seen = self.sort([self.item("Alpha Grant gets a new window"), self.item("A delegation to Berlin for startups"), self.item("Weather tomorrow")])
        self.assertEqual([row["cards"] for row in piles["named"]], [["alpha_open"]])
        self.assertEqual([row["title"] for row in piles["flagged"]], ["A delegation to Berlin for startups"])
        self.assertEqual([row["title"] for row in piles["rest"]], ["Weather tomorrow"])
        self.assertEqual(counts["fresh"], 3)

    def test_an_audience_word_alone_is_not_a_flag(self):
        piles, _counts, _seen = self.sort([self.item("Ten startups to watch")])
        self.assertEqual((piles["flagged"], len(piles["rest"])), ([], 1))

    def test_known_noise_is_set_aside_but_still_shown(self):
        piles, counts, _seen = self.sort([self.item("מענק עבודה: מי זכאי")])
        self.assertEqual((piles["named"], piles["flagged"]), ([], []))
        self.assertTrue(piles["rest"][0]["noise"])
        self.assertEqual(counts["fresh"], 1, "nothing is cut: it is in the folded list")

    def test_nothing_is_dropped_without_a_count(self):
        items = [self.item("Alpha Grant gets a new window - A", "A"), self.item("Alpha Grant gets a new window - B", "B"), self.item("An old grant story", published="2026-10-01"),
                 self.item("Seen last week grant"), self.item("Weather tomorrow")]
        state = {"seen": {wf.title_key("Seen last week grant"): "2026-11-22"}}
        piles, counts, _seen = self.sort(items, state)
        shown = sum(len(rows) for rows in piles.values())
        self.assertEqual(counts, {"received": 5, "duplicates": 1, "seen_before": 1, "old": 1, "fresh": 2})
        self.assertEqual(counts["received"], counts["duplicates"] + counts["seen_before"] + counts["old"] + shown)

    def test_old_news_is_not_news_and_an_undated_headline_is_kept(self):
        piles, counts, _seen = self.sort([self.item("A grant from last month", published="2026-11-14"), self.item("A grant with no date", published="")])
        self.assertEqual(counts["old"], 1)
        self.assertEqual([row["title"] for row in piles["flagged"]], ["A grant with no date"])
        piles, counts, _seen = self.sort([self.item("A grant from two weeks ago", published="2026-11-15")])
        self.assertEqual(counts["old"], 0, "fourteen days is still inside the window")

    def test_what_was_shown_is_remembered_and_old_memory_is_let_go(self):
        state = {"seen": {"aaaa": "2026-01-01", "bbbb": "2026-11-20"}}
        _piles, _counts, seen = self.sort([self.item("Alpha Grant gets a new window")], state)
        self.assertNotIn("aaaa", seen)
        self.assertEqual(seen["bbbb"], "2026-11-20")
        self.assertEqual(seen[wf.title_key("Alpha Grant gets a new window")], "2026-11-29")

    def test_an_old_headline_is_remembered_too_so_it_is_not_counted_again(self):
        _piles, _counts, seen = self.sort([self.item("An old grant story", published="2026-10-01")])
        self.assertIn(wf.title_key("An old grant story"), seen)

    def test_a_state_file_of_the_wrong_shape_is_refused(self):
        with self.assertRaises(ValueError):
            self.sort([], {"seen": ["a", "b"]})

    def test_newest_first_and_noise_last_inside_a_pile(self):
        piles, _counts, _seen = self.sort([self.item("B grant", published="2026-11-20"), self.item("A grant", published="2026-11-28"), self.item("C grant", published="")])
        self.assertEqual([row["title"] for row in piles["flagged"]], ["A grant", "B grant", "C grant"])


class SupplierChangesTest(unittest.TestCase):
    def rows(self):
        return wf.parse_suppliers(feed("ica_supplier_list.json"))[0]

    def test_names_added_and_removed(self):
        out = wf.supplier_changes(self.rows(), FIX, 0.8, None, TODAY)
        self.assertEqual((out["added"], out["removed"], out["partial"]), (["Brand New Supplier GmbH"], ["ABBOTT"], False))
        self.assertEqual(out["added_records"][0]["name"], "Brand New Supplier GmbH")
        self.assertTrue(out["added_records"][0]["country"], "the published country is shown, for whoever adds the row")
        self.assertEqual(out["first_seen"], "2026-11-29")

    def test_the_same_finding_next_week_keeps_its_first_day(self):
        first = wf.supplier_changes(self.rows(), FIX, 0.8, None, TODAY)
        again = wf.supplier_changes(self.rows(), FIX, 0.8, {"signature": first["signature"], "first_seen": "2026-11-29"}, dt.date(2026, 12, 6))
        self.assertEqual(again["first_seen"], "2026-11-29")
        other = wf.supplier_changes(self.rows()[:-1], FIX, 0.8, {"signature": first["signature"], "first_seen": "2026-11-29"}, dt.date(2026, 12, 6))
        self.assertEqual(other["first_seen"], "2026-12-06", "a different finding starts its own clock")

    def test_a_broken_fetch_is_not_a_hundred_suppliers_leaving(self):
        out = wf.supplier_changes(self.rows()[:100], FIX, 0.8, None, TODAY)
        self.assertEqual((out["partial"], out["added"], out["removed"]), (True, [], []))
        out = wf.supplier_changes(self.rows()[:150], FIX, 0.8, None, TODAY)
        self.assertFalse(out["partial"], "150 of 187 is above the share the settings ask for")
        self.assertGreater(len(out["removed"]), 20)

    def test_no_change_no_signature(self):
        with _util.kb_copy() as root:
            _util.edit(root, "offset/foreign-suppliers.csv", "ABBOTT,", "Brand New Supplier GmbH,")
            out = wf.supplier_changes(self.rows(), root, 0.8, None, TODAY)
        self.assertEqual((out["added"], out["removed"]), ([], []))
        self.assertNotIn("signature", out)


class MarkdownSafetyTest(unittest.TestCase):
    """A headline is somebody else's text. It reaches the issue as text and as nothing else."""

    def test_no_mention_no_markup_no_issue_reference(self):
        text = wf.safe("Ping @someone about [this](https://example.invalid) deal #123 <b>now</b> ![x](y)")
        self.assertNotIn("@", text)
        self.assertNotIn("#123", text)
        self.assertNotIn("<b>", text)
        self.assertNotIn("](", text.replace("\\]\\(", ""))

    def test_a_link_is_made_only_for_a_plain_web_address(self):
        self.assertTrue(wf.link("A title", "https://example.org/a").startswith("[A title](https://example.org/a"))
        for address in ("javascript:alert(1)", "http://example.org/a", "data:text/html,x", "//example.org/a", ""):
            self.assertNotIn("](", wf.link("A title", address), address)
        # An address cannot close the link early or smuggle a second one.
        self.assertEqual(wf.link("A title", "https://example.org/a b)(evil"), "[A title](https://example.org/a%20b%29%28evil)")

    def test_newlines_cannot_open_a_new_block(self):
        self.assertNotIn("\n", wf.safe("line one\n## heading\n- bullet"))

    def test_an_id_in_a_code_span_cannot_close_it(self):
        self.assertEqual(wf.code_span("a`b").count("`"), 2)


class RunnerTest(unittest.TestCase):
    def test_a_week_from_saved_feeds(self):
        with _util.temp_dir() as out:
            code, printed, err = run(out)
            self.assertEqual(code, 0, err)
            self.assertEqual(sorted(os.listdir(out)), ["digest.json", "digest.md", "state.json", "title.txt"])
            with open(os.path.join(out, "digest.md"), "r", encoding="utf-8") as handle:
                digest = handle.read()
            with open(os.path.join(out, "digest.json"), "r", encoding="utf-8") as handle:
                result = json.load(handle)
        self.assertIn("3 queries, 1 failed, 4 headlines, 4 new", printed)
        self.assertEqual(result["counts"], {"received": 4, "duplicates": 0, "seen_before": 0, "old": 0, "fresh": 4})
        self.assertEqual([row["cards"] for row in result["piles"]["named"]], [["gamma_old"]])
        self.assertEqual(len(result["piles"]["flagged"]), 2)
        self.assertEqual(len(result["piles"]["rest"]), 1)
        self.assertEqual([row["id"] for row in result["ahead"]], ["alpha_open", "epsilon_soon"])
        self.assertEqual(result["stale"], [{"id": "gamma_old", "verified_on": "2025-07-01"}], "a closed card is not nagged about")
        self.assertEqual(result["failed"], [{"source": "en_eic", "why": "feed declares a DOCTYPE or an entity"}])
        self.assertIn("<details><summary>", digest)
        self.assertIn("+ Brand New Supplier GmbH", digest)
        self.assertIn("- - ABBOTT", digest)
        self.assertNotIn("@", digest)
        self.assertNotIn("javascript", digest)

    def test_the_issue_is_written_in_the_language_asked_for(self):
        with _util.temp_dir() as out:
            run(out, "--lang", "en")
            with open(os.path.join(out, "title.txt"), "r", encoding="utf-8") as handle:
                self.assertEqual(handle.read().strip(), "Grants and in-kind watch: week 2026-W48 (2026-11-29)")
            with open(os.path.join(out, "digest.md"), "r", encoding="utf-8") as handle:
                english = handle.read()
            run(out)
            with open(os.path.join(out, "digest.md"), "r", encoding="utf-8") as handle:
                hebrew = handle.read()
        self.assertIn("Collected by code, with no judgment and no verification.", english)
        self.assertIn("Headlines that name a card in the knowledge base (1)", english)
        self.assertGreater(sum(1 for char in hebrew if "א" <= char <= "ת"), 200)
        self.assertEqual(sorted(wf.labels("he")), sorted(wf.labels("en")))

    def test_the_second_week_repeats_nothing(self):
        with _util.temp_dir() as out:
            run(out)
            code, printed, _err = run(out, "--state", os.path.join(out, "state.json"), "--today", "2026-12-06")
            with open(os.path.join(out, "digest.json"), "r", encoding="utf-8") as handle:
                result = json.load(handle)
            with open(os.path.join(out, "digest.md"), "r", encoding="utf-8") as handle:
                digest = handle.read()
        self.assertEqual(code, 0)
        self.assertEqual((result["counts"]["seen_before"], result["counts"]["fresh"]), (4, 0))
        self.assertEqual(result["suppliers"]["first_seen"], "2026-11-29", "the supplier finding keeps the day it was first seen")
        self.assertIn("אין כותרת חדשה השבוע", digest)

    def test_when_no_feed_can_be_reached_the_run_fails_and_still_writes_the_issue(self):
        with _util.temp_dir() as out, _util.temp_dir() as empty:
            code, _printed, err = _util.run(wf, ["--root", FIX, "--out", out, "--from-dir", empty, "--today", "2026-11-29"])
            self.assertEqual(code, 2)
            self.assertIn("No feed could be reached", err)
            with open(os.path.join(out, "digest.json"), "r", encoding="utf-8") as handle:
                result = json.load(handle)
        self.assertEqual(len(result["failed"]), 4, "three feeds and the supplier list, each named")
        self.assertIsNone(result["suppliers"])

    def test_a_week_without_the_supplier_list_keeps_last_weeks_finding(self):
        with _util.temp_dir() as out:
            run(out)
            run(out, "--state", os.path.join(out, "state.json"), "--no-suppliers", "--today", "2026-12-06")
            with open(os.path.join(out, "state.json"), "r", encoding="utf-8") as handle:
                state = json.load(handle)
        self.assertEqual(state["supplier_diff"]["first_seen"], "2026-11-29")

    def test_a_memory_file_that_cannot_be_read_never_stops_the_watch(self):
        """The workflow restores the memory of the last good run. If that file were bad and the run failed on it, every later run would fail on it too."""
        for content in ("{not json", '["a", "b"]', '{"seen": ["a"]}', ""):
            with _util.temp_dir() as out:
                bad = os.path.join(out, "old-state.json")
                with open(bad, "w", encoding="utf-8") as handle:
                    handle.write(content)
                code, _printed, err = run(out, "--state", bad)
                self.assertEqual(code, 0, err)
                with open(os.path.join(out, "digest.json"), "r", encoding="utf-8") as handle:
                    result = json.load(handle)
                with open(os.path.join(out, "state.json"), "r", encoding="utf-8") as handle:
                    fresh = json.load(handle)
            self.assertIn({"source": "state.json", "why": "last week's memory could not be read, so every headline counts as new"}, result["failed"])
            self.assertEqual(result["counts"]["fresh"], 4)
            self.assertEqual(len(fresh["seen"]), 4, "and this week's memory is written whole, so next week starts clean")

    def test_the_memory_file_of_the_first_version_is_still_read(self):
        with _util.temp_dir() as out:
            old = os.path.join(out, "old-state.json")
            with open(old, "w", encoding="utf-8") as handle:
                json.dump({"schema": 1, "last_run": "2026-11-25", "seen": {wf.title_key("BIRD Foundation announces next call: executive summaries due May 13, 2027 - BIRD Foundation", "BIRD Foundation"): "2026-11-25"}}, handle)
            code, _printed, err = run(out, "--state", old)
            self.assertEqual(code, 0, err)
            with open(os.path.join(out, "digest.json"), "r", encoding="utf-8") as handle:
                result = json.load(handle)
        self.assertEqual((result["counts"]["seen_before"], result["counts"]["fresh"]), (1, 3))

    def test_the_runner_refuses_a_knowledge_base_that_fails_its_lint(self):
        with _util.kb_copy() as root, _util.temp_dir() as out:
            _util.edit(root, "programs/alpha_open.md", "status: open", "status: maybe")
            code, _printed, err = _util.run(wf, ["--root", root, "--out", out, "--from-dir", _util.FEEDS, "--today", "2026-11-29"])
            self.assertEqual(code, 1)
            self.assertIn("fails its lint", err)
            self.assertEqual(os.listdir(out), [])

    def test_a_long_week_stays_under_the_size_an_issue_can_hold(self):
        rows = [{"title": "Headline number %d about nothing in particular, long enough to take real room on the page" % index, "source": "Wire", "summary": "", "published": "2026-11-27",
                 "url": "https://example.org/%d" % index, "key": "k%d" % index, "cards": [], "tags": [], "noise": False} for index in range(900)]
        result = {"today": "2026-11-29", "week": "2026-W48", "queries": 3, "counts": {"received": 900, "duplicates": 0, "seen_before": 0, "old": 0, "fresh": 900},
                  "piles": {"named": [], "flagged": [], "rest": rows}, "ahead": [], "behind": [], "suppliers": None, "stale": [], "stale_after_days": 45, "failed": []}
        text = wf.render_markdown(result, "en")
        self.assertLess(len(text), wf.ISSUE_BODY_LIMIT)
        self.assertRegex(text, r"And \d+ more in digest\.json\.")
        self.assertIn("Everything else this week (900)", text)


if __name__ == "__main__":
    unittest.main()
