"""Guards for the Harness pipeline and trigger YAML under .harness/.

The YAML is the source of truth (applied through the Harness MCP tools), so
these tests pin the shape the runbook depends on: literal identifiers, step
order, cache keys, the branch guard on the publish step, no hard-coded format
slugs, and no plain-text secrets.

The pipelines run in the Harness account behind the `harness3` CLI profile.
GitHub access goes through one GitHub App: its account-level connector clones
the repo, and scripts/github_app_token.sh mints a short-lived write token
from the same App key for the release upload and the manifest push.
"""

from __future__ import annotations

import subprocess
from pathlib import Path

import yaml
from click.testing import CliRunner

from cli import cli
from config import FORMATS, format_region

REPO_ROOT = Path(__file__).resolve().parent.parent
HARNESS = REPO_ROOT / ".harness"
CODEBASE_CONNECTOR = "account.github_app"
REPO_NAME = "tcg-scout"  # the connector URL is https://github.com/dtsong
APP_KEY_SECRET = "account.github_app_key"
APP_ENV = {
    "GITHUB_APP_PRIVATE_KEY": f'<+secrets.getValue("{APP_KEY_SECRET}")>',
    "GITHUB_APP_ID": "5933354",
    "GITHUB_APP_INSTALLATION_ID": "186048909",
}
TOKEN_SCRIPT = "scripts/github_app_token.sh"


def _load(relative: str) -> dict:
    return yaml.safe_load((HARNESS / relative).read_text(encoding="utf-8"))


def _steps(pipeline: dict) -> list[dict]:
    stages = pipeline["pipeline"]["stages"]
    assert len(stages) == 1, "one CI stage keeps the credit math simple"
    return [s["step"] for s in stages[0]["stage"]["spec"]["execution"]["steps"]]


def _run_commands(steps: list[dict]) -> str:
    return "\n".join(s["spec"]["command"] for s in steps if s["type"] == "Run")


