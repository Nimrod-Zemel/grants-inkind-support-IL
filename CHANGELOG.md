# Changelog

Versions follow semantic versioning, and they cover the skill: the instructions, the script and the references. The knowledge base is not versioned this way. It changes every week, and every card carries the day it was read.

## [0.2.2] - 2026-11-30

The version prepared for the founders: a rule on what the knowledge base carries, three more questions in the interview, and documents that say what was tried. The script did not change.

### Changed

- **A rule on what the knowledge base carries.** A card is for a grant or for in-kind help. Loans are left out, and so are programs that put in money for equity: incubators, funds, accelerators that take shares. The instructions tell the model to say that such a program is outside the skill and not to rank it. The weekly watch is told to write no card and no line for one. `knowledge/programs/NOT-CARRIED.md` lists what was looked at and left out, with the reason for each.
- **Three more questions in the interview:** where in Israel the founders live and the company works, whether the technology has a defense use as well as a civilian one, and whether a founder is a new immigrant or a returning resident. The cards added on 30 November 2026 turn on these facts.
- **Two official pages that disagree.** The maintainer's run changes nothing on that card and reports both values. The rule lived in the scheduled task only, and is now in `references/weekly-watch.md`.
- `docs/WATCH.md` shows the instruction of the scheduled task as it runs today, and says what to do when a run ends and no commit arrives.
- **The README is shorter.** The sections on privacy and trust, on limits and on troubleshooting came out of it, in both languages, by the maintainer's decision. `SECURITY.md` says what the skill does on the network and how the knowledge base is held, and the limits of this version are listed below.

### Added

- Cards read at the bodies' own pages on 30 November 2026: the Tnufa call for startups in the Tkuma region, the international R&D and pilot track of the R&D Fund, MEIMAD, InnoFense of DDR&D, the two R&D tracks of the Ministry of Energy, the Jerusalem Development Authority's procedure for startups, the regional innovation centers, and the Ministry of Aliyah's help for immigrant founders.
- The cards of the Germany call, the Pilots Fund and the EIC Accelerator were written again from their pages of 2026.
- Two tests and three mutations for the new rules. 236 tests pass, and the mutation check catches 52 of 52.
- A behavior case for a founder who asks about a loan. Like the other cases, it was not run.
- `CONTRIBUTING.md` opens its rules for a card with the rule on what gets one.

### Tried

- Installing from GitHub in Claude Code 2.1.332, in an empty configuration, in two steps and in one: the marketplace was added, the plugin installed, and `refresh` brought the latest cards.
- The package, unzipped into an empty folder, answers from its own snapshot and then from the refreshed copy.

### Known limits

- Behavior evals were not run for this version. `claude plugin eval` needs a sandbox for shell tools and a signed-in Claude Code, and the build machine had neither.
- The scheduled agent of the weekly watch ran on 25 and 29 November 2026 and pushed no commit. It is not yet known whether it had nothing to change or could not push.
- Uploading the zip in the Claude apps was not tried from the build machine.
- Automatic updates enter without review, and the new cards of 30 November 2026 carry lines in `pending_review` until a person has looked.

## [0.2.1] - 2026-11-30

One file changes form. Nothing the skill does is different.

### Changed

- **`skill-capabilities.json` is now in the form SkillRentgen reads.** That checker settled on one form for the file: `schema_version` and `name` are there, every list is a list, and an empty list says "nothing". This file was written to an earlier draft, with objects and `false` where lists belong. SkillRentgen read it as far as it could and said so in its report, as a note. The facts in the file are the same: one program (`git`), one variable (`GIK_KNOWLEDGE`), two places where files are written, one server the code contacts, and the servers the instructions name. The explanations moved into a `notes` key, and each server now says whether the code or the instructions reach it.
- `tests/test_security.py` reads the new form, and one new test checks the form itself.

### Known limits

- Behavior evals were not run for this version either.

## [0.2.0] - 2026-11-25

A rebuild. The facts moved out of the skill into a knowledge base that is updated every week, the judging moved from code to the model with rules about sources, and code kept the jobs that are the same every time.

### Changed

- **The knowledge base is the core.** `knowledge/` at the top of the repository holds one Markdown card per program, in-kind channel and guide, in English and Hebrew, each with its sources and the day it was read, and the lists as tables. It replaces the JSON tables that lived inside the skill.
- **The model reads and judges.** The instructions are a method: interview first, read the card, read the official page before stating a status, a deadline or an amount, put each condition next to the founder's fact, write the arithmetic out, and end with sources, dates and what was not checked. The deterministic engine is gone.
- **Code is plumbing.** One script, `scripts/kb.py`: find the copy of the knowledge base and say how fresh it is, list and show cards, look a name up on the supplier list, list US bodies, list dates, and check that every card is well formed.
- **The weekly watch writes to the cards.** The feed lane collects and sorts, and cuts nothing: headlines that name a card, headlines with an agreed keyword, and everything else, folded. The agent lane reads official pages and updates cards by itself. Every automatic change leaves a line in `pending_review` on its card until a person has looked.
- **The README** was redesigned in the visual language of american-business-playbook: a header, one picture per mode in a dark and a light version, and a Hebrew section.
- The skill reads the latest knowledge base from GitHub with `kb.py refresh`, and falls back to the snapshot in the package.
- The cards say everything in plain words. Rule fragments and field names of the old engine are gone from them.

