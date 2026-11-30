"""What the documents say must be what the repository does.

Covers the Agent Skills format rules, the Skills IL conventions, parity between
the English and Hebrew instructions, and every place where a document names a
command, a flag, a file or a version. No test here holds a term of a real
program: the knowledge base changes every week and the documents must not.
"""

import json
import os
import re
import unittest

import _util
import kb
import make_assets

SKILL_MD = _util.read("skills", _util.SKILL_NAME, "SKILL.md")
SKILL_HE = _util.read("skills", _util.SKILL_NAME, "SKILL_HE.md")
README = _util.read("README.md")
URL = re.compile(r"https?://[^\s\"'<>)\]`|]+")
HIDDEN = [
    0x00AD, 0x061C, 0x180E, 0x200B, 0x200C, 0x200D, 0x200E, 0x200F,
    0x202A, 0x202B, 0x202C, 0x202D, 0x202E, 0x2060, 0x2066, 0x2067, 0x2068, 0x2069, 0xFEFF,
]
LONG_DASHES = [0x2012, 0x2013, 0x2014, 0x2015]
DOCUMENTS = ["README.md", "SECURITY.md", "CONTRIBUTING.md", "THIRD_PARTY_NOTICES.md", "ACKNOWLEDGEMENTS.md", "CHANGELOG.md",
             os.path.join("docs", "ARCHITECTURE.md"), os.path.join("docs", "WATCH.md"), os.path.join("docs", "RELEASING.md"),
             os.path.join("knowledge", "README.md"), os.path.join("evals", "README.md")]


def front_matter(text):
    """A small reader for the `key: value` and folded-block front matter used here."""
    assert text.startswith("---\n"), "file must start with ---"
    end = text.index("\n---\n", 4)
    block, body = text[4:end], text[end + 5:]
    fields, key = {}, None
    for line in block.split("\n"):
        if line and not line[0].isspace() and ":" in line:
            key, value = line.split(":", 1)
            value = value.strip()
            fields[key] = "" if value in (">-", ">", "|", "|-") else value
        elif key is not None and line.strip():
            fields[key] = (fields[key] + " " + line.strip()).strip()
    return fields, body


def code_spans(text):
    return set(re.findall(r"`([^`\n]+)`", text))


def commands():
    """The sub-commands and flags of kb.py, read from its own parser."""
    import argparse
    found = {}
    real = argparse.ArgumentParser.parse_args

    def grab(self, args=None, namespace=None):
        found["parser"] = self
        raise SystemExit(0)
    argparse.ArgumentParser.parse_args = grab
    try:
        kb.main(["where"])
    except SystemExit:
        pass
    finally:
        argparse.ArgumentParser.parse_args = real
    parser = found["parser"]
    sub = [action for action in parser._actions if isinstance(getattr(action, "choices", None), dict)][0]
    flags = set(option for action in parser._actions for option in action.option_strings if option.startswith("--"))
    for child in sub.choices.values():
        flags.update(option for action in child._actions for option in action.option_strings if option.startswith("--"))
    return set(sub.choices), flags


