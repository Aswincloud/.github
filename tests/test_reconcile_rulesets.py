"""Unit tests for .github/reconcile_rulesets.py.

The module docstring and inline comments are the spec. All GitHub access goes
through the module's `gh()` helper, which every test replaces with FakeGitHub
(see conftest.py); subprocess/urllib are additionally booby-trapped.
"""
import pytest

from conftest import ORG, RECONCILER, TEAM_ID, FakeGitHub, load_module

TMPL_CO = ".github/templates/CODEOWNERS.tmpl"
TMPL_CALLER = ".github/templates/auto-approve-caller.yml.tmpl"
CO_FILE = ".github/CODEOWNERS"
CALLER = ".github/workflows/auto-approve.yml"
DEPBOT = ".github/workflows/dependabot-automerge.yml"
DEPCFG = ".github/dependabot.yml"
TMPL_DEPCFG = ".github/templates/dependabot.yml.tmpl"
ALL_FILES = (CO_FILE, CALLER, DEPBOT, DEPCFG)
WRITE_METHODS = {"POST", "PUT", "PATCH", "DELETE"}


# --------------------------------------------------------------------------
# fixtures / helpers
# --------------------------------------------------------------------------

@pytest.fixture
def load(monkeypatch):
    def _load(dry_run=False, **env):
        base = {"ORG": ORG, "DRY_RUN": "true" if dry_run else "false",
                "BYPASS_TEAM": None, "README_APP_ID": None,
                "SOCKET_APP_ID": None, "GATE_APP_ID": None, "NO_AUTO_APPROVE": None,
                "MERGER_APP_ID": None, "GITHUB_STEP_SUMMARY": None}
        base.update(env)
        return load_module(RECONCILER, "reconcile_rulesets", monkeypatch, base)
    return _load


@pytest.fixture
def rr(load):
    return load()


@pytest.fixture
def fake():
    return FakeGitHub(templates={TMPL_CO: "* @test-org/admins\n",
                                 TMPL_CALLER: "name: caller\n"})


def wire(mod, fake, monkeypatch):
    monkeypatch.setattr(mod, "gh", fake)
    return fake


def run_main(mod, capsys):
    code = 0
    try:
        mod.main()
    except SystemExit as e:
        code = e.code
    out = capsys.readouterr().out
    rows = {}
    for line in out.splitlines():
        parts = [p.strip() for p in line.strip().strip("|").split("|")]
        if line.startswith("| ") and len(parts) == 3 and parts[0] != "repo":
            rows[parts[0]] = (parts[1], parts[2])
    return code, rows, out


def in_sync_repo(mod, fake, name, files=ALL_FILES):
    """A repo already carrying exactly the desired state."""
    fake.add_repo(name, files=files, rulesets=[
        mod.baseline_payload(name), mod.codeowner_payload(TEAM_ID, name)])


def ruleset_writes(fake, repo=None):
    return [c for c in fake.writes if "/rulesets" in c.path
            and (repo is None or f"/{repo}/" in c.path + "/")]


# --------------------------------------------------------------------------
# 1. payload builders
# --------------------------------------------------------------------------

