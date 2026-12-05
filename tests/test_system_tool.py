from __future__ import annotations

import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPOSITORY_ROOT / "scripts"))

import system_tool  # noqa: E402


AGENT = """---
name: example-reviewer
description: Review a proposed change when independent correctness evidence is required.
capabilities: [read, search, shell]
mutation_policy: read-only
evidence_policy: required
---
# Example Reviewer

Inspect the change, run the narrowest meaningful checks, and return a cited verdict.
"""


SKILL = """---
name: example-skill
description: Exercise a deterministic example when the test fixture needs a valid skill.
---
# Example Skill

Run the check and finish only after its observable result is recorded.
"""


class RepositoryFixture:
    def __init__(self):
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary_directory.name)
        (self.root / "agents").mkdir()
        (self.root / "skills" / "example-skill").mkdir(parents=True)
        (self.root / "core").mkdir()
        (self.root / "agents" / "example-reviewer.md").write_text(AGENT, encoding="utf-8")
        (self.root / "skills" / "example-skill" / "SKILL.md").write_text(SKILL, encoding="utf-8")
        (self.root / "core" / "example.json").write_text("{}\n", encoding="utf-8")

    def cleanup(self):
        self.temporary_directory.cleanup()


class AgentParsingTests(unittest.TestCase):
    def test_normalizes_agent_metadata_and_body(self):
        fixture = RepositoryFixture()
        self.addCleanup(fixture.cleanup)

        agent = system_tool.normalized_agent(fixture.root / "agents" / "example-reviewer.md")

        self.assertEqual("example-reviewer", agent["name"])
        self.assertEqual(["read", "search", "shell"], agent["capabilities"])
        self.assertIn("cited verdict", agent["instructions"])

    def test_rejects_filename_name_mismatch(self):
        fixture = RepositoryFixture()
        self.addCleanup(fixture.cleanup)
        wrong_path = fixture.root / "agents" / "wrong.md"
        wrong_path.write_text(AGENT, encoding="utf-8")

        with self.assertRaises(system_tool.ValidationError):
            system_tool.normalized_agent(wrong_path)


class AdapterTests(unittest.TestCase):
    def test_generates_equivalent_codex_and_claude_adapters(self):
        fixture = RepositoryFixture()
        self.addCleanup(fixture.cleanup)
        output = fixture.root / "generated"

        system_tool.render_adapters(fixture.root, output)

        codex = (output / "codex" / "agents" / "example-reviewer.toml").read_text(encoding="utf-8")
        claude = (output / "claude-code" / "agents" / "example-reviewer.md").read_text(encoding="utf-8")
        self.assertIn('name = "example-reviewer"', codex)
        self.assertIn("tools: Read, Grep, Glob, Bash", claude)
        self.assertIn("Mutation policy: `read-only`", claude)

    def test_drift_check_detects_modified_generated_file(self):
        fixture = RepositoryFixture()
        self.addCleanup(fixture.cleanup)
        system_tool.render_adapters(fixture.root, fixture.root / "adapters")
        adapter = fixture.root / "adapters" / "codex" / "agents" / "example-reviewer.toml"
        adapter.write_text("drift\n", encoding="utf-8")

        errors = system_tool.check_drift(fixture.root)

        self.assertTrue(any("content drift" in error for error in errors))


class PolicyTests(unittest.TestCase):
    def setUp(self):
        self.profile = {
            "schema_version": 1,
            "protected_branches": ["stable", "production/*"],
            "production_patterns": ["prod.example.test"],
        }

    def test_blocks_force_push(self):
        errors = system_tool.guard_command("git push --force origin feature/demo", self.profile)
        self.assertTrue(any("force push" in error for error in errors))

    def test_allows_force_with_lease_when_no_other_gate_applies(self):
        errors = system_tool.guard_command("git push --force-with-lease origin feature/demo", self.profile)
        self.assertEqual([], errors)

    def test_requires_human_gate_for_pull_request_merge(self):
        errors = system_tool.guard_command("gh pr merge 42 --squash", self.profile)
        self.assertTrue(any("merge approval" in error for error in errors))

    def test_gate_grant_is_explicit_and_scoped(self):
        with patch.dict(os.environ, {"AGENT_SYSTEM_APPROVAL": "merge"}, clear=False):
            errors = system_tool.guard_command("gh pr merge 42 --squash", self.profile)
        self.assertEqual([], errors)

    def test_production_target_requires_production_gate(self):
        errors = system_tool.guard_command("deploy --host prod.example.test", self.profile)
        self.assertTrue(any("production-targeting" in error for error in errors))


class AuditTests(unittest.TestCase):
    def test_detects_home_paths_without_echoing_the_value(self):
        private_path = "read /" + "Users/example/private/file"
        errors = system_tool.audit_text(private_path, "fixture", [])
        self.assertEqual(["fixture: possible absolute home path"], errors)

    def test_detects_denylist_term_without_echoing_the_term(self):
        errors = system_tool.audit_text("Internal-Customer", "fixture", ["internal-customer"])
        self.assertEqual(["fixture: private denylist term detected"], errors)

    def test_clean_example_passes(self):
        self.assertEqual([], system_tool.audit_text("token = ${TOKEN}", "fixture", []))


class ValidationTests(unittest.TestCase):
    def test_valid_fixture_passes(self):
        fixture = RepositoryFixture()
        self.addCleanup(fixture.cleanup)
        self.assertEqual([], system_tool.validate(fixture.root))


if __name__ == "__main__":
    unittest.main()
