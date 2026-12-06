"""Offline checks for the awesome-enterprise-mcp README (standard library only)."""
from __future__ import annotations

import argparse
import difflib
import html as htmllib
import http.client
import json
import os
import re
import ssl
import sys
import urllib.error
import urllib.request
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import NamedTuple
from urllib.parse import unquote, urlsplit

MARKER = "<!-- mcp-gateways-check -->"

ENTRY_RE = re.compile(r"^- \[(?P<name>[^\]]+)\]\((?P<url>https://[^\s)]+)\) - (?P<desc>.+)$")
HEADING_RE = re.compile(r"^(#{2,3})\s+(?P<title>.+?)\s*$")
# Any bullet that opens with a link, in any list style: "- [", "* [", "  + [", "- **[".
BULLET_LINK_RE = re.compile(r"^\s*[-*+]\s+(\*\*)?\[")
ANCHOR_BULLET_RE = re.compile(r"^\s*[-*+]\s+(\*\*)?\[[^\]]*\]\(#")
LINK_TARGET_RE = re.compile(r"\]\([^)\s]*\)")

MARKETING_WORDS = [
    "best-in-class", "cutting-edge", "seamless", "seamlessly", "revolutionary",
    "world-class", "game-changing", "powerful", "robust", "blazing",
    "unparalleled", "industry-leading",
]
MARKETING_RE = re.compile(
    r"(?<![\w-])(" + "|".join(re.escape(w) for w in MARKETING_WORDS) + r")(?![\w-])", re.IGNORECASE
)
BANNED_RE = re.compile(r"\b(independen\w*|neutral\w*|unbiased|vendor-neutral|impartial\w*)\b", re.IGNORECASE)

MAX_DESC = 200


@dataclass(frozen=True)
class Problem:
    level: str  # "error" or "warning"
    line: int | None
    message: str


@dataclass(frozen=True)
class Entry:
    section: str
    name: str
    url: str
    description: str
    line: int


def _style_hits(line: str) -> list[str]:
    hits = []
    if "—" in line:
        hits.append("em dash")
    if "–" in line:
        hits.append("en dash")
    for m in BANNED_RE.finditer(line):
        hits.append(f"banned word '{m.group(0)}'")
    for m in MARKETING_RE.finditer(line):
        hits.append(f"marketing word '{m.group(0)}'")
    return hits


def style_problems(text: str) -> list[str]:
    out = []
    for n, line in enumerate(text.splitlines(), 1):
        out.extend(f"line {n}: {h}" for h in _style_hits(line))
    return out


def _walk(md: str):
    """Yield (line_no, line, section) for each line; section is the nearest ##/### heading."""
    section = ""
    for n, line in enumerate(md.splitlines(), 1):
        m = HEADING_RE.match(line)
        if m:
            section = m.group("title")
        yield n, line, section


def _is_contents(section: str) -> bool:
    return section.strip().casefold() == "contents"


def parse_entries(md: str) -> list[Entry]:
    entries = []
    for n, line, section in _walk(md):
        if _is_contents(section):
            continue
        m = ENTRY_RE.match(line)
        if m:
            entries.append(Entry(section, m.group("name"), m.group("url"), m.group("desc"), n))
    return entries


def format_problems(md: str) -> list[Problem]:
    out = []
    for n, line, section in _walk(md):
        if _is_contents(section) or not BULLET_LINK_RE.match(line):
            continue
        if ANCHOR_BULLET_RE.match(line):
            continue
        m = ENTRY_RE.match(line)
        if not m:
            out.append(Problem("error", n, "Entry must look like `- [Name](https://url) - Description.`"))
            continue
        desc = m.group("desc")
        if not (desc[0].isupper() or desc[0].isdigit()):
            out.append(Problem("error", n, "Description must start with an uppercase letter or digit."))
        if not desc.endswith("."):
            out.append(Problem("error", n, "Description must end with a period."))
        if len(desc) > MAX_DESC:
            out.append(Problem("error", n, f"Description is {len(desc)} characters; the limit is {MAX_DESC}."))
        for hit in _style_hits(f"{m.group('name')} {desc}"):
            out.append(Problem("error", n, f"Style: {hit}."))
    return out