class TestPayloads:
    def test_baseline_rule_set(self, rr):
        types_ = [r["type"] for r in rr.baseline_rules()]
        assert types_ == ["deletion", "non_fast_forward", "pull_request",
                          "merge_queue", "required_status_checks",
                          "copilot_code_review"]

    def test_baseline_copilot_review_once_per_pr(self, rr):
        # Advisory review when a PR is opened; not on drafts, not on every
        # push (each review spends a Copilot premium request).
        cp = next(r for r in rr.baseline_rules()
                  if r["type"] == "copilot_code_review")
        assert cp["parameters"] == {"review_on_push": False,
                                    "review_draft_pull_requests": False}

    def test_baseline_has_no_review_gate(self, rr):
        # Docstring: approval + code-owner rules must live ONLY in the
        # bypassable ruleset, or the team bypass is silently cancelled.
        pr = next(r for r in rr.baseline_rules() if r["type"] == "pull_request")
        p = pr["parameters"]
        assert p["required_approving_review_count"] == 0
        assert p["require_code_owner_review"] is False
        assert p["required_review_thread_resolution"] is True

    def test_baseline_merge_queue(self, rr):
        mq = next(r for r in rr.baseline_rules() if r["type"] == "merge_queue")
        p = mq["parameters"]
        assert p["merge_method"] == "SQUASH"
        assert p["grouping_strategy"] == "ALLGREEN"
        assert p["min_entries_to_merge"] == 1
        assert p["min_entries_to_merge_wait_minutes"] == 0

    def test_baseline_requires_socket_and_gate_pinned_to_their_apps(self, rr):
        rsc = next(r for r in rr.baseline_rules()
                   if r["type"] == "required_status_checks")
        checks = rsc["parameters"]["required_status_checks"]
        assert checks == [{"context": "Socket Security: Pull Request Alerts",
                           "integration_id": 156372},
                          {"context": "pr-sentinel", "integration_id": 6377807}]

    def test_socket_app_id_env_override(self, load):
        mod = load(SOCKET_APP_ID="99")
        rsc = next(r for r in mod.baseline_rules()
                   if r["type"] == "required_status_checks")
        assert rsc["parameters"]["required_status_checks"][0]["integration_id"] == 99

    def test_codeowner_rules(self, rr):
        (rule,) = rr.codeowner_rules()
        assert rule["type"] == "pull_request"
        assert rule["parameters"]["required_approving_review_count"] == 1
        assert rule["parameters"]["require_code_owner_review"] is True

    @pytest.mark.parametrize("payload", ["baseline", "codeowner"])
    def test_targets_default_branch_active(self, rr, payload):
        p = (rr.baseline_payload("x") if payload == "baseline"
             else rr.codeowner_payload(TEAM_ID, "x"))
        assert p["target"] == "branch"
        assert p["enforcement"] == "active"
        assert p["conditions"]["ref_name"]["include"] == ["~DEFAULT_BRANCH"]

    def test_baseline_has_no_bypass_not_even_owners(self, rr):
        p = rr.baseline_payload("some-repo")
        assert p["name"] == "org-baseline"
        assert p["bypass_actors"] == []

    def test_baseline_bypass_adds_readme_app_on_self_only(self, rr):
        actors = rr.baseline_payload(".github")["bypass_actors"]
        assert actors == [{"actor_id": 1597322, "actor_type": "Integration",
                           "bypass_mode": "always"}]

    def test_codeowner_bypass_team_is_exempt(self, rr):
        p = rr.codeowner_payload(TEAM_ID, "some-repo")
        assert p["name"] == "org-codeowner-review"
        assert p["bypass_actors"][0] == {"actor_id": TEAM_ID,
                                         "actor_type": "Team",
                                         "bypass_mode": "exempt"}

    def test_codeowner_has_no_org_admin_and_no_override_modes(self, rr):
        # Docstring: OrganizationAdmin deliberately absent; "always" /
        # "pull_request" would re-offer the queue-skipping force merge.
        actors = rr.codeowner_payload(TEAM_ID, "some-repo")["bypass_actors"]
        assert all(a["actor_type"] != "OrganizationAdmin" for a in actors)
        assert all(a["bypass_mode"] == "exempt" for a in actors)

    def test_codeowner_merger_app_exempt_on_normal_repo(self, rr):
        actors = rr.codeowner_payload(TEAM_ID, "some-repo")["bypass_actors"]
        assert {"actor_id": 6165371, "actor_type": "Integration",
                "bypass_mode": "exempt"} in actors

    @pytest.mark.parametrize("repo", [".github", "token-broker", "keys",
                                      "gh-org-guard"])
    def test_codeowner_merger_app_absent_on_no_depbot_merge(self, rr, repo):
        actors = rr.codeowner_payload(TEAM_ID, repo)["bypass_actors"]
        assert all(a["actor_id"] != rr.MERGER_APP_ID for a in actors)

    def test_merger_app_id_zero_disables_exemption(self, load):
        mod = load(MERGER_APP_ID="0")
        actors = mod.codeowner_payload(TEAM_ID, "some-repo")["bypass_actors"]
        assert actors == [{"actor_id": TEAM_ID, "actor_type": "Team",
                           "bypass_mode": "exempt"}]

    def test_codeowner_readme_app_on_self_uses_always(self, rr):
        actors = rr.codeowner_payload(TEAM_ID, ".github")["bypass_actors"]
        assert {"actor_id": 1597322, "actor_type": "Integration",
                "bypass_mode": "always"} in actors
        assert sum(a["actor_type"] == "Integration" for a in actors) == 1


# --------------------------------------------------------------------------
# 2. norm() / drift detection
# --------------------------------------------------------------------------

