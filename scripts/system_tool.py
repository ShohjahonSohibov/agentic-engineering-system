#!/usr/bin/env python3
"""Dependency-free validation, adapter generation, and safety gates."""

from __future__ import annotations

import argparse
import fnmatch
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Iterable


CAPABILITIES = {"read", "search", "shell", "write", "web", "issue-tracker"}
MUTATION_POLICIES = {"read-only", "workspace-write", "external-write"}
EVIDENCE_POLICIES = {"required", "recommended"}
NAME_PATTERN = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
TEXT_SUFFIXES = {
    ".json",
    ".md",
    ".mmd",
    ".py",
    ".sh",
    ".toml",
    ".txt",
    ".yaml",
    ".yml",
}
SECRET_PATTERNS = {
    "private key": re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    "AWS access key": re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    "GitHub token": re.compile(r"\bgh[pousr]_[A-Za-z0-9_]{20,}\b"),
    "Slack token": re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{20,}\b"),
    "JWT": re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b"),
    "absolute home path": re.compile(r"/(?:Users|home)/[^/\s]+/"),
    "literal secret assignment": re.compile(
        r"(?i)\b(?:password|token|secret|api[_-]?key)\b\s*[:=]\s*[\"']"
        r"(?!\$\{|<|example|redacted|replace)[^\"']{8,}[\"']"
    ),
}
MARKDOWN_LINK = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
MERMAID_START = re.compile(
    r"^(?:flowchart|graph|sequenceDiagram|classDiagram|stateDiagram(?:-v2)?|"
    r"erDiagram|gantt|timeline|mindmap|gitGraph)\b"
)


class ValidationError(Exception):
    """Expected content or policy validation failure."""


def parse_scalar(value: str):
    value = value.strip()
    if not value:
        return ""
    if value.startswith("[") and value.endswith("]"):
        return [item.strip().strip("\"'") for item in value[1:-1].split(",") if item.strip()]
    if value.startswith(("\"", "'")):
        try:
            return json.loads(value)
        except json.JSONDecodeError:
            return value.strip("\"'")
    return value


def parse_frontmatter(path: Path) -> tuple[dict, str]:
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        raise ValidationError(f"{path}: missing YAML frontmatter")
    try:
        end = next(index for index in range(1, len(lines)) if lines[index].strip() == "---")
    except StopIteration as error:
        raise ValidationError(f"{path}: unclosed YAML frontmatter") from error

    metadata: dict[str, object] = {}
    index = 1
    while index < end:
        line = lines[index]
        if not line.strip() or line.lstrip().startswith("#"):
            index += 1
            continue
        if ":" not in line or line.startswith((" ", "\t")):
            raise ValidationError(f"{path}:{index + 1}: unsupported frontmatter syntax")
        key, raw_value = line.split(":", 1)
        key = key.strip()
        raw_value = raw_value.strip()
        if raw_value in {">", "|"}:
            block: list[str] = []
            index += 1
            while index < end and (not lines[index].strip() or lines[index].startswith((" ", "\t"))):
                block.append(lines[index].strip())
                index += 1
            metadata[key] = (" " if raw_value == ">" else "\n").join(block).strip()
            continue
        metadata[key] = parse_scalar(raw_value)
        index += 1

    body = "\n".join(lines[end + 1 :]).strip() + "\n"
    return metadata, body


def normalized_agent(path: Path) -> dict:
    metadata, body = parse_frontmatter(path)
    required = {"name", "description", "capabilities", "mutation_policy", "evidence_policy"}
    missing = sorted(required - metadata.keys())
    if missing:
        raise ValidationError(f"{path}: missing agent fields: {', '.join(missing)}")

    name = str(metadata["name"])
    description = str(metadata["description"])
    capabilities = metadata["capabilities"]
    if not NAME_PATTERN.fullmatch(name) or len(name) > 64:
        raise ValidationError(f"{path}: invalid agent name {name!r}")
    if path.stem != name:
        raise ValidationError(f"{path}: filename must match agent name {name!r}")
    if not 20 <= len(description) <= 600:
        raise ValidationError(f"{path}: description must be 20..600 characters")
    if not isinstance(capabilities, list) or not set(capabilities) <= CAPABILITIES:
        raise ValidationError(f"{path}: capabilities must be chosen from {sorted(CAPABILITIES)}")
    if metadata["mutation_policy"] not in MUTATION_POLICIES:
        raise ValidationError(f"{path}: invalid mutation_policy")
    if metadata["evidence_policy"] not in EVIDENCE_POLICIES:
        raise ValidationError(f"{path}: invalid evidence_policy")
    if len(body.strip()) < 40:
        raise ValidationError(f"{path}: instructions are too short")
    return {
        "name": name,
        "description": description,
        "capabilities": capabilities,
        "mutation_policy": metadata["mutation_policy"],
        "evidence_policy": metadata["evidence_policy"],
        "instructions": body,
    }