# THIRD-PARTY: skills-il. AgentSkillsFormatTest and HebrewCompanionTest write the
# nine checks of Skills IL's scripts/validate-skill.sh again as unit tests, and
# reuse three of its regular expressions (the name pattern, the when-to-use
# pattern, the secret pattern). MIT License. See THIRD_PARTY_NOTICES.md.
class AgentSkillsFormatTest(unittest.TestCase):
    """agentskills.io format rules, plus the Skills IL validator's nine checks."""

    def setUp(self):
        self.fields, self.body = front_matter(SKILL_MD)

    def test_front_matter_has_only_allowed_keys(self):
        self.assertEqual(sorted(self.fields), ["allowed-tools", "compatibility", "description", "license", "name"])
        self.assertNotIn("metadata", self.fields, "Skills IL: metadata lives in metadata.json, not in the front matter")

    def test_name_matches_the_folder_and_the_naming_rules(self):
        name = self.fields["name"]
        self.assertEqual(name, _util.SKILL_NAME)
        self.assertEqual(name, os.path.basename(_util.SKILL))
        self.assertRegex(name, r"^[a-z0-9]+(-[a-z0-9]+)*$")
        self.assertLessEqual(len(name), 64)
        self.assertNotIn("claude", name)
        self.assertNotIn("anthropic", name)

    def test_description_says_what_and_when(self):
        description = self.fields["description"]
        # The spec allows 1024. The Skills IL validator gates at 1023, because one host rejects exactly 1024.
        self.assertLessEqual(len(description), 1023)
        self.assertGreater(len(description), 200)
        self.assertRegex(description.lower(), r"use when|use for|use if|when user|when the user")
        self.assertIn("Do NOT use for", description)

    def test_no_angle_brackets_in_front_matter(self):
        block = SKILL_MD[: SKILL_MD.index("\n---\n", 4)]
        self.assertNotIn("<", block)
        self.assertNotIn(">", block.replace(">-", ""))

    def test_compatibility_and_license(self):
        self.assertTrue(1 <= len(self.fields["compatibility"]) <= 500)
        self.assertEqual(self.fields["license"], "Apache-2.0")
        self.assertIn("uses the network for one thing", self.fields["compatibility"])

    def test_no_secret_patterns_in_the_skill_folder(self):
        """The Skills IL validator's ninth check, with its pattern."""
        pattern = re.compile(r"""(sk-[a-zA-Z0-9]{20,}|AKIA[A-Z0-9]{16}|ghp_[a-zA-Z0-9]{36}|password:\s*[^\s]+|secret_key|api_key\s*=\s*["'][^\s]+)""")
        for path in _util.text_files(_util.SKILL):
            with open(path, "r", encoding="utf-8") as handle:
                self.assertIsNone(pattern.search(handle.read()), os.path.relpath(path, _util.REPO))

    def test_size_limits(self):
        self.assertLess(SKILL_MD.count("\n"), 300, "the maintainer's target is about 300 lines. Raise a flag before going over it")
        self.assertLess(len(self.body.split()), 5000, "keep the body under 5,000 words")

    def test_no_readme_inside_the_skill_folder(self):
        for folder, _dirs, files in os.walk(_util.SKILL):
            self.assertNotIn("README.md", files, folder)

    def test_required_sections_are_present(self):
        for heading in ("## Overview", "## Examples", "## Bundled Resources", "## Reference Links", "## Gotchas", "## Troubleshooting"):
            self.assertIn("\n%s\n" % heading, SKILL_MD)
        self.assertGreaterEqual(len(re.findall(r"^### Example \d", SKILL_MD, re.M)), 2)

    def test_references_are_one_level_deep_and_all_exist(self):
        mentioned = set(re.findall(r"`(references/[\w.-]+)`", SKILL_MD))
        on_disk = set("references/" + name for name in os.listdir(os.path.join(_util.SKILL, "references")))
        self.assertEqual(mentioned, on_disk)

    def test_front_matter_reads_the_same_with_a_real_yaml_parser(self):
        try:
            import yaml
        except ImportError:
            self.skipTest("PyYAML is not installed (it is optional)")
        for text in (SKILL_MD, SKILL_HE):
            parsed = yaml.safe_load(text[4: text.index("\n---\n", 4)])
            self.assertEqual(sorted(parsed), sorted(self.fields))
            for key in ("name", "license", "allowed-tools"):
                self.assertEqual(parsed[key], self.fields[key])
            self.assertEqual(" ".join(parsed["description"].split()), self.fields["description"])


