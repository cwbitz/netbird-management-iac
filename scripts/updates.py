#!/usr/bin/env python3
"""Check Docker Hub for newer pinned NetBird server-stack image versions.

Usage:
    updates.py check [--repo-root PATH] [--hub-api URL]
    updates.py apply [--repo-root PATH] [--hub-api URL] [--yes]

``check`` is read-only. ``apply`` prints the update plan and the consequences,
asks for confirmation unless ``--yes`` is passed, and rewrites the version pins
in ``roles/management/vars/main.yml``. Exit status 3 means there was nothing to
update.
"""
from __future__ import annotations

import argparse
import contextlib
import dataclasses
import json
import os
import pathlib
import re
import ssl
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.parse
import urllib.request

DEFAULT_HUB_API = "https://hub.docker.com/v2"
VARS_FILE = pathlib.Path("roles/management/vars/main.yml")
REQUEST_TIMEOUT = 20
REQUEST_ATTEMPTS = 3
PAGE_SIZE = 100
MAX_PAGES = 20
RECENT_PAGES = 3
NO_UPDATES_EXIT = 3


@dataclasses.dataclass(frozen=True)
class Component:
    name: str
    var_name: str
    image: str
    hub_repo: str
    tag_prefix: str
    release_url: str


COMPONENTS = (
    Component(
        "netbird-server",
        "server_version",
        "netbirdio/netbird-server",
        "netbirdio/netbird-server",
        "",
        "https://github.com/netbirdio/netbird/releases",
    ),
    Component(
        "dashboard",
        "dashboard_version",
        "netbirdio/dashboard",
        "netbirdio/dashboard",
        "v",
        "https://github.com/netbirdio/dashboard/releases",
    ),
    Component(
        "traefik",
        "traefik_version",
        "traefik",
        "library/traefik",
        "v",
        "https://github.com/traefik/traefik/releases",
    ),
)


class UpdateError(RuntimeError):
    pass


@contextlib.contextmanager
def progress(message: str):
    stream = sys.stdout
    interactive = stream.isatty()
    stop = threading.Event()
    thread: threading.Thread | None = None
    if interactive:
        def animate() -> None:
            dots = 0
            while not stop.is_set():
                stream.write(f"\r\033[2K{message}{'.' * (dots % 3 + 1)}")
                stream.flush()
                dots += 1
                stop.wait(0.4)

        thread = threading.Thread(target=animate, daemon=True)
        thread.start()
    try:
        yield
    finally:
        if interactive and thread is not None:
            stop.set()
            thread.join()
            stream.write("\r\033[2K")
            stream.flush()


@dataclasses.dataclass(frozen=True)
class PinStatus:
    component: Component
    current: str
    version: tuple[int, int, int]
    latest: str
    latest_version: tuple[int, int, int]

    @property
    def has_update(self) -> bool:
        return self.latest_version > self.version

    @property
    def kind(self) -> str:
        if self.latest_version[0] != self.version[0]:
            return "major"
        if self.latest_version[1] != self.version[1]:
            return "minor"
        return "patch"

    @property
    def status(self) -> str:
        if self.has_update:
            return f"update available ({self.kind})"
        if self.latest_version == self.version:
            return "up to date"
        return "pinned version is newer than Docker Hub"


def parse_pin(value: str, component: Component) -> tuple[int, int, int]:
    text = value.strip()
    if component.tag_prefix:
        if not text.startswith(component.tag_prefix):
            raise UpdateError(
                f"{component.var_name} value {value!r} must start with {component.tag_prefix!r}"
            )
        text = text[len(component.tag_prefix):]
    elif text.startswith("v"):
        raise UpdateError(f"{component.var_name} value {value!r} must not start with 'v'")
    match = re.fullmatch(r"(\d+)\.(\d+)\.(\d+)", text)
    if not match:
        raise UpdateError(f"{component.var_name} value {value!r} is not a stable version")
    return tuple(int(part) for part in match.groups())


def render_tag(component: Component, version: tuple[int, int, int]) -> str:
    return f"{component.tag_prefix}{version[0]}.{version[1]}.{version[2]}"


