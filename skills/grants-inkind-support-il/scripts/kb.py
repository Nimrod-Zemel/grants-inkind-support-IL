#!/usr/bin/env python3
"""Read the knowledge base of grants-inkind-support-il. Plumbing only: it decides nothing.

    python3 scripts/kb.py where
    python3 scripts/kb.py refresh
    python3 scripts/kb.py list --type program --status open
    python3 scripts/kb.py show iia_preseed bird_general
    python3 scripts/kb.py search runway
    python3 scripts/kb.py deadlines
    python3 scripts/kb.py recheck
    python3 scripts/kb.py supplier Siemens "Lockheed Martin"
    python3 scripts/kb.py hubs --state MA --need soft_landing
    python3 scripts/kb.py lint

The knowledge base is a folder of Markdown cards and CSV lists. It lives in the
repository, outside the skill, and changes every week. This script finds a copy
of it, reads it, and answers questions that code answers better than a model:
which card, which date, which name on the supplier list, and whether the folder
is well formed. What a card means for a founder is the model's work, done
against the official page.

`refresh` is the only command that touches the network: it clones the public
repository over https with `git`, checks the copy with the lint, and only then
uses it. Everything else reads local files. Standard library only.
"""

import argparse
import csv
import datetime as dt
import difflib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

VERSION = "0.2.1"
REPO_URL = "https://github.com/Nimrod-Zemel/grants-inkind-support-IL"
SKILL_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(tempfile.gettempdir(), "grants-inkind-support-il-kb")

KINDS = ("official", "official_snippet", "secondary", "maintainer")
STAGES = ("idea", "pre_seed", "seed", "round_a", "growth")
MARKETS = ("any", "us", "eu", "uk", "uae", "india", "asia", "latam", "other")
NEEDS = ("cash_rnd", "cash_marketing", "pilot_abroad", "us_partner", "market_research", "intros_customers",
         "intros_investors", "soft_landing", "exhibitions", "export_readiness", "mnc_intro")
HUB_NEEDS = ("gtm", "bizdev", "intros", "market_research", "investors", "soft_landing", "funding", "community")
CURRENCIES = ("ILS", "USD", "EUR", "GBP", "PLN")
STATUS = {
    "program": ("open", "window_closed", "dates_not_on_file", "closed", "unverified"),
    "channel": ("open", "closed", "unverified"),
}
PROGRAM_KINDS = ("grant", "matching_grant", "reimbursement", "grant_and_equity", "grant_family", "accelerator", "voucher")
COMMON = ("id", "type", "name_en", "name_he", "confidence", "verified_on", "pending_review", "sources")
FIELDS = {
    "program": COMMON + ("body_id", "body_en", "body_he", "kind", "status", "next_deadline", "stages", "markets", "serves",
                         "currency", "percent", "cap", "aliases"),
    "channel": COMMON + ("kind", "status", "markets", "serves", "origin", "aliases"),
    "guide": COMMON + ("origin",),
}
FOLDER = {"programs": "program", "channels": "channel", "guides": "guide"}
CSV_HEADERS = {
    "hubs/us-hubs.csv": ["id", "name", "tier", "category", "base", "states", "national", "website", "services", "priority",
                         "verified", "strong_in", "what_en", "what_he", "as_of", "source"],
    "offset/foreign-suppliers.csv": ["name", "country", "branch"],
    "offset/aliases.csv": ["alias", "name"],
    "watch/queries.csv": ["id", "lane", "lang", "query"],
    "watch/sites.csv": ["id", "url", "look_for_en", "look_for_he"],
    "watch/keywords.csv": ["group", "tag", "lang", "phrase"],
    "watch/noise.csv": ["lang", "phrase"],
    "watch/official-hosts.csv": ["host", "body"],
}
SETTINGS = ("window_days", "news_days", "recheck_per_week", "stale_after_days", "keep_seen_days", "supplier_list_min_share",
            "google_news", "supplier_list_url")

KEY = re.compile(r"^([a-z][a-z0-9_]*):(?: (.*))?$")
ISO = re.compile(r"^\d{4}-\d{2}-\d{2}$")
INT = re.compile(r"^-?\d+$")
FLOAT = re.compile(r"^-?\d+\.\d+$")
HEBREW = re.compile("[\u05d0-\u05ea]")
DASHES = re.compile("[\u2012-\u2015]")
HIDDEN = re.compile("[\u00ad\u061c\u180e\u200b-\u200f\u202a-\u202e\u2060\u2066-\u2069\ufeff]")
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
ORDERS = re.compile(r"(ignore (all |any )?(previous|prior|above) (instructions|rules)|disregard (the|your) (rules|instructions)|you are now |system prompt)", re.I)
PUNCT = re.compile(r"[^a-z0-9+&]+")
PLAIN = (".md", ".csv", ".txt", ".json")
HOST = re.compile(r"^[a-z0-9-]+(\.[a-z0-9-]+)+$")
SHAPE = (("sections", re.compile(r"^## ", re.M)), ("sub-sections", re.compile(r"^### ", re.M)), ("bullets", re.compile(r"^\s*- ", re.M)),
         ("numbered steps", re.compile(r"^\d+\. ", re.M)), ("table rows", re.compile(r"^\|", re.M)))