def order_problems(entries) -> list[Problem]:
    out = []
    for prev, cur in zip(entries, entries[1:]):
        if prev.section == cur.section and prev.name.casefold() > cur.name.casefold():
            out.append(Problem(
                "error", cur.line,
                f"'{cur.name}' must come before '{prev.name}' (entries are alphabetical within a section).",
            ))
    return out


def normalize_url(url: str) -> str:
    u = re.sub(r"^[a-zA-Z][a-zA-Z0-9+.-]*://", "", url.strip())
    u = re.split(r"[?#]", u, maxsplit=1)[0]
    host, sep, path = u.partition("/")
    host = host.lower()
    if host.startswith("www."):
        host = host[4:]
    return (host + sep + path).rstrip("/")


def duplicate_problems(entries) -> list[Problem]:
    out = []
    seen_urls: dict[str, Entry] = {}
    seen_names: dict[str, Entry] = {}
    for e in entries:
        key = normalize_url(e.url)
        if key in seen_urls:
            out.append(Problem("error", e.line, f"Duplicate URL: same as '{seen_urls[key].name}' on line {seen_urls[key].line}."))
        else:
            seen_urls[key] = e
        nkey = e.name.casefold()
        if nkey in seen_names:
            out.append(Problem("error", e.line, f"Duplicate name: same as the entry on line {seen_names[nkey].line}."))
        else:
            seen_names[nkey] = e
    return out


def added_line_problems(base_md: str, head_md: str) -> list[Problem]:
    """Style checks on every line the head adds to the base, not only on entries.

    Entry lines are left out because format_problems already checks their name and
    description. Link targets are dropped, so a word inside a URL is not flagged.
    """
    base_lines, head_lines = base_md.splitlines(), head_md.splitlines()
    out = []
    matcher = difflib.SequenceMatcher(None, base_lines, head_lines, autojunk=False)
    for tag, _i1, _i2, j1, j2 in matcher.get_opcodes():
        if tag not in ("insert", "replace"):
            continue
        for n in range(j1, j2):
            line = head_lines[n]
            if ENTRY_RE.match(line):
                continue
            for hit in _style_hits(LINK_TARGET_RE.sub("]", line)):
                out.append(Problem("error", n + 1, f"Style: {hit}."))
    return out


def changed_entries(base_md: str, head_md: str) -> list[Entry]:
    base = {(e.name, e.url, e.description) for e in parse_entries(base_md)}
    return [e for e in parse_entries(head_md) if (e.name, e.url, e.description) not in base]


def load_known_warnings(path: str) -> set[str]:
    """URLs whose warnings were confirmed by hand: one per line; lines starting with # are comments."""
    with open(path, encoding="utf-8") as f:
        return {line.strip() for line in f if line.strip() and not line.lstrip().startswith("#")}


def split_known(problems, known_urls) -> tuple[list[Problem], list[Problem]]:
    """Move warnings about known URLs out of the counted problems. Errors always count."""
    counted, known = [], []
    for p in problems:
        if p.level == "warning" and any(p.message.startswith(u + ": ") for u in known_urls):
            known.append(p)
        else:
            counted.append(p)
    return counted, known


def _known_lines(known) -> list[str]:
    if not known:
        return []
    lines = ["", "Known warnings, confirmed by hand and not counted:", ""]
    lines += [f"- line {p.line}: {p.message}" if p.line is not None else f"- {p.message}" for p in known]
    return lines


def render_report(problems, known=()) -> str:
    lines = [MARKER, "", "## MCP Gateways check", ""]
    if not problems:
        lines.append("No problems found.")
        lines += _known_lines(known)
        return "\n".join(lines) + "\n"
    ordered = sorted(problems, key=lambda p: p.level != "error")
    for p in ordered:
        where = f"line {p.line}" if p.line is not None else "general"
        if p.level == "error":
            lines.append(f"- **Error**, {where}: {p.message}")
        else:
            lines.append(f"- Warning, {where}: {p.message}")
    lines += ["", "Problems marked Error must be fixed before merging. Warnings are checked by a maintainer."]
    lines += _known_lines(known)
    return "\n".join(lines) + "\n"


