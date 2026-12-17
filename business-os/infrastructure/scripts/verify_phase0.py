#!/usr/bin/env python3
"""Deterministic Phase 0 verification gate for business-os."""

from __future__ import annotations

import os
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path
from typing import Any

import yaml

BUSINESS_OS_ROOT = Path(__file__).resolve().parents[2]
PARENT_REPO_ROOT = BUSINESS_OS_ROOT.parent

PHASE0_FILES = (
    "infrastructure/AGENT_EXECUTION_PLAYBOOK.md",
    "infrastructure/PORT_REGISTRY.md",
    "infrastructure/REPO_PROVENANCE.yaml",
    "infrastructure/scripts/check_host_prereqs.sh",
    "infrastructure/scripts/verify_phase0.py",
    "shared/policies/hitl_risk_tiers.yaml",
    "shared/policies/SECURITY_BOUNDARIES.md",
    "shared/policies/STATE_AND_MEMORY_CONTRACT.md",
)

EXPECTED_PHASES = ["5.1", "5.2", "5.3", "5.4", "5.4", "5.5", "5.6", "5.7", "5.8", "5.8"]
EXPECTED_FROZEN_AGPL_REPOS = {"OpenBooks", "postiz-app", "inbox-zero"}

EXPECTED_PORTS = {
    "13000", "13307", "15432", "16333", "16334", "16379",
    "18000", "18010", "18100", "18101", "18200", "18201",
    "18300", "18301", "18302", "18400", "18401", "18410",
    "18500", "18600", "18700", "18701", "18800", "18801",
    "18810", "18811",
}

EXPECTED_NETWORKS = (
    "cos-core",
    "cos-mesh",
    "net-finance",
    "net-support",
    "net-reputation",
    "net-marketing",
    "net-sales",
    "net-inbox",
    "net-receptionist",
    "net-research",
)

EXPECTED_AGENTS = (
    "agent-runtime-sre",
    "agent-architect",
    "agent-memory-rag-engineer",
    "quarantined-research-reader",
    "ollama-coding-engineer",
    "agent-security-auditor",
    "agent-eval-verifier",
)