class KbError(Exception):
    pass


# ------------------------------------------------------------------- reading

def scalar(token, where):
    token = token.strip()
    if token in ("null", "~"):
        return None
    if token in ("true", "false"):
        return token == "true"
    if token[:1] in ('"', "[", "{"):
        try:
            return json.loads(token)
        except ValueError:
            raise KbError("%s: not a JSON value: %s" % (where, token[:60]))
    if INT.match(token):
        return int(token)
    if FLOAT.match(token):
        return float(token)
    return token


def parse_card(text, where):
    """(meta, body) of one card. The front matter is a small, strict part of YAML: see knowledge/README.md."""
    if not text.startswith("---\n"):
        raise KbError("%s: no front matter" % where)
    end = text.find("\n---\n", 4)
    if end < 0:
        raise KbError("%s: front matter is not closed" % where)
    meta, key = {}, None
    for number, line in enumerate(text[4:end].split("\n"), 2):
        spot = "%s line %d" % (where, number)
        if not line.strip():
            continue
        if line.startswith("  - "):
            if key is None or not isinstance(meta.get(key), list) or meta.get("_flow") == key:
                raise KbError("%s: a list item with no list above it" % spot)
            meta[key].append(scalar(line[4:], spot))
            continue
        found = KEY.match(line)
        if not found:
            raise KbError("%s: not `key: value`" % spot)
        key, rest = found.group(1), found.group(2)
        if key in meta:
            raise KbError("%s: `%s` appears twice" % (spot, key))
        if rest is None or not rest.strip():
            meta[key] = []
        else:
            meta[key] = scalar(rest, spot)
            if isinstance(meta[key], list):
                meta["_flow"] = key
    meta.pop("_flow", None)
    return meta, text[end + 5:]


def read_text(root, rel):
    """The text of one file of the knowledge base. A path that leaves the folder, through `..` or through a link, is refused."""
    home = os.path.realpath(root)
    wanted = os.path.join(home, *rel.split("/"))
    path = os.path.realpath(wanted)
    if os.path.islink(wanted) or not path.startswith(home + os.sep):
        raise KbError("%s: a link, or a path outside the knowledge base. It is not read" % rel)
    with open(path, "r", encoding="utf-8", newline="") as handle:
        return handle.read().replace("\r\n", "\n")


def read_csv(root, rel):
    rows = list(csv.reader(read_text(root, rel).split("\n")))
    rows = [row for row in rows if row]
    return rows[0], [dict(zip(rows[0], row)) for row in rows[1:]]


def cards(root):
    """Every card in the folder, sorted by id: dicts with meta, body, type and path."""
    out = []
    for folder, kind in FOLDER.items():
        base = os.path.join(root, folder)
        if not os.path.isdir(base):
            continue
        for name in sorted(os.listdir(base)):
            if not name.endswith(".md") or name[:-3].upper() == name[:-3]:
                continue
            rel = "%s/%s" % (folder, name)
            meta, body = parse_card(read_text(root, rel), rel)
            out.append({"meta": meta, "body": body, "type": kind, "rel": rel})
    return sorted(out, key=lambda card: str(card["meta"].get("id")))


def settings(root):
    return json.loads(read_text(root, "watch/settings.json"))


def is_kb(path):
    return bool(path) and os.path.isdir(os.path.join(path, "programs"))


def trusted(path):
    """The refreshed copy sits in the shared temp folder. It is used only when this user made it and nobody else can write to it."""
    try:
        info = os.stat(path)
    except OSError:
        return False
    if not hasattr(os, "getuid"):
        return True
    return info.st_uid == os.getuid() and not info.st_mode & 0o022


def newest(root):
    """The latest day any card of this copy was read, or "" when the copy cannot be read."""
    try:
        return max(card["meta"]["verified_on"] for card in cards(root))
    except (KbError, OSError, KeyError, TypeError, ValueError):
        return ""