class TestNorm:
    def base_norm(self, rr, rules=None, bypass=None):
        p = rr.baseline_payload("r")
        return rr.norm(rules if rules is not None else p["rules"],
                       rr.MANAGED_BASELINE,
                       bypass if bypass is not None else p["bypass_actors"])

    def test_identical_is_equal(self, rr):
        assert self.base_norm(rr) == self.base_norm(rr)

    def test_owner_bypass_added_back_is_drift(self, rr):
        echoed = [{"actor_id": None, "actor_type": "OrganizationAdmin",
                   "bypass_mode": "always"}]
        written = [dict(echoed[0], actor_id=1)]
        assert self.base_norm(rr, bypass=echoed) != self.base_norm(rr)
        # GitHub echoes null for the id we would have to write as 1
        assert self.base_norm(rr, bypass=echoed) == self.base_norm(rr, bypass=written)

    def test_bypass_order_irrelevant(self, rr):
        p = rr.codeowner_payload(TEAM_ID, "r")
        fwd = rr.norm(p["rules"], rr.MANAGED_CODEOWNER, p["bypass_actors"])
        rev = rr.norm(p["rules"], rr.MANAGED_CODEOWNER,
                      list(reversed(p["bypass_actors"])))
        assert fwd == rev

    def test_unmanaged_params_and_rules_ignored(self, rr):
        rules = rr.baseline_rules()
        for r in rules:
            if r["type"] == "pull_request":
                r["parameters"]["dismiss_stale_reviews_on_push"] = True
            if r["type"] == "merge_queue":
                r["parameters"]["max_entries_to_build"] = 99
        rules.append({"type": "required_signatures"})
        assert self.base_norm(rr, rules=rules) == self.base_norm(rr)

    @pytest.mark.parametrize("rtype,key,val", [
        ("pull_request", "required_approving_review_count", 1),
        ("pull_request", "require_code_owner_review", True),
        ("pull_request", "required_review_thread_resolution", False),
        ("merge_queue", "merge_method", "MERGE"),
        ("merge_queue", "min_entries_to_merge_wait_minutes", 5),
        ("required_status_checks", "required_status_checks", []),
    ])
    def test_managed_param_change_is_drift(self, rr, rtype, key, val):
        rules = rr.baseline_rules()
        next(r for r in rules if r["type"] == rtype)["parameters"][key] = val
        assert self.base_norm(rr, rules=rules) != self.base_norm(rr)

    def test_missing_rule_is_drift(self, rr):
        rules = [r for r in rr.baseline_rules() if r["type"] != "merge_queue"]
        assert self.base_norm(rr, rules=rules) != self.base_norm(rr)

    def test_bypass_mode_change_is_drift(self, rr):
        p = rr.codeowner_payload(TEAM_ID, "r")
        bad = [dict(a, bypass_mode="always") if a["actor_type"] == "Team" else a
               for a in p["bypass_actors"]]
        assert rr.norm(p["rules"], rr.MANAGED_CODEOWNER, bad) != \
            rr.norm(p["rules"], rr.MANAGED_CODEOWNER, p["bypass_actors"])

    def test_extra_or_missing_actor_is_drift(self, rr):
        p = rr.baseline_payload(".github")
        want = self.base_norm(rr, bypass=p["bypass_actors"])
        extra = p["bypass_actors"] + [
            {"actor_id": 7, "actor_type": "Team", "bypass_mode": "always"}]
        assert self.base_norm(rr, bypass=extra) != want
        assert self.base_norm(rr, bypass=[]) != want

    def test_rule_without_parameters(self, rr):
        rs = [{"type": "pull_request", "parameters": None}]
        out = rr.norm(rs, rr.MANAGED_CODEOWNER)
        assert '"required_approving_review_count": null' in out


