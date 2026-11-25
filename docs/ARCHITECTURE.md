# Architecture

How this skill is built, and why it was rebuilt this way in 0.2.

## The idea

**The knowledge base is the asset. The skill is a method for reading it. Code is plumbing.**

| Part | Where | What it is | How often it changes |
|---|---|---|---|
| The facts | `knowledge/` | Cards and lists, each with its sources and the day it was read | Every week |
| The method | `skills/grants-inkind-support-il/` | Instructions for the model, a question bank, one small script | With a release |
| The plumbing | `tools/`, `.github/workflows/` | The build, the package, the weekly feed runner | Rarely |

## Who decides what

| Decision | Who | Why |
|---|---|---|
| What to ask the founder next | The model, from the question bank | An interview follows the conversation |
| Whether a program fits | The model, with each condition next to the founder's fact | Real conditions are sentences, and they change |
| Whether a program is open today | The model, after reading the official page | Only the page knows |
| What the grant is worth | The model, with the arithmetic written out | The reader can check a multiplication |
| Whether a name is on the supplier list | Code | A lookup is the same every time |
| Which dates are ahead and which passed | Code | So is a subtraction of dates |
| Whether a card is well formed | Code | A malformed card must never get in |
| What a headline means | The model, after reading the source | A headline is not a source |

## Why not an engine

Version 0.1 had a deterministic engine: eligibility rules as data, a scorer for headlines, a stamp on every answer and a seal over every file. Two live runs showed where that broke.

- **Conditions did not fit rules.** The three programs added after the first live run each had conditions the rules could not hold, and each got the note "the code does not check". An engine that says so on every new entry is not judging much.
- **The best findings came from reading.** A window that had closed six days earlier, a budget notice on a programme page, a new incentives model: all were found by reading a page, and none by a rule.
- **The scorer hid what it dropped.** It kept 5 of 51 headlines and showed none of the 40 it set aside, and it ranked three items by the name of their publisher.
- **The data aged in place.** Facts lived inside the skill, so they were as old as the last release.

So the facts moved out to a folder that changes every week, the judging moved to the model with rules about sources, and code kept the jobs that are the same every time.

## What that costs

Said plainly, because a design that hides its price is not a design.

- **The same facts can get differently worded answers.** The engine gave the same output every time. A model does not. What holds the answer in place is the card, the page, and the rule that every claim carries its source and date.
- **A model can misread a page.** That is why the arithmetic is shown, why a card keeps its sources, and why an automatic change is marked until a person has looked.
- **The knowledge base is a trust dependency.** The skill believes its cards. See [SECURITY.md](../SECURITY.md).
- **There is no seal.** A hash of every shipped file cannot cover a folder that changes weekly. Release provenance covers the package, and the lint covers every card.

## A card

A card is a Markdown file with a small front matter. [`knowledge/README.md`](../knowledge/README.md) describes every field.

The front matter is a strict slice of YAML: one `key: value` per line, JSON for text and lists, one block list for sources. The reason is practical. The skill has no dependencies, so it reads cards with a parser of about thirty lines, and a format that small can be read the same way by that parser, by GitHub and by a person.

Both languages live in one file, English first and then one right-to-left block of Hebrew. The lint checks that the two parts have the same shape, so a line added in one language and not in the other is caught.

## Where the knowledge base comes from at run time

`kb.py` looks for a copy in this order:

1. A folder that was asked for: `--root`, or the `GIK_KNOWLEDGE` variable. A wrong folder is an error, never a silent switch to another copy.
2. The refreshed copy: `kb.py refresh` clones this repository, runs the lint on the clone, and only then keeps the `knowledge/` folder in the system temp directory.
3. The copy next to the skill: the snapshot inside a release package, or the folder of a checkout.

Two guards on the refreshed copy. It is used only when the current user made it and nobody else can write to it. And it loses to the copy next to the skill when that one holds a later reading, so a refresh from last week cannot hide a package installed today.

`kb.py where` says which copy is in use and how fresh it is, and the instructions tell the model to pass that on.

## The weekly loop

Two lanes. [WATCH.md](WATCH.md) is the operating guide.

| Lane | Runs | Does | Writes |
|---|---|---|---|
| Feed | GitHub Actions, every Sunday | Fetches the news queries and the supplier list, sorts the headlines into three piles, lists the dates | One issue. Nothing in the repository |
| Agent | A scheduled agent, every Sunday | Reads official pages, scans for what is missing, edits cards | One commit to `knowledge/`, with a line in `pending_review` for every change |

The feed lane cuts nothing. Headlines that name a card come first, then headlines with an agreed keyword, then everything else, folded. A sorter that shows what it set aside can be checked.

The agent lane writes without asking first. That was the maintainer's choice, and four things keep it honest: a change needs an official page read in that run, a page is official only when its host is on a list that the agent may not edit, every change is marked on its card, and the lint runs before the commit.

## Tests

| Suite | Covers |
|---|---|
| `tests/test_kb.py` | The parser, every lint rule, the lookups, the dates, where the knowledge base comes from, the refresh with a stand-in for git |
| `tests/test_watch_fetch.py` | Feed parsing, the fetch guards, the sorting, the supplier diff, the issue text |
| `tests/test_knowledge.py` | The real knowledge base: it passes the lint, the index is current, the templates are valid cards |
| `tests/test_docs.py` | The Agent Skills format, parity of the two instruction files, versions, links, the README's claims |
| `tests/test_security.py` | What the script can do, compared with what `skill-capabilities.json` says |
| `tests/test_package.py` | The package: reproducible, complete, and usable after it is unzipped |

The code tests run on a small frozen knowledge base under `tests/fixtures/kb`. No test holds a term of a real program, so a weekly update of the real cards can never turn the build red. Time passing cannot either: a deadline that went by is a warning.

`python3 tools/mutation_check.py` breaks one rule at a time and reports whether the suite noticed.

What the unit tests do not cover is the method itself: whether a model that follows the instructions asks first, reads the page and shows its work. The cases for that are in [`evals/`](../evals).

## What was left out on purpose

- **A database.** Markdown files in git give history, review, diffs and a web editor for free.
- **A site.** GitHub renders the cards and lets anyone search the tables.
- **An API key.** The skill calls no paid service. Reading pages is the host agent's own ability.
- **Scoring.** No program gets a number. The model ranks, and says why.
- **Contact details.** Organizations only. The lint rejects an email address or a personal profile.