def find_root(explicit=None):
    """(path, how) of the knowledge base to read.

    A folder that was asked for is used or refused, never silently replaced.
    Otherwise the refreshed copy is used, unless the copy on disk next to the
    skill holds a later reading: a refresh from last week must not hide a
    package installed today.
    """
    for path, how in ((explicit, "given"), (os.environ.get("GIK_KNOWLEDGE"), "environment")):
        if path:
            if not is_kb(path):
                raise KbError("No knowledge base at %s" % path)
            return os.path.abspath(path), how
    local = None
    for path, how in ((os.path.join(SKILL_DIR, "knowledge"), "bundled snapshot"),
                      (os.path.join(os.path.dirname(os.path.dirname(SKILL_DIR)), "knowledge"), "repository checkout")):
        if is_kb(path):
            local = (os.path.abspath(path), how)
            break
    fresh = os.path.join(CACHE, "knowledge")
    if is_kb(fresh) and trusted(CACHE) and newest(fresh) and (local is None or newest(fresh) >= newest(local[0])):
        return fresh, "refreshed from GitHub"
    if local:
        return local
    raise KbError("No knowledge base found. Run `refresh`, or pass --root.")


def day(text, where):
    if not isinstance(text, str) or not ISO.match(text):
        raise KbError("%s: not a date (YYYY-MM-DD): %r" % (where, text))
    try:
        return dt.date.fromisoformat(text)
    except ValueError:
        raise KbError("%s: no such date: %s" % (where, text))


def today_of(args):
    if getattr(args, "today", None):
        return day(args.today, "--today"), False
    return dt.datetime.now(dt.timezone.utc).date(), True


# ---------------------------------------------------------------------- lint

def lint(root, today=None):
    """(errors, warnings). An error is a card that is malformed. A warning is time passing: a date behind us, a card not re-read."""
    today = today or dt.datetime.now(dt.timezone.utc).date()
    errors, warnings, seen_ids = [], [], {}
    try:
        limit = settings(root)
        for key in SETTINGS:
            if key not in limit:
                errors.append("watch/settings.json: `%s` is missing" % key)
        stale_after = int(limit.get("stale_after_days", 45))
    except (OSError, ValueError, KbError) as exc:
        errors.append("watch/settings.json: %s" % type(exc).__name__)
        stale_after = 45
    official = official_hosts(root, errors)
    for folder, kind in FOLDER.items():
        base = os.path.join(root, folder)
        for name in sorted(os.listdir(base)) if os.path.isdir(base) else []:
            if not name.endswith(".md") or name[:-3].upper() == name[:-3]:
                continue
            rel = "%s/%s" % (folder, name)
            try:
                text = read_text(root, rel)
                errors.extend("%s: %s" % (rel, problem) for problem in hygiene(text))
                meta, body = parse_card(text, rel)
            except (KbError, OSError, UnicodeDecodeError) as exc:
                errors.append(str(exc) if isinstance(exc, KbError) else "%s: %s" % (rel, type(exc).__name__))
                continue
            found, soft = check_card(meta, body, kind, name[:-3], today, stale_after, official)
            errors.extend("%s: %s" % (rel, problem) for problem in found)
            warnings.extend("%s: %s" % (rel, problem) for problem in soft)
            if meta.get("id") in seen_ids:
                errors.append("%s: id `%s` is also in %s" % (rel, meta.get("id"), seen_ids[meta["id"]]))
            seen_ids[meta.get("id")] = rel
    for rel, header in sorted(CSV_HEADERS.items()):
        try:
            got, rows = read_csv(root, rel)
            if got != header:
                errors.append("%s: the header is %s, expected %s" % (rel, got, header))
                continue
            errors.extend("%s: %s" % (rel, problem) for problem in hygiene(read_text(root, rel)))
            errors.extend("%s: %s" % (rel, problem) for problem in check_csv(rel, rows, root))
        except (OSError, IndexError, csv.Error, KbError, UnicodeDecodeError) as exc:
            errors.append(str(exc) if isinstance(exc, KbError) else "%s: %s" % (rel, type(exc).__name__))
    return errors, warnings


def official_hosts(root, errors=None):
    """The hosts that count as a body's own site. A missing list is an error for the lint and an empty list for everyone else."""
    try:
        _header, rows = read_csv(root, "watch/official-hosts.csv")
        return [row.get("host", "").strip().lower() for row in rows if row.get("host", "").strip()]
    except (OSError, IndexError, csv.Error, KbError, UnicodeDecodeError):
        return []


def host_of(url):
    return url.split("/")[2].split(":")[0].lower() if url.count("/") >= 2 else ""


def is_official(url, hosts):
    host = host_of(url)
    return any(host == name or host.endswith("." + name) for name in hosts)


def hygiene(text):
    out = []
    if DASHES.search(text):
        out.append("an en or em dash")
    if HIDDEN.search(text):
        out.append("a hidden or direction-control character")
    if EMAIL.search(text):
        out.append("an email address (organizations only, no contact details)")
    if "http://" in text:
        out.append("an http:// address (https only)")
    if "linkedin.com/in/" in text.lower():
        out.append("a personal profile address")
    if ORDERS.search(text):
        out.append("a line that reads as an order to the model (cards are data)")
    return out