class TestDriftInMain:
    def test_in_sync_repo_makes_no_writes(self, rr, fake, monkeypatch, capsys):
        wire(rr, fake, monkeypatch)
        in_sync_repo(rr, fake, "app")
        code, rows, _ = run_main(rr, capsys)
        assert code == 0
        assert rows["app"] == ("in-sync", "")
        assert fake.writes == []

    def test_second_enforce_run_is_a_noop(self, rr, fake, monkeypatch, capsys):
        # Round-trip through the fake (which echoes OrganizationAdmin's id as
        # null) must converge: no perpetual drift.
        wire(rr, fake, monkeypatch)
        fake.add_repo("app", files=ALL_FILES)
        run_main(rr, capsys)
        assert ruleset_writes(fake)
        fake.calls.clear()
        code, rows, _ = run_main(rr, capsys)
        assert code == 0 and rows["app"] == ("in-sync", "")
        assert fake.writes == []

    def test_changed_baseline_is_put_in_place(self, rr, fake, monkeypatch, capsys):
        wire(rr, fake, monkeypatch)
        in_sync_repo(rr, fake, "app")
        base = fake.ruleset_by_name("app", "org-baseline")
        next(r for r in base["rules"] if r["type"] == "pull_request")[
            "parameters"]["required_approving_review_count"] = 3
        code, rows, _ = run_main(rr, capsys)
        assert code == 0
        (w,) = fake.writes
        assert w.method == "PUT"
        assert w.path == f"repos/{ORG}/app/rulesets/{base['id']}"
        assert w.body == rr.baseline_payload("app")
        assert rows["app"][0] == "REVIEW"

    def test_disabled_enforcement_is_drift(self, rr, fake, monkeypatch, capsys):
        wire(rr, fake, monkeypatch)
        in_sync_repo(rr, fake, "app")
        fake.ruleset_by_name("app", "org-codeowner-review")["enforcement"] = "evaluate"
        run_main(rr, capsys)
        (w,) = fake.writes
        assert w.method == "PUT" and w.body["name"] == "org-codeowner-review"

    def test_changed_codeowner_bypass_is_put(self, rr, fake, monkeypatch, capsys):
        wire(rr, fake, monkeypatch)
        in_sync_repo(rr, fake, "app")
        co = fake.ruleset_by_name("app", "org-codeowner-review")
        co["bypass_actors"][0]["bypass_mode"] = "always"
        run_main(rr, capsys)
        (w,) = fake.writes
        assert w.method == "PUT"
        assert w.path.endswith(f"/rulesets/{co['id']}")
        assert w.body["bypass_actors"][0]["bypass_mode"] == "exempt"

    def test_missing_baseline_is_posted(self, rr, fake, monkeypatch, capsys):
        wire(rr, fake, monkeypatch)
        fake.add_repo("app", files=ALL_FILES,
                      rulesets=[rr.codeowner_payload(TEAM_ID, "app")])
        run_main(rr, capsys)
        (w,) = fake.writes
        assert (w.method, w.path) == ("POST", f"repos/{ORG}/app/rulesets")
        assert w.body["name"] == "org-baseline"

    def test_unmanaged_extra_rule_is_left_alone(self, rr, fake, monkeypatch, capsys):
        wire(rr, fake, monkeypatch)
        in_sync_repo(rr, fake, "app")
        fake.ruleset_by_name("app", "org-baseline")["rules"].append(
            {"type": "required_linear_history"})
        code, rows, _ = run_main(rr, capsys)
        assert fake.writes == [] and rows["app"][0] == "in-sync"


# --------------------------------------------------------------------------
# 3. classification
# --------------------------------------------------------------------------

class TestClassification:
    @pytest.mark.parametrize("flags,why", [
        ({"private": True}, "private (needs Pro/Team)"),
        ({"archived": True}, "archived"),
        ({"fork": True}, "fork"),
        ({"is_template": True}, "template"),
        ({"default_branch": None}, "empty"),
        ({}, None),
    ])
    def test_skip_reason(self, rr, flags, why):
        repo = {"name": "r", "private": False, "archived": False,
                "fork": False, "is_template": False, "default_branch": "main"}
        repo.update(flags)
        assert rr.skip_reason(repo) == why

    def test_private_wins_over_other_reasons(self, rr):
        assert rr.skip_reason({"private": True, "archived": True,
                               "fork": True}) == "private (needs Pro/Team)"

    def test_skipped_repos_are_never_touched(self, rr, fake, monkeypatch, capsys):
        wire(rr, fake, monkeypatch)
        fake.add_repo("priv", private=True)
        fake.add_repo("arch", archived=True)
        fake.add_repo("frk", fork=True)
        fake.add_repo("empty", default_branch=None)
        code, rows, out = run_main(rr, capsys)
        assert code == 0
        assert {rows[n][0] for n in ("priv", "arch", "frk", "empty")} == {"skip"}
        assert not any(f"/{n}" in c.path for c in fake.calls
                       for n in ("priv", "arch", "frk", "empty"))
        assert "skip=4" in out

    @pytest.mark.parametrize("repo", ["keys", "gh-org-guard", "invoicer",
                                      "flaredesk"])
    def test_no_auto_approve_default_list(self, rr, repo):
        assert repo in rr.NO_AUTO_APPROVE

    def test_no_auto_approve_env_override(self, load):
        assert load(NO_AUTO_APPROVE="a,,b").NO_AUTO_APPROVE == {"a", "b"}

    def test_excluded_repo_held_at_floor_without_files(self, rr, fake,
                                                       monkeypatch, capsys):
        wire(rr, fake, monkeypatch)
        fake.add_repo("keys", auto_merge=False)
        code, rows, _ = run_main(rr, capsys)
        assert code == 0
        assert rows["keys"] == ("FLOOR",
                                "excluded from auto-approve (NO_AUTO_APPROVE)")
        # no file writes, no allow_auto_merge PATCH, only the baseline POST
        assert [(c.method, c.path) for c in fake.writes] == [
            ("POST", f"repos/{ORG}/keys/rulesets")]
        assert fake.writes[0].body["name"] == "org-baseline"

    def test_excluded_repo_codeowner_ruleset_removed_even_with_files(
            self, rr, fake, monkeypatch, capsys):
        wire(rr, fake, monkeypatch)
        fake.add_repo("invoicer", files=ALL_FILES, rulesets=[
            rr.baseline_payload("invoicer"),
            rr.codeowner_payload(TEAM_ID, "invoicer")])
        code, rows, _ = run_main(rr, capsys)
        assert rows["invoicer"][0] == "FLOOR"
        assert [c.method for c in fake.writes] == ["DELETE"]
        assert fake.ruleset_by_name("invoicer", "org-codeowner-review") is None

    def test_missing_depbot_caller_is_noted(self, rr, fake, monkeypatch, capsys):
        wire(rr, fake, monkeypatch)
        in_sync_repo(rr, fake, "app", files=(CO_FILE, CALLER, DEPCFG))
        code, rows, _ = run_main(rr, capsys)
        assert rows["app"] == ("REVIEW", "no Dependabot auto-merge caller")
        assert fake.writes == []

    def test_no_depbot_merge_repo_not_nagged(self, rr, fake, monkeypatch, capsys):
        wire(rr, fake, monkeypatch)
        in_sync_repo(rr, fake, "token-broker", files=(CO_FILE, CALLER, DEPCFG))
        code, rows, _ = run_main(rr, capsys)
        assert rows["token-broker"] == ("in-sync", "")

    def test_self_repo_caller_considered_present(self, rr, fake, monkeypatch,
                                                 capsys):
        wire(rr, fake, monkeypatch)
        # .github hosts the reusable auto-approve.yml at CALLER_PATH; its own
        # caller has a different filename, so no caller write is attempted.
        in_sync_repo(rr, fake, ".github", files=(CO_FILE, CALLER))
        code, rows, _ = run_main(rr, capsys)
        assert rows[".github"] == ("in-sync", "")
        assert fake.writes == []

    def test_auto_merge_enabled_on_normal_repo(self, rr, fake, monkeypatch,
                                               capsys):
        wire(rr, fake, monkeypatch)
        in_sync_repo(rr, fake, "app")
        fake.auto_merge["app"] = False
        code, rows, _ = run_main(rr, capsys)
        assert [(c.method, c.path) for c in fake.writes] == [
            ("PATCH", f"repos/{ORG}/app")]
        assert rows["app"] == ("REVIEW", "auto-merge on")


