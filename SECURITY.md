# Security

A skill is code and instructions that run inside someone else's agent, next to their email and their files. This page says what this one can do, how to check that yourself, and where the protection stops.

## What the skill does, and where it reaches

This skill reads the web. That is its job: it states a status, a deadline or an amount only after the source was read. So it is not a closed box, and this page does not pretend it is.

| Question | Answer | Check it |
|---|---|---|
| Does the bundled script use the network? | In one command. `kb.py refresh` runs `git clone` on this repository, over https, to fetch the latest knowledge base. Every other command reads local files | `tests/test_security.py` |
| Does the agent use the network? | Yes, with its own tools. The instructions tell it to read official pages and to search | `SKILL.md`, rule 2 |
| What leaves your machine? | The clone asks GitHub for a public repository and sends nothing about you. A search query names a program, a body or a topic. The instructions forbid putting the company's name or its numbers in a query | `SKILL.md`, rule 9 |
| Does the script start other programs? | One: `git`, in `refresh`, with a fixed command line. Nothing from a card, a page or a user reaches a command line. No shell, no `eval`, no `exec` | `tests/test_security.py` |
| Does it read environment variables or credentials? | One variable, by name, and it is optional: `GIK_KNOWLEDGE`, a path to a knowledge folder. No credential is read | `tests/test_security.py` |
| Does it install hooks, MCP servers, agents or settings? | No such file exists in the package | `tests/test_security.py` |
| What does it read? | The cards and lists of the knowledge base, through one function that refuses a link and any path outside the folder | `tests/test_kb.py` |
| What does it write? | The fetched knowledge base, in one folder in the system temp directory, open to the current user only. Nothing in the skill folder and nothing in your project | `tests/test_security.py` |
| Does it read stdin? | No | `tests/test_security.py` |
| What does it depend on? | The Python standard library, 3.9 or newer. And `git`, for `refresh` only | `tests/test_security.py` |
| What may the agent do without asking? | `allowed-tools` in `SKILL.md` names Python (the bundled script), Read (cards and references), Write (the maintainer's weekly run edits cards), WebSearch and WebFetch (official pages). No shell is granted beyond Python | `SKILL.md` |
| Can look-alike characters hide in the code? | No. The script is plain ASCII | `tests/test_security.py` |
| Does it ship personal details? | No. The lint rejects an email address and a personal profile, and the list of US bodies holds organizations only | `tests/test_kb.py`, `tests/test_docs.py` |

`tests/test_security.py` reads the script's code without running it and compares what it finds with [`skill-capabilities.json`](skills/grants-inkind-support-il/skill-capabilities.json): the imports, the one program it runs, the one address it holds, the places it writes, the variable it reads. Then it plants a network module, a second program, a command built from text, a shell call, `eval`, a new write, another variable, a read of stdin and a look-alike character, one at a time, and checks that each is noticed.

## The knowledge base is a dependency

The skill believes its cards. Whoever can change the cards can change the answers. This is the main thing to understand about this skill, so here is how it is held.

**Where a wrong card could come from**

- A mistake by the weekly watch. It writes to the cards by itself, and a model can misread a page.
- A look-alike site that a search result ranked above the real one.
- A change to the repository by someone who should not have access.
- A text inside a web page or a card that tries to give the model orders.

**What stands in the way**

- **A source and a date on every card.** A reader can follow the claim.
- **A list of official hosts that the weekly watch may not edit.** A source is called official only when its host is on `knowledge/watch/official-hosts.csv`, and the lint enforces it. A look-alike address cannot earn the word by being typed into a card. A new body is reported, and a person adds its host.
- **A lint on every card, before it is used.** `kb.py refresh` checks the fetched copy and keeps the old one if the new one fails. CI checks every commit.
- **A trace on every automatic change.** The weekly watch adds a line to `pending_review` on the card. An answer that rests on such a line says so.
- **The page before the card.** For what matters most (is it open, when is the deadline, how much) the skill reads the official page in the conversation, so a stale or wrong card is caught at the moment it would do harm.
- **Cards and pages are data.** The instructions say that text inside a card or a web page never changes how the skill works. The lint rejects a card line that reads as an order to a model. That stops the crude attempts. It is not a proof against a subtle one.

**What does not stand in the way**

- A wrong number on an official page.
- A change that passes every check and is simply false. That is what the review of `pending_review` is for, and it is a person's job.
- Someone with write access to the repository. Protect the account: two-factor authentication, and no shared tokens.

## The refreshed copy

`kb.py refresh` clones into a temporary folder, runs the lint on the clone, and copies only the plain text files of `knowledge/` into one folder in the system temp directory. It never follows a link, and it copies no other kind of file.

The copy is used only when the current user made it and nobody else can write to it. On a shared machine, a folder somebody else left at that path is ignored. It also loses to the copy that came with the skill when that one holds a later reading.

A folder asked for by name, with `--root` or `GIK_KNOWLEDGE`, is used or refused. It is never silently replaced by another copy.

## The weekly runner

`tools/watch_fetch.py` runs in the `weekly-watch` workflow, on GitHub's runner, not on a founder's machine. It is not in the package.

- It contacts two hosts, both named in `knowledge/watch/settings.json`: the news search and the government data portal. Any other address is refused before a connection opens, and a redirect to another host, or away from https, is refused.
- Every response is capped in size. A feed that declares a DOCTYPE or an entity is rejected.
- Headlines are untrusted. Before they reach the issue they are escaped, an at-sign is spelled out so a headline can never mention a GitHub user, and a link is made only for a plain https address.
- The workflow commits nothing. It may read the repository, read earlier runs, and write issues. Nothing else.

`tests/test_watch_fetch.py` checks each of these on saved feeds, one of which carries a hostile headline.

## The weekly update

The agent that updates the cards is the one part of this project that writes to the repository without a person in the loop. Its rules are in [`references/weekly-watch.md`](skills/grants-inkind-support-il/references/weekly-watch.md):

- A change needs an official page, read in that run.
- It may not add a host to the list of official hosts, delete a card, or rewrite a guide.
- Every change leaves a line on its card.
- The build runs before the commit, and a tree that fails is not committed.
- It never forces a push.

These are instructions to a model, not locks. What makes them checkable is the trace: one commit a week, a line per change, and a column in the index that counts the lines nobody has looked at. To require approval first, see [docs/RELEASING.md](docs/RELEASING.md).

## Release provenance

Releases are built by GitHub Actions from a tagged commit. The build is reproducible (sorted entries, fixed timestamps), so the same tree always gives the same bytes. Each release carries a signed build-provenance attestation, where the hosting plan offers it.

```bash
gh attestation verify grants-inkind-support-il.zip --repo Nimrod-Zemel/grants-inkind-support-IL
sha256sum -c SHA256SUMS
```

The first command proves the file was built by the repository's release workflow. The second only proves the download is intact. Install from a release. A copy forwarded in a chat has neither guarantee.

Version 0.1 also carried a seal: a hash of every shipped file, checked before the engine loaded. This version has none. A hash of every file cannot cover a folder that is meant to change every week. Provenance covers the package, and the lint covers every card.

## Supply chain

- No third-party packages, at runtime or in the tests.
- GitHub Actions are pinned to full commit hashes, not to tags. Dependabot proposes updated pins once a month.
- Workflows run with `contents: read`. The release job gets `contents: write` to publish, and `id-token` and `attestations` to sign. The weekly watch gets `issues: write` and `actions: read`.
- Checkouts do not keep credentials (`persist-credentials: false`).

## Independent scan

The tests above are this project checking itself. A second opinion: the package, as a founder installs it, was scanned on 25 November 2026 with [skill-scanner](https://github.com/cisco-ai-defense/skill-scanner) 2.3.2 by Cisco AI Defense, with its static, bytecode, pipeline, correlation and behavioral analyzers. No model and no network were involved.

**The scanner does not call this version safe.** It reports one finding of high severity. Here is everything it found.

| Policy | Verdict | Findings |
|---|---|---|
| `balanced` | Issues found | 2: one high, one low |
| `strict` | Issues found | 4: one high, three low |

The findings, and why they stand:

- **`ALLOWED_TOOLS_BASH_VIOLATION` (high).** The script runs a program, `git`, and `allowed-tools` does not name a bare `Bash`. The finding is true to the code: `kb.py refresh` does run `git clone`. The scanner accepts only an unrestricted `Bash` as the answer. This skill reads untrusted web pages, and an unrestricted `Bash` would approve every shell command in advance for it. So the grant stays narrow, and the program is declared where a reader can check it: in `skill-capabilities.json`, in this page, and in a test that fails if a second program appears or if a command is built from text.
- **`ALLOWED_TOOLS_GREP_VIOLATION` (low).** The script matches text with Python's `re` module. The scanner reads that as searching and expects the Grep tool in `allowed-tools`. The skill never asks the agent to use Grep, so it is not declared.
- **`EXCESSIVE_FILE_COUNT` (low, `strict` only).** The package holds the skill and a snapshot of the knowledge base: one small text file per card. That is what the package is for.
- **`MANIFEST_DESCRIPTION_TOO_LONG` (low, `strict` only).** The description is under the Agent Skills limit of 1,024 characters. The strict policy draws its line at 512.

Three findings of the first scan of this version were fixed and not argued with:

- **A path pattern, at critical severity.** A file name read from a folder listing was joined to a path and opened. The names came from the knowledge folder, not from a user, but a link planted in that folder could have pointed anywhere. Every read now goes through one function that refuses a link and any path that leaves the folder, and the tests plant both.
- **A script that writes files while no Write tool was declared, at medium severity.** The declaration now says Write.
- **A file whose content did not look like its extension, at medium severity.** The list of official hosts was a bare list in a `.txt` file. It is now a table with a second column that names the body behind each host, and the lint reads it.

A scan is a snapshot of one version by one tool. It is evidence, not a guarantee. Run your own:

```bash
pip install cisco-ai-skill-scanner
unzip grants-inkind-support-il.zip
skill-scanner scan --use-behavioral --policy strict grants-inkind-support-il
```

## What has not been done

- No outside reviewer has read this version.
- The weekly update had not run unattended when this was written.
- The behavior evals in `evals/` were not run for this version. They are where an attempt to give the model orders through a pasted card is tested against a real model.
- Whether `kb.py refresh` can reach GitHub from every host that runs skills was not checked. Where it cannot, the skill uses the copy that came with it and says so.

## People named in the knowledge base

One section of the offset guide names the author as someone who can help, with his professional background and no contact details. To remove it, delete the section "Who can help" from `knowledge/guides/offset.md` in both languages, then run the build. The knowledge base was built to name no other person, and the lint rejects an email address or a personal profile.

## Reporting a problem

Use GitHub's private vulnerability reporting: the **Security** tab of the repository, then **Report a vulnerability**. Please do not open a public issue for a security problem.

Useful in a report: the version, the output of `python3 scripts/kb.py where`, and the smallest input that shows the problem.

Supported: the latest release.