def validate_agents(root: Path) -> list[str]:
    errors: list[str] = []
    names: set[str] = set()
    paths = sorted((root / "agents").glob("*.md"))
    if not paths:
        return ["agents/: no canonical agents found"]
    for path in paths:
        try:
            agent = normalized_agent(path)
            if agent["name"] in names:
                errors.append(f"{path}: duplicate agent name {agent['name']}")
            names.add(agent["name"])
        except (OSError, ValidationError) as error:
            errors.append(str(error))
    return errors


def validate_skills(root: Path) -> list[str]:
    errors: list[str] = []
    paths = sorted((root / "skills").glob("**/SKILL.md"))
    if not paths:
        return ["skills/: no skills found"]
    names: set[str] = set()
    for path in paths:
        try:
            metadata, body = parse_frontmatter(path)
            name = str(metadata.get("name", ""))
            description = str(metadata.get("description", ""))
            if not NAME_PATTERN.fullmatch(name) or len(name) > 64:
                errors.append(f"{path}: invalid skill name {name!r}")
            if path.parent.name != name:
                errors.append(f"{path}: folder must match skill name {name!r}")
            if not description:
                errors.append(f"{path}: missing description")
            if name in names:
                errors.append(f"{path}: duplicate skill name {name}")
            names.add(name)
            if len(body.strip()) < 30:
                errors.append(f"{path}: skill body is too short")
            if re.search(
                r"\b(?:TODO|TBD|FIXME)\b|\{\{[^}]+\}\}|\[PLACEHOLDER\]|^PLACEHOLDER:",
                body,
                re.IGNORECASE | re.MULTILINE,
            ):
                errors.append(f"{path}: unfinished scaffold marker")
        except (OSError, ValidationError) as error:
            errors.append(str(error))
    return errors


def markdown_files(root: Path) -> Iterable[Path]:
    for path in root.rglob("*.md"):
        if ".git" not in path.parts and "adapters" not in path.parts:
            yield path


def validate_links(root: Path) -> list[str]:
    errors: list[str] = []
    for path in markdown_files(root):
        text = path.read_text(encoding="utf-8")
        for raw_target in MARKDOWN_LINK.findall(text):
            target = raw_target.strip().split(maxsplit=1)[0].strip("<>\"'")
            if not target or target.startswith(("#", "http://", "https://", "mailto:", "codex://")):
                continue
            local_target = target.split("#", 1)[0]
            if local_target and not (path.parent / local_target).resolve().exists():
                errors.append(f"{path}: broken relative link {target}")
    return errors


def validate_mermaid(root: Path) -> list[str]:
    errors: list[str] = []
    for path in root.rglob("*.md"):
        if ".git" in path.parts:
            continue
        text = path.read_text(encoding="utf-8")
        mermaid_starts = text.count("```mermaid")
        mermaid_blocks = len(re.findall(r"```mermaid\s*\n.*?```", text, re.DOTALL))
        if mermaid_starts != mermaid_blocks:
            errors.append(f"{path}: unclosed Mermaid fence")
        for block in re.findall(r"```mermaid\s*\n(.*?)```", text, re.DOTALL):
            first = next((line.strip() for line in block.splitlines() if line.strip()), "")
            if not MERMAID_START.match(first):
                errors.append(f"{path}: Mermaid block has unsupported start {first!r}")
    for path in root.rglob("*.mmd"):
        first = next((line.strip() for line in path.read_text(encoding="utf-8").splitlines() if line.strip()), "")
        if not MERMAID_START.match(first):
            errors.append(f"{path}: Mermaid source has unsupported start {first!r}")
    return errors


def validate_json(root: Path) -> list[str]:
    errors: list[str] = []
    for path in root.rglob("*.json"):
        if ".git" in path.parts:
            continue
        try:
            json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as error:
            errors.append(f"{path}: invalid JSON: {error}")
    profile_path = root / "core" / "project-profile.example.json"
    if profile_path.exists():
        profile = json.loads(profile_path.read_text(encoding="utf-8"))
        required = {
            "schema_version",
            "project",
            "protected_branches",
            "production_patterns",
            "approval_gates",
            "checks",
        }
        missing = sorted(required - profile.keys())
        if missing:
            errors.append(f"{profile_path}: missing fields: {', '.join(missing)}")
        if profile.get("schema_version") != 1:
            errors.append(f"{profile_path}: schema_version must be 1")
    return errors


