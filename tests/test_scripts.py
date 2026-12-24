"""Unit tests for the decision logic in scripts/.

Every HTTP / `gh` helper is replaced with an in-process stub; conftest's
autouse `no_network` fixture makes any real call raise.
"""
import json
import urllib.error

import pytest

from conftest import SCRIPTS, load_module, _res


# --------------------------------------------------------------------------
# update_readme.py
# --------------------------------------------------------------------------

@pytest.fixture
def ur(monkeypatch):
    return load_module(SCRIPTS / "update_readme.py", "update_readme",
                       monkeypatch, {})


def _repo(name, **kw):
    base = {"name": name, "html_url": f"https://example.test/{name}",
            "fork": False, "description": None, "language": None,
            "stargazers_count": 0, "pushed_at": None, "archived": False,
            "homepage": None}
    base.update(kw)
    return base


class TestUpdateReadme:
    def test_sort_pinned_first_then_case_insensitive(self, ur):
        repos = [_repo(n) for n in ("zeta", "portfolio", "Alpha", "ttperf",
                                    "beta")]
        assert [r["name"] for r in ur.sort_repos(repos)] == [
            "ttperf", "portfolio", "Alpha", "beta", "zeta"]

    def test_build_table_rows_and_fallbacks(self, ur):
        block = ur.build_table([
            _repo("3d_printing"),                                  # custom description
            _repo("ttperf", description="  a | b  ", language="Go",
                  stargazers_count=3, homepage="https://ttperf.example/"),
            _repo("chat", homepage="https://aswincloud.com"),      # generic: no live link
            _repo("shiptrack", homepage="http://insecure.example"),  # not https: no link
        ])
        lines = block.splitlines()
        assert lines[0].startswith("**4 public projects** across 2 areas · ⭐ 3 stars")
        assert ("| [**ttperf**](https://example.test/ttperf) · [🌐 live](https://ttperf.example)"
                " | a \\| b | Go | ⭐ 3 |") in lines
        assert "| [**chat**](https://example.test/chat) | – | – |  |" in lines
        assert "| [**shiptrack**](https://example.test/shiptrack) | – | – |  |" in lines
        assert any("3D print portfolio" in l for l in lines)

    def test_build_table_groups_archived_and_uncategorized(self, ur):
        block = ur.build_table([
            _repo("brand-new-repo"),                 # in no category
            _repo("ttperf"),
            _repo("old-thing", archived=True),
            _repo("whatsapp_bot"),
        ])
        heads = [l for l in block.splitlines() if l.startswith("### ")]
        # Category order from CATEGORIES, uncategorized last.
        assert heads == ["### ⚡ Tenstorrent performance tooling",
                         "### 🤖 Bots & assistants", f"### {ur.OTHER_TITLE}"]
        assert block.splitlines()[0].startswith("**3 public projects** across 3 areas")
        before, archived = block.split("<details><summary>🗄️ Archived (1)</summary>")
        assert "old-thing" not in before and "old-thing" in archived
        assert archived.rstrip().endswith("</details>")
        assert "brand-new-repo" in before.split(f"### {ur.OTHER_TITLE}")[1]

    def test_build_table_no_archived_section_when_none(self, ur):
        assert "<details>" not in ur.build_table([_repo("ttperf")])

    def test_replace_between_markers_only(self, ur):
        doc = f"head\n{ur.MARKER_START}\nold\nstuff\n{ur.MARKER_END}\ntail\n"
        out = ur.replace_between_markers(doc, "NEW")
        assert out == f"head\n{ur.MARKER_START}\nNEW\n{ur.MARKER_END}\ntail\n"

    def test_update_file(self, ur, tmp_path):
        f = tmp_path / "README.md"
        f.write_text(f"a\n{ur.MARKER_START}\nold\n{ur.MARKER_END}\n")
        assert ur.update_file(str(f), "T") is True
        assert ur.update_file(str(f), "T") is False           # unchanged
        g = tmp_path / "nomarkers.md"
        g.write_text("plain")
        assert ur.update_file(str(g), "T") is False
        assert g.read_text() == "plain"
        assert ur.update_file(str(tmp_path / "missing.md"), "T") is False

    def test_fetch_repos_paginates_and_filters(self, ur, monkeypatch):
        pages = {1: [_repo("a"), _repo("f", fork=True), _repo(".github")],
                 2: [_repo("b")], 3: []}
        seen = []

        class Resp:
            def __init__(self, data):
                self.data = data

            def __enter__(self):
                return self

            def __exit__(self, *a):
                return False

            def read(self):
                return json.dumps(self.data).encode()

        def fake_urlopen(req):
            page = int(req.full_url.rsplit("page=", 1)[1])
            seen.append((page, req.get_header("Authorization")))
            return Resp(pages[page])

        monkeypatch.setattr(ur.urllib.request, "urlopen", fake_urlopen)
        out = ur.fetch_repos("tok")
        assert [r["name"] for r in out] == ["a", "b"]
        assert [p for p, _ in seen] == [1, 2, 3]
        assert all(h == "Bearer tok" for _, h in seen)