### Added

- A lint for the knowledge base, with rules for sources, dates, status, the shape of the two languages, and hygiene: no long dash, no hidden character, no email address, no personal profile, and no line that reads as an order to a model.
- `knowledge/INDEX.md`, generated: every card with its status, its next deadline, the day it was read, and how many automatic changes wait for a look.
- A rule in the instructions that keeps the founder out of the search box: a query names a program, a body or a topic, never the company or its numbers.
- Behavior eval cases under `evals/`, in the layout `claude plugin eval` reads.
- A marketplace manifest and an icon, so the plugin installs in Claude Code in one step.
- The four Startup Fund cards (Tnufa, Pre-Seed, Seed, Round A) were read again on their official pages on 25 November 2026 and now carry their submission dates.

### Removed

- The engine `scripts/money.py` and its twelve commands, the eligibility rules as data, the stamp on every answer, the integrity seal, the generated references, `tools/catalog_update.py`, `tools/audit.py`, `tools/notices.py` and `tools/seal.py`. The checks the last three made are now tests.
- The scoring of headlines. Nothing is scored and nothing is dropped.
- Every count of programs, bodies and records from the README. The index holds the counts, so a weekly update cannot make the README false.

### Fixed

- One address of a personal profile, used as the source of one program in 0.1.0, is gone from the knowledge base, and the lint now rejects such an address. The history of the repository still holds it: see `docs/RELEASING.md`.
- Two back-plan lines of the BIRD cards said "before the deadline" for a step that comes after it.

### Known limits

- The same facts can get differently worded answers, and a model can misread a page. Every claim carries its source and date for that reason.
- Automatic updates enter without review. They are marked until a person has looked.
- Behavior evals were not run for this version. One full run was done by hand on 25 November 2026, and the README shows it.
- The scheduled agent of the weekly watch had not run unattended when this was written.
- Installing the plugin from GitHub was not tried, because the repository was private. The manifests pass `claude plugin validate`.
- Cards that came from the program's own table and were not read again since 2025 are marked `unverified`.
- Posts on social networks are found only when a public search engine indexed them.

## [0.1.0] - 2026-11-25

The first version.

### Added

- The engine, `scripts/money.py`, with twelve commands: `interview`, `match`, `timeline`, `offset`, `attache`, `hubs`, `watch-plan`, `watch-ingest`, `watch-tags`, `catalog`, `schema`, `doctor`.
- A catalog of cash programs with gates, money terms, strings, cycle notes and sources, and a catalog of in-kind channels.
- The guide to working with economic attaches as data: the channel ladder, what to know, and the four US missions.
- Offset as a door-opener: the published list of foreign suppliers, the guidelines' numbers, a row per deal type, and the way to the door.
- The list of US bodies with an Israel angle, by tier, state and service.
- The weekly watch: agreed tags, news queries, open-web searches and official sites in `data/watch.json`, a deterministic digest, a state file, a diff of the supplier list, a weekly re-read of catalog entries on their official pages, and a list of entries that need re-verification.
- A recency rule in the watch, added after the first live run returned mostly program pages of no particular date: a result is news only when it was published lately or names a date ahead, and an old or undated one is listed apart, a handful of each.
- Offset changes announced after the guidelines on file, quoted with their source and never applied to the verdict.
- Three Innovation Authority entries and one US body that the first live watch found missing, each read on its official page. Two of the entries give value in kind and print no amount.
- A catalog deadline that passes is marked in `match` and listed in the weekly digest until someone updates the entry.
- The feed runner `tools/watch_fetch.py` and the `weekly-watch` workflow, outside the shipped skill.
- `tools/catalog_update.py`: reviewed updates to the catalog, each with its source.
- An interview that picks the questions: a bank in Hebrew and English, three statuses, three depths.
- The integrity seal, the self-audit, the credits check, the generated references and a reproducible package.

### Known limits

- Entries that came from the program's own grants table were not re-read on the bodies' pages. They carry a marker and a date.
- The catalog holds a future deadline only where an official page was read: two entries on the release date. Once a deadline passes the entry is marked, and the weekly digest lists it until someone updates the table.
- The feed runner was tested on saved feeds before the release. Its first run on a GitHub runner came the same day, after the push.
- Posts on social networks are found only when a public search engine indexed them. The watch reads no feed that needs a login.
- An agent run that starts fresh every week keeps no state, so an item can come back until its date passes.
- The first live run of the agent lane covered part of the plan: 14 searches and 11 page reads, 9 of which opened. The digest of that run names what was not opened.