# --------------------------------------------------------------------------
# 4. deadlock-safe ordering
# --------------------------------------------------------------------------

class TestDeadlockOrdering:
    @pytest.mark.parametrize("missing", [CALLER, CO_FILE])
    def test_review_repo_missing_file_drops_writes_then_raises(
            self, rr, fake, monkeypatch, capsys, missing):
        wire(rr, fake, monkeypatch)
        in_sync_repo(rr, fake, "app",
                     files=tuple(f for f in ALL_FILES if f != missing))
        old_id = fake.ruleset_by_name("app", "org-codeowner-review")["id"]
        code, rows, _ = run_main(rr, capsys)
        assert code == 0
        seq = [(c.method, c.path) for c in fake.writes]
        assert seq == [
            ("DELETE", f"repos/{ORG}/app/rulesets/{old_id}"),
            ("PUT", f"repos/{ORG}/app/contents/{missing}"),
            ("POST", f"repos/{ORG}/app/rulesets"),
        ]
        assert fake.writes[2].body["name"] == "org-codeowner-review"
        assert rows["app"][0] == "REVIEW"

    def test_fresh_repo_codeowner_only_after_both_files(self, rr, fake,
                                                        monkeypatch, capsys):
        wire(rr, fake, monkeypatch)
        fake.add_repo("app", files=(DEPBOT,))
        run_main(rr, capsys)
        file_puts = [i for i, c in enumerate(fake.calls)
                     if c.method == "PUT" and "/contents/" in c.path]
        co_post = fake.index(lambda c: c.method == "POST" and
                             c.body["name"] == "org-codeowner-review")
        assert len(file_puts) == 2
        assert co_post is not None and co_post > max(file_puts)
        assert fake.files["app"] >= {CO_FILE, CALLER}

    @pytest.mark.parametrize("stderr,note", [
        ("Resource not accessible by integration (HTTP 403)",
         "needs App contents/workflows:write"),
        ("refusing to allow a GitHub App to create or update workflow",
         "needs App contents/workflows:write"),
        ("Repository rule violations found",
         "branch protected (floor not applied first?)"),
    ])
    def test_file_write_failure_holds_at_floor(self, rr, fake, monkeypatch,
                                               capsys, stderr, note):
        wire(rr, fake, monkeypatch)
        in_sync_repo(rr, fake, "app", files=(CO_FILE, DEPBOT))
        fake.fail("PUT", "/contents/", stderr)
        code, rows, _ = run_main(rr, capsys)
        # dropped to FLOOR, NOT re-raised, and that is not an error
        assert code == 0
        assert rows["app"] == ("FLOOR", f"caller:{note}")
        assert fake.ruleset_by_name("app", "org-codeowner-review") is None
        assert fake.ruleset_by_name("app", "org-baseline") is not None
        assert not any(c.method in ("POST", "PUT") and c.body and
                       c.body.get("name") == "org-codeowner-review"
                       for c in fake.writes)

    def test_missing_template_means_floor(self, rr, fake, monkeypatch, capsys):
        fake.templates.pop(TMPL_CALLER)
        wire(rr, fake, monkeypatch)
        fake.add_repo("app", files=(CO_FILE, DEPBOT))
        code, rows, _ = run_main(rr, capsys)
        assert rows["app"] == ("FLOOR", "no auto-approver yet -> floor only")
        assert all(c.body["name"] == "org-baseline"
                   for c in ruleset_writes(fake))

    def test_codeowner_present_but_files_gone_and_unwritable_is_floor(
            self, rr, fake, monkeypatch, capsys):
        wire(rr, fake, monkeypatch)
        in_sync_repo(rr, fake, "app", files=(DEPBOT,))
        fake.fail("PUT", "/contents/", "Resource not accessible by integration")
        code, rows, _ = run_main(rr, capsys)
        assert rows["app"][0] == "FLOOR"
        assert "CODEOWNERS:needs App" in rows["app"][1]
        assert fake.rulesets["app"] and \
            fake.ruleset_by_name("app", "org-codeowner-review") is None

    def test_ensure_files_reports_written_files(self, rr, fake, monkeypatch):
        wire(rr, fake, monkeypatch)
        fake.add_repo("app")
        assert rr.ensure_files("app", "main", "co", "caller") == (True, True, "")
        assert fake.files["app"] == {CO_FILE, CALLER}

    def test_new_caller_brings_dependabot_config(self, rr, fake, monkeypatch):
        # The caller is pinned to a release; without github-actions updates the
        # pin would never move, so onboarding writes a Dependabot config too.
        wire(rr, fake, monkeypatch)
        fake.add_repo("app")
        assert rr.ensure_files("app", "main", "co", "caller", "dep") == \
            (True, True, "")
        assert fake.files["app"] == {CO_FILE, CALLER, DEPCFG}

    @pytest.mark.parametrize("existing", [DEPCFG, ".github/dependabot.yaml"])
    def test_existing_dependabot_config_never_overwritten(self, rr, fake,
                                                          monkeypatch, existing):
        wire(rr, fake, monkeypatch)
        fake.add_repo("app", files=(existing,))
        rr.ensure_files("app", "main", "co", "caller", "dep")
        assert [c.path.rsplit("/contents/", 1)[1] for c in fake.writes] == \
            [CO_FILE, CALLER]

    def test_present_caller_does_not_write_dependabot(self, rr, fake,
                                                      monkeypatch):
        # Existing repos sit behind their review gate: report, never write.
        wire(rr, fake, monkeypatch)
        fake.add_repo("app", files=(CO_FILE, CALLER))
        assert rr.ensure_files("app", "main", "co", "caller", "dep") == \
            (True, True, "")
        assert fake.writes == []

    def test_failed_caller_write_skips_dependabot(self, rr, fake, monkeypatch):
        wire(rr, fake, monkeypatch)
        fake.add_repo("app", files=(CO_FILE,))
        fake.fail("PUT", CALLER, "HTTP 403: Resource not accessible by integration")
        co, caller, note = rr.ensure_files("app", "main", "co", "caller", "dep")
        assert (co, caller) == (True, False)
        assert DEPCFG not in fake.files["app"]

    def test_onboarding_in_main_writes_dependabot(self, rr, fake, monkeypatch,
                                                  capsys):
        wire(rr, fake, monkeypatch)
        fake.templates[TMPL_DEPCFG] = "version: 2\n"
        fake.add_repo("app", files=(DEPBOT,))
        code, rows, _ = run_main(rr, capsys)
        assert DEPCFG in fake.files["app"]
        assert "Dependabot config" not in rows["app"][1]

    def test_caller_without_dependabot_is_noted(self, rr, fake, monkeypatch,
                                                capsys):
        wire(rr, fake, monkeypatch)
        in_sync_repo(rr, fake, "app", files=(CO_FILE, CALLER, DEPBOT))
        code, rows, _ = run_main(rr, capsys)
        assert rows["app"] == ("REVIEW", "no Dependabot config (auto-approve pin never bumped)")
        assert fake.writes == []

    def test_excluded_repo_not_nagged_about_dependabot(self, load, fake,
                                                       monkeypatch, capsys):
        mod = load(NO_AUTO_APPROVE="invoicer")
        wire(mod, fake, monkeypatch)
        fake.add_repo("invoicer", files=(DEPBOT,))
        code, rows, _ = run_main(mod, capsys)
        assert "Dependabot config" not in rows["invoicer"][1]

    def test_ensure_files_on_self_never_writes(self, rr, fake, monkeypatch):
        wire(rr, fake, monkeypatch)
        fake.add_repo(".github")
        assert rr.ensure_files(".github", "main", "co", "caller") == \
            (False, True, "self")
        assert fake.writes == []