# --------------------------------------------------------------------------
# probe_sites.py
# --------------------------------------------------------------------------

@pytest.fixture
def ps_loader(monkeypatch):
    def _load(dry_run=True, repo="org/repo", attempts="3", **env):
        mod = load_module(SCRIPTS / "probe_sites.py", "probe_sites",
                          monkeypatch,
                          {"DRY_RUN": "true" if dry_run else "false",
                           "GITHUB_REPOSITORY": repo,
                           "PROBE_ATTEMPTS": attempts,
                           "GITHUB_STEP_SUMMARY": None, **env})
        monkeypatch.setattr(mod.time, "sleep", lambda s: None)
        return mod
    return _load


def scripted(*answers):
    """probe_once stub returning/raising the given answers in order."""
    it = iter(answers)

    def _probe_once(url):
        a = next(it)
        if isinstance(a, Exception):
            raise a
        return a
    return _probe_once


class TestProbe:
    def test_success_first_try(self, ps_loader, monkeypatch):
        ps = ps_loader()
        monkeypatch.setattr(ps, "probe_once", scripted((200, "ok", "", 12)))
        assert ps.probe({"url": "u"}) == (True, "200 in 12ms")

    def test_retries_then_succeeds(self, ps_loader, monkeypatch):
        ps = ps_loader()
        monkeypatch.setattr(ps, "probe_once", scripted(
            urllib.error.URLError("dns"), (500, "", "", 1), (200, "", "", 5)))
        assert ps.probe({"url": "u"}) == (True, "200 in 5ms (attempt 3)")

    def test_all_attempts_fail(self, ps_loader, monkeypatch):
        ps = ps_loader(attempts="2")
        monkeypatch.setattr(ps, "probe_once", scripted((503, "", "", 1),
                                                       (503, "", "", 1)))
        ok, detail = ps.probe({"url": "u"})
        assert not ok
        assert detail == "HTTP 503 (expected 200) after 2 attempts"

    def test_redirect_host_pinned_exactly(self, ps_loader, monkeypatch):
        ps = ps_loader(attempts="1")
        site = {"url": "u", "expect": [302], "redirect_to": "login.example"}
        monkeypatch.setattr(ps, "probe_once", scripted(
            (302, "", "https://evil.test/?next=login.example", 1)))
        ok, detail = ps.probe(site)
        assert not ok and "wanted 'login.example'" in detail
        monkeypatch.setattr(ps, "probe_once", scripted(
            (302, "", "https://login.example/x", 1)))
        assert ps.probe(site)[0] is True

    def test_needle_checked_on_200_not_on_redirect(self, ps_loader, monkeypatch):
        ps = ps_loader(attempts="1")
        site = {"url": "u", "expect": [200, 302], "contains": "Welcome"}
        monkeypatch.setattr(ps, "probe_once", scripted((200, "nope", "", 1)))
        assert ps.probe(site) == (False, "HTTP 200 but body missing 'Welcome' "
                                         "after 1 attempt")
        monkeypatch.setattr(ps, "probe_once", scripted((302, "", "", 1)))
        assert ps.probe(site)[0] is True