class HebrewCompanionTest(unittest.TestCase):
    """SKILL_HE.md mirrors SKILL.md: same structure, same commands, same code."""

    def test_same_front_matter(self):
        self.assertEqual(front_matter(SKILL_HE)[0], front_matter(SKILL_MD)[0])

    def test_same_heading_structure(self):
        levels = lambda text: [len(mark) for mark in re.findall(r"^(#+) ", text, re.M)]
        self.assertEqual(levels(SKILL_HE), levels(SKILL_MD))

    def test_same_commands_flags_paths_and_literals(self):
        self.assertEqual(code_spans(SKILL_HE), code_spans(SKILL_MD))

    def test_same_code_blocks(self):
        blocks = lambda text: re.findall(r"```.*?```", text, re.S)
        self.assertEqual(blocks(SKILL_HE), blocks(SKILL_MD))

    def test_same_number_of_steps_bullets_and_table_rows(self):
        for pattern in (r"^\d+\. ", r"^\s*- ", r"^\|"):
            self.assertEqual(len(re.findall(pattern, SKILL_HE, re.M)), len(re.findall(pattern, SKILL_MD, re.M)), pattern)

    def test_the_same_addresses(self):
        self.assertEqual(sorted(URL.findall(SKILL_HE)), sorted(URL.findall(SKILL_MD)))

    def test_the_hebrew_file_is_actually_hebrew(self):
        body = front_matter(SKILL_HE)[1]
        hebrew = sum(1 for char in body if 0x05D0 <= ord(char) <= 0x05EA)
        self.assertGreater(hebrew, 3000)

    def test_no_english_section_heading_is_left_in_the_hebrew_file(self):
        """An untranslated heading renders as-is on a Hebrew page. Headings inside code fences do not count."""
        outside_fences = re.sub(r"```.*?```", "", SKILL_HE, flags=re.S)
        left = re.findall(
            r"^#{2,3} (?:Examples|Troubleshooting|Instructions|Gotchas|Reference Links|Bundled Resources|Recommended MCP Servers|References|Scripts|Overview|Data|Knowledge)[ \t]*$",
            outside_fences, re.M,
        )
        self.assertEqual(left, [])

    def test_the_hebrew_body_is_under_the_same_word_cap(self):
        self.assertLess(len(front_matter(SKILL_HE)[1].split()), 5000)


class InstructionsMatchTheScriptTest(unittest.TestCase):
    """A command the instructions name must exist, and a command that exists must be reachable from the instructions."""

    @classmethod
    def setUpClass(cls):
        cls.commands, cls.flags = commands()
        base = os.path.join(_util.SKILL, "references")
        cls.texts = [SKILL_MD] + [_util.read("skills", _util.SKILL_NAME, "references", name) for name in sorted(os.listdir(base))]

    def named(self):
        found = set()
        for text in self.texts:
            found.update(re.findall(r"kb\.py (?:--root \S+ )?([a-z]+)\b", text))
        return found

    def test_every_command_the_instructions_name_exists(self):
        unknown = self.named() - self.commands - {"stands"}
        self.assertEqual(unknown, set())

    def test_every_command_is_reachable_from_the_instructions(self):
        self.assertEqual(self.commands - self.named(), {"search", "stale"} - self.named())
        for name in ("refresh", "where", "list", "show", "supplier", "hubs", "recheck", "deadlines", "lint"):
            self.assertIn(name, self.named())

    def test_every_flag_the_instructions_name_exists(self):
        for text in self.texts:
            for flag in set(re.findall(r"(?<![\w-])--[a-z][a-z-]*", text)):
                self.assertIn(flag, self.flags | {"--help"}, flag)

    def test_the_values_the_instructions_show_are_values_the_script_takes(self):
        self.assertIn("pre_seed", kb.STAGES)
        self.assertIn("--stage pre_seed", SKILL_MD)
        for status in re.findall(r"^\| `(\w+)` \| ", _util.read("skills", _util.SKILL_NAME, "references", "knowledge-base.md"), re.M):
            if status != "confidence":  # the header of the second table
                self.assertIn(status, set(kb.STATUS["program"]) | set(kb.KINDS), status)
        for status in kb.STATUS["program"]:
            self.assertIn("| `%s` |" % status, _util.read("skills", _util.SKILL_NAME, "references", "knowledge-base.md"))

    def test_the_sentences_the_instructions_quote_are_the_scripts(self):
        code, out, _err = _util.run(kb, ["--root", _util.FIXTURE_KB, "supplier", "Siemens"])
        self.assertEqual(code, 0)
        self.assertIn("On the list means the company owed offset on some contract.", out)
        self.assertIn("On the list means the company owed offset on some contract.", SKILL_MD)
        self.assertIn("GitHub could not be reached", SKILL_MD)
        self.assertIn('"GitHub could not be reached (%s)', _util.read("skills", _util.SKILL_NAME, "scripts", "kb.py"))

    def test_the_limits_the_instructions_state_are_the_settings(self):
        limit = kb.settings(_util.KNOWLEDGE)
        self.assertIn("published in the last %d days" % limit["news_days"], SKILL_MD)
        watch = _util.read("skills", _util.SKILL_NAME, "references", "weekly-watch.md")
        self.assertIn("published in the last %d days" % limit["news_days"], watch)
        self.assertIn("passed %d days" % limit["stale_after_days"], watch)
        self.assertIn("in the last %d days" % limit["stale_after_days"], _util.read("skills", _util.SKILL_NAME, "references", "knowledge-base.md"))
        self.assertIn("within 21 days", watch)
        days = limit["stale_after_days"]
        self.assertIn("in the last %d days" % days, _util.read("knowledge", "README.md"))
        self.assertIn("nobody read in %d days" % days, _util.read("docs", "WATCH.md"))
        self.assertIn("%d days or more" % days, _util.read("tools", "watch_labels.json").replace("{days}", str(days)))
        self.assertIn("<= 21", _util.read("skills", _util.SKILL_NAME, "scripts", "kb.py"))

    def test_every_question_in_the_bank_comes_in_both_languages_with_a_reason(self):
        bank = _util.read("skills", _util.SKILL_NAME, "references", "question-bank.md")
        asks = re.findall(r"^- `(\w+)`: (.+)\n  - (.+)\n  - Why: (.+)$", bank, re.M)
        self.assertEqual(len(asks), len(re.findall(r"^- `", bank, re.M)))
        self.assertGreater(len(asks), 30)
        for name, english, hebrew, why in asks:
            self.assertTrue(kb.HEBREW.search(hebrew), name)
            self.assertFalse(kb.HEBREW.search(english), name)
            self.assertTrue(why.strip(), name)
        self.assertIn("Ask at most three a turn", bank)
        self.assertIn("At most three questions a turn", SKILL_MD)