def validate(root: Path) -> list[str]:
    return (
        validate_agents(root)
        + validate_skills(root)
        + validate_links(root)
        + validate_mermaid(root)
        + validate_json(root)
    )


def claude_tools(capabilities: list[str]) -> list[str]:
    mapping = {
        "read": ["Read"],
        "search": ["Grep", "Glob"],
        "shell": ["Bash"],
        "write": ["Edit", "Write"],
        "web": ["WebFetch", "WebSearch"],
    }
    tools: list[str] = []
    for capability in capabilities:
        for tool in mapping.get(capability, []):
            if tool not in tools:
                tools.append(tool)
    return tools


def codex_adapter(agent: dict) -> str:
    policy = (
        f"Mutation policy: {agent['mutation_policy']}. "
        f"Evidence policy: {agent['evidence_policy']}.\n\n"
    )
    return (
        f"name = {json.dumps(agent['name'])}\n"
        f"description = {json.dumps(agent['description'])}\n"
        f"developer_instructions = {json.dumps(policy + agent['instructions'])}\n"
    )


def claude_adapter(agent: dict) -> str:
    tools = ", ".join(claude_tools(agent["capabilities"]))
    metadata = [
        "---",
        f"name: {agent['name']}",
        f"description: {json.dumps(agent['description'])}",
    ]
    if tools:
        metadata.append(f"tools: {tools}")
    metadata.extend(["---", ""])
    policy = (
        "## Runtime policy\n\n"
        f"- Mutation policy: `{agent['mutation_policy']}`.\n"
        f"- Evidence policy: `{agent['evidence_policy']}`.\n\n"
    )
    return ("\n".join(metadata) + agent["instructions"].rstrip() + "\n\n" + policy).rstrip() + "\n"


def render_adapters(root: Path, output_root: Path) -> None:
    codex_dir = output_root / "codex" / "agents"
    claude_dir = output_root / "claude-code" / "agents"
    codex_dir.mkdir(parents=True, exist_ok=True)
    claude_dir.mkdir(parents=True, exist_ok=True)
    expected_codex: set[Path] = set()
    expected_claude: set[Path] = set()
    for path in sorted((root / "agents").glob("*.md")):
        agent = normalized_agent(path)
        codex_path = codex_dir / f"{agent['name']}.toml"
        claude_path = claude_dir / f"{agent['name']}.md"
        codex_path.write_text(codex_adapter(agent), encoding="utf-8")
        claude_path.write_text(claude_adapter(agent), encoding="utf-8")
        expected_codex.add(codex_path)
        expected_claude.add(claude_path)
    for path in set(codex_dir.glob("*.toml")) - expected_codex:
        path.unlink()
    for path in set(claude_dir.glob("*.md")) - expected_claude:
        path.unlink()


def directory_snapshot(path: Path) -> dict[str, str]:
    if not path.exists():
        return {}
    return {
        str(file.relative_to(path)): file.read_text(encoding="utf-8")
        for file in sorted(path.rglob("*"))
        if file.is_file()
    }


def check_drift(root: Path) -> list[str]:
    with tempfile.TemporaryDirectory() as temp_directory:
        generated = Path(temp_directory)
        render_adapters(root, generated)
        expected = directory_snapshot(generated)
        actual = directory_snapshot(root / "adapters")
        if expected == actual:
            return []
        errors: list[str] = []
        for name in sorted(expected.keys() - actual.keys()):
            errors.append(f"adapters/{name}: missing generated adapter")
        for name in sorted(actual.keys() - expected.keys()):
            errors.append(f"adapters/{name}: stale generated adapter")
        for name in sorted(expected.keys() & actual.keys()):
            if expected[name] != actual[name]:
                errors.append(f"adapters/{name}: generated content drift")
        return errors


def load_denylist(path: Path | None) -> list[str]:
    if not path:
        return []
    if not path.exists():
        raise ValidationError(f"denylist not found: {path}")
    return [
        line.strip().casefold()
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    ]


def auditable_files(root: Path) -> Iterable[Path]:
    for path in root.rglob("*"):
        if not path.is_file() or ".git" in path.parts:
            continue
        if path.suffix.lower() in TEXT_SUFFIXES or path.name in {"LICENSE", "NOTICE"}:
            yield path


def audit_text(text: str, label: str, denylist: list[str]) -> list[str]:
    errors: list[str] = []
    for name, pattern in SECRET_PATTERNS.items():
        if pattern.search(text):
            errors.append(f"{label}: possible {name}")
    folded = text.casefold()
    for term in denylist:
        if term in folded:
            errors.append(f"{label}: private denylist term detected")
    return errors


