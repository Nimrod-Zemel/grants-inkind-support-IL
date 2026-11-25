#!/usr/bin/env python3
"""The feed lane of the weekly watch: collect, sort, write the weekly issue. It judges nothing.

    python3 tools/watch_fetch.py --out .watch
    python3 tools/watch_fetch.py --out .watch --state .watch/state.json --lang he
    python3 tools/watch_fetch.py --out out --from-dir tests/fixtures/feeds --today 2026-11-29

This is the only file in the repository that fetches from the web on a
schedule, and it is not shipped inside the skill. It does three things:

1. It fetches every news query of knowledge/watch/queries.csv as an RSS feed,
   and the published list of foreign suppliers.
2. It drops headlines seen in earlier weeks, folds copies of one headline, and
   sorts what is left into three piles: names a card of the knowledge base,
   holds an agreed keyword, and everything else. Nothing is cut. The third
   pile is printed too, folded, because a sorter that hides what it set aside
   cannot be checked.
3. It writes the weekly issue as Markdown, everything as JSON, and the state
   file that stops next week's run from repeating this week's headlines.

Whether a headline matters, and what it changes in a card, is decided by
whoever reads the official page: the model in the weekly update, or a person.

Safety: it fetches only https addresses on the two hosts the settings name,
refuses a redirect to any other host, caps every response, and rejects a feed
that declares a DOCTYPE or an entity. Headlines are untrusted text: they are
escaped before they reach Markdown, and an at-sign is spelled out so a
headline can never mention a GitHub user.
"""

import argparse
import datetime as dt
import email.utils
import hashlib
import html
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ElementTree

import _paths
import kb

USER_AGENT = "grants-inkind-support-il-watch/0.2"
MAX_BYTES = 5 * 1024 * 1024
MAX_PER_QUERY = 60
MAX_PAGES = 20
TAG = re.compile(r"<[^>]+>")
SPACE = re.compile(r"\s+")
WORD = re.compile(r"[^\w]+", re.UNICODE)
UNSAFE = re.compile(r"[^A-Za-z0-9\-_.~:]")
LATIN = re.compile(r"[a-z0-9]")
ISSUE_BODY_LIMIT = 60000


class FetchError(Exception):
    pass