class VersionTest(unittest.TestCase):
    def test_one_version_everywhere(self):
        meta = json.loads(_util.read("skills", _util.SKILL_NAME, "metadata.json"))
        plugin = json.loads(_util.read(".claude-plugin", "plugin.json"))
        declared = json.loads(_util.read("skills", _util.SKILL_NAME, "skill-capabilities.json"))
        first = re.search(r"^## \[(\d+\.\d+\.\d+)\]", _util.read("CHANGELOG.md"), re.M).group(1)
        self.assertEqual(
            {"script": kb.VERSION, "metadata": meta["version"], "plugin": plugin["version"], "changelog": first, "capabilities": declared["version"]},
            dict.fromkeys(("script", "metadata", "plugin", "changelog", "capabilities"), kb.VERSION),
        )
        self.assertIn("Version %s." % kb.VERSION, README)
        self.assertIn("גרסה %s." % kb.VERSION, README)
        self.assertIn("git tag v%s" % kb.VERSION, _util.read("docs", "RELEASING.md"))

    def test_metadata_is_bilingual_and_names_the_skill(self):
        meta = json.loads(_util.read("skills", _util.SKILL_NAME, "metadata.json"))
        for key in ("display_name", "display_description", "tags"):
            self.assertEqual(sorted(meta[key]), ["en", "he"])
        self.assertEqual(len(meta["tags"]["he"]), len(meta["tags"]["en"]))
        self.assertEqual(json.loads(_util.read(".claude-plugin", "plugin.json"))["name"], _util.SKILL_NAME)

    def test_the_marketplace_lists_this_plugin_and_the_readme_gives_its_install_line(self):
        market = json.loads(_util.read(".claude-plugin", "marketplace.json"))
        self.assertEqual([plugin["name"] for plugin in market["plugins"]], [_util.SKILL_NAME])
        self.assertEqual(market["plugins"][0]["source"], "./")
        self.assertIn("/plugin install %s@%s" % (_util.SKILL_NAME, market["name"]), README)
        self.assertTrue(os.path.isfile(os.path.join(_util.REPO, ".claude-plugin", "icon.png")))

    def test_the_repository_address_is_the_same_everywhere(self):
        plugin = json.loads(_util.read(".claude-plugin", "plugin.json"))
        self.assertEqual(plugin["repository"], kb.REPO_URL)
        self.assertIn(kb.REPO_URL + ".git", README)
        self.assertIn(kb.REPO_URL + "/tree/main/knowledge", SKILL_MD)