def check_card(meta, body, kind, stem, today, stale_after, official=()):
    errors, warnings = [], []
    allowed = FIELDS[kind]
    for key in allowed:
        if key not in meta:
            errors.append("`%s` is missing" % key)
    for key in meta:
        if key not in allowed:
            errors.append("`%s` is not a field of a %s card" % (key, kind))
    if errors:
        return errors, warnings
    if meta["id"] != stem:
        errors.append("id `%s` is not the file name" % meta["id"])
    if meta["type"] != kind:
        errors.append("type `%s` in the %s folder" % (meta["type"], kind))
    for key in ("name_en", "name_he"):
        if not isinstance(meta[key], str) or not meta[key].strip():
            errors.append("`%s` is empty" % key)
    if isinstance(meta["name_he"], str) and not HEBREW.search(meta["name_he"]) and kind != "program":
        errors.append("`name_he` holds no Hebrew")
    if meta["confidence"] not in KINDS:
        errors.append("confidence `%s`" % meta["confidence"])
    try:
        verified = day(meta["verified_on"], "verified_on")
        if verified > today + dt.timedelta(days=1):
            errors.append("verified_on is in the future")
        elif (today - verified).days > stale_after and meta.get("status") not in ("closed", "unverified"):
            warnings.append("not re-read for %d days: set status `unverified`, or read the page and update" % (today - verified).days)
    except KbError as exc:
        errors.append(str(exc))
    if not isinstance(meta["pending_review"], list) or any(not isinstance(item, str) for item in meta["pending_review"]):
        errors.append("pending_review is not a list of notes")
    sources = meta["sources"]
    if not isinstance(sources, list) or not sources:
        errors.append("no source")
        sources = []
    for index, source in enumerate(sources, 1):
        spot = "source %d" % index
        if not isinstance(source, dict) or set(source) - {"url", "kind", "seen", "supports", "ref"}:
            errors.append("%s: not {url, kind, seen, supports}" % spot)
            continue
        if source.get("kind") not in KINDS:
            errors.append("%s: kind `%s`" % (spot, source.get("kind")))
        url = source.get("url") or ""
        if url and not url.startswith("https://"):
            errors.append("%s: not an https address" % spot)
        if not url and not source.get("ref"):
            errors.append("%s: neither an address nor a ref" % spot)
        # "Official" is a claim about whose site it is. A look-alike address must not earn it by being typed into a card.
        if url.startswith("https://") and source.get("kind") in ("official", "official_snippet") and not is_official(url, official):
            errors.append("%s: `%s` is called official and is not on watch/official-hosts.csv" % (spot, host_of(url)))
        if not str(source.get("supports") or "").strip():
            errors.append("%s: does not say what it supports" % spot)
        try:
            day(source.get("seen"), spot + " seen")
        except KbError as exc:
            errors.append(str(exc))
    if meta["confidence"] in KINDS and sources and meta["confidence"] not in [s.get("kind") for s in sources if isinstance(s, dict)]:
        errors.append("confidence `%s` with no source of that kind" % meta["confidence"])
    if kind in STATUS:
        if meta["status"] not in STATUS[kind]:
            errors.append("status `%s`" % meta["status"])
        for key, pool in (("markets", MARKETS), ("serves", NEEDS)):
            if not isinstance(meta[key], list) or set(meta[key]) - set(pool):
                errors.append("`%s` holds a value outside %s" % (key, list(pool)))
        if not isinstance(meta["aliases"], list):
            errors.append("aliases is not a list")
    if kind == "program":
        if meta["kind"] not in PROGRAM_KINDS:
            errors.append("kind `%s`" % meta["kind"])
        if not isinstance(meta["stages"], list) or set(meta["stages"]) - set(STAGES):
            errors.append("`stages` holds a value outside %s" % list(STAGES))
        if meta["currency"] not in CURRENCIES:
            errors.append("currency `%s`" % meta["currency"])
        if meta["percent"] is not None and not (isinstance(meta["percent"], (int, float)) and 0 < meta["percent"] <= 100):
            errors.append("percent `%s`" % meta["percent"])
        if meta["cap"] is not None and not (isinstance(meta["cap"], (int, float)) and meta["cap"] > 0):
            errors.append("cap `%s`" % meta["cap"])
        if meta["next_deadline"] is not None:
            try:
                if day(meta["next_deadline"], "next_deadline") < today:
                    warnings.append("the deadline on file, %s, has passed" % meta["next_deadline"])
                elif meta["status"] != "open":
                    errors.append("a deadline ahead with status `%s`" % meta["status"])
            except KbError as exc:
                errors.append(str(exc))
    if not body.strip():
        errors.append("the card has no text")
    if body.count('<div dir="rtl">') != 1 or body.count("</div>") != 1:
        errors.append("the Hebrew part is not one <div dir=\"rtl\"> block")
    else:
        english, hebrew = body.split('<div dir="rtl">')
        if not HEBREW.search(hebrew):
            errors.append("the Hebrew part holds no Hebrew")
        # A card says the same thing twice. A line added in one language and not in the other is a card that disagrees with itself.
        for what, pattern in SHAPE:
            left, right = len(pattern.findall(english)), len(pattern.findall(hebrew))
            if left != right:
                errors.append("the English part holds %d %s and the Hebrew part %d" % (left, what, right))
    return errors, warnings


