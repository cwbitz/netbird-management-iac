#!/usr/bin/env python3
"""Audit the example host files against the project's knobs.

`make prep` copies the example (comment-free) to
``inventory/host_vars/<host>/main.yml`` and
``inventory/host_vars/<host>/.config/netbird/tenant.yml``, so the examples are
the templates for every new host and must carry every operator knob with its
project default. This audit (run by ``make lint`` / CI) keeps that true:

* **Presence** — every operator knob, i.e. every variable declared in
  ``inventory/group_vars/**/main.yml`` or ``roles/*/defaults/main.yml``, must be
  represented in the example.
* **Value** — its example value must equal the EFFECTIVE default (group_vars wins
  over the role default), so scaffolding a host is behaviour-neutral.
* **Derived knobs** — a knob whose value is derived from another variable at run
  time (e.g. ``x | default(<derived>)``) is NOT an operator knob: it must be
  omitted from the example (setting it, even empty, defeats the derivation).
* Not per-host knobs (skipped): the SSH connection wiring, the control-node
  baseline, role-internal constants and vault-bound secrets — see the explicit
  sets below. Playbook-level knobs are presence-checked through ``EXTRA``.

Standard library only (like the other scripts/), so a plain `python3` can run it.
Values are compared with a small scalar parser; a key whose value is a block or
nested structure is presence-checked only.

Usage: audit_example_knobs.py [repo root]      # exit 1 with a report on failure
"""
from __future__ import annotations

import glob
import os
import re
import sys

WIRING = {
    "ssh_user", "ssh_password",
    "ssh_privkey_file", "ssh_become", "ssh_common_args",
    "ansible_user", "ansible_password", "ansible_ssh_private_key_file",
    "ansible_become", "ansible_ssh_common_args", "become", "user", "password",
    "privkey", "pubkey", "root", "admin", "iac", "legacy", "ansible",
    "ansible_core_min_version", "ansible_core_max_version",
    "ansible_core_allow_untested",
}
INTERNAL = {
    "agent_dir", "monitoring_dir",
    "apt_lock_timeout",
    "netbird_agent_version", "alloy_version",
    "server_image", "server_version", "dashboard_image", "dashboard_version",
    "traefik_image", "traefik_version",
    "network_name", "network_subnet", "network_gateway", "traefik_ip",
    "netbird_project_name",
    "users", "users_shell", "users_sudoers_file",
    "users_root_pam_password", "users_admin_pam_password", "users_iac_pam_password",
    "sshd_cfg", "sshd_permit_root_login",
    "sshd_password_authentication", "sshd_kbd_interactive_authentication",
}
VAULT_BOUND: set[str] = set()
DERIVED = {"users_admin_pam_salt", "users_iac_pam_salt", "apt_security_mirror", "netbird_peer_setup_key", "owner_entry", "owner_email", "owner_name"}
EXTRA = {
    "mirrors", "timezone", "allow_root_login", "is_test_host",
}

EXAMPLE_REL = "inventory/host_vars/example/main.yml"
TENANT_EXAMPLE_REL = "inventory/host_vars/example/.config/netbird/tenant.yml.example"

KEY_RE = re.compile(r"^\s*([A-Za-z_][A-Za-z0-9_]*):\s*(.*)$")
CKEY_RE = re.compile(r"^\s*#\s*([A-Za-z_][A-Za-z0-9_]*):\s*(.*)$")


def strip_inline_comment(raw: str) -> str:
    """Drop a trailing ` # comment` that is outside quotes."""
    quote = ""
    for index, char in enumerate(raw):
        if quote:
            if char == quote:
                quote = ""
        elif char in "\"'":
            quote = char
        elif char == "#" and (index == 0 or raw[index - 1].isspace()):
            return raw[:index]
    return raw


def split_top_level(text: str) -> list[str]:
    """Split a flow collection body on commas that are outside quotes."""
    items, current, quote, depth = [], "", "", 0
    for char in text:
        if quote:
            current += char
            if char == quote:
                quote = ""
            continue
        if char in "\"'":
            quote = char
            current += char
        elif char in "[{":
            depth += 1
            current += char
        elif char in "]}":
            depth -= 1
            current += char
        elif char == "," and depth == 0:
            items.append(current)
            current = ""
        else:
            current += char
    if current.strip():
        items.append(current)
    return items


def parse_scalar(raw: str):
    """Parse the YAML subset used by the knob values; None = block/nested."""
    text = strip_inline_comment(raw).strip()
    if text == "":
        return None
    if text in ("true", "True"):
        return True
    if text in ("false", "False"):
        return False
    if text.startswith("[") and text.endswith("]"):
        body = text[1:-1].strip()
        return [parse_scalar(item) for item in split_top_level(body)] if body else []
    if len(text) >= 2 and text[0] == text[-1] and text[0] in "\"'":
        return text[1:-1]
    try:
        return int(text)
    except ValueError:
        return text


