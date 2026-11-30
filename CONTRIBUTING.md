# Contributing

Most changes to this project are a change to a card: a cap that moved, a date, a new program. A card is a Markdown file, so most contributions need no Python.

## The loop

```bash
# 1. edit a card under knowledge/, in both languages
# 2. check everything
python3 tools/build.py
# 3. commit, with the page you read in the message
git commit -am "fix(knowledge): the Seed cap after the July update"
```

`tools/build.py` does three things in order and stops at the first that fails: it runs the lint on the knowledge base, writes `knowledge/INDEX.md` again, and runs the tests. Nothing needs installing. Python 3.9 or newer is enough.

On GitHub's site you can skip the terminal: press the pencil on a card, change it, and open a pull request. `ci` runs the same checks.

## Where things live

| You want to change | Edit |
|---|---|
| A program: terms, conditions, dates, sources | `knowledge/programs/<id>.md` |
| An in-kind channel | `knowledge/channels/<id>.md` |
| The attache guide, the offset guide, the cautions | `knowledge/guides/` |
| A US body | `knowledge/hubs/us-hubs.csv` |
| The list of foreign suppliers, or a name people use for one | `knowledge/offset/` |
| What the weekly watch searches, reads and flags | `knowledge/watch/` |
| A question the skill asks the founder | `skills/grants-inkind-support-il/references/question-bank.md` |
| What the model is told | `SKILL.md` and `SKILL_HE.md`, together |
| How the weekly update writes to cards | `skills/grants-inkind-support-il/references/weekly-watch.md` |

Never edit `knowledge/INDEX.md`. The build writes it.

## Rules for a card

[`knowledge/README.md`](knowledge/README.md) describes the format. The rules behind it:

- **A card is for a grant or for in-kind help.** A loan gets no card, and neither does a program that puts in money for equity: an incubator, a fund, an accelerator that takes shares. [`knowledge/programs/NOT-CARRIED.md`](knowledge/programs/NOT-CARRIED.md) lists what was looked at and left out, and why. A program you leave out gets a line there.
- **A number names its source.** Every card carries `sources`, each with its kind, the day it was seen, and what it supports.
- **Confidence never claims more than the sources carry.** `official` needs a source read on the body's own page, and the body's own page is one whose host is on `knowledge/watch/official-hosts.csv`. The lint enforces both. A new body means a new line in that list, added by a person.
- **A deadline is published or absent.** `next_deadline` holds a date only when the body's page shows it. A date that passed moves into the text under "When".
- **Both languages, the same shape.** The English part and the Hebrew part hold the same sections, bullets and steps. The lint counts.
- **No market value is invented.** A channel states what it costs. It does not state what the service is worth.
- **No people.** No person's name, email address or profile address. The list of US bodies holds organizations only.
- **A private workspace is never an address.** A fact that came from an internal table names the table in `ref` and leaves `url` empty.
- **A card describes. It does not instruct.** A line that reads as an order to a model fails the lint.

A new card starts from `knowledge/templates/`. The file name is the id.

## A keyword or a query for the weekly watch

`knowledge/watch/queries.csv` holds the searches: `news` rows are fetched by the feed runner, `web` rows are run by the agent. An open-web search is plain words, with no operators.

`knowledge/watch/keywords.csv` holds the agreed keywords. A headline with a keyword of the groups `cash`, `in_kind` or `access` is listed before the rest. English phrases must stand as whole words. Nothing is cut either way, so a keyword changes the order of the weekly issue and nothing else.

A card is recognized in a headline by its `aliases`. Keep them specific: "round a" would match every funding story.

## Changes to the script and the tools

- Standard library only. `tests/test_security.py` compares the imports with the declaration in `skill-capabilities.json`.
- `kb.py` decides nothing. It finds, lists, looks up and checks. A rule about eligibility belongs on a card, in words.
- The network is used in one place, `refresh`, and it runs a fixed `git` command. Nothing from a card, a page or a user reaches a command line.
- No Hebrew and no long dash in Python code. Words the feed runner prints are in `tools/watch_labels.json`.
- Python 3.9 syntax.
- A new command or flag goes into `SKILL.md` and `SKILL_HE.md`. `tests/test_docs.py` fails if the instructions name a command the script does not have.
- A test of the code runs on `tests/fixtures/kb`, never on the real knowledge base. A test that holds a term of a real program would break on the next weekly update.
- A claim in the README has a test or a dated measurement behind it. No count of cards is written there: the index holds the counts.

## Credit what you borrow

Four cases, and each has one place:

1. **A dependency you install and run.** A line under "Built on" in the README. This project has none.
2. **A file copied from another project.** The original license in `licenses/`, an entry in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) (link, full commit, files), and a `THIRD-PARTY:` line at the top of the file that says what was changed.
3. **Something written with the source open, following its structure.** That is a derived work. Treat it as case 2.
4. **An idea or a pattern learned from reading.** One exact sentence in [ACKNOWLEDGEMENTS.md](ACKNOWLEDGEMENTS.md), with a link. Not in the notices.

Before calling something case 4, read the source file next to ours, line by line. Credit that is larger than the debt reads as name-dropping, and credit that is missing hurts the person whose work it was.

`tests/test_docs.py` fails when a marked file is not listed, a listed file lost its marker, a commit is not a full hash, or a license text is missing. A link to the source goes in the commit message of every copy or adaptation.

Commit messages follow [Conventional Commits](https://www.conventionalcommits.org/): `fix(knowledge): the Seed cap after the July update`, `feat(skill): a question about academic IP`, `docs: ...`. The scope is the part a reader would look for: `knowledge`, `skill`, `watch`, `docs`, `ci`.

## Do the tests still bite?

```bash
python3 tools/mutation_check.py
```

It breaks one rule at a time in a copy of the repository (a lint rule, the generic-word guard, the trust check on the refreshed copy, the redirect guard of the runner) and reports whether the suite noticed. It takes a minute or two, so CI does not run it. Run it before a release that touches the code, and add a mutation when you add a rule.

## Versions and releases

A change to a card needs no release. The version covers the skill itself and lives in four places that the tests keep in step: `VERSION` in `scripts/kb.py`, `metadata.json`, `skill-capabilities.json` and `.claude-plugin/plugin.json`. The walk-through, in English and Hebrew: [docs/RELEASING.md](docs/RELEASING.md).

## License of contributions

The project is licensed under [Apache 2.0](LICENSE). A contribution you send is offered under the same license.

## Security problems

Not in a public issue. See [SECURITY.md](SECURITY.md).
