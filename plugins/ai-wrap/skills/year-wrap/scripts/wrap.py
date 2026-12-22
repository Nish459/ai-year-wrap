#!/usr/bin/env python3
"""Local helper for the year-wrap skill. Standard library only, no network.

  wrap.py scan --year 2026          list sessions worth a look, secrets masked
  wrap.py session ID                show one session, secrets masked
  wrap.py build cards.json out.html fill the page template
"""
import argparse, collections, datetime as dt, json, os, re, sys
from pathlib import Path

HOME = Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude")
KEYS = ["line", "build", "save", "silly", "rage", "battle", "claude", "type", "tip"]

MASKS = [
    (re.compile(r"-----BEGIN[^-]*-----.*?(-----END[^-]*-----|$)", re.S), "[key]"),
    (re.compile(r"(?i)\b([a-z][a-z0-9+.-]*://)[^\s/@]*@"), r"\1[login]@"),
    (re.compile(r"(?i)\b([\w-]*(?:password|passwd|pwd|secret|token|api[_-]?key|access[_-]?key|account[_-]?key)[\w-]*)[\"']?(\s*[:=]\s*|\s+is\s+)(\"[^\"]*\"|'[^']*'|[^\s,;]+)"), r"\1\2[hidden]"),
    (re.compile(r"(?i)\b(bearer|basic)\s+[\w.~+/=-]{8,}"), r"\1 [hidden]"),
    (re.compile(r"\beyJ[\w-]+\.[\w-]+\.[\w-]*"), "[token]"),
    (re.compile(r"\b(sk|pk|ghp|gho|ghs|github_pat|glpat|xox[a-z]|AKIA|AIza)[-_]?[\w-]{12,}"), "[key]"),
    (re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+"), "[email]"),
    (re.compile(r"\b\d{1,3}(?:\.\d{1,3}){3}\b"), "[ip]"),
    (re.compile(r"\b(?=[\w+/-]*\d)(?=[\w+/-]*[a-z])(?=[\w+/-]*[A-Z])[\w+/-]{28,}={0,2}"), "[long value]"),
]
SIGNALS = re.compile(r"(?i)still (?:not|failing|broken|getting|the same)|not working|doesn'?t work|does not work|again|why (?:is|does|are|did)|wrong|error|crash|deadlock|stuck|finally|it works|fixed|thank|are (?:these|they) (?:the )?same|build|create|deploy|wtf|omg|!!")


def mask(text):
    for pattern, to in MASKS:
        text = pattern.sub(to, text)
    return text


def lines(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            for row in f:
                try:
                    value = json.loads(row)
                except ValueError:
                    continue
                if isinstance(value, dict):
                    yield value
    except OSError:
        return


def when(value):
    try:
        if isinstance(value, (int, float)):
            return dt.datetime.fromtimestamp(value / 1000 if value > 1e11 else value)
        return dt.datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone().replace(tzinfo=None)
    except (ValueError, TypeError, AttributeError, OSError, OverflowError):
        return None


def text_of(row):
    """What a person or Claude wrote; tool output is left out."""
    message = row.get("message")
    content = message.get("content") if isinstance(message, dict) else None
    if isinstance(content, list):
        content = "\n".join(str(p.get("text", "")) for p in content if isinstance(p, dict) and p.get("type") == "text")
    return content.strip() if isinstance(content, str) else ""


def is_prompt(row, text):
    return (row.get("type") == "user" and text and not row.get("isMeta") and not row.get("isSidechain")
            and not text.startswith(("<", "[Request interrupted", "Caveat:", "This session is being continued")))


def transcripts():
    root = HOME / "projects"
    return sorted(root.glob("*/*.jsonl")) if root.is_dir() else []


def short(text, n):
    text = " ".join(mask(text).split())
    return text if len(text) <= n else text[:n] + "..."


def scan(year, limit):
    sessions = {}
    for path in transcripts():
        for row in lines(path):
            text, at = text_of(row), when(row.get("timestamp"))
            if at and at.year == year and is_prompt(row, text):
                sessions.setdefault(path.stem, []).append((at, text))
    with_transcript = set(sessions)
    seen = {(at.strftime("%Y%m%d%H%M"), t[:60]) for p in sessions.values() for at, t in p}
    for row in lines(HOME / "history.jsonl"):
        text, at = row.get("display"), when(row.get("timestamp"))
        if not (isinstance(text, str) and text.strip() and at and at.year == year) or text.startswith("/"):
            continue
        key = str(row.get("sessionId") or "prompts-" + at.strftime("%Y-%m-%d"))
        if key in with_transcript or (at.strftime("%Y%m%d%H%M"), text.strip()[:60]) in seen:
            continue
        sessions.setdefault(key, []).append((at, text.strip()))
    if not sessions:
        print(f"No Claude Code history for {year} in {HOME}.")
        return
    every = [at for p in sessions.values() for at, _ in p]
    print(f"Year {year}. First prompt {min(every):%d %b}, last {max(every):%d %b}. "
          f"{len(every)} prompts, {len(sessions)} sessions, {len({a.date() for a in every})} active days.")
    print("Only sessions marked [full] can be opened with the session command.\n")

    def score(item):
        prompts = item[1]
        return len(prompts) + 4 * sum(bool(SIGNALS.search(t)) for _, t in prompts)

    # Best sessions of every month, so one busy month cannot crowd out the rest.
    months = collections.defaultdict(list)
    for item in sorted(sessions.items(), key=score, reverse=True):
        months[min(a for a, _ in item[1]).month].append(item)
    picked = []
    while len(picked) < limit and any(months.values()):
        for m in sorted(months):
            if months[m] and len(picked) < limit:
                picked.append(months[m].pop(0))
    for sid, prompts in sorted(picked, key=lambda i: min(a for a, _ in i[1])):
        prompts.sort(key=lambda p: p[0])
        print(f"## {sid} {'[full]' if sid in with_transcript else '[prompts only]'} "
              f"{prompts[0][0]:%d %b %H:%M} to {prompts[-1][0]:%d %b %H:%M}, {len(prompts)} prompts")
        rest = [p for p in prompts[1:] if SIGNALS.search(p[1])] or prompts[1:]
        for at, text in [prompts[0]] + rest[:5]:
            print("- " + short(text, 220))
        print()


def session(sid, limit):
    match = [p for p in transcripts() if p.stem == sid] or [p for p in transcripts() if p.stem.startswith(sid)]
    if len(match) != 1:
        sys.exit("No single session matches that id.")
    parts = []
    for row in lines(match[0]):
        text = text_of(row)
        if is_prompt(row, text):
            parts.append("PERSON: " + short(text, 700))
        elif row.get("type") == "assistant" and text and not row.get("isSidechain"):
            parts.append("CLAUDE: " + short(text, 500))
    out = "\n".join(parts)
    if len(out) > limit:
        half = limit // 2
        out = out[:half] + "\n\n[... middle left out; use --limit to see more ...]\n\n" + out[-half:]
    print(out)


def build(src, dst):
    data = json.loads(Path(src).read_text(encoding="utf-8-sig"))
    cards = {}
    for key in KEYS:
        card = (data.get("cards") or {}).get(key) or {}
        big, small = str(card.get("big") or "").strip(), str(card.get("small") or "").strip()
        if big:
            cards[key] = [big[:140], small[:260]]
            joined = big + " " + small
            if mask(joined) != joined:
                print(f"Check the {key} card: it may contain something private.")
    if not cards:
        sys.exit("cards.json has no cards.")
    out = {"year": int(data.get("year") or dt.date.today().year), "name": str(data.get("name") or "")[:30], "cards": cards}
    blob = json.dumps(out, ensure_ascii=False).replace("<", "\\u003c")
    page = (Path(__file__).resolve().parent.parent / "assets" / "wrap.html").read_text(encoding="utf-8")
    head, rest = page.split('<script id="wrap-data" type="application/json">', 1)
    page = head + '<script id="wrap-data" type="application/json">' + blob + rest[rest.index("</script>"):]
    Path(dst).write_text(page, encoding="utf-8")
    print(f"Saved {Path(dst).resolve()} with {len(cards)} cards.")


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("scan"); a.add_argument("--year", type=int, default=dt.date.today().year); a.add_argument("--limit", type=int, default=40)
    b = sub.add_parser("session"); b.add_argument("id"); b.add_argument("--limit", type=int, default=16000)
    c = sub.add_parser("build"); c.add_argument("cards"); c.add_argument("out")
    o = ap.parse_args()
    if o.cmd == "scan": scan(o.year, o.limit)
    elif o.cmd == "session": session(o.id, o.limit)
    else: build(o.cards, o.out)


if __name__ == "__main__":
    main()