def scan(path: str) -> tuple[dict, dict]:
    """Return ({key: value}, {key: value}) for ACTIVE and COMMENTED lines."""
    active: dict = {}
    commented: dict = {}
    try:
        handle = open(path, encoding="utf-8")
    except OSError:
        return active, commented
    with handle:
        for line in handle:
            if (m := KEY_RE.match(line)):
                active[m.group(1)] = parse_scalar(m.group(2))
            elif (m := CKEY_RE.match(line)):
                commented[m.group(1)] = parse_scalar(m.group(2))
    return active, commented


def declared_knobs(root: str) -> dict[str, tuple[object, str]]:
    """Effective default per knob: role defaults first, group_vars win."""
    knobs: dict[str, tuple[object, str]] = {}
    paths = sorted(glob.glob(os.path.join(root, "roles/*/defaults/main.yml")))
    paths += sorted(glob.glob(os.path.join(root, "inventory/group_vars/*/main.yml")))
    for path in paths:
        for key, value in scan(path)[0].items():
            knobs[key] = (value, os.path.relpath(path, root))
    return knobs


def schema_keys(root):
    """Return the top-level keys of operator_knob_schema (stdlib only)."""
    path = os.path.join(root, "inventory/knob_schema.yml")
    if not os.path.isfile(path):
        return set()
    keys = set()
    in_schema = False
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            if line.startswith("operator_knob_schema:"):
                in_schema = True
                continue
            if not in_schema:
                continue
            if line.strip() and not line[0].isspace():
                break
            match = re.match(r"^  ([A-Za-z_][A-Za-z0-9_]*):", line)
            if match:
                keys.add(match.group(1))
    return keys


def example_top_keys(path):
    keys = set()
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            match = re.match(r"^([A-Za-z_][A-Za-z0-9_]*):", line)
            if match:
                keys.add(match.group(1))
    return keys


def main(argv: list[str]) -> int:
    root = argv[1] if len(argv) > 1 else os.getcwd()
    example = os.path.join(root, EXAMPLE_REL)
    tenant_example = os.path.join(root, TENANT_EXAMPLE_REL)
    for path in (example, tenant_example):
        if not os.path.isfile(path):
            print(f"ERROR: {path} does not exist", file=sys.stderr)
            return 1
    active, commented = scan(example)
    tenant_active, tenant_commented = scan(tenant_example)

    problems: list[str] = []
    schema = schema_keys(root)
    example_top = example_top_keys(example)
    tenant_top = example_top_keys(tenant_example)
    for key in sorted(example_top & tenant_top):
        problems.append(
            f"{key}: present in both {EXAMPLE_REL} and {TENANT_EXAMPLE_REL}; "
            f"tenant state lives only in the tenant file"
        )
    for key in sorted(example_top - tenant_top - schema):
        problems.append(f"{key}: present in the example but missing from inventory/knob_schema.yml")
    for key in sorted(tenant_top - example_top - schema):
        problems.append(f"{key}: present in the tenant example but missing from inventory/knob_schema.yml")
    for key in sorted(schema - (example_top | tenant_top)):
        problems.append(f"{key}: in inventory/knob_schema.yml but not the example")
    knobs = declared_knobs(root)
    for key, (default, source) in sorted(knobs.items()):
        if key in WIRING or key in INTERNAL:
            continue
        in_tenant = key in tenant_top
        present = tenant_active if in_tenant else active
        still_commented = (tenant_commented if in_tenant else commented).keys()
        label = "the tenant example" if in_tenant else "the example"
        if key in DERIVED:
            if key in present or key in still_commented:
                problems.append(
                    f"{key}: must be omitted from {label} — its value is derived "
                    f"at run time from another setting ({source})"
                )
            continue
        if key not in present:
            problems.append(f"{key}: missing from {label} (default {default!r} in {source})")
            continue
        if key in VAULT_BOUND:
            continue
        if default is not None and present[key] != default:
            problems.append(
                f"{key}: {'tenant example' if in_tenant else 'example'} value {present[key]!r} "
                f"!= effective default {default!r} ({source})"
            )

    for key in sorted(EXTRA):
        if key not in active:
            problems.append(f"{key}: playbook-level knob missing (or commented out) in the example")

    if problems:
        print(f"audit_example_knobs: {len(problems)} problem(s):")
        for problem in problems:
            print(f"  - {problem}")
        return 1
    print(f"audit_example_knobs: OK ({len(knobs)} declared knobs checked)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
