# Releasing

For the maintainer: from a folder on disk to a release a founder can install. No Git background is assumed.

[עברית בהמשך הדף](#hebrew)

## Before the repository goes public

Six decisions that are not technical. Make them before anything is public.

1. **Private first, then public.** Switch the repository to Public once `ci` is green and the points below are settled.
2. **The content.** The knowledge base carries working material of Dan Launchpad: the grants table, the guide to economic attaches, the list of US bodies, and the lines that say the team knows people at a body. Make the repository public only with the program's agreement. To ship without the team lines, delete the section "Dan Launchpad" from the cards that have one, in both languages, and run the build.
3. **The name on the offset guide.** `knowledge/guides/offset.md` has a section "Who can help" that names the author. Keep it, or delete the section in both languages and run the build.
4. **The copyright line.** `LICENSE`, `NOTICE` and `NOTICE.txt` say "Copyright 2026 Nimrod Zemel". Who holds the rights depends on the terms of the work, and it is worth checking with whoever is qualified before the first public commit.
5. **Automatic commits.** The weekly watch writes to `knowledge/` by itself, in the maintainer's name. Every change is marked on its card until a person has looked. If you would rather approve first, change step 4 of the task in [WATCH.md](WATCH.md) to "open a pull request" in place of "push to main".
6. **The history.** The first commit of this repository, version 0.1.0, holds one address of a personal profile, used there as the source of one program. The knowledge base no longer holds it, and the lint now rejects such an address. History still does. To remove it, publish from a fresh history: one new first commit, pushed with force. That replaces what is on GitHub, so do it once, on purpose, before the repository is public.

## Repository settings, once

Under **Settings**:

- **Private vulnerability reporting**: switch it on (Security section). `SECURITY.md` sends people there.
- **Watch**, on the repository's front page: **All Activity**, so the weekly issue reaches your inbox.
- **Two-factor authentication** on your GitHub account.
- **Social preview**: upload `assets/social-preview.png` (General section).

Once a month Dependabot may open a pull request that refreshes the pinned GitHub Actions. If `ci` is green on it, merge it.

## A change to a card

No release is needed. The knowledge base is read from the repository, so a card that is on `main` reaches every user at their next refresh.

1. Edit the card under `knowledge/`, in both languages. On GitHub's site: the pencil on the file.
2. `python3 tools/build.py`. On GitHub's site there is nothing to run: `ci` runs the same check on the commit.
3. Commit: `fix(knowledge): the Seed cap after the July update`, with the page you read in the message.

## Cutting a release

A release is for a change to the skill itself: the instructions, the script, the references. It also refreshes the snapshot of the knowledge base inside the package.

1. Set the new version in four places: `VERSION` in `scripts/kb.py`, `metadata.json`, `skill-capabilities.json` and `.claude-plugin/plugin.json`. Add a section to `CHANGELOG.md`, and update the version line in `README.md`. The tests fail if one of them is forgotten.
2. Run `python3 tools/build.py`. If it ends without an error, the cards, the index and the tests agree.
3. Commit, push, and wait for `ci` to turn green.
4. Tag the commit:

```bash
git tag v0.2.1
git push origin v0.2.1
```

The `release` workflow runs every check again, builds the package, signs its provenance and attaches three files to the release:

| File | What it is |
|---|---|
| `grants-inkind-support-il.zip` | The file to install in Claude: the skill and a snapshot of the knowledge base |
| `grants-inkind-support-il.skill` | The same bytes under another extension |
| `SHA256SUMS` | Checksums of the two packages |

The "Source code" archives that GitHub adds on its own are not the package.

Signed provenance is a feature of the hosting plan. At the time of writing GitHub offers it for public repositories on every plan, and for private ones on its enterprise plan only. On a private repository the signing step may fail: build the package locally with `python3 tools/build.py --package`, and release from the workflow once the repository is public.

## The pictures

`python3 tools/make_assets.py` draws the README images and the plugin icon. It needs `rsvg-convert` and the Inter typeface on the machine. Run it only when a picture changes. The pictures show the method and name no program, so a card can change without a picture going stale.

## When you borrow from another project

Credit is part of the build, and a test fails without it. The four cases are in [CONTRIBUTING.md](../CONTRIBUTING.md#credit-what-you-borrow).

---

<a id="hebrew"></a>

<div dir="rtl">

## עברית

**לפני שהריפו נהיה ציבורי**, שש החלטות שאינן טכניות:

1. **קודם פרטי, אחר כך ציבורי.** עוברים ל-Public כש-`ci` ירוק והנקודות שלמטה סגורות.
2. **התוכן.** המאגר מחזיק חומר עבודה של Dan Launchpad: טבלת המענקים, מדריך הנספחים, רשימת הגופים בארה"ב, והשורות שאומרות שהצוות מכיר אנשים בגוף מסוים. מפרסמים רק בהסכמת התוכנית. כדי לפרסם בלי שורות הצוות, מוחקים את הסעיף "דן לאנצ'פד" מהכרטיסים שיש בהם כזה, בשתי השפות, ומריצים את הבנייה.
3. **השם במדריך רכש הגומלין.** בסעיף "מי יכול לעזור" מופיע שם המחבר. משאירים, או מוחקים את הסעיף בשתי השפות.
4. **שורת זכויות היוצרים.** כדאי לבדוק מול מי שמוסמך לפני ה-commit הציבורי הראשון.
5. **Commits אוטומטיים.** המעקב השבועי כותב ל-`knowledge/` לבד, בשם המתחזק. כל שינוי מסומן בכרטיס עד שאדם הסתכל. מי שמעדיף לאשר קודם, מחליף בצעד 4 של המשימה את "push to main" ב-"open a pull request".
6. **ההיסטוריה.** ה-commit הראשון של הריפו, גרסה 0.1.0, מחזיק כתובת אחת של פרופיל אישי, שהופיעה שם כמקור של תוכנית אחת. המאגר כבר לא מחזיק אותה, והבדיקה דוחה כתובת כזאת. ההיסטוריה עדיין כן. כדי להסיר אותה מפרסמים מהיסטוריה חדשה: commit ראשון אחד, שנדחף ב-force. זה מחליף את מה שנמצא ב-GitHub, ולכן עושים את זה פעם אחת, בכוונה, לפני שהריפו ציבורי.

**שינוי בכרטיס לא דורש גרסה.** המאגר נקרא מהריפו, ולכן כרטיס שנמצא ב-`main` מגיע לכל משתמש ברענון הבא שלו. עורכים בשתי השפות, מריצים `python3 tools/build.py`, ועושים commit עם הדף שנקרא.

**גרסה חדשה** היא לשינוי בסקיל עצמו. מעדכנים את המספר בארבעה מקומות (הבדיקות נכשלות אם שוכחים אחד), מוסיפים סעיף ל-`CHANGELOG.md`, מריצים את הבנייה, דוחפים, ומתייגים:

</div>

```bash
git tag v0.2.1
git push origin v0.2.1
```

<div dir="rtl">

ה-workflow בשם `release` בונה את החבילה ומצרף אותה לגרסה. הקובץ להתקנה הוא `grants-inkind-support-il.zip`, לא קובצי "Source code".

</div>