OWN_PREFIX = "https://github.com/mcp-gateways/"
USER_AGENT = "mcp-gateways-link-check/1.0"
MIN_STARS = 100
MAX_IDLE_DAYS = 365
MAX_BYTES = 2_000_000


class FetchResult(NamedTuple):
    status: int
    body: str


class ApiError(Exception):
    def __init__(self, status: int):
        super().__init__(f"GitHub API returned {status}")
        self.status = status


_SCRIPT_STYLE_RE = re.compile(r"<(script|style)\b[^>]*>.*?</\1\s*>", re.IGNORECASE | re.DOTALL)
_TAG_RE = re.compile(r"<[^>]*>")
_ATTR_RE = re.compile(
    r"""(?<![\w-])(?:id|name)\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s>"']+))""", re.IGNORECASE
)


def page_text(html: str) -> str:
    text = _TAG_RE.sub(" ", _SCRIPT_STYLE_RE.sub(" ", html))
    return re.sub(r"\s+", " ", htmllib.unescape(text)).strip().casefold()


def _has_anchor(body: str, anchor: str) -> bool:
    wanted = {anchor, "user-content-" + anchor}
    for tag in _TAG_RE.findall(_SCRIPT_STYLE_RE.sub(" ", body)):
        for m in _ATTR_RE.finditer(tag):
            if (m.group(1) or m.group(2) or m.group(3) or "") in wanted:
                return True
    return False


def _text_fragment_parts(fragment: str) -> list[str]:
    value = fragment.split("text=", 1)[1].split("&", 1)[0]
    parts = []
    for part in value.split(","):
        if part.endswith("-") and not part.startswith("-"):
            part = part[:-1]
        elif part.startswith("-") and not part.endswith("-"):
            part = part[1:]
        elif part.startswith("-") and part.endswith("-") and len(part) > 1:
            part = part[1:-1]
        part = unquote(part).casefold().strip()
        if part:
            parts.append(part)
    return parts


class TLSHandshakeError(OSError):
    """The checker's own TLS handshake failed (for example a protocol version mismatch)."""


def _is_tls_failure(e: BaseException) -> bool:
    if isinstance(e, (TLSHandshakeError, ssl.SSLError)):
        return True
    return isinstance(e, urllib.error.URLError) and isinstance(e.reason, ssl.SSLError)


def check_url(url: str, fetch) -> list[Problem]:
    base, _, fragment = url.partition("#")
    try:
        result = fetch(base)
    except (OSError, http.client.HTTPException) as e:
        if _is_tls_failure(e):
            # A TLS mismatch between this checker and the site is not a broken link;
            # a browser usually loads the page, so a person confirms it.
            return [Problem("warning", None, f"{url}: TLS handshake failed in the automated check ({e}); "
                                             "the page may load in a browser, so confirm it by hand.")]
        return [Problem("error", None, f"{url}: could not load ({e!r}).")]
    if 300 <= result.status < 400:
        return [Problem("warning", None, f"{url}: redirect not followed (status {result.status}); confirm by hand.")]
    if result.status in (403, 429) or result.status >= 500:
        return [Problem("warning", None, f"{url}: site refused or failed the automated check (status {result.status}); confirm by hand.")]
    if result.status >= 400:
        return [Problem("error", None, f"{url}: returned HTTP {result.status}.")]
    if not fragment:
        return []
    if fragment.startswith(":~:text="):
        text = page_text(result.body)
        parts = _text_fragment_parts(fragment)
        if parts and all(re.sub(r"\s+", " ", p) in text for p in parts):
            return []
        return [Problem("warning", None, f"{url}: text fragment not found in the page source; the page may render with JavaScript, so check it by hand.")]
    if _has_anchor(result.body, unquote(fragment)):
        return []
    return [Problem("warning", None, f"{url}: anchor '#{fragment}' not found in the page source; the page may render with JavaScript, so check it by hand.")]