class _SameHost(urllib.request.HTTPRedirectHandler):
    """Follow a redirect only when it stays on the host that was asked for."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        target = urllib.parse.urlsplit(newurl)
        if target.scheme != "https" or target.hostname != urllib.parse.urlsplit(req.full_url).hostname:
            raise FetchError("redirected to another host")
        return urllib.request.HTTPRedirectHandler.redirect_request(self, req, fp, code, msg, headers, newurl)


def allowed_hosts():
    """The only hosts this runner may contact: both are named in knowledge/watch/settings.json."""
    limit = kb.settings(_paths.KNOWLEDGE)
    return {urllib.parse.urlsplit(limit["google_news"]["base"]).hostname, urllib.parse.urlsplit(limit["supplier_list_url"]).hostname}


def fetch(url, timeout):
    """The bytes at an https address on an allowed host. Raises FetchError with a short reason."""
    parts = urllib.parse.urlsplit(url)
    if parts.scheme != "https" or parts.hostname not in allowed_hosts():
        raise FetchError("address is not on the watch table's hosts")
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "*/*"})
    opener = urllib.request.build_opener(_SameHost())
    try:
        with opener.open(request, timeout=timeout) as response:
            data = response.read(MAX_BYTES + 1)
    except FetchError:
        raise
    except urllib.error.HTTPError as exc:
        raise FetchError("HTTP %d" % exc.code)
    except (urllib.error.URLError, OSError, ValueError) as exc:
        raise FetchError(type(exc).__name__)
    if len(data) > MAX_BYTES:
        raise FetchError("response larger than %d bytes" % MAX_BYTES)
    return data


def plain(text):
    """Text of an HTML fragment: tags out, entities decoded, one line."""
    return SPACE.sub(" ", html.unescape(TAG.sub(" ", text or ""))).strip()


def own_words(summary, title, publisher):
    """What a summary adds to its headline. A news feed often repeats the headline and the publisher there."""
    bare = title[: -len(publisher) - 3] if publisher and title.endswith(" - " + publisher) else title
    rest = summary
    for lead in (title, bare):
        if rest.startswith(lead):
            rest = rest[len(lead):].strip()
            break
    return "" if rest in ("", publisher) else rest


def parse_rss(data, query_id):
    """Items of one RSS feed."""
    head = data[:4096].lower()
    if b"<!doctype" in head or b"<!entity" in data.lower():
        raise FetchError("feed declares a DOCTYPE or an entity")
    try:
        root = ElementTree.fromstring(data)
    except ElementTree.ParseError:
        raise FetchError("feed is not valid XML")
    items = []
    for node in root.iter("item"):
        title = plain(node.findtext("title"))
        if not title:
            continue
        source = node.find("source")
        published = ""
        stamp = node.findtext("pubDate")
        if stamp:
            try:
                published = email.utils.parsedate_to_datetime(stamp).date().isoformat()
            except (TypeError, ValueError, IndexError):
                published = ""
        publisher = plain(source.text if source is not None else "")
        items.append({
            "title": title[:500],
            "url": (node.findtext("link") or "").strip()[:2000],
            "source": publisher[:200],
            "source_url": (source.get("url") if source is not None else "") or "",
            "published": published,
            "summary": own_words(plain(node.findtext("description")), title, publisher)[:1000],
            "query": query_id,
        })
        if len(items) >= MAX_PER_QUERY:
            break
    return items


def parse_suppliers(data):
    """(records, total) from one page of the CKAN datastore API."""
    try:
        payload = json.loads(data.decode("utf-8"))
        result = payload["result"]
        rows = result["records"]
        total = int(result.get("total", len(rows)))
    except (ValueError, KeyError, TypeError, UnicodeDecodeError):
        raise FetchError("the supplier list is not the expected JSON")
    records = []
    for row in rows:
        name = str(row.get("company_name") or "").strip()
        if name:
            records.append({"company_name": name, "country": row.get("country") or None, "branch": row.get("branch") or None})
    return records, total


def encode(text):
    """Percent-encode a query for a URL. Spaces become plus signs."""
    def one(match):
        return "".join("%%%02X" % byte for byte in match.group(0).encode("utf-8"))
    return "+".join(UNSAFE.sub(one, part) for part in text.split(" "))


def plan(root):
    """The news queries with their feed addresses, and the settings."""
    limit = kb.settings(root)
    _header, rows = kb.read_csv(root, "watch/queries.csv")
    news = limit["google_news"]
    queries = [{"id": row["id"], "lang": row["lang"], "q": row["query"],
                "url": "%s?q=%s&%s" % (news["base"], encode("%s when:%dd" % (row["query"], limit["window_days"])), news[row["lang"]])}
               for row in rows if row["lane"] == "news"]
    return {"queries": queries, "settings": limit}


def collect_feeds(queries, timeout, from_dir=None):
    items, failed = [], []
    for row in queries:
        try:
            if from_dir:
                with open(os.path.join(from_dir, row["id"] + ".xml"), "rb") as handle:
                    data = handle.read()
            else:
                data = fetch(row["url"], timeout)
            items.extend(parse_rss(data, row["id"]))
        except FetchError as exc:
            failed.append({"source": row["id"], "why": str(exc)})
        except OSError:
            failed.append({"source": row["id"], "why": "no saved feed"})
    return items, failed


def collect_suppliers(address, timeout, from_dir=None):
    """The published supplier list, every page. Returns (records or None, failure or None)."""
    try:
        if from_dir:
            with open(os.path.join(from_dir, "ica_supplier_list.json"), "rb") as handle:
                records, _total = parse_suppliers(handle.read())
            return records, None
        records, offset = [], 0
        for _page in range(MAX_PAGES):
            page, total = parse_suppliers(fetch("%s&offset=%d" % (address, offset), timeout))
            records.extend(page)
            offset += len(page)
            if not page or offset >= total:
                break
        return records, None
    except FetchError as exc:
        return None, {"source": "ica_supplier_list", "why": str(exc)}
    except OSError:
        return None, {"source": "ica_supplier_list", "why": "no saved list"}


# ------------------------------------------------------------------- sorting

def bare_title(title, source):
    """A headline without the " - Publisher" tail a news feed adds. The publisher is not part of what was said."""
    text = title.strip()
    if source and text.lower().endswith(" - " + source.strip().lower()):
        text = text[: -len(source.strip()) - 3]
    return text


def title_key(title, source=""):
    """A stable key for a headline: the publisher tail and punctuation do not count."""
    text = WORD.sub(" ", bare_title(title, source).lower()).strip()
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def has(text, phrase):
    """A Latin phrase must stand as whole words. A Hebrew one may carry a prefix letter, so it is matched as written."""
    phrase = phrase.lower()
    if LATIN.search(phrase):
        return re.search(r"(?<![a-z0-9])%s(?![a-z0-9])" % re.escape(phrase), text) is not None
    return phrase in text


def marks(item, table):
    """What a headline holds: card names, agreed keywords, known noise. Read from its own words, never from its publisher."""
    text = ("%s %s" % (bare_title(item["title"], item.get("source") or ""), item.get("summary") or "")).lower()
    named = sorted(card for card, names in table["aliases"].items() if any(has(text, name) for name in names))
    tags = sorted(set(row["tag"] for row in table["keywords"] if has(text, row["phrase"])))
    groups = sorted(set(row["group"] for row in table["keywords"] if row["tag"] in tags and row["group"] in ("cash", "in_kind", "access")))
    return {"cards": named, "tags": tags, "groups": groups, "noise": any(has(text, row["phrase"]) for row in table["noise"])}


def watch_table(root):
    _h, keywords = kb.read_csv(root, "watch/keywords.csv")
    _h, noise = kb.read_csv(root, "watch/noise.csv")
    aliases = {}
    for card in kb.cards(root):
        names = [name for name in card["meta"].get("aliases", []) if name.strip()]
        if names:
            aliases[card["meta"]["id"]] = names
    return {"keywords": keywords, "noise": noise, "aliases": aliases}


def sort_items(items, table, state, today, limit):
    """Fold copies, drop what earlier weeks showed, and sort the rest into three piles. Returns (piles, counts, seen)."""
    raw_seen = state.get("seen") or {}
    if not isinstance(raw_seen, dict):
        raise ValueError("state.seen must be an object of key to date")
    seen = dict((str(key), str(value)) for key, value in raw_seen.items())
    groups = {}
    for item in items:
        groups.setdefault(title_key(item["title"], item.get("source") or ""), []).append(item)
    counts = {"received": len(items), "duplicates": len(items) - len(groups), "seen_before": 0, "old": 0, "fresh": 0}
    piles = {"named": [], "flagged": [], "rest": []}
    for key in sorted(groups):
        if key in seen:
            counts["seen_before"] += 1
            continue
        seen[key] = today.isoformat()
        item = max(groups[key], key=lambda row: (len(row.get("summary") or ""), row["title"], row.get("url") or ""))
        published = item.get("published") or ""
        if kb.ISO.match(published) and (today - dt.date.fromisoformat(published)).days > int(limit["news_days"]):
            counts["old"] += 1
            continue
        found = marks(item, table)
        row = dict(item, key=key, cards=found["cards"], tags=found["tags"], noise=found["noise"])
        pile = "rest" if found["noise"] else "named" if found["cards"] else "flagged" if found["groups"] else "rest"
        piles[pile].append(row)
        counts["fresh"] += 1
    for name in piles:
        # Newest first, and known noise at the bottom of its pile.
        piles[name].sort(key=lambda row: row["title"])
        piles[name].sort(key=lambda row: row.get("published") or "", reverse=True)
        piles[name].sort(key=lambda row: row["noise"])
    horizon = (today - dt.timedelta(days=int(limit["keep_seen_days"]))).isoformat()
    return piles, counts, dict((key, value) for key, value in seen.items() if value >= horizon)


def supplier_changes(rows, root, min_share, previous=None, today=None):
    """Names added to or removed from the published list since the copy in the knowledge base.

    A fetch that returns far fewer rows than the copy is a broken fetch, not a
    hundred suppliers leaving the list: it is reported as partial and no name
    is called removed.
    """
    _header, bundled = kb.read_csv(root, "offset/foreign-suppliers.csv")
    old = dict((kb.norm(row["name"]), row["name"]) for row in bundled)
    new = dict((kb.norm(row["company_name"]), row["company_name"].strip()) for row in rows)
    out = {"on_file": len(bundled), "today": len(rows), "partial": False, "added": [], "removed": [], "added_records": [], "first_seen": None}
    if len(rows) < float(min_share) * len(bundled):
        out["partial"] = True
        return out
    out["added"] = sorted(new[key] for key in new if key not in old)
    out["removed"] = sorted(old[key] for key in old if key not in new)
    # The published country and branch of a new name, as the dataset words them, for whoever adds the row.
    out["added_records"] = sorted(({"name": row["company_name"].strip(), "country": row.get("country") or "", "branch": row.get("branch") or ""}
                                   for row in rows if kb.norm(row["company_name"]) not in old), key=lambda row: (row["name"], row["branch"]))
    if out["added"] or out["removed"]:
        text = "|".join(["+" + name for name in out["added"]] + ["-" + name for name in out["removed"]])
        out["signature"] = hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]
        same = isinstance(previous, dict) and previous.get("signature") == out["signature"]
        out["first_seen"] = previous.get("first_seen") if same else today.isoformat()
    return out


# ------------------------------------------------------------------ markdown

def safe(text):
    """A headline as inert Markdown: no markup, no mention, no issue reference."""
    text = SPACE.sub(" ", str(text)).strip()
    text = text.replace("@", "(at)")
    text = re.sub(r"#(?=\d)", "No. ", text)
    text = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return re.sub(r"([\\`*_\[\]()|~])", r"\\\1", text)


def code_span(text):
    """An id inside backticks. A code span needs no escaping, only no backtick of its own."""
    return "`%s`" % SPACE.sub(" ", str(text)).replace("`", "'").strip()


def link(title, url):
    """A Markdown link when the address is a plain https address, the bare title otherwise."""
    parts = urllib.parse.urlsplit(url or "")
    if parts.scheme != "https" or not parts.hostname:
        return safe(title)
    address = url.replace("(", "%28").replace(")", "%29").replace(" ", "%20").replace("<", "%3C").replace(">", "%3E")
    return "[%s](%s)" % (safe(title), address)


def labels(lang):
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "watch_labels.json"), "r", encoding="utf-8") as handle:
        return json.load(handle)[lang]


def item_line(row, text):
    tail = [part for part in (row.get("published") or "", safe(row.get("source") or ""),
                              ", ".join(code_span(name) for name in row["cards"]), ", ".join(code_span(name) for name in row["tags"]),
                              text["noise"] if row["noise"] else "") if part]
    return "- %s%s" % (link(bare_title(row["title"], row.get("source") or ""), row.get("url") or ""), "  \n  " + " | ".join(tail) if tail else "")


def render_markdown(result, lang):
    text = labels(lang)
    counts = result["counts"]
    out = ["## %s" % text["title"].format(week=result["week"], today=result["today"]), "",
           text["counts"].format(received=counts["received"], queries=result["queries"], fresh=counts["fresh"], seen=counts["seen_before"],
                                 dup=counts["duplicates"], old=counts["old"]), "", "### %s" % text["ahead"], ""]
    if result["ahead"]:
        out.extend("- `%s`: %s (%s)" % (row["id"], row["date"], text["days_left"].format(n=row["days"])) for row in result["ahead"])
    else:
        out.append(text["ahead_none"])
    if result["behind"]:
        out.extend(["", "### %s" % text["behind"], ""])
        out.extend("- `%s`: %s" % (row["id"], row["date"]) for row in result["behind"])
    for pile in ("named", "flagged"):
        rows = result["piles"][pile]
        if rows:
            out.extend(["", "### %s" % text[pile].format(n=len(rows)), ""])
            out.extend(item_line(row, text) for row in rows)
    if not counts["fresh"]:
        out.extend(["", text["nothing"]])
    rest = result["piles"]["rest"]
    if rest:
        shown, used = [], sum(len(line) + 1 for line in out)
        for row in rest:
            line = item_line(row, text)
            if used + len(line) > ISSUE_BODY_LIMIT - 4000:
                break
            shown.append(line)
            used += len(line) + 1
        out.extend(["", "<details><summary>%s</summary>" % text["rest"].format(n=len(rest)), ""])
        out.extend(shown)
        if len(shown) < len(rest):
            out.extend(["", text["rest_more"].format(n=len(rest) - len(shown))])
        out.extend(["", "</details>"])
    changes = result["suppliers"]
    if changes is not None:
        out.extend(["", "### %s" % text["suppliers"].format(old=changes["on_file"], new=changes["today"]), ""])
        if changes["partial"]:
            out.append(text["suppliers_partial"])
        elif not changes["added"] and not changes["removed"]:
            out.append(text["suppliers_same"])
        else:
            if changes["first_seen"]:
                out.extend([text["suppliers_first"].format(date=changes["first_seen"]), ""])
            out.extend("- + %s (%s)" % (safe(row["name"]), safe(", ".join(part for part in (row["country"], row["branch"]) if part) or "-")) for row in changes["added_records"])
            out.extend("- - %s" % safe(name) for name in changes["removed"])
    if result["stale"]:
        out.extend(["", "### %s" % text["stale"].format(days=result["stale_after_days"], n=len(result["stale"])), ""])
        out.extend("- `%s`: %s" % (row["id"], row["verified_on"]) for row in result["stale"])
    if result["failed"]:
        out.extend(["", "### %s" % text["failed"].format(n=len(result["failed"])), ""])
        out.extend("- %s: %s" % (code_span(row["source"]), safe(row["why"])) for row in result["failed"])
    out.extend(["", "---", "", text["footer"], ""])
    return "\n".join(out)


def run(args):
    root = args.root or _paths.KNOWLEDGE
    errors, _warnings = kb.lint(root)
    if errors:
        print("The knowledge base fails its lint (%d errors). Fix it first: python3 tools/build.py" % len(errors), file=sys.stderr)
        return 1
    today = kb.day(args.today, "--today") if args.today else dt.datetime.now(dt.timezone.utc).date()
    todo = plan(root)
    limit = todo["settings"]
    items, failed = collect_feeds(todo["queries"], args.timeout, args.from_dir)
    state = {}
    if args.state and os.path.isfile(args.state):
        # A memory file that cannot be read must not stop the watch, this week or any later one: start fresh and say so.
        try:
            with open(args.state, "r", encoding="utf-8") as handle:
                state = json.load(handle)
            if not isinstance(state, dict) or not isinstance(state.get("seen") or {}, dict):
                raise ValueError("wrong shape")
        except (ValueError, OSError, UnicodeDecodeError):
            state = {}
            failed.append({"source": "state.json", "why": "last week's memory could not be read, so every headline counts as new"})
    piles, counts, seen = sort_items(items, watch_table(root), state, today, limit)
    changes = None
    if not args.no_suppliers:
        records, failure = collect_suppliers(limit["supplier_list_url"], args.timeout, args.from_dir)
        if failure:
            failed.append(failure)
        else:
            changes = supplier_changes(records, root, limit["supplier_list_min_share"], state.get("supplier_diff"), today)
    ahead, behind = kb.deadlines(root, today)
    stale = [{"id": card["meta"]["id"], "verified_on": card["meta"]["verified_on"]} for card in kb.cards(root)
             if (today - kb.day(card["meta"]["verified_on"], card["rel"])).days > int(limit["stale_after_days"]) and card["meta"].get("status") != "closed"]
    year, week, _weekday = today.isocalendar()
    result = {"today": today.isoformat(), "week": "%d-W%02d" % (year, week), "queries": len(todo["queries"]), "counts": counts, "piles": piles,
              "ahead": ahead, "behind": behind, "suppliers": changes, "stale": stale, "stale_after_days": int(limit["stale_after_days"]), "failed": failed}
    new_state = {"schema": 2, "last_run": today.isoformat(), "seen": seen}
    if changes is not None and changes.get("signature"):
        new_state["supplier_diff"] = {"signature": changes["signature"], "first_seen": changes["first_seen"]}
    elif (changes is None or changes["partial"]) and isinstance(state.get("supplier_diff"), dict):
        # Nothing was compared this week, so last week's finding still stands.
        new_state["supplier_diff"] = state["supplier_diff"]
    os.makedirs(args.out, exist_ok=True)
    written = {
        "digest.md": render_markdown(result, args.lang),
        "digest.json": json.dumps(result, ensure_ascii=False, indent=1, sort_keys=True) + "\n",
        "state.json": json.dumps(new_state, ensure_ascii=False, indent=1, sort_keys=True) + "\n",
        "title.txt": labels(args.lang)["title"].format(week=result["week"], today=result["today"]) + "\n",
    }
    for name, text in written.items():
        with open(os.path.join(args.out, name), "w", encoding="utf-8", newline="\n") as handle:
            handle.write(text)
    feeds_failed = len([row for row in failed if row["source"] != "ica_supplier_list"])
    print("%d queries, %d failed, %d headlines, %d new. Wrote %s" % (len(todo["queries"]), feeds_failed, counts["received"], counts["fresh"], ", ".join(sorted(written))))
    if todo["queries"] and feeds_failed == len(todo["queries"]):
        print("No feed could be reached. The issue says so, and this run fails so that somebody looks.", file=sys.stderr)
        return 2
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", required=True, help="folder for digest.md, digest.json, state.json and title.txt")
    parser.add_argument("--state", help="last week's state.json, if there is one")
    parser.add_argument("--lang", choices=("he", "en"), default="he")
    parser.add_argument("--today", help="YYYY-MM-DD (default: the system clock, UTC)")
    parser.add_argument("--timeout", type=int, default=20)
    parser.add_argument("--from-dir", help="read saved feeds from this folder instead of the network (tests)")
    parser.add_argument("--no-suppliers", action="store_true", help="skip the supplier list")
    parser.add_argument("--root", help="the knowledge folder (default: the repository's)")
    args = parser.parse_args(argv)
    try:
        return run(args)
    except (kb.KbError, ValueError) as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