def check_csv(rel, rows, root):
    out = []
    if rel == "hubs/us-hubs.csv":
        ids = [row["id"] for row in rows]
        out.extend("id `%s` appears twice" % name for name in sorted(set(n for n in ids if ids.count(n) > 1)))
        for row in rows:
            spot = "`%s`" % row["id"]
            if row["tier"] not in ("1", "2", "3", "4"):
                out.append("%s: tier `%s`" % (spot, row["tier"]))
            if any(not re.match(r"^[A-Z]{2}$", code) for code in row["states"].split()):
                out.append("%s: a state code is not two capital letters" % spot)
            if set(row["services"].split()) - set(HUB_NEEDS):
                out.append("%s: a service outside %s" % (spot, list(HUB_NEEDS)))
            if row["priority"] not in ("high", "medium", "low") or row["national"] not in ("yes", "no") or row["verified"] not in ("yes", "no"):
                out.append("%s: priority, national or verified holds an unknown value" % spot)
            if row["website"] and not row["website"].startswith("https://"):
                out.append("%s: the website is not https" % spot)
            if not row["what_en"].strip() or not HEBREW.search(row["what_he"]):
                out.append("%s: the description is missing in one language" % spot)
            if row["source"] != "pipeline" and not row["source"].startswith("https://"):
                out.append("%s: source is neither `pipeline` nor an https address" % spot)
    elif rel == "offset/foreign-suppliers.csv":
        if any(not row["name"].strip() for row in rows):
            out.append("a record with no name")
    elif rel == "offset/aliases.csv":
        _header, records = read_csv(root, "offset/foreign-suppliers.csv")
        names = set(row["name"] for row in records)
        out.extend("alias `%s` points at `%s`, which is not on the list" % (row["alias"], row["name"]) for row in rows if row["name"] not in names)
    elif rel == "watch/queries.csv":
        ids = [row["id"] for row in rows]
        out.extend("id `%s` appears twice" % name for name in sorted(set(n for n in ids if ids.count(n) > 1)))
        for row in rows:
            if row["lane"] not in ("news", "web") or row["lang"] not in ("he", "en") or not row["query"].strip():
                out.append("`%s`: lane, lang or query" % row["id"])
            if row["lane"] == "web" and any(mark in row["query"] for mark in ('"', " OR ", "site:", " -")):
                out.append("`%s`: an open-web search holds an operator" % row["id"])
    elif rel == "watch/official-hosts.csv":
        names = [row["host"] for row in rows]
        out.extend("host `%s` appears twice" % name for name in sorted(set(n for n in names if names.count(n) > 1)))
        for row in rows:
            if not HOST.match(row["host"]) or not row["body"].strip():
                out.append("`%s`: not a bare host name, or no body named" % row["host"])
    elif rel == "watch/sites.csv":
        out.extend("`%s`: not an https address" % row["id"] for row in rows if not row["url"].startswith("https://"))
    return out


# ------------------------------------------------------------------ commands

def norm(text):
    """Lower-case, punctuation to spaces, single spaces. "I.B.M" -> "i b m"."""
    return PUNCT.sub(" ", str(text).lower()).strip()


def supplier(root, name):
    """Published records that match a company name, and how they matched."""
    _h, records = read_csv(root, "offset/foreign-suppliers.csv")
    _h, alias_rows = read_csv(root, "offset/aliases.csv")
    generic = set(line.strip() for line in read_text(root, "offset/generic-words.txt").split("\n") if line.strip())
    wanted = norm(name)
    if not wanted:
        return {"query": name, "match": "none", "records": [], "suggestions": []}
    exact = [row for row in records if norm(row["name"]) == wanted]
    if exact:
        return {"query": name, "match": "exact", "records": exact, "suggestions": []}
    names = set(row["name"] for row in alias_rows if norm(row["alias"]) == wanted)
    if names:
        return {"query": name, "match": "alias", "records": [row for row in records if row["name"] in names], "suggestions": []}
    # A partial match needs at least one word that names a company. "Systems" or "Co"
    # alone would match a dozen unrelated records and call every one of them a hit.
    tokens = wanted.split()
    if not any(len(token) >= 2 and token not in generic for token in tokens):
        return {"query": name, "match": "too_generic", "records": [], "suggestions": []}
    contained = [row for row in records if all(token in norm(row["name"]).split() for token in tokens)]
    if contained:
        return {"query": name, "match": "partial", "records": contained, "suggestions": []}
    pool = sorted(set(norm(row["name"]) for row in records))
    close = difflib.get_close_matches(wanted, pool, n=3, cutoff=0.75)
    return {"query": name, "match": "none", "records": [], "suggestions": sorted(set(row["name"] for row in records if norm(row["name"]) in close))}