# --------------------------------------------------------------------------
# 5. DRY_RUN performs no writes
# --------------------------------------------------------------------------

class TestDryRun:
    def test_default_is_dry_run(self, load):
        assert load(DRY_RUN=None).DRY_RUN is True

    @pytest.mark.parametrize("val,expect", [("false", False), ("FALSE ", False),
                                            ("true", True), ("no", True),
                                            ("", True)])
    def test_only_literal_false_enforces(self, load, val, expect):
        assert load(DRY_RUN=val).DRY_RUN is expect

    def test_dry_run_whole_org_makes_no_writes(self, load, fake, monkeypatch,
                                               capsys):
        mod = load(dry_run=True)
        wire(mod, fake, monkeypatch)
        fake.add_repo("fresh", auto_merge=False)
        in_sync_repo(mod, fake, "drifted")
        fake.ruleset_by_name("drifted", "org-baseline")["enforcement"] = "disabled"
        in_sync_repo(mod, fake, "lost-caller", files=(CO_FILE, DEPBOT))
        fake.add_repo("keys", rulesets=[mod.codeowner_payload(TEAM_ID, "keys")])
        code, rows, out = run_main(mod, capsys)
        assert code == 0
        assert [c for c in fake.calls if c.method in WRITE_METHODS] == []
        assert "DRY-RUN (no changes)" in out
        assert rows["fresh"] == ("FLOOR", "would add CODEOWNERS; would add "
                                 "caller; no Dependabot auto-merge caller; "
                                 "would enable auto-merge")
        assert rows["lost-caller"] == ("FLOOR", "would add caller")

    def test_dry_run_choke_points(self, load, fake, monkeypatch):
        mod = load(dry_run=True)
        wire(mod, fake, monkeypatch)
        fake.add_repo("app", auto_merge=False)
        assert mod.put_ruleset("app", None, {"name": "x"}) is None
        assert mod.put_ruleset("app", {"id": 1}, {"name": "x"}) is None
        assert mod.delete_ruleset("app", {"id": 1}) is None
        assert mod.ensure_repo_settings("app") == "would enable auto-merge"
        assert mod.ensure_files("app", "main", "co", "caller") == \
            (False, False, "would add CODEOWNERS; would add caller")
        assert [c for c in fake.calls if c.method in WRITE_METHODS] == []