class TestScrapePipeline:
    @classmethod
    def setup_class(cls):
        cls.doc = _load("pipelines/scrape.yaml")
        cls.pipeline = cls.doc["pipeline"]
        cls.steps = _steps(cls.doc)

    def test_identity_and_codebase(self):
        assert self.pipeline["identifier"] == "scout_scrape"
        assert self.pipeline["projectIdentifier"] == "default_project"
        assert self.pipeline["orgIdentifier"] == "default"
        codebase = self.pipeline["properties"]["ci"]["codebase"]
        assert codebase["connectorRef"] == CODEBASE_CONNECTOR
        assert codebase["repoName"] == REPO_NAME

    def test_runs_on_harness_cloud_linux(self):
        stage = self.pipeline["stages"][0]["stage"]["spec"]
        assert stage["runtime"]["type"] == "Cloud"
        assert stage["platform"] == {"os": "Linux", "arch": "Amd64"}
        assert stage["runtime"]["spec"] == {"size": "xsmall"}, "credit budget: 1 credit/min"

    def test_step_order(self):
        assert [(s["type"], s["identifier"]) for s in self.steps] == [
            ("Run", "bootstrap"),
            ("Run", "scrape"),
            ("Run", "validate"),
            ("Run", "publish"),
            ("Run", "discard_state"),
        ]

    def test_state_rides_cache_intelligence(self):
        """Harness Cloud has no bucket connector, so stage-level caching holds the state."""
        caching = self.pipeline["stages"][0]["stage"]["spec"]["caching"]
        assert caching["enabled"] is True
        assert caching["key"] == "scout-state", "a fixed key so every run restores the last one"
        assert caching["override"] is True, "each run must replace the previous state"
        assert "/harness/data" in caching["paths"]
        assert "/harness/web/public/data" in caching["paths"]

    def test_failed_run_discards_cached_state(self):
        discard = self.steps[-1]
        assert discard["when"] == {"stageStatus": "Failure"}
        assert "rm -rf data web/public/data" in discard["spec"]["command"]
        publish = next(s for s in self.steps if s["identifier"] == "publish")
        assert "when" not in publish, "publish runs only on the default (success) path"

    def test_scrape_step_derives_formats_from_config_not_literals(self):
        scrape = next(s for s in self.steps if s["identifier"] == "scrape")
        command = scrape["spec"]["command"]
        assert "formats-list --status active --region jp" in command
        assert "formats-list --status active" in command
        assert "formats-list --status frozen" in command
        for slug in FORMATS:
            assert slug not in command, f"{slug} is hard-coded; use formats-list"
        # Harness Cloud expires a stage at 30m; the step must leave room for the
        # setup, validate, publish and cache-save work around it.
        assert scrape["timeout"] == "24m"

    def test_jp_scrape_backfills_limitless_decklists_over_plain_http(self):
        """Card-level pages need decklists. The Kernel browser source needs a paid
        secret, so the pipeline takes Limitless lists only, in a bounded window."""
        scrape = next(s for s in self.steps if s["identifier"] == "scrape")
        command = scrape["spec"]["command"]
        backfill = next(
            line.strip() for line in command.splitlines() if "backfill-decklists" in line
        )
        assert "--source limitless" in backfill
        assert "--since" in backfill, "an unbounded backfill retries dead links forever"
        # ~12 lists/min: a backlog (e.g. after an outage) must drain over several
        # runs, newest first, instead of overrunning the step timeout.
        assert "--limit" in backfill, "an uncapped backlog overruns the step timeout"
        assert command.index("scrape-jp") < command.index("backfill-decklists")
        assert command.index("backfill-decklists") < command.index('"$slug" meta')
        assert "KERNEL_API_KEY" not in command

    def test_archetype_backfill_is_bounded_to_the_decklist_window(self):
        """Unbounded, backfill-archetypes rechecked every Limitless event in the
        format (~500 pages, ~20 min) for Unknowns it could never resolve."""
        scrape = next(s for s in self.steps if s["identifier"] == "scrape")
        backfill = next(
            line.strip()
            for line in scrape["spec"]["command"].splitlines()
            if "backfill-archetypes" in line and not line.strip().startswith("#")
        )
        assert '--start "$decklist_since"' in backfill

    def test_release_check_runs_before_the_jp_scrape(self):
        """A JP set with no format must fail the run, not leave the JP loop empty."""
        scrape = next(s for s in self.steps if s["identifier"] == "scrape")
        command = scrape["spec"]["command"]
        assert "uv run scout release-check" in command
        assert command.index("release-check") < command.index("--region jp")

    def test_publish_step_guards_on_main_and_mints_an_app_token(self):
        publish = next(s for s in self.steps if s["identifier"] == "publish")
        env = publish["spec"]["envVariables"]
        assert {k: env[k] for k in APP_ENV} == APP_ENV
        assert "GITHUB_TOKEN" not in env, "the token is minted in the step, not stored"
        assert env["BRANCH"] == "<+codebase.branch>"
        command = publish["spec"]["command"]
        guard = command.index('if [ "$BRANCH" != "main" ]')
        assert guard < command.index(TOKEN_SCRIPT), "no token is minted off main"
        assert command.index(TOKEN_SCRIPT) < command.index("publish_data_release.py publish")
        assert "git add web/data-manifest.json" in command
        assert "HEAD:main" in command

    def test_push_keeps_the_unmasked_token_out_of_urls(self):
        """Harness masks only its own secrets; a minted token in a URL can leak in logs."""
        command = next(s for s in self.steps if s["identifier"] == "publish")["spec"]["command"]
        assert "@github.com" not in command
        assert "extraheader" in command

    def test_validate_blocks_on_active_formats_only(self):
        """Frozen exports are restored, not rebuilt, so their findings must not stop publishing."""
        validate = next(s for s in self.steps if s["identifier"] == "validate")
        command = validate["spec"]["command"]
        assert "formats-list --status active" in command
        assert "formats-list --status frozen" in command
        active_loop = command.index("formats-list --status active")
        frozen_loop = command.index("formats-list --status frozen")
        assert active_loop < frozen_loop
        assert "||" not in command[active_loop:frozen_loop], "active validation must be fatal"
        assert "|| echo" in command[frozen_loop:], "frozen validation must be non-blocking"

    def test_bootstrap_restores_before_scraping(self):
        bootstrap = next(s for s in self.steps if s["identifier"] == "bootstrap")
        command = bootstrap["spec"]["command"]
        assert "publish_data_release.py restore" in command
        assert command.index(TOKEN_SCRIPT) < command.index("publish_data_release.py restore")
        env = bootstrap["spec"]["envVariables"]
        assert {k: env[k] for k in APP_ENV} == APP_ENV

    def test_restore_from_release_flag_drops_cached_state_first(self):
        variables = {v["name"]: v for v in self.pipeline["variables"]}
        assert variables["restore_from_release"]["value"] == "<+input>.default(false)"
        bootstrap = next(s for s in self.steps if s["identifier"] == "bootstrap")
        env = bootstrap["spec"]["envVariables"]
        assert env["RESTORE_FROM_RELEASE"] == "<+pipeline.variables.restore_from_release>"
        command = bootstrap["spec"]["command"]
        assert 'if [ "$RESTORE_FROM_RELEASE" = "true" ]' in command
        assert command.index("rm -rf data web/public/data") < command.index(
            "publish_data_release.py restore"
        )

    def test_no_plain_text_secrets(self):
        text = (HARNESS / "pipelines" / "scrape.yaml").read_text(encoding="utf-8")
        for marker in ("ghp_", "gho_", "ghs_", "github_pat_", "pat."):
            assert marker not in text