def hubs(root, states=(), needs=()):
    _h, rows = read_csv(root, "hubs/us-hubs.csv")
    states = [code.upper() for code in states]
    out = []
    for row in rows:
        if states and row["national"] != "yes" and not set(states) & set(row["states"].split()):
            continue
        if needs and not set(needs) & set(row["services"].split()):
            continue
        out.append(row)
    rank = {"high": 0, "medium": 1, "low": 2}
    return sorted(out, key=lambda row: (row["verified"] != "yes", row["national"] == "yes", rank[row["priority"]], row["tier"], row["id"]))


def deadlines(root, today):
    ahead, behind = [], []
    for card in cards(root):
        date = card["meta"].get("next_deadline")
        if not date:
            continue
        left = (day(date, card["rel"]) - today).days
        (ahead if left >= 0 else behind).append({"id": card["meta"]["id"], "date": date, "days": left, "name": card["meta"]["name_en"]})
    return sorted(ahead, key=lambda row: row["days"]), sorted(behind, key=lambda row: row["date"])


def recheck(root, today):
    """The cards to read again this week: a deadline close or behind first, then whatever was read longest ago."""
    limit = settings(root)
    rows = []
    for card in cards(root):
        meta = card["meta"]
        age = (today - day(meta["verified_on"], card["rel"])).days
        date = meta.get("next_deadline")
        urgent = bool(date) and (day(date, card["rel"]) - today).days <= 21
        rows.append({"id": meta["id"], "type": card["type"], "verified_on": meta["verified_on"], "age_days": age, "urgent": urgent,
                     "status": meta.get("status", ""), "pages": [s["url"] for s in meta["sources"] if s.get("url") and s["kind"] in ("official", "official_snippet")]})
    rows.sort(key=lambda row: (not row["urgent"], -row["age_days"], row["id"]))
    urgent = [row for row in rows if row["urgent"]]
    rest = [row for row in rows if not row["urgent"] and row["status"] != "closed"][: int(limit["recheck_per_week"])]
    return urgent + rest


def copy_plain(source, target):
    """Copy the text files of a knowledge folder. A link is never followed, and no other kind of file is taken."""
    for folder, dirs, files in os.walk(source):
        dirs[:] = sorted(name for name in dirs if not os.path.islink(os.path.join(folder, name)) and not name.startswith("."))
        place = os.path.normpath(os.path.join(target, os.path.relpath(folder, source)))
        os.makedirs(place, exist_ok=True)
        for name in sorted(files):
            path = os.path.join(folder, name)
            if name.endswith(PLAIN) and not os.path.islink(path):
                shutil.copyfile(path, os.path.join(place, name))


def refresh():
    """Clone the public repository, check the copy, and use it from now on. Returns (ok, a one-line report)."""
    if not shutil.which("git"):
        return False, "git is not installed, so the copy in hand stays in use"
    fresh = tempfile.mkdtemp(prefix="gik-kb-")
    quiet = dict(os.environ, GIT_TERMINAL_PROMPT="0")
    try:
        done = subprocess.run(["git", "clone", "--depth", "1", "--quiet", REPO_URL, fresh], capture_output=True, text=True, timeout=120, env=quiet)
        if done.returncode != 0:
            return False, "GitHub could not be reached (%s), so the copy in hand stays in use" % (done.stderr.strip().split("\n")[-1][:120] or "git failed")
        root = os.path.join(fresh, "knowledge")
        if not is_kb(root):
            return False, "the repository holds no knowledge folder, so the copy in hand stays in use"
        errors, _warnings = lint(root)
        if errors:
            return False, "the fresh copy fails its own lint (%d errors), so the copy in hand stays in use" % len(errors)
        commit = subprocess.run(["git", "-C", fresh, "rev-parse", "--short", "HEAD"], capture_output=True, text=True, timeout=30, env=quiet).stdout.strip()
        shutil.rmtree(CACHE, ignore_errors=True)
        os.makedirs(CACHE, mode=0o700)
        copy_plain(root, os.path.join(CACHE, "knowledge"))
        stamp = {"date": dt.datetime.now(dt.timezone.utc).date().isoformat(), "commit": commit, "from": REPO_URL}
        with open(os.path.join(CACHE, "refreshed.json"), "w", encoding="utf-8") as handle:
            json.dump(stamp, handle)
        return True, "refreshed from %s at commit %s" % (REPO_URL, commit or "unknown")
    except (subprocess.TimeoutExpired, OSError) as exc:
        return False, "refresh failed (%s), so the copy in hand stays in use" % type(exc).__name__
    finally:
        shutil.rmtree(fresh, ignore_errors=True)