class TestProbeMain:
    SITES = [{"name": "a", "url": "https://a.test"},
             {"name": "b", "url": "https://b.test"},
             {"name": "c", "url": "https://c.test"}]

    def run(self, ps, monkeypatch, tmp_path, results, open_issues):
        f = tmp_path / "sites.json"
        f.write_text(json.dumps(self.SITES))
        monkeypatch.setattr(ps, "SITES_FILE", str(f))
        monkeypatch.setattr(ps, "probe_all", lambda sites: results)
        gh_calls = []

        def fake_gh(*args):
            gh_calls.append(args)
            if args[:2] == ("issue", "list"):
                return _res(0, json.dumps(
                    [{"number": n, "title": ps.TITLE_PREFIX + name}
                     for name, n in open_issues.items()]))
            return _res(0)
        monkeypatch.setattr(ps, "gh", fake_gh)
        emails = []
        monkeypatch.setattr(ps, "send_email",
                            lambda d, r: emails.append((d, r)) or "sent")
        code = 0
        try:
            ps.main()
        except SystemExit as e:
            code = e.code
        return code, gh_calls, emails

    def test_live_transitions(self, ps_loader, monkeypatch, tmp_path):
        ps = ps_loader(dry_run=False)
        # a: newly down, b: recovered, c: still down
        code, calls, emails = self.run(
            ps, monkeypatch, tmp_path,
            [(False, "HTTP 500"), (True, "200 in 1ms"), (False, "timeout")],
            {"b": 7, "c": 9})
        assert code == 1
        verbs = [c[:2] for c in calls]
        assert ("issue", "create") in verbs
        assert any(c[:3] == ("issue", "close", "7") for c in calls)
        assert any(c[:3] == ("issue", "comment", "9") for c in calls)
        assert emails == [([("a", "https://a.test", "HTTP 500")],
                           [("b", "https://b.test", "200 in 1ms")])]

    def test_still_down_does_not_email(self, ps_loader, monkeypatch, tmp_path):
        ps = ps_loader(dry_run=False)
        code, calls, emails = self.run(
            ps, monkeypatch, tmp_path,
            [(True, "ok"), (True, "ok"), (False, "x")], {"c": 9})
        assert emails == [] and code == 1

    def test_dry_run_no_issue_writes_no_email(self, ps_loader, monkeypatch,
                                              tmp_path, capsys):
        ps = ps_loader(dry_run=True)
        code, calls, emails = self.run(
            ps, monkeypatch, tmp_path,
            [(False, "x"), (True, "ok"), (True, "ok")], {"b": 7})
        assert [c[:2] for c in calls] == [("issue", "list")]
        assert emails == []
        assert "would email" in capsys.readouterr().out
        assert code == 1

    def test_all_up_exits_zero(self, ps_loader, monkeypatch, tmp_path):
        ps = ps_loader(dry_run=False)
        code, _, emails = self.run(ps, monkeypatch, tmp_path,
                                   [(True, "ok")] * 3, {})
        assert code == 0 and emails == []

    @pytest.mark.parametrize("content", [
        "[]", "{}", "not json",
        json.dumps([{"name": "a"}]),
        json.dumps([{"name": "a", "url": "u"}, {"name": "a", "url": "v"}]),
    ])
    def test_bad_sites_file_exits_2(self, ps_loader, monkeypatch, tmp_path,
                                    content):
        ps = ps_loader()
        f = tmp_path / "sites.json"
        f.write_text(content)
        monkeypatch.setattr(ps, "SITES_FILE", str(f))
        with pytest.raises(SystemExit) as e:
            ps.main()
        assert e.value.code == 2

    def test_send_email_skipped_without_config(self, ps_loader, monkeypatch):
        ps = ps_loader(RESEND_API_KEY=None, ALERT_FROM=None, ALERT_TO=None)
        assert ps.send_email([("a", "u", "d")], []).startswith("skipped")

    def test_repo_sites_json_is_valid(self):
        sites = json.loads((SCRIPTS / "sites.json").read_text())
        names = [s["name"] for s in sites]
        assert sites and all(s.get("url") for s in sites)
        assert len(names) == len(set(names))


# --------------------------------------------------------------------------
# sync_security_triage.py
# --------------------------------------------------------------------------

@pytest.fixture
def sst(monkeypatch):
    return load_module(SCRIPTS / "sync_security_triage.py",
                       "sync_security_triage", monkeypatch,
                       {"GH_TOKEN": "dummy-not-a-token"})