class TestGithubAppTokenScript:
    def test_script_is_valid_bash(self):
        subprocess.run(["bash", "-n", str(REPO_ROOT / TOKEN_SCRIPT)], check=True)

    def test_token_is_scoped_to_this_repo_with_contents_write_only(self):
        text = (REPO_ROOT / TOKEN_SCRIPT).read_text(encoding="utf-8")
        assert "GITHUB_APP_REPO:-tcg-scout" in text
        assert '\\"permissions\\":{\\"contents\\":\\"write\\"}' in text

    def test_fails_without_the_app_key(self):
        result = subprocess.run(
            ["bash", str(REPO_ROOT / TOKEN_SCRIPT)],
            env={"PATH": "/usr/bin:/bin"},
            capture_output=True,
            text=True,
        )
        assert result.returncode != 0
        assert "GITHUB_APP_PRIVATE_KEY is not set" in result.stderr
        assert result.stdout == ""


class TestScrapeTrigger:
    def test_daily_cron_on_main(self):
        trigger = _load("triggers/scrape-cron.yaml")["trigger"]
        assert trigger["identifier"] == "scout_scrape_daily"
        assert trigger["pipelineIdentifier"] == "scout_scrape"
        assert trigger["enabled"] is True
        assert trigger["source"]["type"] == "Scheduled"
        assert trigger["source"]["spec"]["spec"]["expression"] == "0 6 * * *"
        inputs = yaml.safe_load(trigger["inputYaml"])
        assert inputs["pipeline"]["properties"]["ci"]["codebase"]["build"] == {
            "type": "branch",
            "spec": {"branch": "main"},
        }
        assert inputs["pipeline"]["variables"] == [
            {"name": "restore_from_release", "type": "String", "value": "false"}
        ]


class TestFormatsListRegion:
    def test_region_filter_returns_only_jp_active_formats(self):
        result = CliRunner().invoke(cli, ["formats-list", "--status", "active", "--region", "jp"])
        assert result.exit_code == 0, result.output
        slugs = result.output.split()
        assert slugs, "at least one active JP format is expected during a season"
        assert all(format_region(s) == "jp" for s in slugs)
        assert "tpci-standard-2027" not in slugs

    def test_region_defaults_to_all(self):
        result = CliRunner().invoke(cli, ["formats-list"])
        assert result.output.split() == list(FORMATS)


class TestVerifyPipeline:
    @classmethod
    def setup_class(cls):
        cls.doc = _load("pipelines/verify.yaml")
        cls.pipeline = cls.doc["pipeline"]
        cls.steps = _steps(cls.doc)

    def test_identity_and_codebase(self):
        assert self.pipeline["identifier"] == "scout_verify"
        codebase = self.pipeline["properties"]["ci"]["codebase"]
        assert codebase["connectorRef"] == CODEBASE_CONNECTOR
        assert codebase["repoName"] == REPO_NAME

    def test_runs_on_the_cheapest_cloud_machine(self):
        stage = self.pipeline["stages"][0]["stage"]["spec"]
        assert stage["runtime"] == {"type": "Cloud", "spec": {"size": "xsmall"}}

    def test_python_and_web_gates(self):
        assert [s["identifier"] for s in self.steps] == ["python", "web"]
        python = self.steps[0]["spec"]["command"]
        for gate in ("uv sync --locked", "ruff check .", "ruff format --check .", "pytest tests/"):
            assert gate in python, gate
        web = self.steps[1]["spec"]["command"]
        for gate in ("npm ci", "tsc --noEmit", "eslint . --quiet", "vitest run"):
            assert gate in web, gate

    def test_playwright_is_not_run_on_harness(self):
        """e2e would blow the free-tier credit budget; see the spec's budget table."""
        assert "playwright" not in _run_commands(self.steps).lower()

    def test_no_secrets_needed(self):
        assert "secrets.getValue" not in (HARNESS / "pipelines" / "verify.yaml").read_text()

    def test_dependency_cache_keyed_on_lockfiles(self):
        caching = self.pipeline["stages"][0]["stage"]["spec"]["caching"]
        assert caching["enabled"] is True
        assert 'checksum "uv.lock"' in caching["key"]
        assert 'checksum "web/package-lock.json"' in caching["key"]