def audit(root: Path, denylist_path: Path | None) -> list[str]:
    denylist = load_denylist(denylist_path)
    errors: list[str] = []
    forbidden_names = {".env", "auth.json", "credentials.json", "id_rsa", "id_ed25519"}
    for path in root.rglob("*"):
        if path.is_file() and path.name in forbidden_names:
            errors.append(f"{path}: forbidden sensitive filename")
    for path in auditable_files(root):
        try:
            errors.extend(audit_text(path.read_text(encoding="utf-8"), str(path), denylist))
        except UnicodeDecodeError:
            errors.append(f"{path}: expected text file is not UTF-8")
    return errors


def load_profile(path: Path) -> dict:
    try:
        profile = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise ValidationError(f"cannot read project profile {path}: {error}") from error
    if profile.get("schema_version") != 1:
        raise ValidationError("project profile schema_version must be 1")
    return profile


def granted_gates() -> set[str]:
    return {gate.strip() for gate in os.environ.get("AGENT_SYSTEM_APPROVAL", "").split(",") if gate.strip()}


def guard_command(command: str, profile: dict) -> list[str]:
    errors: list[str] = []
    grants = granted_gates()
    if re.search(r"\bgit\s+push\b[^\n]*(?:\s--force(?:\s|=|$)|\s-f(?:\s|$))", command):
        errors.append("force push is blocked; use --force-with-lease only after explicit project approval")
    if re.search(r"\bgh\s+pr\s+create\b", command) and "open-pr" not in grants:
        errors.append("opening a pull request requires the open-pr approval gate")
    if re.search(r"\bgh\s+pr\s+merge\b", command) and "merge" not in grants:
        errors.append("merging a pull request requires the merge approval gate")
    lowered = command.casefold()
    for pattern in profile.get("production_patterns", []):
        if pattern.casefold() in lowered and "deploy-production" not in grants:
            errors.append("a production-targeting command requires the deploy-production approval gate")
            break
    push_match = re.search(r"\bgit\s+push\b([^\n]*)", command)
    if push_match and "merge" not in grants:
        push_tail = push_match.group(1)
        for branch_pattern in profile.get("protected_branches", []):
            tokens = re.findall(r"[A-Za-z0-9_./*-]+", push_tail)
            if any(fnmatch.fnmatch(token.split(":")[-1], branch_pattern) for token in tokens):
                errors.append("pushing a protected branch requires the merge approval gate")
                break
    return errors


def run_checks(profile: dict, category: str) -> int:
    commands = profile.get("checks", {}).get(category, [])
    for command in commands:
        print(f"[{category}] {command}")
        completed = subprocess.run(command, shell=True, check=False)
        if completed.returncode != 0:
            return completed.returncode
    return 0


def print_errors(errors: list[str]) -> int:
    if not errors:
        print("PASS")
        return 0
    for error in errors:
        print(f"FAIL: {error}", file=sys.stderr)
    return 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    subparsers = parser.add_subparsers(dest="command", required=True)
    subparsers.add_parser("validate")
    subparsers.add_parser("generate-adapters")
    subparsers.add_parser("check-drift")
    audit_parser = subparsers.add_parser("audit")
    audit_parser.add_argument("--denylist", type=Path)
    guard_parser = subparsers.add_parser("guard-command")
    guard_parser.add_argument("--profile", type=Path, required=True)
    guard_parser.add_argument("--action")
    scan_parser = subparsers.add_parser("scan-input")
    scan_parser.add_argument("--denylist", type=Path)
    checks_parser = subparsers.add_parser("run-checks")
    checks_parser.add_argument("--profile", type=Path, required=True)
    checks_parser.add_argument("--category", choices=["build", "test", "invariants"], required=True)
    return parser


def main() -> int:
    args = build_parser().parse_args()
    root = args.root.resolve()
    try:
        if args.command == "validate":
            return print_errors(validate(root))
        if args.command == "generate-adapters":
            render_adapters(root, root / "adapters")
            print("Generated Codex and Claude Code adapters")
            return 0
        if args.command == "check-drift":
            return print_errors(check_drift(root))
        if args.command == "audit":
            return print_errors(audit(root, args.denylist))
        if args.command == "guard-command":
            action = args.action if args.action is not None else sys.stdin.read()
            return print_errors(guard_command(action, load_profile(args.profile)))
        if args.command == "scan-input":
            denylist = load_denylist(args.denylist)
            return print_errors(audit_text(sys.stdin.read(), "stdin", denylist))
        if args.command == "run-checks":
            return run_checks(load_profile(args.profile), args.category)
    except ValidationError as error:
        print(f"FAIL: {error}", file=sys.stderr)
        return 2
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