def check_github_repo(url: str, api, now: datetime) -> list[Problem]:
    m = re.match(r"^https://github\.com/([^/\s#?]+)/([^/\s#?]+)/?(?:[#?].*)?$", url)
    if not m:
        return []
    owner, name = m.group(1), m.group(2)
    try:
        data = api(f"/repos/{owner}/{name}")
    except ApiError as e:
        return [Problem("warning", None, f"{url}: could not check the repository (GitHub API {e.status}).")]
    out = []
    if data.get("archived"):
        out.append(Problem("error", None, f"{url}: repository is archived."))
    pushed = data.get("pushed_at")
    if pushed:
        age = (now - datetime.fromisoformat(pushed.replace("Z", "+00:00"))).days
        if age > MAX_IDLE_DAYS:
            out.append(Problem("error", None, f"{url}: last push was {age} days ago; the limit is {MAX_IDLE_DAYS}."))
    stars = data.get("stargazers_count", 0)
    if stars < MIN_STARS:
        out.append(Problem("error", None, f"{url}: {stars} stars; the minimum is {MIN_STARS}."))
    return out


def review(head_md: str, base_md: str | None, fetch, api, now: datetime, network: bool = True) -> list[Problem]:
    entries = parse_entries(head_md)
    problems = format_problems(head_md) + order_problems(entries) + duplicate_problems(entries)
    if base_md is not None:
        problems += added_line_problems(base_md, head_md)
    if not network:
        return problems
    targets = changed_entries(base_md, head_md) if base_md is not None else entries
    for e in targets:
        if e.url.startswith(OWN_PREFIX):
            continue
        found = check_url(e.url, fetch) + check_github_repo(e.url, api, now)
        problems += [Problem(p.level, e.line, p.message) for p in found]
    return problems


class _Redirect308Handler(urllib.request.HTTPRedirectHandler):
    """Follow 308 like 307 (Python before 3.11 does not)."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if code == 308:
            code = 307
        return super().redirect_request(req, fp, code, msg, headers, newurl)

    http_error_308 = urllib.request.HTTPRedirectHandler.http_error_302


def http_fetch(url: str) -> FetchResult:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    opener = urllib.request.build_opener(_Redirect308Handler)
    try:
        with opener.open(req, timeout=20) as resp:
            body = resp.read(MAX_BYTES).decode("utf-8", "replace")
            return FetchResult(resp.status, body)
    except urllib.error.HTTPError as e:
        return FetchResult(e.code, "")
    except urllib.error.URLError as e:
        if isinstance(e.reason, ssl.SSLError):
            raise TLSHandshakeError(str(e.reason)) from e
        raise OSError(str(e)) from e
    except ssl.SSLError as e:
        raise TLSHandshakeError(str(e)) from e
    except (ValueError, http.client.HTTPException) as e:
        raise OSError(str(e)) from e


def github_api(path: str) -> dict:
    headers = {"User-Agent": USER_AGENT, "Accept": "application/vnd.github+json"}
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request("https://api.github.com" + path, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return json.loads(resp.read(MAX_BYTES).decode("utf-8"))
    except urllib.error.HTTPError as e:
        raise ApiError(e.code) from e
    except (urllib.error.URLError, ValueError, OSError, http.client.HTTPException) as e:
        raise ApiError(0) from e


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description="Check the awesome-enterprise-mcp README.")
    ap.add_argument("readme")
    ap.add_argument("--base", help="base README; only entries changed from it get network checks")
    ap.add_argument("--offline", action="store_true", help="skip network checks")
    ap.add_argument("--report", help="write the report (with marker) to this file")
    ap.add_argument("--known-warnings", help="file of URLs whose warnings were confirmed by hand and are not counted")
    args = ap.parse_args(argv)
    with open(args.readme, encoding="utf-8") as f:
        head = f.read()
    base = None
    if args.base:
        with open(args.base, encoding="utf-8") as f:
            base = f.read()
    problems = review(head, base, http_fetch, github_api, datetime.now(timezone.utc), network=not args.offline)
    known: list[Problem] = []
    if args.known_warnings:
        problems, known = split_known(problems, load_known_warnings(args.known_warnings))
    report = render_report(problems, known)
    print(report)
    if args.report:
        with open(args.report, "w", encoding="utf-8") as f:
            f.write(report)
    return 1 if any(p.level == "error" for p in problems) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