def test_step_names_are_harness_safe():
    """Harness rejects step names containing commas or other punctuation."""
    import re

    for name in ("scrape.yaml", "verify.yaml", "monitor.yaml"):
        for step in _steps(_load(f"pipelines/{name}")):
            assert re.fullmatch(r"[a-zA-Z_][-0-9a-zA-Z_\s]{0,127}", step["name"]), step["name"]


class TestVerifyTrigger:
    def test_push_to_main_aborts_previous(self):
        trigger = _load("triggers/verify-on-push.yaml")["trigger"]
        assert trigger["identifier"] == "scout_verify_on_push"
        assert trigger["pipelineIdentifier"] == "scout_verify"
        assert trigger["enabled"] is True
        webhook = trigger["source"]["spec"]
        assert webhook["type"] == "Github"
        assert webhook["spec"]["type"] == "Push"
        assert webhook["spec"]["spec"]["connectorRef"] == CODEBASE_CONNECTOR
        assert webhook["spec"]["spec"]["repoName"] == REPO_NAME
        assert webhook["spec"]["spec"]["autoAbortPreviousExecutions"] is True
        conditions = webhook["spec"]["spec"]["payloadConditions"]
        assert {"key": "targetBranch", "operator": "Equals", "value": "main"} in conditions


class TestMonitorPipeline:
    """Replaces the GitHub Actions freshness check and post-deploy smoke test."""

    @classmethod
    def setup_class(cls):
        cls.doc = _load("pipelines/monitor.yaml")
        cls.pipeline = cls.doc["pipeline"]
        cls.steps = _steps(cls.doc)

    def test_identity_and_codebase(self):
        assert self.pipeline["identifier"] == "scout_monitor"
        assert self.pipeline["projectIdentifier"] == "default_project"
        codebase = self.pipeline["properties"]["ci"]["codebase"]
        assert codebase["connectorRef"] == CODEBASE_CONNECTOR
        assert codebase["repoName"] == REPO_NAME

    def test_runs_on_the_cheapest_cloud_machine(self):
        stage = self.pipeline["stages"][0]["stage"]["spec"]
        assert stage["runtime"] == {"type": "Cloud", "spec": {"size": "xsmall"}}

    def test_runs_both_checks_and_fails_if_either_fails(self):
        assert [s["identifier"] for s in self.steps] == ["check"]
        step = self.steps[0]["spec"]
        assert step["image"].startswith("python:3.12"), "scripts need datetime.UTC (3.11+)"
        command = step["command"]
        assert "python3 scripts/check_freshness.py || rc=1" in command
        assert "python3 scripts/smoke_test.py --manifest web/data-manifest.json" in command
        assert 'exit "$rc"' in command
        assert "set -e" not in command, "set -e would skip the smoke test after a stale manifest"

    def test_no_secrets_needed(self):
        assert "secrets.getValue" not in (HARNESS / "pipelines" / "monitor.yaml").read_text()


def _variables(trigger: dict) -> dict:
    inputs = yaml.safe_load(trigger["inputYaml"])["pipeline"]
    return {v["name"]: v["value"] for v in inputs["variables"]}


class TestMonitorTriggers:
    def test_twice_daily_on_main_without_waiting(self):
        trigger = _load("triggers/monitor-cron.yaml")["trigger"]
        assert trigger["pipelineIdentifier"] == "scout_monitor"
        assert trigger["enabled"] is True
        assert trigger["source"]["spec"]["spec"]["expression"] == "0 3,15 * * *"
        assert _variables(trigger) == {"wait_seconds": "0", "smoke_attempts": "1"}

    def test_manifest_push_waits_for_the_vercel_deploy(self):
        trigger = _load("triggers/monitor-on-deploy.yaml")["trigger"]
        assert trigger["pipelineIdentifier"] == "scout_monitor"
        assert trigger["enabled"] is True
        spec = trigger["source"]["spec"]["spec"]["spec"]
        assert spec["connectorRef"] == CODEBASE_CONNECTOR
        assert spec["repoName"] == REPO_NAME
        assert {"key": "targetBranch", "operator": "Equals", "value": "main"} in spec[
            "payloadConditions"
        ]
        assert {
            "key": "changedFiles",
            "operator": "Equals",
            "value": "web/data-manifest.json",
        } in spec["payloadConditions"]
        variables = _variables(trigger)
        assert int(variables["wait_seconds"]) >= 90
        assert int(variables["smoke_attempts"]) > 1