class ReadmeTest(unittest.TestCase):
    """What the README promises a visitor."""

    def test_it_states_no_count_that_a_weekly_update_would_make_false(self):
        """The index holds the counts. A count typed into a document goes stale the week a card is added."""
        pattern = re.compile(r"\b\d+ (?:programs?|channels?|cards?|guides?|US bodies|bodies|hubs|supplier records|records|suppliers|queries|searches|sites|keywords|tags)\b")
        for name in ("README.md", os.path.join("docs", "ARCHITECTURE.md"), os.path.join("docs", "WATCH.md"), "SECURITY.md", "CONTRIBUTING.md", os.path.join("knowledge", "README.md")):
            found = pattern.findall(_util.read(name))
            self.assertEqual(found, [], name)
        for text in (SKILL_MD, SKILL_HE):
            self.assertEqual(pattern.findall(text), [])
        self.assertIn("[see what is in it today](knowledge/INDEX.md)", README)

    def test_every_picture_exists_in_a_dark_and_a_light_version(self):
        pictures = re.findall(r'srcset="(assets/[\w-]+\.png)"', README) + re.findall(r'<img [^>]*src="(assets/[\w-]+\.png)"', README)
        self.assertGreaterEqual(len(set(pictures)), 9)
        for rel in set(pictures):
            self.assertTrue(os.path.isfile(os.path.join(_util.REPO, *rel.split("/"))), rel)
        for name, _maker in make_assets.STRIPS:
            self.assertIn('srcset="assets/%s.png"' % name, README)
            self.assertIn('srcset="assets/%s-light.png"' % name, README)
        self.assertTrue(os.path.isfile(os.path.join(_util.REPO, "assets", "social-preview.png")))

    def test_the_pictures_are_the_ones_the_generator_draws(self):
        for name, svg in make_assets.drawings() + [("icon", make_assets.icon())]:
            self.assertEqual(_util.read("assets", "src", name + ".svg"), svg, "run python3 tools/make_assets.py")

    def test_no_picture_names_a_program_or_a_real_body(self):
        """A picture cannot be updated every week, so it shows the method and names nothing."""
        words = " ".join(svg for _name, svg in make_assets.drawings()).lower()
        for needle in ("startup fund", "pre-seed track", "bird", "siemens", "innovation authority", "horizon", "eic", "tnufa", "nebius"):
            self.assertNotIn(needle, words, needle)

    def test_each_mode_has_the_same_four_parts(self):
        english = README[: README.index('<a id="hebrew"></a>')]
        for label in ("**What it does:**", "**What to provide:**", "**What you get back:**", "**Example prompts:**"):
            self.assertEqual(english.count(label), len(make_assets.STRIPS), label)
        for title in ("### The Stack", "### In-Kind Doors", "### A Door Through Offset", "### The Weekly Watch", "### The knowledge base"):
            self.assertIn("\n%s\n" % title, english)

    def test_every_link_in_the_contents_lands_on_a_heading(self):
        slug = lambda heading: re.sub(r"[^\w\- ]", "", heading.lower()).strip().replace(" ", "-")
        slugs = set(slug(heading) for heading in re.findall(r"^#{2,3} (.+)$", README, re.M)) | {"hebrew"}
        for anchor in re.findall(r"\]\(#([^)]+)\)", README):
            self.assertIn(anchor, slugs, anchor)

    def test_the_hebrew_section_is_one_right_to_left_part_with_commands_outside_it(self):
        hebrew = README[README.index('<a id="hebrew"></a>'):]
        self.assertEqual(hebrew.count('<div dir="rtl">'), hebrew.count("</div>"))
        self.assertGreater(sum(1 for char in hebrew if 0x05D0 <= ord(char) <= 0x05EA), 4000)
        for block in re.findall(r"```text\n(/plugin .*?)```", hebrew, re.S):
            before = hebrew[: hebrew.index(block)]
            self.assertEqual(before.count('<div dir="rtl">'), before.count("</div>"), "a command block inside the right-to-left part reads backwards")

    def test_the_sample_answer_adds_up(self):
        self.assertIn("60% x NIS 4,000,000 = NIS 2,400,000, capped at NIS 2,000,000.", README)
        self.assertEqual(int(0.60 * 4000000), 2400000)
        self.assertIn("at least 15% of the round,\n                NIS 600,000", README)
        self.assertEqual(int(0.15 * 4000000), 600000)
        self.assertIn("One run, done by hand on 25 November 2026", README)

    def test_what_the_security_document_says_about_privacy_is_what_is_declared(self):
        """The README has no section on privacy, by the maintainer's decision of 30 November 2026. SECURITY.md is where a reader finds it."""
        declared = json.loads(_util.read("skills", _util.SKILL_NAME, "skill-capabilities.json"))
        security = _util.read("SECURITY.md")
        self.assertIn("`%s`" % declared["env_reads"][0], security)
        self.assertIn("| Does the script start other programs? | One: `git`, in `refresh`, with a fixed command line.", security)
        self.assertEqual(declared["subprocess"], ["git"])
        self.assertIn("| Does it install hooks, MCP servers, agents or settings? | No such file exists in the package |", security)
        self.assertIn("A search query names a program, a body or a topic.", security)
        for name in ("README.md", "SECURITY.md"):
            text = _util.read(name).lower()
            for phrase in ("offline by default", "network: none", "sends nothing anywhere", "has no network access", "uses no network", "no network access"):
                self.assertFalse(phrase in text, "%s says %r, and the skill does use the network" % (name, phrase))

    def test_what_was_not_done_is_said(self):
        """The README has no list of limits, by the maintainer's decision of 30 November 2026. The changelog and the security document say what was not done."""
        changelog = _util.read("CHANGELOG.md")
        self.assertIn("Behavior evals were not run for this version.", changelog)
        self.assertIn("Automatic updates enter without review", changelog)
        self.assertIn("It writes to the cards by itself, and a model can misread a page.", _util.read("SECURITY.md"))
        self.assertIn("They were not run for version %s." % kb.VERSION, _util.read("evals", "README.md"))

    def test_the_first_line_credits_the_page_structure(self):
        self.assertTrue(README.startswith("<!-- THIRD-PARTY: founder-skills (page structure, rewritten). See THIRD_PARTY_NOTICES.md. -->\n"))