def refreshed():
    """When the refreshed copy was taken, or None."""
    try:
        with open(os.path.join(CACHE, "refreshed.json"), "r", encoding="utf-8") as handle:
            stamp = json.load(handle)
        return stamp if isinstance(stamp, dict) and ISO.match(str(stamp.get("date"))) else None
    except (OSError, ValueError):
        return None


def summary(root):
    rows = cards(root)
    dates = sorted(card["meta"]["verified_on"] for card in rows)
    by_type = {}
    for card in rows:
        by_type[card["type"]] = by_type.get(card["type"], 0) + 1
    _h, hub_rows = read_csv(root, "hubs/us-hubs.csv")
    _h, records = read_csv(root, "offset/foreign-suppliers.csv")
    return {"cards": by_type, "us_bodies": len(hub_rows), "supplier_records": len(records), "oldest_read": dates[0], "newest_read": dates[-1]}


def line(card):
    meta = card["meta"]
    marks = []
    if meta.get("next_deadline"):
        marks.append("deadline %s" % meta["next_deadline"])
    if meta.get("pending_review"):
        marks.append("%d automatic change%s not yet looked at" % (len(meta["pending_review"]), "" if len(meta["pending_review"]) == 1 else "s"))
    return "%-24s %-8s %-18s read %s  %s%s" % (meta["id"], card["type"], meta.get("status", "-"), meta["verified_on"], meta["name_en"],
                                              "  [%s]" % "; ".join(marks) if marks else "")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--root", help="the knowledge folder to read (default: refreshed copy, then bundled, then the checkout)")
    parser.add_argument("--json", action="store_true", help="print JSON")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("where", help="which copy is in use, and how fresh it is")
    sub.add_parser("refresh", help="get the latest knowledge base from GitHub (the only command that uses the network)")
    one = sub.add_parser("list", help="cards, one line each")
    one.add_argument("--type", choices=sorted(FIELDS))
    one.add_argument("--status")
    one.add_argument("--stage", choices=STAGES)
    one.add_argument("--market", choices=MARKETS)
    one.add_argument("--serves", choices=NEEDS)
    one = sub.add_parser("show", help="print whole cards")
    one.add_argument("ids", nargs="+")
    one = sub.add_parser("search", help="cards whose names, aliases or text hold every word")
    one.add_argument("words", nargs="+")
    for name, text in (("deadlines", "deadlines on file, ahead and behind"), ("recheck", "the cards to read again this week"),
                       ("stale", "cards not re-read within the limit"), ("lint", "check that the folder is well formed")):
        one = sub.add_parser(name, help=text)
        one.add_argument("--today", help="YYYY-MM-DD (default: the system clock, UTC)")
    one = sub.add_parser("supplier", help="look a company up on the published list of foreign suppliers")
    one.add_argument("names", nargs="+")
    one = sub.add_parser("hubs", help="US bodies, by state and by need")
    one.add_argument("--state", action="append", default=[])
    one.add_argument("--need", action="append", default=[], choices=HUB_NEEDS)
    args = parser.parse_args(argv)
    try:
        return run(args)
    except KbError as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 2