class TestSecurityTriage:
    def test_next_link(self, sst):
        hdr = ('<https://api.test/x?page=2>; rel="next", '
               '<https://api.test/x?page=5>; rel="last"')
        assert sst._next_link(hdr) == "https://api.test/x?page=2"
        assert sst._next_link('<u>; rel="last"') is None
        assert sst._next_link("") is None

    def test_paginate_follows_links_and_aborts_on_error(self, sst, monkeypatch):
        replies = {"/p?per_page=100": (200, [1, 2], '<NEXT>; rel="next"'),
                   "NEXT": (200, [3], "")}
        monkeypatch.setattr(sst, "http", lambda m, u, d=None: replies[u])
        assert sst.paginate("/p", "src") == [1, 2, 3]
        monkeypatch.setattr(sst, "http",
                            lambda m, u, d=None: (403, {"message": "no"}, ""))
        with pytest.raises(sst.SourceError, match="Aborting"):
            sst.paginate("/p", "src")
        monkeypatch.setattr(sst, "http", lambda m, u, d=None: (200, {}, ""))
        with pytest.raises(sst.SourceError, match="unexpected payload"):
            sst.paginate("/p", "src")

    def test_code_alert_severity_mapping(self, sst, monkeypatch):
        alerts = [{"repository": {"name": "r"}, "number": n, "rule": rule}
                  for n, rule in enumerate([
                      {"severity": "error"}, {"severity": "note"},
                      {"security_severity_level": "CRITICAL"},
                      {"severity": "bogus"}])]
        monkeypatch.setattr(sst, "paginate", lambda p, s: alerts)
        assert [a["sev"] for a in sst.code_alerts()] == [
            "high", "low", "critical", "medium"]

    def test_main_aborts_before_touching_board(self, sst, monkeypatch):
        monkeypatch.setattr(sst, "dependabot_alerts", lambda: [])

        def boom():
            raise sst.SourceError("x")
        monkeypatch.setattr(sst, "secret_alerts", boom)
        monkeypatch.setattr(sst, "existing_items",
                            lambda: pytest.fail("board read after source error"))
        assert sst.main() == 1

    def test_main_reconciles_board(self, sst, monkeypatch):
        alert = lambda m, t: {"marker": m, "type": t, "sev": "high",
                              "title": m, "url": ""}
        monkeypatch.setattr(sst, "dependabot_alerts",
                            lambda: [alert("new", "Dependabot"),
                                     alert("reopened", "Dependabot")])
        monkeypatch.setattr(sst, "secret_alerts",
                            lambda: [alert("ok", "Secret")])
        monkeypatch.setattr(sst, "code_alerts", lambda: [])
        monkeypatch.setattr(sst, "existing_items", lambda: {
            "reopened": {"id": "I1", "status": sst.STATUS_DONE},
            "ok": {"id": "I2", "status": sst.STATUS_TODO},
            "gone": {"id": "I3", "status": sst.STATUS_TODO},
            "gone-done": {"id": "I4", "status": sst.STATUS_DONE},
        })
        added, sets = [], []
        monkeypatch.setattr(sst, "add_draft", lambda a: added.append(a["marker"]))
        monkeypatch.setattr(sst, "set_select",
                            lambda i, f, o: sets.append((i, o)))
        assert sst.main() == 0
        assert added == ["new"]
        assert sets == [("I1", sst.STATUS_TODO), ("I3", sst.STATUS_DONE)]


# --------------------------------------------------------------------------
# sync_pr_review_board.py
# --------------------------------------------------------------------------

@pytest.fixture
def prb(monkeypatch):
    mod = load_module(SCRIPTS / "sync_pr_review_board.py",
                      "sync_pr_review_board", monkeypatch,
                      {"GH_TOKEN": "dummy-not-a-token"})
    monkeypatch.setattr(mod.time, "sleep", lambda s: None)
    return mod


class TestPrReviewBoard:
    def _urlopen(self, prb, monkeypatch, answers):
        it = iter(answers)

        class Resp:
            def __init__(self, payload):
                self.payload = payload

            def __enter__(self):
                return self

            def __exit__(self, *a):
                return False

            def read(self, *a):
                return json.dumps(self.payload).encode()

        def fake(req, timeout=None):
            a = next(it)
            if isinstance(a, Exception):
                raise a
            return Resp(a)
        monkeypatch.setattr(prb.urllib.request, "urlopen", fake)

    def test_retries_transient_then_returns_data(self, prb, monkeypatch):
        err = urllib.error.HTTPError("u", 502, "bad gw", {}, None)
        self._urlopen(prb, monkeypatch, [
            err,
            {"errors": [{"message": "Something went wrong while executing"}]},
            {"data": {"ok": 1}}])
        assert prb.gql("q") == {"ok": 1}

    def test_non_transient_graphql_error_exits(self, prb, monkeypatch):
        self._urlopen(prb, monkeypatch, [{"errors": [{"message": "denied"}]}])
        with pytest.raises(SystemExit):
            prb.gql("q")

    def test_non_retryable_http_error_raises(self, prb, monkeypatch):
        err = urllib.error.HTTPError("u", 401, "unauth", {}, None)
        self._urlopen(prb, monkeypatch, [err])
        with pytest.raises(urllib.error.HTTPError):
            prb.gql("q")

    def test_main_moves_closed_to_done(self, prb, monkeypatch):
        monkeypatch.setattr(prb, "get_project",
                            lambda: ("P", "F", {"Todo": "t", "Done": "d"}))
        monkeypatch.setattr(prb, "all_open_prs", lambda: ["C1"])
        monkeypatch.setattr(prb, "add_pr", lambda p, c: "I-" + c)
        monkeypatch.setattr(prb, "project_items", lambda p: [
            ("I-C1", "OPEN"), ("I2", "MERGED"), ("I3", "CLOSED")])
        sets = []
        monkeypatch.setattr(prb, "set_status",
                            lambda p, i, f, o: sets.append((i, o)))
        prb.main()
        assert sets == [("I-C1", "t"), ("I2", "d"), ("I3", "d")]

    def test_main_requires_status_options(self, prb, monkeypatch):
        monkeypatch.setattr(prb, "get_project", lambda: ("P", "F", {"Todo": "t"}))
        with pytest.raises(SystemExit):
            prb.main()