class EvalsTest(unittest.TestCase):
    ROOT = os.path.join(_util.REPO, "evals")

    def cases(self):
        return sorted(name for name in os.listdir(self.ROOT) if os.path.isdir(os.path.join(self.ROOT, name)))

    def test_every_case_has_the_three_parts(self):
        self.assertGreaterEqual(len(self.cases()), 8)
        for name in self.cases():
            base = os.path.join(self.ROOT, name)
            case = _util.read("evals", name, "case.yaml")
            self.assertIn('schema_version: "1.1"\n', case, name)
            self.assertIn("name: %s\n" % name, case, name)
            self.assertRegex(case, r"expected_outcome: \|\n  \S", name)
            fields, body = front_matter(_util.read("evals", name, "prompt.md"))
            self.assertEqual(sorted(fields), ["allowed_tools", "max_turns", "tags", "timeout_seconds"], name)
            self.assertEqual(fields["tags"], "[%s]" % _util.SKILL_NAME)
            self.assertTrue(body.strip(), name)
            graders = sorted(os.listdir(os.path.join(base, "graders")))
            self.assertGreaterEqual(len(graders), 3, name)
            for index, grader in enumerate(graders, 1):
                self.assertRegex(grader, r"^%02d-[a-z0-9-]+\.md$" % index, name)
                head, criterion = front_matter(_util.read("evals", name, "graders", grader))
                self.assertEqual(head, {"type": "llm", "focus": "trace", "weight": "1"}, grader)
                self.assertTrue(criterion.strip().endswith("."), grader)

    def test_no_grader_holds_a_term_of_a_program(self):
        """A grader that says "NIS 2,000,000" is wrong the week the cap moves. Graders point at the card the run read."""
        for name in self.cases():
            for grader in os.listdir(os.path.join(self.ROOT, name, "graders")):
                text = _util.read("evals", name, "graders", grader)
                self.assertIsNone(re.search(r"\b\d{1,2}(?:\.\d)?%|\b(?:NIS|ILS|USD|EUR) ?\d[\d,.]*M?\b(?! raised| revenue| round)", text.replace("NIS 4,000,000 round", "").replace("NIS 900,000 raised", "").replace("NIS 900,000", "").replace("NIS 7,350,000", "").replace("NIS 412,000", "").replace("NIS 18M", "")), "%s/%s" % (name, grader))

    def test_the_readme_of_the_evals_says_they_were_not_run(self):
        text = _util.read("evals", "README.md")
        self.assertIn("They were not run for version %s." % kb.VERSION, text)
        self.assertIn("CI does not run them", text)