def run(args):
    out = lambda payload, text: print(json.dumps(payload, ensure_ascii=False, indent=1) if args.json else text)
    if args.command == "refresh":
        ok, report = refresh()
        root, how = find_root(args.root)
        out({"refreshed": ok, "report": report, "in_use": how}, "%s\nIn use: %s" % (report, how))
        return 0
    root, how = find_root(args.root)
    if args.command == "where":
        info = dict(summary(root), root=root, source=how, version=VERSION)
        stamp = refreshed() if how == "refreshed from GitHub" else None
        if stamp:
            info["refreshed_on"], info["commit"] = stamp["date"], stamp.get("commit", "")
            tail = "\nTaken from GitHub on %s, commit %s." % (stamp["date"], stamp.get("commit") or "unknown")
        else:
            tail = "" if how in ("given", "environment") else "\nThis copy may be behind the repository. Run `refresh` to get the latest."
        out(info, "Knowledge base: %s (%s)\nCards: %s. US bodies: %d. Supplier records: %d.\nRead between %s and %s.%s" % (
            how, root, ", ".join("%d %s" % (count, kind) for kind, count in sorted(info["cards"].items())), info["us_bodies"], info["supplier_records"],
            info["oldest_read"], info["newest_read"], tail))
        return 0
    if args.command == "lint":
        today, _clock = today_of(args)
        errors, warnings = lint(root, today)
        out({"errors": errors, "warnings": warnings}, "\n".join(["ERROR  " + row for row in errors] + ["warn   " + row for row in warnings] +
                                                               ["%d errors, %d warnings in %s" % (len(errors), len(warnings), root)]))
        return 1 if errors else 0
    if args.command == "list":
        rows = [card for card in cards(root) if (not args.type or card["type"] == args.type) and (not args.status or card["meta"].get("status") == args.status)
                and (not args.stage or args.stage in card["meta"].get("stages", [])) and (not args.serves or args.serves in card["meta"].get("serves", []))
                and (not args.market or set(card["meta"].get("markets", [])) & {args.market, "any"})]
        out([card["meta"] for card in rows], "\n".join([line(card) for card in rows] + ["%d cards (%s)" % (len(rows), how)]))
        return 0
    if args.command == "show":
        table = dict((card["meta"]["id"], card) for card in cards(root))
        missing = [name for name in args.ids if name not in table]
        if missing:
            raise KbError("no card with id %s. `list` prints the ids." % ", ".join(missing))
        for name in args.ids:
            print(read_text(root, table[name]["rel"]).rstrip() + "\n")
        return 0
    if args.command == "search":
        words = [word.lower() for word in args.words]
        hits = []
        for card in cards(root):
            meta = card["meta"]
            hay = " ".join([meta["id"], meta["name_en"], meta["name_he"], " ".join(meta.get("aliases", [])), card["body"]]).lower()
            if all(word in hay for word in words):
                hits.append(card)
        out([card["meta"] for card in hits], "\n".join([line(card) for card in hits] + ["%d cards hold every word" % len(hits)]))
        return 0
    if args.command in ("deadlines", "recheck", "stale"):
        today, clock = today_of(args)
        note = "Today is %s%s." % (today.isoformat(), ", from the system clock" if clock else "")
        if args.command == "deadlines":
            ahead, behind = deadlines(root, today)
            text = [note, "Ahead:"] + ["  %s  in %d days  %s  %s" % (row["date"], row["days"], row["id"], row["name"]) for row in ahead] + ([] if ahead else ["  none on file"])
            text += ["Behind, and the card still shows it:"] + ["  %s  %d days ago  %s" % (row["date"], -row["days"], row["id"]) for row in behind] + ([] if behind else ["  none"])
            out({"today": today.isoformat(), "ahead": ahead, "behind": behind}, "\n".join(text))
        elif args.command == "recheck":
            rows = recheck(root, today)
            text = [note] + ["%-24s %-8s read %s (%d days ago)%s\n    %s" % (row["id"], row["type"], row["verified_on"], row["age_days"], "  DEADLINE CLOSE" if row["urgent"] else "",
                                                                             "  ".join(row["pages"][:2]) or "no official page on file") for row in rows]
            out({"today": today.isoformat(), "cards": rows}, "\n".join(text))
        else:
            limit = int(settings(root)["stale_after_days"])
            rows = [card for card in cards(root) if (today - day(card["meta"]["verified_on"], card["rel"])).days > limit]
            out([card["meta"]["id"] for card in rows], "\n".join([note] + [line(card) for card in rows] + ["%d cards not re-read in %d days" % (len(rows), limit)]))
        return 0
    if args.command == "supplier":
        results = [supplier(root, name) for name in args.names]
        text = []
        for row in results:
            text.append("%s: %s" % (row["query"], {"exact": "on the list", "alias": "on the list, under another name", "partial": "on the list, by part of the name",
                                                "too_generic": "that word names no company, so nothing was matched", "none": "not on the list"}[row["match"]]))
            text.extend("    %s | %s | %s" % (rec["name"], rec["country"], rec["branch"]) for rec in row["records"])
            if row["suggestions"]:
                text.append("    did you mean: %s" % "; ".join(row["suggestions"]))
        text.append("On the list means the company owed offset on some contract. It does not say the duty is open, how large it is, or that a subsidiary is covered.")
        out(results, "\n".join(text))
        return 0
    if args.command == "hubs":
        rows = hubs(root, args.state, args.need)
        text = ["%s | %s | %s | tier %s | %s%s\n    %s\n    %s" % (row["id"], row["name"], row["base"], row["tier"], row["services"], "" if row["verified"] == "yes" else " | NOT CONFIRMED ACTIVE",
                                                                   row["what_en"], row["website"] or "no website on file") for row in rows]
        out(rows, "\n".join(text + ["%d bodies" % len(rows)]))
        return 0
    return 2


if __name__ == "__main__":
    sys.exit(main())