def read_pins(text: str, path: pathlib.Path) -> dict[str, tuple[str, tuple[int, int, int]]]:
    pins: dict[str, tuple[str, tuple[int, int, int]]] = {}
    for component in COMPONENTS:
        pattern = re.compile(rf'(?m)^({re.escape(component.var_name)}:\s*")([^"]+)(".*)$')
        matches = pattern.findall(text)
        if len(matches) != 1:
            raise UpdateError(
                f"{path}: expected one quoted {component.var_name} entry, found {len(matches)}"
            )
        value = matches[0][1]
        try:
            version = parse_pin(value, component)
        except UpdateError as error:
            raise UpdateError(f"{path}: {error}") from error
        pins[component.name] = (value, version)
    return pins


def fetch_json(url: str):
    last_error: Exception | None = None
    for attempt in range(1, REQUEST_ATTEMPTS + 1):
        try:
            request = urllib.request.Request(
                url,
                headers={
                    "Accept": "application/json",
                    "User-Agent": "netbird-management-iac/updates",
                },
            )
            with urllib.request.urlopen(request, timeout=REQUEST_TIMEOUT) as response:
                return json.load(response)
        except urllib.error.HTTPError as error:
            if 400 <= error.code < 500:
                raise UpdateError(f"Docker Hub request failed ({error.code}) for {url}") from error
            last_error = error
        except (
            json.JSONDecodeError,
            OSError,
            TimeoutError,
            ssl.SSLError,
            urllib.error.URLError,
        ) as error:
            last_error = error
        if attempt < REQUEST_ATTEMPTS:
            time.sleep(attempt)
    raise UpdateError(f"failed to query Docker Hub at {url}: {last_error}")


def fetch_tag_names(
    hub_api: str, repo: str, name_filter: str, max_pages: int
) -> list[str]:
    names: list[str] = []
    page = 1
    while page <= max_pages:
        params = {
            "page": page,
            "page_size": PAGE_SIZE,
            "ordering": "last_updated",
        }
        if name_filter:
            params["name"] = name_filter
        query = urllib.parse.urlencode(params)
        url = f"{hub_api.rstrip('/')}/repositories/{repo}/tags?{query}"
        data = fetch_json(url)
        if not isinstance(data, dict) or not isinstance(data.get("results"), list):
            raise UpdateError(f"unexpected Docker Hub response for {repo}")
        results = data["results"]
        for item in results:
            if isinstance(item, dict) and isinstance(item.get("name"), str):
                names.append(item["name"])
        if not results or not data.get("next"):
            break
        page += 1
    return names


def find_latest_version(
    hub_api: str, component: Component, current: tuple[int, int, int]
) -> tuple[int, int, int]:
    major_filter = f"{component.tag_prefix}{current[0]}."
    names = fetch_tag_names(hub_api, component.hub_repo, major_filter, MAX_PAGES)
    names += fetch_tag_names(hub_api, component.hub_repo, "", RECENT_PAGES)
    stable = re.compile(
        rf"^{re.escape(component.tag_prefix)}(\d+)\.(\d+)\.(\d+)$"
    )
    versions = {
        tuple(int(part) for part in match.groups())
        for name in names
        if (match := stable.fullmatch(name))
    }
    if not versions:
        raise UpdateError(
            f"could not find a stable {component.name} tag on Docker Hub ({component.hub_repo})"
        )
    return max(versions)


def build_plan(
    hub_api: str, pins: dict[str, tuple[str, tuple[int, int, int]]]
) -> list[PinStatus]:
    rows: list[PinStatus] = []
    for component in COMPONENTS:
        current, current_version = pins[component.name]
        latest_version = find_latest_version(hub_api, component, current_version)
        rows.append(
            PinStatus(
                component=component,
                current=current,
                version=current_version,
                latest=render_tag(component, latest_version),
                latest_version=latest_version,
            )
        )
    return rows


def render_table(rows: list[PinStatus]) -> str:
    table = [
        ("COMPONENT", "IMAGE", "CURRENT", "LATEST", "STATUS"),
        *[
            (
                row.component.name,
                row.component.image,
                row.current,
                row.latest,
                row.status,
            )
            for row in rows
        ],
    ]
    widths = [max(len(line[column]) for line in table) for column in range(5)]
    return "\n".join(
        "  ".join(cell.ljust(widths[index]) for index, cell in enumerate(line)).rstrip()
        for line in table
    )