class RepositoryHygieneTest(unittest.TestCase):
    def test_no_long_dashes_and_no_hidden_characters_anywhere(self):
        for path in _util.text_files(_util.REPO):
            if os.sep + "licenses" + os.sep in path or os.path.basename(path) in ("LICENSE", "LICENSE.txt"):
                continue
            with open(path, "r", encoding="utf-8") as handle:
                text = handle.read()
            rel = os.path.relpath(path, _util.REPO)
            for code in LONG_DASHES + HIDDEN:
                self.assertFalse(chr(code) in text, "%s holds U+%04X" % (rel, code))

    def test_every_file_a_document_points_to_exists(self):
        link = re.compile(r"\]\((?!https?:|#|mailto:)([^)#\s]+)(?:#[^)]*)?\)")
        code = re.compile(r"`((?:tools|tests|docs|licenses|skills|knowledge|evals|assets|\.github|\.claude-plugin)/[\w./*<>-]+|[A-Z_]+\.md)`")
        for name in DOCUMENTS:
            text = _util.read(name)
            base = os.path.dirname(os.path.join(_util.REPO, name))
            for target in link.findall(text):
                self.assertTrue(os.path.exists(os.path.normpath(os.path.join(base, target))), "%s links to %s" % (name, target))
            for target in code.findall(text):
                if "*" in target or "<" in target or name == "CHANGELOG.md":
                    continue  # a changelog is history: it names files that were removed
                places = [os.path.join(_util.REPO, *target.split("/")), os.path.join(base, *target.split("/")), os.path.join(_util.SKILL, *target.split("/"))]
                self.assertTrue(any(os.path.exists(place) for place in places), "%s points to %s" % (name, target))
        own = "\n".join(_util.read(name) for name in DOCUMENTS if name not in ("THIRD_PARTY_NOTICES.md", "CHANGELOG.md"))
        for target in set(re.findall(r"`((?:references|scripts)/[\w./-]+)`", own)):
            self.assertTrue(os.path.exists(os.path.join(_util.SKILL, *target.split("/"))), target)

    def test_no_document_still_talks_about_the_engine_of_the_first_version(self):
        """0.1 had an engine, a seal and a stamp. A document that still tells a reader to run them sends the reader nowhere."""
        gone = ("money.py", "seal.json", "tools/seal.py", "tools/audit.py", "tools/notices.py", "tools/build_refs.py", "tools/catalog_update.py", "docs/AUDIT.md", "docs/SOURCES.md", "docs/ASSUMPTIONS.md", "[verified by code")
        for path in _util.text_files(_util.REPO):
            rel = os.path.relpath(path, _util.REPO).replace(os.sep, "/")
            if rel in ("CHANGELOG.md", "tests/test_docs.py") or rel.startswith(("licenses/", "dist/")):
                continue
            with open(path, "r", encoding="utf-8") as handle:
                text = handle.read()
            for needle in gone:
                self.assertFalse(needle in text, "%s still names %s" % (rel, needle))

    def test_ci_checks_the_cards_runs_the_tests_and_builds_the_package(self):
        text = _util.read(".github", "workflows", "ci.yml")
        for needle in ("unittest discover -s tests", "kb.py --root knowledge lint", "tools/package.py"):
            self.assertIn(needle, text)
        self.assertEqual(len(re.findall(r'"3\.\d+"', text)), 6)
        self.assertIn("Python 3.9 to 3.14", README)
        for name in ("watch.yml", "release.yml"):
            self.assertIn("kb.py --root knowledge lint", _util.read(".github", "workflows", name), name)

    def test_the_license_travels_with_the_package(self):
        self.assertEqual(_util.read("LICENSE"), _util.read("skills", _util.SKILL_NAME, "LICENSE.txt"))
        self.assertEqual(_util.read("NOTICE"), _util.read("skills", _util.SKILL_NAME, "NOTICE.txt"))
        self.assertIn("Apache License", _util.read("LICENSE"))

    def test_nothing_private_reached_the_repository(self):
        """No internal workspace address, no personal email, no personal profile, and no person in the list of US bodies."""
        for path in _util.text_files(_util.REPO):
            with open(path, "r", encoding="utf-8") as handle:
                text = handle.read().lower()
            rel = os.path.relpath(path, _util.REPO).replace(os.sep, "/")
            for needle in ("notion" + ".so", "app.notion" + ".com", "gmail" + ".com"):
                self.assertFalse(needle in text, "%s holds %s" % (rel, needle))
            # The lint holds the pattern it looks for, and the mutation check quotes that line of the lint.
            if not rel.startswith("tests/") and rel not in ("skills/%s/scripts/kb.py" % _util.SKILL_NAME, "tools/mutation_check.py"):
                self.assertFalse("linkedin.com/in/" in text, "%s holds a personal profile address" % rel)
        _header, rows = kb.read_csv(_util.KNOWLEDGE, "hubs/us-hubs.csv")
        for row in rows:
            entry = json.dumps(row, ensure_ascii=False).lower()
            for word in ("linkedin.com/in/", "phone", "mailto"):
                self.assertFalse(word in entry, "%s holds %s" % (row["id"], word))
        self.assertNotIn("users.noreply.github.com", _util.read("docs", "WATCH.md"), "the author's address belongs in the private task, not in a public file")


