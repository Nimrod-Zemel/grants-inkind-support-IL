<!-- THIRD-PARTY: founder-skills (page structure, rewritten). See THIRD_PARTY_NOTICES.md. -->
<p align="center">
  <img src="assets/header.png" alt="Grants and In-Kind Money. Find the money that does not dilute you. A skill for Israeli founders." />
</p>

[![CI](https://github.com/Nimrod-Zemel/grants-inkind-support-IL/actions/workflows/ci.yml/badge.svg)](https://github.com/Nimrod-Zemel/grants-inkind-support-IL/actions/workflows/ci.yml)
[![Weekly watch](https://github.com/Nimrod-Zemel/grants-inkind-support-IL/actions/workflows/watch.yml/badge.svg)](https://github.com/Nimrod-Zemel/grants-inkind-support-IL/actions/workflows/watch.yml)
[![License: Apache 2.0](https://img.shields.io/badge/license-Apache%202.0-blue.svg)](LICENSE)
[![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue.svg)](https://www.python.org/downloads/)
[![Agent Skills](https://img.shields.io/badge/Agent_Skills-compatible-3FB27F.svg)](https://agentskills.io)
[![Claude Code plugin](https://img.shields.io/badge/Claude_Code-plugin-D97757?logo=claude&logoColor=fff)](https://code.claude.com/docs/en/plugins)
[![Knowledge base: updated weekly](https://img.shields.io/badge/knowledge_base-updated_weekly-3FB27F.svg)](knowledge/INDEX.md)
[![Python packages: none](https://img.shields.io/badge/python_packages-none-3FB27F.svg)](SECURITY.md)

**A skill that finds the non-dilutive money and the free help an Israeli startup can get, and reads the official page before it says a word about either.** By [Nimrod Zemel](https://github.com/Nimrod-Zemel), built on the grants table, the guide to economic attaches and the list of US bodies that [Dan Launchpad](https://www.danlaunchpad.co.il/), Tel Aviv University's venture enhancement program, keeps for its founders.

Ask an AI about grants and you get last year's terms, said with confidence. Tracks open and close within months, caps move, and a window that closed last week still looks open in every article about it. This skill works the other way around. It holds a knowledge base of cards, each with its sources and the day it was read. It reads the official page again before it calls anything open. And it works the amount out on your own numbers, where you can see it.

It covers four things: cash (grants and support tracks), in-kind help (economic attaches, the Export Institute, chambers of commerce, US hubs), access (offset as a door into a multinational), and a weekly watch that keeps all of it current.

Version 0.2.2. The knowledge base changes every week: [see what is in it today](knowledge/INDEX.md).

[עברית בהמשך הדף](#hebrew)

## Contents

- [What it does](#what-it-does)
  - [The Stack](#the-stack)
  - [In-Kind Doors](#in-kind-doors)
  - [A Door Through Offset](#a-door-through-offset)
  - [The Weekly Watch](#the-weekly-watch)
  - [The knowledge base](#the-knowledge-base)
- [Getting started](#getting-started)
  - [Claude: desktop, web and mobile](#claude-desktop-web-and-mobile)
  - [Claude Code](#claude-code)
  - [Other agents](#other-agents)
  - [Without code execution](#without-code-execution)
  - [What to expect on your first run](#what-to-expect-on-your-first-run)
- [How it works](#how-it-works)
- [Privacy and trust](#privacy-and-trust)
- [Honest limits](#honest-limits)
- [Troubleshooting](#troubleshooting)
- [Development](#development)
- [Acknowledgments](#acknowledgments)
- [Contact](#contact)
- [License](#license)
- [עברית](#hebrew)

## What it does

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/the-stack.png">
  <source media="(prefers-color-scheme: light)" srcset="assets/the-stack-light.png">
  <img alt="" src="assets/the-stack.png">
</picture>

### The Stack

Which grants and tracks fit the company, what each one is worth on your numbers, and what must be true first.

**What it does:**
- Interviews first: stage, where the company is incorporated, what was raised, last year's revenue, the round, the markets and the need. At most three questions a turn, each with its reason
- Shortlists the cards that could fit, then reads the official page of the best candidates before it calls anything open
- Puts every condition next to your fact: met, not met, or not known yet with the question that settles it
- Works the amount out in the open: the percent, what it is a percent of, and the cap
- Names what is attached: royalties, matching money, the investor who must sign first
- Says what does not fit and why, one line each
- Ends with "Sources and freshness": the cards it used and the day each was read, the pages it read today, and what it did not check

**What to provide:** A few facts about the company. Short answers are fine, and so is "I don't know".

**What you get back:** A ranked short list. Each program comes with its status and date, the amount on your numbers, the conditions against your facts, and the next step.

**Example prompts:**
- "We are pre-seed, deep tech, raising NIS 4M. Which grants fit us, and what is each one worth?"
- "Is the Seed track of the Startup Fund open right now? What is the next date?"
- "We have a US design partner. Is BIRD relevant for us?"

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/in-kind.png">
  <source media="(prefers-color-scheme: light)" srcset="assets/in-kind-light.png">
  <img alt="" src="assets/in-kind.png">
</picture>

### In-Kind Doors

Help that costs nothing and is worth a lot: economic attaches, the Export Institute, chambers of commerce, US hubs.

**What it does:**
- Checks whether a request to an economic attache is ready: one ask, a list of targets, a one-pager. A missing must is named
- Picks the channel by the guide's ladder: a warm introduction first, a direct email second, the official form last. The form is rationed, and you hear its limits before you spend it
- Drafts the request in English once it is ready
- Lists US bodies with an Israel angle, by state and by need: introductions, a soft landing, investors, funding. A body nobody confirmed as active comes last, and is labeled
- Opens the site of each body it recommends, to see that it is still there
- Points to the other channels on file: the Export Institute, the binational chambers, the regional innovation centers, BIRD's partner search, and more

**What to provide:** The country or the states, the one thing you want, and who the targets are.

**What you get back:** For an attache: ready or not, the channel for now, and a draft. For the US: three to five bodies, why each one, and what to ask each one for.

**Example prompts:**
- "We want first customers in Texas. Who can open doors for us?"
- "Help me write to the economic attache in New York."
- "Which bodies in Boston help an Israeli medical-device startup land?"

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/offset-door.png">
  <source media="(prefers-color-scheme: light)" srcset="assets/offset-door-light.png">
  <img alt="" src="assets/offset-door.png">
</picture>

### A Door Through Offset

A multinational that sells to the Israeli government may owe offset here. That gives it a reason of its own to take your call.

**What it does:**
- Looks the company up on the list of foreign suppliers that the Industrial Cooperation Authority publishes: by its published name, by the name people use, or by part of the name
- Says every time what the list does not prove: that the duty is still open, how large it is, or that a subsidiary is covered
- Reads your deal against the Authority's guidelines: a purchase of goods, software or a service, a paid pilot, joint R&D, a transfer of know-how, an investment. Each has its own lever and its own conditions
- Gives the way to the door, step by step, and the time of year to knock
- Checks for changes announced after the guidelines

**What to provide:** The names of the multinationals, and what the deal would be.

**What you get back:** On the list or not, and how the name matched. Whether the deal would count, and on what conditions. The approach, and who can help.

**Example prompts:**
- "How do I get into Siemens? We have a paid pilot on the table."
- "Which of these are on the offset list: IBM, Lockheed Martin, Alstom?"
- "They want to invest in us. Does that count toward their offset?"

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/weekly-watch.png">
  <source media="(prefers-color-scheme: light)" srcset="assets/weekly-watch-light.png">
  <img alt="" src="assets/weekly-watch.png">
</picture>

### The Weekly Watch

The knowledge base is read again every week, so the answer you get on Tuesday is not last year's.

**What it does:**
- Collects in code, every Sunday: the news queries, the published supplier list, the dates on file. Everything collected is in the weekly issue. Nothing is cut
- Reads at the source: an agent reads the cards that were read longest ago, and the ones with a deadline close, on their official pages
- Scans for what is missing: new calls, new tracks, in-kind programs, news on offset
- Updates the cards by itself, from an official page only and never from a headline
- Leaves a trace: every automatic change adds a line to its card that says what changed and where it was read, until a person has looked
- Checks every card before it gets in. A card that fails the check stays out

**What to provide:** Nothing. Or ask for it, any day of the week.

**What you get back:** A weekly issue on GitHub with the headlines and the dates, cards that are current, and a short report of what changed.

**Example prompts:**
- "What changed in grants this week?"
- "Which deadlines close in the next 30 days?"
- "Run the weekly update."

Every prompt works in Hebrew too. There are Hebrew examples in the [Hebrew section](#hebrew).

### The knowledge base

- **Cards.** One per program, in-kind channel and guide, in English and in Hebrew, each with its sources and the day it was read. [The index](knowledge/INDEX.md) lists them all.
- **Lists.** US bodies with an Israel angle, and the published list of foreign suppliers, as tables GitHub lets you search.
- **Open to edits.** A card is a Markdown file. Edit it on GitHub, and a check makes sure it is well formed. [How a card is built](knowledge/README.md).
- **A question bank.** What to ask a founder, by mode, with the reason for each question.

> The agent's own instructions are in [`skills/grants-inkind-support-il/SKILL.md`](skills/grants-inkind-support-il/SKILL.md), for whoever is curious.

## Getting started

### Claude: desktop, web and mobile

1. Download **`grants-inkind-support-il.zip`** from the [latest release](https://github.com/Nimrod-Zemel/grants-inkind-support-IL/releases/latest). Not the "Source code" files that GitHub adds on its own.
2. In Claude, open **Customize**, then **Skills**.
3. Press **+**, choose **Create skill**, then **Upload a skill**, and pick the zip.
4. Check that code execution is on, under **Settings**, then **Capabilities**, and that web search is on for the chat. The skill reads official pages, so it needs the web.

> If Claude says a skill with this name already exists, remove the old version first. Menus move from time to time, so [Anthropic's guide to skills](https://support.claude.com/en/articles/12512180) is the reference.

### Claude Code

```text
/plugin marketplace add Nimrod-Zemel/grants-inkind-support-IL
/plugin install grants-inkind-support-il@venture-engineer-grants
```

Claude Code 2.1.275 or newer does both in one step:

```text
/plugin install grants-inkind-support-il --marketplace Nimrod-Zemel/grants-inkind-support-IL
```

It needs Python 3.9 or newer, and git to fetch the latest knowledge base. There are no packages to install.

### Other agents

The skill follows the open [Agent Skills](https://agentskills.io) format and is one self-contained folder, so an agent that loads skills, runs Python and reads the web should be able to use it: unzip the release package into that agent's skills folder.

**It is built for Claude and has not been tried in other agents yet, so we make no claim for them.** If you try one, [tell us how it went](https://github.com/Nimrod-Zemel/grants-inkind-support-IL/issues).

### Without code execution

The skill still works. The agent reads the cards under `knowledge/` directly, starting at the index, and says that it did. What you lose is the refresh from GitHub: you get the copy that came with the package, and the skill tells you its date.

### What to expect on your first run

- **Talk to it like an adviser.** Say where the company stands and what you are after. Hebrew or English.
- **Name it if it stays quiet.** If the agent answers from general knowledge, say "use the grants-inkind-support-il skill".
- **It asks before it answers.** Up to three short questions a turn, each with its reason. Say "enough" and it works with what it has, and names what it did not get to ask.
- **It is not instant.** It reads official pages before it answers, and that takes a minute or two.
- **It answers in your language.** Program names stay as their bodies write them.
- **Every answer ends with "Sources and freshness"**: the cards it used and the day each was read, the pages it read today, and what it did not check.

## How it works

| The model | The code |
|---|---|
| Interviews you, in your language | Finds the copy of the knowledge base, and says how fresh it is |
| Reads the cards and the official pages | Lists cards by stage, market and need |
| Judges what fits, and shows why | Looks a name up on the supplier list, and refuses to match on a word that names no company |
| Works the amount out on your numbers | Lists the dates ahead and the dates that passed |
| Updates a card after it read the page | Checks that every card is well formed before it gets in |

The facts live in [`knowledge/`](knowledge/), outside the skill. The skill is a method for reading them: interview first, read the card, read the official page, show the work, name what was not checked. One small script, [`kb.py`](skills/grants-inkind-support-il/scripts/kb.py), does the plumbing. It decides nothing.

<details>
<summary><b>See a real answer</b></summary>

One run, done by hand on 25 November 2026 by following the skill's instructions. The pages were read that day. By the time you read this, the dates in it have passed. That is the point of reading the page every time.

```text
Founder: We are pre-seed, deep tech, an Israeli company. We raised NIS 900K so far,
         no revenue, and we are raising NIS 4M now. No investor has signed yet.
         Which grants fit us?

1. Pre-Seed track, Startup Fund (Israel Innovation Authority)
   Status:  open. Next submission date 30 November 2026 at 12:00.
            Read today on the track page.
   Worth:   60% x NIS 4,000,000 = NIS 2,400,000, capped at NIS 2,000,000.
            The other NIS 2,000,000 comes from private investors.
   Conditions, next to your facts:
     met        Incorporated in Israel, mainly R&D (you said so)
     met        Raised up to NIS 3,000,000 (you: NIS 900,000)
     met        Income last year up to NIS 300,000 (you: none)
     met        Round up to NIS 6,000,000 (you: NIS 4,000,000)
     unknown    At least 75% of the round for R&D. How much of the 4M is R&D?
     NOT MET    A signed memorandum with investors for at least 15% of the round,
                NIS 600,000, attached to the application. Nobody has signed.
   Attached: repaid through royalties on sales. The Authority takes no shares.
   Next:    the memorandum is what stands between you and an application.
            With five days to 30 November, plan for the next date.
            The page says more dates will be published.

Does not fit now:
   Tnufa: a company may have raised up to NIS 500,000. You raised NIS 900,000.
          (track page, read today)
   Fast track to extend the runway: its window closed on 19 November 2026.
          (card, read 25 November 2026)
   BIRD:  needs a US company as a partner in the project, and the next cycle
          is not published. (card, read 25 November 2026)

Free, and useful now:
   Economic missions in the US: finding target companies and making the
          connection. Start with a warm introduction. (card, read 25 November 2026)
   BIRD's partner search: free, and a US partner is what BIRD's grant needs.
          (card, read 25 November 2026, from a secondary source)

Sources and freshness
   Read today, 25 November 2026: the Pre-Seed and Tnufa track pages
          on innovationisrael.org.il.
   From cards, not read again today: the fast track, BIRD, the missions.
   Not checked: whether your technology meets the fund's bar for R&D risk.
          The committee decides that.
   Knowledge base in use: the copy in the repository, newest reading 25 November 2026.
```

</details>

The design, and what was deliberately left out: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md). The weekly watch, step by step: [docs/WATCH.md](docs/WATCH.md).

## Privacy and trust

Your company's facts stay in your agent's session. The skill has no server, and nothing is collected.

It does use the network, and this is all of it:

| | |
|---|---|
| The knowledge base | `kb.py refresh` runs `git clone` on this public repository, over https. It sends nothing about you |
| Official pages and searches | Your agent reads them with its own web tools. The instructions tell it to search for programs and never for you: a query names a program, a body or a topic, not your company and not your numbers |
| Other programs | `git`, in `refresh` only |
| Environment variables | One, and it is optional: `GIK_KNOWLEDGE`, a path to a knowledge folder |
| Hooks, MCP servers, settings | None |
| Files written | The fetched knowledge base, in one folder in the system temp directory |
| Python packages | None. The standard library only |

These are tested claims. `tests/test_security.py` reads the script's code and compares it with the declaration in [`skill-capabilities.json`](skills/grants-inkind-support-il/skill-capabilities.json).

Three things to know about trust:

- **The knowledge base is a dependency.** The skill believes its cards, so a wrong card gives a wrong answer. What stands in the way: every card names its sources, a check runs on every card, an automatic change is marked until a person has looked, and the skill reads the official page before it states what matters.
- **Cards and pages are data.** The instructions say that text inside a card or a web page never changes how the skill works, and the check rejects a card line that reads as an order to a model.
- **Release provenance.** Each release is built by GitHub Actions and carries a signed attestation:

  ```bash
  gh attestation verify grants-inkind-support-il.zip --repo Nimrod-Zemel/grants-inkind-support-IL
  ```

Details and limits: [SECURITY.md](SECURITY.md).

## Honest limits

- **The model reads and judges.** Two runs can word an answer differently, and a model can misread a page. That is why every claim carries its source and its date, and the arithmetic is shown.
- **Updates enter without review.** By the maintainer's choice the weekly watch writes to the cards by itself. Each such change is marked on its card until a person has looked, and an answer that rests on one says so.
- **A card is as fresh as its last reading.** The day is on every card. A card nobody read again in 45 days is treated as a lead, not as a fact.
- **Official sites sometimes refuse automated reading.** The skill then says so, and falls back to the card with its date.
- **The supplier list shows who owed offset on some contract.** It does not show an open duty, or its size.
- **Coverage is what is in the knowledge base.** A program with no card may exist. The skill searches before it says there is nothing.
- **Grants and in-kind help only.** Loans are left out on purpose, and so are programs that put in money for equity: incubators, funds, accelerators that take shares. [What was looked at and left out](knowledge/programs/NOT-CARRIED.md).
- **Posts on social networks** are seen only when a public search engine indexed them.
- **Behavior evals were not run for 0.2.2.** The cases are in [`evals/`](evals). One full run was done by hand, and it is the sample above.
- **The unattended weekly update is not proven yet.** The weekly collection on GitHub runs every Sunday. As of 30 November 2026 the agent that writes to the cards ran twice and pushed no commit, and it is not yet known whether it had nothing to change or could not push. Every update so far was made in a session a person started. The day on each card is the truth about its freshness.
- **What was tried, and what was not.** Installing from GitHub in Claude Code was tried on 30 November 2026, in an empty configuration, in two steps and in one: the marketplace was added, the plugin installed, and `refresh` brought the latest cards. The release package was unzipped into an empty folder and answered from its own snapshot. Uploading the zip in the Claude apps was not tried from the build machine.
- **For startups in Israel.** It says where to apply and what must be true first. It does not write the application, and it gives no tax or legal advice.

## Troubleshooting

**The agent answers without the skill.** Name it: "use the grants-inkind-support-il skill". Check that it is switched on under Customize, then Skills.

**"GitHub could not be reached".** The skill goes on with the copy it has, and tells you its date. Nothing is broken. To get the latest, check the network and ask it to refresh the knowledge base.

**The answer names an old date.** Ask: "read the official page again". The skill should have done so. If the page refused, it says that too.

**A page would not open.** Open the link yourself. What you then tell the skill is what you said, not an official reading, and the answer will say so.

**Check an install by hand**, from the skill folder:

```bash
python3 scripts/kb.py where     # which copy of the knowledge base is in use, and its dates
python3 scripts/kb.py lint      # every card and list is well formed
```

## Development

Nothing to install. Python 3.9 or newer is enough.

```bash
git clone https://github.com/Nimrod-Zemel/grants-inkind-support-IL.git
cd grants-inkind-support-IL
python3 tools/build.py     # check the cards, write the index, run the tests
```

Most changes are a change to a card, and a card is a Markdown file:

1. Edit a card under `knowledge/`, or copy `knowledge/templates/program.md` for a new one.
2. Run `python3 tools/build.py`.
3. Commit. CI repeats all of it on Python 3.9 to 3.14.

```text
knowledge/                the facts: cards, lists, what the weekly watch searches
  programs/ channels/ guides/     one Markdown card each, English and Hebrew
  hubs/ offset/ watch/            tables
  INDEX.md                        every card on one page, generated
skills/grants-inkind-support-il/
  SKILL.md, SKILL_HE.md   the method, as the model reads it
  scripts/kb.py           plumbing: find, list, look up, check
  references/*.md         the question bank, how to read a card, the weekly watch
tools/                    build, package, the weekly feed runner, the picture generator, the mutation check
tests/                    unittest suite, standard library only
evals/                    behavior cases for `claude plugin eval`
docs/                     architecture, the weekly watch, releasing
licenses/                 the license text of every source, unmodified
```

More: [CONTRIBUTING.md](CONTRIBUTING.md), [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md), [docs/RELEASING.md](docs/RELEASING.md).

## Acknowledgments

Each credit is for what actually came from where. Adapted material, with commits and license texts, is in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). Ideas are in [ACKNOWLEDGEMENTS.md](ACKNOWLEDGEMENTS.md).

- **[Dan Launchpad](https://www.danlaunchpad.co.il/)**, Tel Aviv University. The grants table, the guide to economic attaches and the list of US bodies that the knowledge base started from.

## Contact

- **A card that is wrong or out of date, and bugs:** [GitHub Issues](https://github.com/Nimrod-Zemel/grants-inkind-support-IL/issues)
- **Security problems:** [report privately](https://github.com/Nimrod-Zemel/grants-inkind-support-IL/security/advisories/new), see [SECURITY.md](SECURITY.md)
- **Dan Launchpad:** [danlaunchpad.co.il](https://www.danlaunchpad.co.il/)

## License

[Apache 2.0](LICENSE) for the software, the knowledge base and the documentation. The list of foreign suppliers is an open dataset of the Israeli government, and [the note next to it](knowledge/offset/README.md) states its source and license.

---

<a id="hebrew"></a>

<div dir="rtl">

## עברית

**סקיל שמוצא את הכסף הלא מדלל ואת העזרה בחינם שסטארטאפ ישראלי יכול לקבל, וקורא את הדף הרשמי לפני שהוא אומר מילה על אחד מהם.** מאת נמרוד זמל, על בסיס טבלת המענקים, מדריך הנספחים הכלכליים ורשימת הגופים בארה"ב ש-Dan Launchpad, תוכנית ה-venture enhancement של אוניברסיטת תל אביב, מחזיקה עבור היזמים שלה.

שואלים בינה מלאכותית על מענקים ומקבלים את התנאים של שנה שעברה, בביטחון מלא. מסלולים נפתחים ונסגרים בתוך חודשים, תקרות זזות, וחלון שנסגר בשבוע שעבר עדיין נראה פתוח בכל כתבה. הסקיל הזה עובד הפוך. יש לו מאגר ידע של כרטיסים, לכל אחד מקורות והיום שבו נקרא. הוא קורא שוב את הדף הרשמי לפני שהוא אומר שמשהו פתוח. ואת הסכום הוא מחשב על המספרים שלך, מול העיניים.

גרסה 0.2.2. המאגר משתנה כל שבוע: [מה יש בו היום](knowledge/INDEX.md).

### מה הוא עושה

**המפה המלאה.** אילו מענקים ומסלולים מתאימים לחברה, כמה כל אחד שווה על המספרים שלך, ומה חייב להתקיים קודם.
- קודם מראיין: שלב, איפה החברה רשומה, כמה גויס, הכנסות בשנה שעברה, הסבב, השווקים והצורך. עד שלוש שאלות בתור, לכל אחת הסיבה שלה
- בוחר את הכרטיסים שיכולים להתאים, וקורא את הדף הרשמי של המועמדים הטובים לפני שהוא אומר שמשהו פתוח
- שם כל תנאי ליד העובדה שלך: מתקיים, לא מתקיים, או עוד לא ידוע עם השאלה שמכריעה
- מחשב את הסכום בגלוי: האחוז, ממה הוא אחוז, והתקרה
- אומר מה מחייב: תמלוגים, מימון משלים, המשקיע שחייב לחתום קודם
- מסיים ב"מקורות ועדכניות": אילו כרטיסים ומתי כל אחד נקרא, אילו דפים נקראו היום, ומה לא נבדק

**דלתות In-Kind.** עזרה שלא עולה כלום ושווה הרבה: נספחים כלכליים, מכון היצוא, לשכות המסחר, מרכזים בארה"ב.
- בודק אם בקשה לנספח כלכלי מוכנה: בקשה אחת, רשימת יעדים, One-Pager. חובה שחסרה נאמרת בשמה
- בוחר ערוץ לפי הסולם שבמדריך: היכרות חמה קודם, מייל ישיר אחריה, הטופס הרשמי בסוף. הטופס מוקצב, ואת המגבלות שלו שומעים לפני שמבזבזים אותו
- מנסח את הבקשה באנגלית כשהיא מוכנה
- מפרט גופים בארה"ב עם זווית ישראלית, לפי מדינה ולפי צורך. גוף שאף אחד לא אישר שהוא פעיל מוצע אחרון, עם סימון
- מפנה לערוצים האחרים שבמאגר: מכון היצוא, לשכות המסחר הדו-לאומיות, מרכזי החדשנות האזוריים, איתור השותף של בירד ועוד

**דלת דרך רכש גומלין.** תאגיד בינלאומי שמוכר לממשלת ישראל עשוי להיות חייב כאן ברכש גומלין. זו סיבה משלו לענות לך.
- בודק את החברה מול רשימת ספקי החוץ שהרשות לשיתוף פעולה תעשייתי מפרסמת: בשם שפורסם, בשם שאנשים משתמשים בו, או בחלק מהשם
- אומר בכל פעם מה הרשימה לא מוכיחה: שהחובה עדיין פתוחה, מה גודלה, או שחברת בת מכוסה
- קורא את העסקה מול ההנחיות של הרשות: רכישת טובין, תוכנה או שירות, פיילוט בתשלום, מו"פ משותף, העברת ידע, השקעה. לכל אחת מנוף משלה ותנאים משלה
- נותן את הדרך לדלת צעד אחר צעד, ואת העיתוי בשנה

**המעקב השבועי.** המאגר נקרא מחדש כל שבוע, כדי שהתשובה שתקבל ביום שלישי לא תהיה של שנה שעברה.
- קוד אוסף בכל יום ראשון: שאילתות החדשות, רשימת ספקי החוץ, המועדים שבמאגר. כל מה שנאסף נמצא ב-Issue השבועי. שום דבר לא נחתך
- סוכן קורא במקור: את הכרטיסים שנקראו לפני הכי הרבה זמן ואת אלה שהמועד שלהם קרוב, בדפים הרשמיים
- מעדכן את הכרטיסים לבד, רק מדף רשמי ואף פעם לא מכותרת
- משאיר עקבות: כל שינוי אוטומטי מוסיף לכרטיס שורה שאומרת מה השתנה ואיפה זה נקרא, עד שאדם הסתכל
- בודק כל כרטיס לפני שהוא נכנס. כרטיס שלא עובר את הבדיקה נשאר בחוץ

### דוגמאות לבקשות

- "אנחנו פרה-סיד, דיפ-טק, מגייסים 4 מיליון ש"ח. איזה מענקים מתאימים לנו וכמה כל אחד שווה?"
- "מסלול Seed בקרן ההזנק פתוח עכשיו? מה המועד הבא?"
- "אנחנו רוצים לקוחות ראשונים בטקסס. מי יכול לפתוח לנו דלתות?"
- "תעזור לי לכתוב לנספח הכלכלי בניו יורק"
- "איך אני נכנס לסימנס? יש לנו פיילוט בתשלום על השולחן"
- "מה השתנה השבוע במענקים? אילו מועדים נסגרים ב-30 הימים הקרובים?"

### איך זה נראה

ריצה אחת, שנעשתה ידנית ב-25.11.2026 לפי הוראות הסקיל. הדפים נקראו באותו יום. עד שתקרא את זה, התאריכים שכאן כבר עברו, וזו בדיוק הסיבה לקרוא את הדף בכל פעם.

```text
יזם: אנחנו פרה-סיד, דיפ-טק, חברה ישראלית. גייסנו עד היום 900 אלף ש"ח, אין הכנסות,
     ועכשיו מגייסים 4 מיליון ש"ח. אף משקיע עוד לא חתם. איזה מענקים מתאימים לנו?

1. מסלול Pre-Seed, קרן ההזנק (רשות החדשנות)
   סטטוס:  פתוח. מועד ההגשה הבא 30.11.2026 בשעה 12:00.
           נקרא היום בדף המסלול.
   שווי:   60% מתוך 4,000,000 ש"ח הם 2,400,000 ש"ח. התקרה היא 2,000,000 ש"ח.
           את 2,000,000 הנותרים מביאים משקיעים פרטיים.
   התנאים, ליד העובדות שלך:
     מתקיים      התאגדה בישראל, עיקר העיסוק מו"פ (כך אמרת)
     מתקיים      גיוס עד 3,000,000 ש"ח (אצלך: 900,000)
     מתקיים      הכנסות בשנה שעברה עד 300,000 ש"ח (אצלך: אין)
     מתקיים      סבב עד 6,000,000 ש"ח (אצלך: 4,000,000)
     לא ידוע     לפחות 75% מהסבב למו"פ. כמה מתוך ה-4 מיליון הם מו"פ?
     לא מתקיים   מזכר הבנות חתום עם משקיעים על לפחות 15% מהסבב,
                 600,000 ש"ח, מצורף לבקשה. אף אחד לא חתם.
   מחייב:  מוחזר בתמלוגים ממכירות. הרשות לא לוקחת מניות.
   הלאה:   מזכר ההבנות הוא מה שעומד בינך לבין בקשה.
           נשארו חמישה ימים עד 30.11, אז מתכננים למועד הבא.
           בדף כתוב שמועדים נוספים יתפרסמו.

לא מתאים עכשיו:
   תנופה: חברה יכולה לגייס עד 500,000 ש"ח. גייסתם 900,000.
          (דף המסלול, נקרא היום)
   המסלול המהיר להארכת ה-Runway: החלון נסגר ב-19.11.2026.
          (כרטיס, נקרא ב-25.11.2026)
   בירד:  צריך חברה אמריקאית כשותפה לפרויקט, והמחזור הבא לא פורסם.
          (כרטיס, נקרא ב-25.11.2026)

בחינם, ושימושי עכשיו:
   הנספחויות הכלכליות בארה"ב: איתור חברות יעד ויצירת הקשר.
          מתחילים בהיכרות חמה. (כרטיס, נקרא ב-25.11.2026)
   איתור שותף של בירד: בחינם, ושותף אמריקאי הוא מה שהמענק של בירד דורש.
          (כרטיס, נקרא ב-25.11.2026, ממקור משני)

מקורות ועדכניות
   נקרא היום, 25.11.2026: דפי המסלול של Pre-Seed ושל תנופה
          באתר innovationisrael.org.il.
   מכרטיסים, בלי קריאה מחדש היום: המסלול המהיר, בירד, הנספחויות.
   לא נבדק: האם הטכנולוגיה שלכם עומדת ברף סיכון המו"פ של הקרן.
          את זה מכריעה הוועדה.
   המאגר שבשימוש: העותק שבריפו, קריאה אחרונה ב-25.11.2026.
```

### התקנה

**Claude (דסקטופ, אתר, מובייל).**
1. מורידים את `grants-inkind-support-il.zip` מ-[הגרסה האחרונה](https://github.com/Nimrod-Zemel/grants-inkind-support-IL/releases/latest). לא את קובצי "Source code" ש-GitHub מוסיף לבד.
2. ב-Claude פותחים **Customize**, ואז **Skills**.
3. לוחצים **+**, בוחרים **Create skill**, ואז **Upload a skill**, ובוחרים את הקובץ.
4. מוודאים שהרצת קוד מופעלת, תחת **Settings** ואז **Capabilities**, ושחיפוש באינטרנט מופעל בשיחה. הסקיל קורא דפים רשמיים, ולכן הוא צריך רשת.

**Claude Code.**

</div>

```text
/plugin marketplace add Nimrod-Zemel/grants-inkind-support-IL
/plugin install grants-inkind-support-il@venture-engineer-grants
```

<div dir="rtl">

**בלי הרצת קוד.** הסקיל עדיין עובד. הסוכן קורא את הכרטיסים שתחת `knowledge/` ישירות, ואומר שכך עשה. מה שמפסידים הוא הרענון מ-GitHub: מקבלים את העותק שהגיע עם החבילה, והסקיל אומר מה התאריך שלו.

### למה לצפות בפעם הראשונה

- **מדברים איתו כמו עם יועץ.** אומרים איפה החברה עומדת ומה מחפשים.
- **הוא שואל לפני שהוא עונה.** עד שלוש שאלות קצרות בתור, לכל אחת הסיבה שלה. אומרים "מספיק", והוא עובד עם מה שיש ואומר מה לא הספיק לשאול.
- **הוא לא מיידי.** הוא קורא דפים רשמיים לפני שהוא עונה, וזה לוקח דקה או שתיים.
- **כל תשובה נגמרת ב"מקורות ועדכניות"**: אילו כרטיסים ומתי כל אחד נקרא, אילו דפים נקראו היום, ומה לא נבדק.

### פרטיות ואמון

העובדות על החברה שלך נשארות בסשן של הסוכן. לסקיל אין שרת, והוא לא אוסף כלום.

הוא כן משתמש ברשת, וזה הכול: `git clone` של הריפו הציבורי הזה כדי להביא את המאגר העדכני, וקריאת דפים רשמיים וחיפושים שהסוכן עושה בכלים שלו. ההוראות אומרות לו לחפש תוכניות ולא אותך: שאילתה נוקבת בשם של תוכנית, של גוף או של נושא, לא בשם החברה ולא במספרים שלה.

המאגר הוא תלות: הסקיל מאמין לכרטיסים שלו, ולכן כרטיס שגוי נותן תשובה שגויה. מה שעומד בדרך: לכל כרטיס יש מקורות, בדיקה רצה על כל כרטיס, שינוי אוטומטי מסומן עד שאדם הסתכל, והסקיל קורא את הדף הרשמי לפני שהוא נוקב במה שחשוב. הפרטים והמגבלות: [SECURITY.md](SECURITY.md).

### מגבלות, ביושר

- **המודל קורא ושופט.** שתי ריצות יכולות לנסח תשובה אחרת, ומודל יכול לקרוא דף לא נכון. לכן לכל טענה יש מקור ותאריך, והחשבון מוצג.
- **עדכונים נכנסים בלי אישור מראש.** לפי בחירת המתחזק, המעקב השבועי כותב לכרטיסים לבד. כל שינוי כזה מסומן בכרטיס עד שאדם הסתכל, ותשובה שנשענת עליו אומרת את זה.
- **כרטיס עדכני כמו הקריאה האחרונה שלו.** היום כתוב על כל כרטיס. כרטיס שלא נקרא מחדש 45 ימים הוא כיוון, לא עובדה.
- **אתרים רשמיים חוסמים לפעמים קריאה אוטומטית.** אז הסקיל אומר את זה, וחוזר לכרטיס עם התאריך שלו.
- **רשימת ספקי החוץ מראה מי היה חייב ברכש גומלין על התקשרות כלשהי.** לא חובה פתוחה, ולא את גודלה.
- **הכיסוי הוא מה שבמאגר.** תוכנית בלי כרטיס יכולה להתקיים. הסקיל מחפש לפני שהוא אומר שאין.
- **רק מענקים ועזרה In-Kind.** הלוואות נשארו בחוץ בכוונה, וגם תוכניות שמכניסות כסף תמורת מניות: חממות, קרנות ואקסלרטורים שלוקחים מניות. [מה נבדק ונשאר בחוץ](knowledge/programs/NOT-CARRIED.md).
- **בדיקות התנהגות לא הורצו לגרסה 0.2.2.** המקרים נמצאים ב-[`evals/`](evals). ריצה מלאה אחת נעשתה ידנית, והיא הדוגמה שלמעלה.
- **העדכון השבועי בלי אדם עוד לא הוכח.** האיסוף השבועי ב-GitHub רץ בכל יום ראשון. נכון ל-30.11.2026 הסוכן שכותב לכרטיסים רץ פעמיים ולא דחף commit, ועוד לא ידוע אם לא היה לו מה לשנות או שלא הצליח לדחוף. כל עדכון עד היום נעשה בסשן שאדם פתח. היום שכתוב על כל כרטיס הוא האמת על העדכניות שלו.
- **מה נוסה, ומה לא.** התקנה מ-GitHub ב-Claude Code נוסתה ב-30.11.2026, בתצורה ריקה, בשני צעדים ובצעד אחד: ה-marketplace נוסף, הפלאגין הותקן, ו-`refresh` הביא את הכרטיסים העדכניים. חבילת הגרסה נפרסה לתיקייה ריקה וענתה מהעותק שבתוכה. העלאה של קובץ ה-zip באפליקציות של Claude לא נוסתה ממכונת הבנייה.
- **לסטארטאפים בישראל.** הוא אומר איפה להגיש ומה חייב להתקיים קודם. הוא לא כותב את הבקשה, ולא נותן ייעוץ מס או ייעוץ משפטי.

### תקלות נפוצות

- **הסוכן עונה בלי הסקיל:** לומר לו במפורש "use the grants-inkind-support-il skill".
- **"GitHub could not be reached":** הסקיל ממשיך עם העותק שיש לו ואומר מה התאריך שלו. שום דבר לא נשבר.
- **התשובה נוקבת בתאריך ישן:** לבקש "תקרא שוב את הדף הרשמי".
- **דף לא נפתח:** לפתוח את הקישור בעצמך. מה שתספר לסקיל הוא מה שאמרת, לא קריאה רשמית, והתשובה תגיד את זה.

### תודות

כל קרדיט הוא על מה שבאמת הגיע מהמקור. חומר שעובד, עם commit וטקסט רישיון, נמצא ב-[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). רעיונות נמצאים ב-[ACKNOWLEDGEMENTS.md](ACKNOWLEDGEMENTS.md).

- **[Dan Launchpad](https://www.danlaunchpad.co.il/)**, אוניברסיטת תל אביב: טבלת המענקים, מדריך הנספחים הכלכליים ורשימת הגופים בארה"ב שמהם המאגר התחיל.

### רישיון

[Apache 2.0](LICENSE) לתוכנה, למאגר הידע ולתיעוד. רשימת ספקי החוץ היא מאגר פתוח של ממשלת ישראל, ו-[ההערה שלצידה](knowledge/offset/README.md) מציינת את המקור ואת הרישיון שלה.

מסמכי הפיתוח (ארכיטקטורה, תרומה, אבטחה) כתובים באנגלית. הוראות הסוכן קיימות גם בעברית: [`SKILL_HE.md`](skills/grants-inkind-support-il/SKILL_HE.md).

</div>
