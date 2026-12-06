from __future__ import annotations

import contextlib
import http.client
import io
import os
import socket
import ssl
import tempfile
import urllib.error
import urllib.request
import unittest
from datetime import datetime, timezone

from check import (
    MARKER,
    OWN_PREFIX,
    _Redirect308Handler,
    ApiError,
    added_line_problems,
    FetchResult,
    Problem,
    TLSHandshakeError,
    changed_entries,
    check_github_repo,
    check_url,
    duplicate_problems,
    format_problems,
    load_known_warnings,
    main,
    normalize_url,
    order_problems,
    page_text,
    http_fetch,
    parse_entries,
    render_report,
    review,
    split_known,
    style_problems,
)

GOOD = "# Awesome\n\n## Contents\n\n- [Gateways](#gateways)\n\n## Gateways\n\n- [Alpha](https://alpha.dev/docs) - Proxies MCP traffic.\n- [beta](https://beta.io) - Holds upstream credentials.\n"

NOW = datetime(2026, 12, 6, tzinfo=timezone.utc)


def fake(status=200, body=""):
    return lambda url: FetchResult(status, body)


def repo(**kw):
    d = {"archived": False, "pushed_at": "2026-11-01T00:00:00Z", "stargazers_count": 500}
    d.update(kw)
    return lambda path: d