class CreditsTest(unittest.TestCase):
    """Every borrowed file is listed with its source and license, and every listed file says so itself."""

    MARK = re.compile(r"^(?:#|<!--) THIRD-PARTY: ([\w-]+)", re.M)

    def sections(self):
        text = _util.read("THIRD_PARTY_NOTICES.md")
        out = {}
        for block in re.split(r"^## ", text, flags=re.M)[1:]:
            marker = re.search(r"^- Marker: `THIRD-PARTY: ([\w-]+)`", block, re.M)
            if marker:
                out[marker.group(1)] = block
        return out

    def test_every_marked_file_is_listed(self):
        sections = self.sections()
        seen = 0
        for path in _util.text_files(_util.REPO):
            rel = os.path.relpath(path, _util.REPO).replace(os.sep, "/")
            if rel.startswith(("licenses/", "dist/")):
                continue
            with open(path, "r", encoding="utf-8") as handle:
                for name in self.MARK.findall(handle.read()):
                    seen += 1
                    self.assertIn(name, sections, "%s is marked %s, and the notices have no such source" % (rel, name))
                    self.assertIn("- `%s`:" % rel, sections[name], "%s is marked and not listed" % rel)
        self.assertEqual(seen, 2, "README.md and tests/test_docs.py")

    def test_every_listed_file_exists_and_is_marked(self):
        for name, block in self.sections().items():
            listed = re.findall(r"^- `([\w./-]+)`:", block, re.M)
            self.assertTrue(listed, name)
            for rel in listed:
                self.assertIn("THIRD-PARTY: %s" % name, _util.read(*rel.split("/")), "%s is listed under %s and does not say so" % (rel, name))

    def test_every_source_has_a_full_commit_and_its_license_text(self):
        for name, block in self.sections().items():
            self.assertRegex(block, r"- Commit: `[0-9a-f]{40}`", name)
            self.assertRegex(block, r"- Source: https://github\.com/\S+", name)
            license_file = re.search(r"- License text: `(licenses/[\w.-]+)`", block).group(1)
            self.assertGreater(len(_util.read(*license_file.split("/"))), 500, license_file)
        self.assertEqual(sorted(os.listdir(os.path.join(_util.REPO, "licenses"))), sorted(os.path.basename(re.search(r"`(licenses/[\w.-]+)`", block).group(1)) for block in self.sections().values()))

    def test_ideas_are_acknowledged_in_one_sentence_each_with_a_link(self):
        lines = [line for line in _util.read("ACKNOWLEDGEMENTS.md").split("\n") if line.startswith("- **")]
        self.assertGreaterEqual(len(lines), 4)
        for line in lines:
            self.assertRegex(line, r"\]\(https://[^)]+\)", line[:60])
        self.assertNotIn("deterministic script decides", _util.read("ACKNOWLEDGEMENTS.md"), "that was true of 0.1. This version has no such script")


if __name__ == "__main__":
    unittest.main()