# --------------------------------------------------------------------------
# 6. error rows / BLOCKED reporting
# --------------------------------------------------------------------------

class TestErrorsAndBlocked:
    def test_repo_list_failure_exits_2(self, rr, fake, monkeypatch, capsys):
        wire(rr, fake, monkeypatch)
        fake.fail("GET", f"orgs/{ORG}/repos", "HTTP 500")
        with pytest.raises(SystemExit) as e:
            rr.main()
        assert e.value.code == 2

    def test_unresolvable_team_refuses_before_any_write(self, load, fake,
                                                        monkeypatch, capsys):
        mod = load(BYPASS_TEAM="nope")
        wire(mod, fake, monkeypatch)
        fake.add_repo("app")
        with pytest.raises(SystemExit) as e:
            mod.main()
        assert e.value.code == 2
        assert fake.writes == []
        assert "refusing" in capsys.readouterr().err

    def test_team_id_bad_json(self, rr, monkeypatch):
        from conftest import _res
        monkeypatch.setattr(rr, "gh", lambda *a, **k: _res(0, "not json"))
        assert rr.team_id("admins") is None

    def test_ruleset_list_error_row_and_continue(self, rr, fake, monkeypatch,
                                                 capsys):
        wire(rr, fake, monkeypatch)
        fake.add_repo("bad", files=ALL_FILES)
        in_sync_repo(rr, fake, "good")
        fake.fail("GET", "/bad/rulesets", "gh: Server Error (HTTP 500)")
        code, rows, out = run_main(rr, capsys)
        assert code == 1
        assert rows["bad"] == ("error", "gh: Server Error (HTTP 500)")
        assert rows["good"] == ("in-sync", "")
        assert "error=1" in out
        assert not any("/bad/" in c.path for c in fake.writes)

    def test_ruleset_write_needs_admin_is_blocked(self, rr, fake, monkeypatch,
                                                  capsys):
        wire(rr, fake, monkeypatch)
        fake.add_repo("app", files=ALL_FILES)
        fake.fail("POST", "/rulesets", "Resource not accessible by integration")
        code, rows, out = run_main(rr, capsys)
        assert code == 1
        assert rows["app"] == ("BLOCKED", "needs App administration:write")
        assert "blocked=1" in out
        # baseline failed -> codeowner ruleset never attempted
        assert len(ruleset_writes(fake)) == 1

    def test_codeowner_delete_failure_is_blocked(self, rr, fake, monkeypatch,
                                                 capsys):
        # Excluded repo carrying a codeowner ruleset: Step 2 must remove it;
        # if that fails the run must go red, not report FLOOR.
        wire(rr, fake, monkeypatch)
        fake.add_repo("keys", files=ALL_FILES, rulesets=[
            rr.baseline_payload("keys"), rr.codeowner_payload(TEAM_ID, "keys")])
        fake.fail("DELETE", "/rulesets/", "gh: weird failure")
        code, rows, _ = run_main(rr, capsys)
        assert code == 1
        assert rows["keys"] == ("BLOCKED", "gh: weird failure")

    @pytest.mark.parametrize("stderr,expect", [
        ("Resource not accessible by integration", "needs App administration:write"),
        ("Must have admin rights; administration permission", "needs App administration:write"),
        ("x" * 100, "x" * 70),
    ])
    def test_rs_err(self, rr, stderr, expect):
        from conftest import _res
        assert rr._rs_err(_res(1, "", stderr)) == expect

    def test_put_file_unknown_error_truncated(self, rr, fake, monkeypatch):
        wire(rr, fake, monkeypatch)
        fake.add_repo("app")
        fake.fail("PUT", "/contents/", "  " + "y" * 200)
        assert rr.put_file("app", "p", "c", "main", "m") == "y" * 70

    def test_put_file_sends_base64_on_branch(self, rr, fake, monkeypatch):
        wire(rr, fake, monkeypatch)
        fake.add_repo("app")
        assert rr.put_file("app", "a.txt", "hi", "dev", "msg") is None
        (c,) = fake.writes
        assert c.extra == ("-f", "message=msg", "-f", "content=aGk=",
                           "-f", "branch=dev")

    def test_auto_merge_failure_surfaced_in_note(self, rr, fake, monkeypatch,
                                                 capsys):
        wire(rr, fake, monkeypatch)
        in_sync_repo(rr, fake, "app")
        fake.auto_merge["app"] = False
        fake.fail("PATCH", f"repos/{ORG}/app", "nope")
        code, rows, _ = run_main(rr, capsys)
        assert rows["app"] == ("REVIEW", "auto-merge FAILED")

    def test_step_summary_written(self, load, fake, monkeypatch, capsys,
                                  tmp_path):
        summ = tmp_path / "summary.md"
        mod = load(GITHUB_STEP_SUMMARY=str(summ))
        wire(mod, fake, monkeypatch)
        in_sync_repo(mod, fake, "app")
        run_main(mod, capsys)
        text = summ.read_text()
        assert "| app | in-sync |  |" in text
        assert "in-sync=1" in text