class CheckTests(unittest.TestCase):
    def test_good_file_has_no_offline_problems(self):
        entries = parse_entries(GOOD)
        self.assertEqual([e.name for e in entries], ["Alpha", "beta"])
        self.assertEqual(entries[0].section, "Gateways")
        self.assertEqual(entries[0].line, 9)
        self.assertEqual(format_problems(GOOD) + order_problems(entries) + duplicate_problems(entries), [])

    def test_bad_format_is_error_with_line(self):
        md = GOOD + "- [Gamma](https://g.io): no dash separator\n"
        p = format_problems(md)
        self.assertEqual((p[0].level, p[0].line), ("error", 11))

    def test_description_rules(self):
        for desc in ["lowercase start.", "No period", "A" * 201 + ".", "A seamless gateway.", "Fast — really."]:
            self.assertTrue(format_problems(f"## G\n\n- [X](https://x.io) - {desc}\n"), desc)

    def test_other_bullet_styles_are_errors(self):
        for line in [
            "* [X](https://x.io) - A seamless gateway.",
            "+ [X](https://x.io) - A gateway.",
            "  - [X](https://x.io) - A gateway.",
            "- **[X](https://x.io)** - A gateway.",
            "- [X](https://x.io): a gateway",
        ]:
            p = format_problems(f"## G\n\n{line}\n")
            self.assertEqual([(x.level, x.line) for x in p], [("error", 3)], line)
            self.assertIn("Entry must look like", p[0].message)

    def test_anchor_bullets_and_contents_are_skipped(self):
        md = "## Contents\n\n* [G](#g)\n  - [H](#h)\n\n## G\n\n- **[Top](#g)**\n  * [Back](#contents)\n"
        self.assertEqual(format_problems(md), [])

    def test_added_lines_get_style_checks(self):
        head = GOOD + "\nA seamless and independent list \u2014 see [docs](https://robust.io/powerful).\n"
        p = added_line_problems(GOOD, head)
        self.assertEqual({x.line for x in p}, {12})
        self.assertEqual(
            sorted(x.message for x in p),
            ["Style: banned word 'independent'.", "Style: em dash.", "Style: marketing word 'seamless'."],
        )

    def test_added_line_checks_skip_entries_and_unchanged_lines(self):
        base = GOOD + "A powerful line that was already here.\n"
        head = base + "- [Gamma](https://gamma.io) - A powerful gateway.\n"
        self.assertEqual(added_line_problems(base, head), [])
        p = review(head, base, fake(), lambda p: {}, NOW, network=False)
        self.assertEqual([(x.level, x.line) for x in p], [("error", 12)])

    def test_review_runs_added_line_checks_only_with_base(self):
        head = GOOD + "\nIntro text with an en dash \u2013 here.\n"
        self.assertEqual(review(head, None, fake(), lambda p: {}, NOW, network=False), [])
        p = review(head, GOOD, fake(), lambda p: {}, NOW, network=False)
        self.assertEqual([(x.level, x.line, x.message) for x in p], [("error", 12, "Style: en dash.")])

    def test_style_ignores_url(self):
        url = "https://independent-gateway.io/docs/powerful-search"
        self.assertEqual(format_problems(f"## G\n\n- [X]({url}) - A gateway.\n"), [])
        self.assertTrue(format_problems(f"## G\n\n- [X]({url}) - A powerful gateway.\n"))

    def test_out_of_order_is_error(self):
        md = "## G\n\n- [beta](https://b.io) - B.\n- [Alpha](https://a.io) - A.\n"
        self.assertEqual(order_problems(parse_entries(md))[0].level, "error")

    def test_duplicate_url_variants(self):
        self.assertEqual(normalize_url("http://www.Example.com/x/"), normalize_url("https://example.com/x"))
        md = "## A\n\n- [One](https://www.example.com/x/) - A.\n\n## B\n\n- [Two](https://example.com/x) - B.\n"
        self.assertEqual(len(duplicate_problems(parse_entries(md))), 1)

    def test_duplicate_name_case_insensitive(self):
        md = "## A\n\n- [Kong](https://a.io) - A.\n\n## B\n\n- [kong](https://b.io) - B.\n"
        self.assertEqual(len(duplicate_problems(parse_entries(md))), 1)

    def test_banned_words(self):
        for w in ["An independent list", "independently tested", "vendor-neutral", "neutrality", "unbiased", "impartial"]:
            self.assertTrue(style_problems(w), w)

    def test_style_reports_line_numbers(self):
        self.assertIn("line 2", style_problems("fine\nBest-in-class thing\n")[0])

    def test_changed_entries(self):
        head = GOOD + "- [Gamma](https://g.io) - New.\n"
        self.assertEqual([e.name for e in changed_entries(GOOD, head)], ["Gamma"])

    def test_report(self):
        self.assertTrue(render_report([]).startswith(MARKER))
        self.assertIn("No problems found", render_report([]))
        r = render_report([Problem("warning", 3, "w"), Problem("error", 9, "e")])
        self.assertLess(r.index("line 9"), r.index("line 3"))

    def test_page_text(self):
        self.assertEqual(page_text("<p>A &amp;  <b>B</b>\n C</p>"), "a & b c")

    def test_http_status_levels(self):
        self.assertEqual(check_url("https://x.io/a", fake(404))[0].level, "error")
        self.assertEqual(check_url("https://x.io/a", fake(410))[0].level, "error")
        for status in (403, 429, 503):
            p = check_url("https://x.io/a", fake(status))
            self.assertEqual(p[0].level, "warning", status)
            self.assertIn(f"site refused or failed the automated check (status {status}); confirm by hand", p[0].message)

    def test_unfollowed_redirect_is_warning(self):
        for status in (301, 308):
            p = check_url("https://x.io/a#frag", fake(status))
            self.assertEqual(p[0].level, "warning", status)
            self.assertIn(f"redirect not followed (status {status}); confirm by hand", p[0].message)

    def test_redirect_handler_follows_308(self):
        req = urllib.request.Request("https://x.io/old")
        new = _Redirect308Handler().redirect_request(req, None, 308, "Permanent Redirect", {}, "https://x.io/new")
        self.assertEqual(new.full_url, "https://x.io/new")

    def test_http_client_exception_is_error(self):
        def boom(url):
            raise http.client.IncompleteRead(b"")
        p = check_url("https://x.io", boom)
        self.assertEqual((p[0].level, "could not load" in p[0].message), ("error", True))

    def test_data_id_is_not_an_anchor(self):
        for body in ['<div data-id="install">', '<meta name="install">'.replace("meta name", "meta data-name"),
                     '<script>var s = \'<a id="install">\'</script>']:
            self.assertEqual(check_url("https://x.io#install", fake(body=body))[0].level, "warning", body)

    def test_empty_text_fragment_is_warning(self):
        for frag in ("#:~:text=", "#:~:text=,"):
            self.assertEqual(check_url("https://x.io" + frag, fake(body="<p>hi</p>"))[0].level, "warning", frag)

    def test_text_only_in_script_is_not_found(self):
        html = "<p>hi</p><script>var t = 'Single sign-on';</script><style>.a{}</style>"
        p = check_url("https://x.io#:~:text=Single%20sign-on", fake(body=html))
        self.assertIn("may render with JavaScript", p[0].message)
        self.assertEqual(page_text("<p>a</p><script>b</script><style>c</style>d"), "a d")

    def test_tls_handshake_failure_is_warning_not_error(self):
        alert = "[SSL: TLSV1_ALERT_PROTOCOL_VERSION] tlsv1 alert protocol version"
        for exc in (ssl.SSLError(alert), urllib.error.URLError(ssl.SSLError(alert)), TLSHandshakeError(alert)):
            def boom(url, exc=exc):
                raise exc
            p = check_url("https://x.io/pricing#:~:text=Free", boom)
            self.assertEqual([x.level for x in p], ["warning"], repr(exc))
            self.assertIn("TLS handshake failed", p[0].message)

    def test_dns_and_refused_connections_stay_errors(self):
        for reason in (socket.gaierror(8, "nodename nor servname provided"), ConnectionRefusedError(61, "refused")):
            def boom(url, reason=reason):
                raise urllib.error.URLError(reason)
            p = check_url("https://x.io", boom)
            self.assertEqual((p[0].level, "could not load" in p[0].message), ("error", True), repr(reason))

    def test_http_fetch_labels_tls_failures(self):
        class Opener:
            def __init__(self, exc):
                self.exc = exc

            def open(self, req, timeout):
                raise self.exc

        saved = urllib.request.build_opener
        try:
            urllib.request.build_opener = lambda *h: Opener(urllib.error.URLError(ssl.SSLError("tlsv1 alert")))
            with self.assertRaises(TLSHandshakeError):
                http_fetch("https://x.io")
            urllib.request.build_opener = lambda *h: Opener(urllib.error.URLError(ConnectionRefusedError(61, "refused")))
            with self.assertRaises(OSError) as ctx:
                http_fetch("https://x.io")
            self.assertNotIsInstance(ctx.exception, TLSHandshakeError)
        finally:
            urllib.request.build_opener = saved

    def test_network_failure_is_error(self):
        def boom(url):
            raise OSError("timeout")
        self.assertIn("could not load", check_url("https://x.io", boom)[0].message)

    def test_fetch_gets_url_without_fragment(self):
        seen = []
        check_url("https://x.io/p#a", lambda u: seen.append(u) or FetchResult(200, '<a id="a">'))
        self.assertEqual(seen, ["https://x.io/p"])

    def test_anchor_found_including_github_prefix(self):
        self.assertEqual(check_url("https://x.io#install", fake(body='<h2 id="install">')), [])
        self.assertEqual(check_url("https://github.com/o/r#install", fake(body='<a id="user-content-install">')), [])
        self.assertEqual(check_url("https://x.io#top", fake(body="<a name='top'>")), [])

    def test_missing_anchor_is_warning(self):
        self.assertEqual(check_url("https://x.io#nope", fake(body="<p>hi</p>"))[0].level, "warning")

    def test_text_fragment_found_across_tags(self):
        html = "<p>Single sign-on with <b>SAML</b></p>"
        self.assertEqual(check_url("https://x.io#:~:text=Single%20sign%2Don%20with%20SAML", fake(body=html)), [])
        self.assertEqual(check_url("https://x.io#:~:text=Single%20sign,SAML", fake(body=html)), [])
        self.assertEqual(check_url("https://x.io#:~:text=Single-,sign,-on", fake(body=html)), [])

    def test_missing_text_fragment_is_warning(self):
        p = check_url("https://x.io#:~:text=not%20here", fake(body="<div id=root></div>"))
        self.assertEqual(p[0].level, "warning")
        self.assertIn("may render with JavaScript", p[0].message)

    def test_github_repo_rules(self):
        self.assertEqual(check_github_repo("https://github.com/o/r", repo(), NOW), [])
        for kw in [{"archived": True}, {"pushed_at": "2025-10-01T00:00:00Z"}, {"stargazers_count": 99}]:
            self.assertEqual(check_github_repo("https://github.com/o/r", repo(**kw), NOW)[0].level, "error", kw)

    def test_only_repo_root_urls_checked(self):
        calls = []
        api = lambda p: calls.append(p) or {}
        check_github_repo("https://github.com/o/r/blob/main/x.md", api, NOW)
        check_github_repo("https://github.com/o", api, NOW)
        self.assertEqual(calls, [])
        self.assertEqual(check_github_repo("https://github.com/o/r/", repo(archived=True), NOW)[0].level, "error")

    def test_github_api_error_is_warning(self):
        def api(p):
            raise ApiError(403)
        p = check_github_repo("https://github.com/o/r", api, NOW)
        self.assertEqual((p[0].level, "could not check" in p[0].message), ("warning", True))

    def test_review_checks_links_only_for_changed_entries_and_skips_own_org(self):
        fetched = []
        f = lambda u: fetched.append(u) or FetchResult(200, "")
        base = "## G\n\n- [Alpha](https://alpha.dev) - A.\n"
        head = base + "- [Beta](https://beta.dev) - B.\n- [List](" + OWN_PREFIX + "x) - L.\n"
        review(head, base, f, lambda p: {}, NOW)
        self.assertEqual(fetched, ["https://beta.dev"])

    def test_review_without_base_checks_all_and_offline_checks_none(self):
        fetched = []
        f = lambda u: fetched.append(u) or FetchResult(200, "")
        review(GOOD, None, f, lambda p: {}, NOW)
        self.assertEqual(fetched, ["https://alpha.dev/docs", "https://beta.io"])
        fetched.clear()
        self.assertEqual(review(GOOD, None, f, lambda p: {}, NOW, network=False), [])
        self.assertEqual(fetched, [])

    def test_review_reports_offline_problems_with_entry_line(self):
        bad = GOOD.replace("Alpha", "Zed")
        p = review(bad, None, fake(), lambda p: {}, NOW, network=False)
        self.assertEqual([x.level for x in p], ["error"])

    def test_known_warnings_are_listed_but_not_counted(self):
        url = "https://refuses.example/docs"
        problems = [
            Problem("warning", 9, f"{url}: site refused or failed the automated check (status 403); confirm by hand."),
            Problem("error", 9, f"{url}: returned HTTP 404."),
            Problem("warning", 10, "https://other.example: site refused or failed the automated check (status 403); confirm by hand."),
            Problem("warning", 11, f"{url}/deeper: site refused or failed the automated check (status 403); confirm by hand."),
        ]
        counted, known = split_known(problems, {url})
        self.assertEqual(known, problems[:1])
        self.assertEqual(counted, problems[1:])
        report = render_report([], known)
        self.assertIn("\nNo problems found.\n", report)
        self.assertIn("Known warnings, confirmed by hand and not counted:", report)
        self.assertIn(f"- line 9: {url}: site refused", report)

    def test_load_known_warnings_skips_comments_and_blanks(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "known.txt")
            with open(path, "w") as f:
                f.write("# comment\n\nhttps://a.example/x\n  https://b.example/#y  \n")
            self.assertEqual(load_known_warnings(path), {"https://a.example/x", "https://b.example/#y"})

    def test_hub_known_warnings_file_lists_readme_links(self):
        here = os.path.dirname(os.path.abspath(__file__))
        known = load_known_warnings(os.path.join(here, "..", "known-warnings.txt"))
        with open(os.path.join(here, "..", "..", "README.md"), encoding="utf-8") as f:
            urls = {e.url for e in parse_entries(f.read())}
        self.assertEqual(len(known), 3)
        self.assertLessEqual(known, urls)

    def test_main_known_warnings_keep_report_clean(self):
        url = "https://refuses.example/docs"
        md = f"## G\n\n- [Alpha]({url}) - A gateway.\n"
        with tempfile.TemporaryDirectory() as d:
            readme, known, out = (os.path.join(d, n) for n in ("README.md", "known.txt", "out.md"))
            with open(readme, "w") as f:
                f.write(md)
            with open(known, "w") as f:
                f.write(url + "\n")
            import check
            saved = check.http_fetch, check.github_api
            check.http_fetch = fake(403)
            check.github_api = lambda p: {}
            try:
                with contextlib.redirect_stdout(io.StringIO()):
                    self.assertEqual(main([readme, "--report", out]), 0)
                    with open(out) as f:
                        self.assertNotIn("No problems found", f.read())
                    self.assertEqual(main([readme, "--known-warnings", known, "--report", out]), 0)
            finally:
                check.http_fetch, check.github_api = saved
            with open(out) as f:
                text = f.read()
            self.assertIn("\nNo problems found.\n", text)
            self.assertIn("Known warnings", text)

    def test_main_exit_codes(self):
        bad = GOOD.replace("[Alpha]", "[Zed]")
        with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(io.StringIO()):
            good_path, bad_path, out = (os.path.join(d, n) for n in ("good.md", "bad.md", "out.md"))
            for path, text in ((good_path, GOOD), (bad_path, bad)):
                with open(path, "w") as f:
                    f.write(text)
            self.assertEqual(main([good_path, "--offline"]), 0)
            self.assertEqual(main([bad_path, "--offline"]), 1)
            self.assertEqual(main([bad_path, "--offline", "--report", out]), 1)
            with open(out) as f:
                self.assertTrue(f.read().startswith(MARKER))
            self.assertEqual(main([good_path, "--offline", "--base", good_path, "--report", out]), 0)
            with open(out) as f:
                self.assertIn("No problems found", f.read())


if __name__ == "__main__":
    unittest.main()