def load_yaml_file(path: Path, label: str, errors: list[str]) -> Any:
    """Parse a YAML file safely and record an error on failure."""
    if not path.is_file():
        errors.append(f"{label}: missing file at {path}")
        return None
    try:
        return yaml.safe_load(path.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as exc:
        errors.append(f"{label}: failed to parse YAML ({exc})")
        return None


def check_phase0_files(errors: list[str]) -> None:
    """Ensure all 8 Phase 0 files exist and are non-empty."""
    for rel_path in PHASE0_FILES:
        target = BUSINESS_OS_ROOT / rel_path
        if not target.is_file():
            errors.append(f"Missing Phase 0 file: {rel_path}")
        elif target.stat().st_size == 0:
            errors.append(f"Empty Phase 0 file: {rel_path}")


def check_repo_provenance(errors: list[str]) -> None:
    """Validate REPO_PROVENANCE.yaml repository count, order, AGPL freeze, and paths."""
    data = load_yaml_file(
        BUSINESS_OS_ROOT / "infrastructure/REPO_PROVENANCE.yaml",
        "REPO_PROVENANCE.yaml",
        errors,
    )
    if not isinstance(data, dict) or not isinstance(data.get("repositories"), list):
        errors.append("REPO_PROVENANCE.yaml: expected top-level 'repositories' list")
        return

    repos = data["repositories"]
    if len(repos) != 10:
        errors.append(f"REPO_PROVENANCE.yaml: expected 10 repositories, got {len(repos)}")

    phases = [str(r.get("phase", "")) for r in repos if isinstance(r, dict)]
    if phases != EXPECTED_PHASES:
        errors.append(
            f"REPO_PROVENANCE.yaml: phase order mismatch: got {phases}, expected {EXPECTED_PHASES}"
        )

    frozen_agpl = {
        r.get("name")
        for r in repos
        if isinstance(r, dict)
        and r.get("freeze_policy") == "frozen_readonly"
        and "agpl" in str(r.get("license_class", r.get("license", ""))).lower()
    }
    if frozen_agpl != EXPECTED_FROZEN_AGPL_REPOS:
        errors.append(
            f"REPO_PROVENANCE.yaml: frozen_readonly AGPL repos mismatch: "
            f"got {sorted(map(str, frozen_agpl))}, expected {sorted(EXPECTED_FROZEN_AGPL_REPOS)}"
        )

    resolved_root = BUSINESS_OS_ROOT.resolve()
    for idx, repo in enumerate(repos):
        if not isinstance(repo, dict):
            errors.append(f"REPO_PROVENANCE.yaml: entry {idx} is not a mapping")
            continue
        rel_repo_path = repo.get("local_path") or repo.get("path")
        name = repo.get("name", f"index-{idx}")
        if not rel_repo_path or not isinstance(rel_repo_path, str):
            errors.append(f"REPO_PROVENANCE.yaml: repo '{name}' missing path/local_path")
            continue
        candidate = (BUSINESS_OS_ROOT / rel_repo_path).resolve()
        try:
            candidate.relative_to(resolved_root)
        except ValueError:
            errors.append(f"REPO_PROVENANCE.yaml: repo '{name}' escapes business-os/: {rel_repo_path}")
            continue
        if not candidate.exists():
            errors.append(f"REPO_PROVENANCE.yaml: repo '{name}' path missing on disk: {rel_repo_path}")


def check_hitl_risk_tiers(errors: list[str]) -> None:
    """Validate hitl_risk_tiers.yaml schema, fail-closed default, and T0..T4 definitions."""
    data = load_yaml_file(
        BUSINESS_OS_ROOT / "shared/policies/hitl_risk_tiers.yaml",
        "hitl_risk_tiers.yaml",
        errors,
    )
    if not isinstance(data, dict):
        errors.append("hitl_risk_tiers.yaml: expected top-level mapping")
        return

    if data.get("default_on_expiry") != "deny":
        errors.append(
            f"hitl_risk_tiers.yaml: default_on_expiry must be 'deny', got {data.get('default_on_expiry')!r}"
        )

    tiers = data.get("tiers")
    if not isinstance(tiers, list):
        errors.append("hitl_risk_tiers.yaml: expected 'tiers' list")
        return

    tier_map: dict[str, dict[str, Any]] = {}
    for item in tiers:
        if isinstance(item, dict) and isinstance(item.get("tier"), str):
            tier_map[item["tier"]] = item

    expected_tiers = ["T0", "T1", "T2", "T3", "T4"]
    actual_tiers = [t.get("tier") for t in tiers if isinstance(t, dict)]
    if actual_tiers != expected_tiers:
        errors.append(
            f"hitl_risk_tiers.yaml: expected tiers {expected_tiers}, got {actual_tiers}"
        )

    t4 = tier_map.get("T4")
    if t4 is None:
        errors.append("hitl_risk_tiers.yaml: missing T4 tier definition")
    elif t4.get("withheld_from_cos_tokens") is not True:
        errors.append("hitl_risk_tiers.yaml: T4 must set withheld_from_cos_tokens: true")


def check_port_registry(errors: list[str]) -> None:
    """Validate PORT_REGISTRY.md defines all 26 unique ports and 10 Docker networks."""
    path = BUSINESS_OS_ROOT / "infrastructure/PORT_REGISTRY.md"
    if not path.is_file():
        errors.append("PORT_REGISTRY.md: file missing")
        return
    text = path.read_text(encoding="utf-8")

    bindings = re.findall(r"127\.0\.0\.1:(\d+):", text)
    counts = Counter(bindings)
    duplicates = sorted(port for port, count in counts.items() if count > 1)
    if duplicates:
        errors.append(f"PORT_REGISTRY.md: duplicate 127.0.0.1:<port>: bindings found: {duplicates}")

    found_ports = set(bindings)
    missing_ports = sorted(EXPECTED_PORTS - found_ports)
    extra_ports = sorted(found_ports - EXPECTED_PORTS)
    if missing_ports:
        errors.append(f"PORT_REGISTRY.md: missing expected 127.0.0.1:<port>: bindings: {missing_ports}")
    if extra_ports:
        errors.append(f"PORT_REGISTRY.md: unexpected 127.0.0.1:<port>: bindings: {extra_ports}")

    for network in EXPECTED_NETWORKS:
        if not re.search(rf"(?<![\w-]){re.escape(network)}(?![\w-])", text):
            errors.append(f"PORT_REGISTRY.md: missing network '{network}'")


def check_playbook_agents(errors: list[str]) -> None:
    """Validate AGENT_EXECUTION_PLAYBOOK.md references all 7 custom agents."""
    path = BUSINESS_OS_ROOT / "infrastructure/AGENT_EXECUTION_PLAYBOOK.md"
    if not path.is_file():
        errors.append("AGENT_EXECUTION_PLAYBOOK.md: file missing")
        return
    text = path.read_text(encoding="utf-8")
    for agent in EXPECTED_AGENTS:
        if not re.search(rf"(?<![\w-]){re.escape(agent)}(?![\w-])", text):
            errors.append(f"AGENT_EXECUTION_PLAYBOOK.md: missing agent '{agent}'")


def check_host_prereqs_script(errors: list[str]) -> None:
    """Validate check_host_prereqs.sh is executable and passes bash syntax check."""
    script = BUSINESS_OS_ROOT / "infrastructure/scripts/check_host_prereqs.sh"
    if not script.is_file():
        errors.append("check_host_prereqs.sh: file missing")
        return
    if not os.access(script, os.X_OK):
        errors.append("check_host_prereqs.sh: file is not executable")
    proc = subprocess.run(
        ["bash", "-n", str(script)],
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        detail = proc.stderr.strip() or proc.stdout.strip() or f"exit {proc.returncode}"
        errors.append(f"check_host_prereqs.sh: bash -n failed ({detail})")


def check_agents_clean_git_status(errors: list[str]) -> None:
    """Verify git status --short on parent repo root shows no dirty files under business-os/agents/."""
    proc = subprocess.run(
        ["git", "-C", str(PARENT_REPO_ROOT), "status", "--short"],
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        detail = proc.stderr.strip() or proc.stdout.strip() or f"exit {proc.returncode}"
        errors.append(f"git status --short failed at {PARENT_REPO_ROOT}: {detail}")
        return

    dirty_agents = [
        line for line in proc.stdout.splitlines() if "business-os/agents/" in line
    ]
    if dirty_agents:
        errors.append(
            "git status --short reports modified/untracked files under business-os/agents/: "
            + "; ".join(dirty_agents)
        )


def main() -> int:
    """Run all Phase 0 deterministic checks and report pass/fail status."""
    errors: list[str] = []
    check_phase0_files(errors)
    check_repo_provenance(errors)
    check_hitl_risk_tiers(errors)
    check_port_registry(errors)
    check_playbook_agents(errors)
    check_host_prereqs_script(errors)
    check_agents_clean_git_status(errors)

    if errors:
        print("PHASE0_VERIFICATION_FAILED", file=sys.stderr)
        for err in errors:
            print(f"- {err}", file=sys.stderr)
        return 1

    print("PHASE0_VERIFICATION_PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
