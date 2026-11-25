"""The real knowledge base. These tests hold no term of any program, so a weekly update can never break them.

They check that the folder is well formed today, that what is generated from it
is current, and that the things a weekly run starts from (the templates) are
themselves valid.
"""

import datetime as dt
import os
import re
import shutil
import unittest

import _util
import build
import kb

KB = _util.KNOWLEDGE


class WellFormedTest(unittest.TestCase):
    def test_the_lint_finds_no_error_today(self):
        errors, _warnings = kb.lint(KB)
        self.assertEqual(errors, [])

    def test_time_passing_never_makes_it_an_error(self):
        """A year from now every date on file has passed and every card is old. That is a list of warnings, and CI stays green."""
        errors, warnings = kb.lint(KB, dt.date.today() + dt.timedelta(days=400))
        self.assertEqual(errors, [])
        self.assertTrue(warnings)

    def test_every_kind_of_card_and_list_is_there(self):
        info = kb.summary(KB)
        self.assertEqual(sorted(info["cards"]), ["channel", "guide", "program"])
        for key, floor in (("program", 10), ("channel", 5), ("guide", 3)):
            self.assertGreaterEqual(info["cards"][key], floor, "%s cards went missing" % key)
        self.assertGreaterEqual(info["us_bodies"], 30)
        self.assertGreaterEqual(info["supplier_records"], 150)

    def test_the_guides_the_instructions_name_exist(self):
        ids = set(card["meta"]["id"] for card in kb.cards(KB))
        skill = _util.read("skills", _util.SKILL_NAME, "SKILL.md")
        for name in re.findall(r"`kb\.py show ([a-z_ ]+)`", skill):
            for card in name.split():
                self.assertIn(card, ids, "SKILL.md shows a card that is not in the knowledge base")
        self.assertTrue({"attache", "offset", "cautions", "fta_attaches"} <= ids)

    def test_every_open_program_names_a_page_to_read(self):
        for card in kb.cards(KB):
            if card["type"] == "program" and card["meta"]["status"] == "open":
                pages = [source for source in card["meta"]["sources"] if source.get("url") and source["kind"] in ("official", "official_snippet")]
                self.assertTrue(pages, "%s is open and names no official page" % card["meta"]["id"])

    def test_a_line_waiting_for_review_says_when_what_and_where(self):
        for card in kb.cards(KB):
            for note in card["meta"]["pending_review"]:
                self.assertRegex(note, r"^\d{4}-\d{2}-\d{2}: ", card["rel"])
                self.assertIn("https://", note, "%s: a change with no page behind it" % card["rel"])

    def test_no_card_holds_a_leftover_of_the_old_engine(self):
        for card in kb.cards(KB):
            text = card["body"].lower()
            for needle in ("the code does not", "the engine", "fact sheet"):
                self.assertNotIn(needle, text, card["rel"])

    def test_the_watch_has_something_to_search_in_both_languages(self):
        _header, rows = kb.read_csv(KB, "watch/queries.csv")
        for lane in ("news", "web"):
            for lang in ("he", "en"):
                self.assertTrue([row for row in rows if row["lane"] == lane and row["lang"] == lang], (lane, lang))
        limit = kb.settings(KB)
        self.assertGreaterEqual(int(limit["recheck_per_week"]), 1)
        self.assertTrue(limit["supplier_list_url"].startswith("https://data.gov.il/"))
        self.assertEqual(limit["google_news"]["base"], "https://news.google.com/rss/search")

    def test_every_alias_of_the_supplier_list_resolves(self):
        _header, rows = kb.read_csv(KB, "offset/aliases.csv")
        for row in rows[:40]:
            found = kb.supplier(KB, row["alias"])
            self.assertIn(found["match"], ("exact", "alias"), row["alias"])


class RealYamlTest(unittest.TestCase):
    """The front matter is a strict slice of YAML, read here by a parser of thirty lines. GitHub reads it with a real one. Both must see the same card."""

    def test_every_card_reads_the_same_with_a_real_yaml_parser(self):
        try:
            import yaml
        except ImportError:
            self.skipTest("PyYAML is not installed (it is optional)")

        def plain(value):
            if isinstance(value, (dt.date, dt.datetime)):
                return value.isoformat()
            if isinstance(value, list):
                return [plain(item) for item in value]
            if isinstance(value, dict):
                return dict((key, plain(item)) for key, item in value.items())
            return value
        seen = 0
        for root in (KB, _util.FIXTURE_KB):
            for folder in ("programs", "channels", "guides", "templates"):
                base = os.path.join(root, folder)
                for name in sorted(os.listdir(base)) if os.path.isdir(base) else []:
                    with open(os.path.join(base, name), "r", encoding="utf-8") as handle:
                        text = handle.read()
                    if not text.startswith("---\n"):
                        continue
                    mine, _body = kb.parse_card(text, name)
                    self.assertEqual(mine, plain(yaml.safe_load(text[4: text.index("\n---\n", 4)])), "%s/%s" % (folder, name))
                    seen += 1
        self.assertGreater(seen, 30)


class GeneratedTest(unittest.TestCase):
    def test_the_index_is_current(self):
        self.assertFalse(build.stale_index(), "run python3 tools/build.py")

    def test_the_index_lists_every_card_once(self):
        text = _util.read("knowledge", "INDEX.md")
        for card in kb.cards(KB):
            self.assertEqual(text.count("](%s)" % card["rel"]), 1, card["rel"])
        self.assertIn("Do not edit it by hand.", text)

    def test_the_bundled_readme_describes_every_folder(self):
        text = _util.read("knowledge", "README.md")
        for name in sorted(os.listdir(KB)):
            if os.path.isdir(os.path.join(KB, name)):
                self.assertIn("[`%s/`](%s)" % (name, name), text, name)
        for status in kb.STATUS["program"]:
            self.assertIn("`%s`" % status, text)
        for kind in kb.KINDS:
            self.assertIn("`%s`" % kind, text)


class TemplatesTest(unittest.TestCase):
    """The weekly run copies a template to start a card. A template that fails the lint would poison every new card."""

    def check(self, template, folder, stem):
        """A copied template is a valid card but for one thing: its placeholder address, which the lint will not let anyone forget to replace."""
        with _util.kb_copy(KB) as root:
            shutil.copyfile(os.path.join(root, "templates", template), os.path.join(root, folder, stem + ".md"))
            errors, _warnings = kb.lint(root)
            self.assertEqual(errors, ["%s/%s.md: source 1: `example.org` is called official and is not on watch/official-hosts.csv" % (folder, stem)])
            _util.edit(root, "%s/%s.md" % (folder, stem), "https://example.org/the-official-page", "https://innovationisrael.org.il/the-official-page")
            self.assertEqual(kb.lint(root)[0], [], "with a real host in place, the template passes")

    def test_the_program_template_is_a_valid_card(self):
        self.check("program.md", "programs", "body_short_name")

    def test_the_channel_template_is_a_valid_card(self):
        self.check("channel.md", "channels", "channel_short_name")

    def test_a_template_claims_nothing(self):
        for name in ("program.md", "channel.md"):
            meta, _body = kb.parse_card(_util.read("knowledge", "templates", name), name)
            self.assertEqual(meta["pending_review"], [])
            self.assertTrue(all("example.org" in source["url"] for source in meta["sources"]))


if __name__ == "__main__":
    unittest.main()