def print_warning(updates: list[PinStatus]) -> None:
    lines = [
        "WARNING: updating the NetBird control plane is a disruptive operation:",
        "  - the server stack is restarted; the dashboard, API and relay may be briefly unavailable;",
        "  - netbird-server runs schema migrations on startup that may be irreversible, so a rollback needs the pre-update data backup;",
        "  - review the release notes for breaking changes before continuing:",
    ]
    for row in updates:
        lines.append(f"      {row.component.name}: {row.component.release_url}")
    lines.extend(
        [
            "  - restore the same vault_datastore_encryption_key with any data restore, or encrypted user data is unrecoverable;",
            "  - a pre-update backup is written on each target host under /var/backups/netbird/ (root-only; it contains config secrets and server data);",
            "  - update server components before NetBird clients.",
            "",
            "This rewrites the pinned versions in roles/management/vars/main.yml and then runs `make deploy`.",
        ]
    )
    print("\n".join(lines))


def rewrite_pins(
    path: pathlib.Path, text: str, updates: list[PinStatus]
) -> None:
    new_text = text
    for row in updates:
        pattern = re.compile(
            rf'(?m)^({re.escape(row.component.var_name)}:\s*")([^"]+)(".*)$'
        )
        new_text, count = pattern.subn(
            lambda match, row=row: f"{match.group(1)}{row.latest}{match.group(3)}",
            new_text,
        )
        if count != 1:
            raise UpdateError(
                f"{path}: expected one quoted {row.component.var_name} entry, found {count}"
            )
    if new_text == text:
        return
    descriptor, temporary = tempfile.mkstemp(
        dir=str(path.parent), prefix=".updates-", suffix=".tmp", text=True
    )
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
            handle.write(new_text)
        os.chmod(temporary, path.stat().st_mode & 0o7777)
        os.replace(temporary, path)
    except BaseException:
        try:
            os.unlink(temporary)
        except OSError:
            pass
        raise


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["check", "apply"])
    parser.add_argument(
        "--repo-root",
        default=str(pathlib.Path(__file__).resolve().parents[1]),
        help="Repository root (default: this checkout)",
    )
    parser.add_argument(
        "--hub-api",
        default=os.environ.get("NETBIRD_DOCKER_HUB_API", DEFAULT_HUB_API),
        help="Docker Hub API base URL",
    )
    parser.add_argument(
        "--yes",
        action="store_true",
        help="apply: skip the interactive confirmation",
    )
    args = parser.parse_args(argv)

    path = pathlib.Path(args.repo_root) / VARS_FILE
    try:
        text = path.read_text(encoding="utf-8")
        pins = read_pins(text, path)
        with progress("Checking for updates"):
            rows = build_plan(args.hub_api, pins)
    except (OSError, UpdateError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1

    print(render_table(rows))
    updates = [row for row in rows if row.has_update]

    if args.command == "check":
        if updates:
            print("\nUpdates available:")
            for row in updates:
                print(
                    f"  {row.component.name}: {row.current} -> {row.latest} "
                    f"({row.kind}) - {row.component.release_url}"
                )
            print("Run `make update` to update and deploy with caution.")
        else:
            print("\nAll pinned NetBird server-stack images are up to date.")
        return 0

    if not updates:
        return NO_UPDATES_EXIT

    print()
    print_warning(updates)

    if not args.yes:
        try:
            answer = input("Continue? [N/y]: ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            print("\nUpdate cancelled; nothing changed.", file=sys.stderr)
            return 1
        if answer not in ("y", "yes"):
            print("Update cancelled; nothing changed.", file=sys.stderr)
            return 1

    try:
        rewrite_pins(path, text, updates)
    except (OSError, UpdateError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1

    print(f"\nUpdated pinned versions in {VARS_FILE}:")
    for row in updates:
        print(f"  {row.component.var_name}: {row.current} -> {row.latest}")
    print("Review the git diff before committing this change through the pull-request workflow.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