# --------------------------------------------------------------------------
# Regression tests for findings where the code contradicted its documented
# invariants (failure handling in Step 1 and find_ruleset), now fixed.
# --------------------------------------------------------------------------

class TestFindings:
    def test_step1_delete_failure_is_reported(self, rr, fake, monkeypatch,
                                              capsys):
        wire(rr, fake, monkeypatch)
        in_sync_repo(rr, fake, "app", files=(CO_FILE, DEPBOT))
        fake.fail("DELETE", "/rulesets/", "Resource not accessible by integration")
        code, rows, _ = run_main(rr, capsys)
        assert fake.ruleset_by_name("app", "org-codeowner-review") is not None
        assert rows["app"][0] in ("BLOCKED", "error")
        assert code == 1

    def test_ruleset_detail_get_failure_is_error_row(self, rr, fake,
                                                     monkeypatch, capsys):
        wire(rr, fake, monkeypatch)
        in_sync_repo(rr, fake, "app")
        in_sync_repo(rr, fake, "other")
        rid = fake.ruleset_by_name("app", "org-baseline")["id"]
        fake.fail("GET", f"/app/rulesets/{rid}", "gh: HTTP 502")
        code, rows, _ = run_main(rr, capsys)
        assert rows["app"][0] == "error"
        assert rows["other"] == ("in-sync", "")
