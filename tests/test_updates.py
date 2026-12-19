"""Coverage for the pinned-image update helper ``scripts/updates.py``."""
from __future__ import annotations

import json
import pathlib
import subprocess
import sys
import threading
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

SCRIPTS = pathlib.Path(__file__).resolve().parents[1] / "scripts"

VARS_SOURCE = """---
# renovate: datasource=docker depName=netbirdio/netbird-server
server_version: "{server}"

# renovate: datasource=docker depName=netbirdio/dashboard
dashboard_version: "{dashboard}"

# renovate: datasource=docker depName=traefik
traefik_version: "{traefik}"

http_protocol: "https"
"""

DEFAULT_TAGS = {
    "netbirdio/netbird-server": [
        "latest",
        "0.85.2",
        "0.85.2-ubi",
        "0.86.0-rc.1",
        "0.86.0",
        "0.86.0-ubi",
        "0.86.1-canary.1",
    ],
    "netbirdio/dashboard": [
        "main",
        "sha-abc",
        "v2.103.0",
        "v2.103.0-ubi",
        "v2.103.1",
        "v2.103.1-ubi",
        "v2.103.1-rootless",
    ],
    "library/traefik": [
        "v3.8",
        "v3.8.3",
        "v3.8.3-windowsservercore-ltsc2025",
        "v3.9.0-rc.1",
    ],
}


def write_vars(
    tmp_path: pathlib.Path,
    server: str = "0.85.2",
    dashboard: str = "v2.103.0",
    traefik: str = "v3.8.3",
) -> pathlib.Path:
    path = tmp_path / "roles/management/vars/main.yml"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        VARS_SOURCE.format(server=server, dashboard=dashboard, traefik=traefik),
        encoding="utf-8",
    )
    path.chmod(0o644)
    return path


@pytest.fixture
def docker_hub():
    servers = []

    def start(tags_by_repo):
        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):
                path = urllib.parse.urlparse(self.path).path
                try:
                    repo = path.split("/repositories/", 1)[1].rsplit("/tags", 1)[0]
                except IndexError:
                    self.send_response(404)
                    self.end_headers()
                    return
                tags = tags_by_repo.get(repo)
                if tags is None:
                    self.send_response(404)
                    self.end_headers()
                    return
                next_url = None
                if isinstance(tags, dict):
                    page = int(
                        urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
                        .get("page", ["1"])[0]
                    )
                    pages = tags["pages"]
                    tags = pages[page - 1] if page <= len(pages) else []
                    if page < len(pages):
                        next_url = f"http://127.0.0.1:{self.server.server_address[1]}/next"
                payload = json.dumps(
                    {
                        "count": len(tags),
                        "next": next_url,
                        "results": [{"name": name} for name in tags],
                    }
                ).encode()
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(payload)))
                self.end_headers()
                self.wfile.write(payload)

            def log_message(self, *_args):
                pass

        server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        servers.append(server)
        return f"http://127.0.0.1:{server.server_address[1]}/v2"

    yield start
    for server in servers:
        server.shutdown()
        server.server_close()


def run_updates(
    tmp_path: pathlib.Path,
    hub: str,
    *args: str,
    input_text: str | None = None,
) -> subprocess.CompletedProcess:
    return subprocess.run(
        [
            sys.executable,
            str(SCRIPTS / "updates.py"),
            *args,
            "--repo-root",
            str(tmp_path),
            "--hub-api",
            hub,
        ],
        input=input_text,
        capture_output=True,
        text=True,
        timeout=30,
    )


def test_check_reports_updates_without_changing_pins(tmp_path, docker_hub):
    path = write_vars(tmp_path)
    before = path.read_text(encoding="utf-8")
    hub = docker_hub(DEFAULT_TAGS)

    result = run_updates(tmp_path, hub, "check")

    assert result.returncode == 0, result.stdout + result.stderr
    assert "netbird-server" in result.stdout
    assert "0.85.2" in result.stdout and "0.86.0" in result.stdout
    assert "update available (minor)" in result.stdout
    assert "v2.103.0" in result.stdout and "v2.103.1" in result.stdout
    assert "update available (patch)" in result.stdout
    assert "v3.8.3" in result.stdout and "up to date" in result.stdout
    assert "0.86.0-rc.1" not in result.stdout
    assert "v2.103.1-ubi" not in result.stdout
    assert "https://github.com/netbirdio/netbird/releases" in result.stdout
    assert path.read_text(encoding="utf-8") == before


def test_check_when_up_to_date(tmp_path, docker_hub):
    write_vars(tmp_path, server="0.86.0", dashboard="v2.103.1", traefik="v3.8.3")
    hub = docker_hub(DEFAULT_TAGS)

    result = run_updates(tmp_path, hub, "check")

    assert result.returncode == 0, result.stdout + result.stderr
    assert "All pinned NetBird server-stack images are up to date." in result.stdout
    assert "update available" not in result.stdout


def test_apply_yes_warns_and_rewrites_only_newer_pins(tmp_path, docker_hub):
    path = write_vars(tmp_path)
    hub = docker_hub(DEFAULT_TAGS)

    result = run_updates(tmp_path, hub, "apply", "--yes")

    assert result.returncode == 0, result.stdout + result.stderr
    assert "WARNING" in result.stdout
    assert "migrations" in result.stdout
    assert "release notes" in result.stdout
    assert "/var/backups/netbird/" in result.stdout
    assert "vault_datastore_encryption_key" in result.stdout
    text = path.read_text(encoding="utf-8")
    assert 'server_version: "0.86.0"' in text
    assert 'dashboard_version: "v2.103.1"' in text
    assert 'traefik_version: "v3.8.3"' in text
    assert "# renovate: datasource=docker depName=netbirdio/netbird-server" in text
    assert 'http_protocol: "https"' in text
    assert path.stat().st_mode & 0o777 == 0o644
    assert 'server_version: 0.85.2 -> 0.86.0' in result.stdout
    assert 'dashboard_version: v2.103.0 -> v2.103.1' in result.stdout


def test_apply_requires_explicit_confirmation(tmp_path, docker_hub):
    path = write_vars(tmp_path)
    before = path.read_text(encoding="utf-8")
    hub = docker_hub(DEFAULT_TAGS)

    for answer in ("", "n\n", "no\n", "update\n", "maybe\n"):
        result = run_updates(tmp_path, hub, "apply", input_text=answer)
        assert result.returncode == 1, result.stdout + result.stderr
        assert "WARNING" in result.stdout
        assert "Update cancelled" in result.stderr
        assert path.read_text(encoding="utf-8") == before


def test_apply_accepts_interactive_confirmation(tmp_path, docker_hub):
    path = write_vars(tmp_path)
    hub = docker_hub(DEFAULT_TAGS)

    result = run_updates(tmp_path, hub, "apply", input_text="y\n")

    assert result.returncode == 0, result.stdout + result.stderr
    assert "Continue? [N/y]: " in result.stdout
    assert 'server_version: "0.86.0"' in path.read_text(encoding="utf-8")


def test_apply_without_updates_exits_3_and_keeps_pins(tmp_path, docker_hub):
    path = write_vars(tmp_path, server="0.86.0", dashboard="v2.103.1", traefik="v3.8.3")
    before = path.read_text(encoding="utf-8")
    hub = docker_hub(DEFAULT_TAGS)

    result = run_updates(tmp_path, hub, "apply", "--yes")

    assert result.returncode == 3, result.stdout + result.stderr
    assert "No updates available" not in result.stdout
    assert "WARNING" not in result.stdout
    assert path.read_text(encoding="utf-8") == before


def test_newer_pinned_version_is_not_downgraded(tmp_path, docker_hub):
    path = write_vars(tmp_path, server="0.90.0", dashboard="v2.103.1", traefik="v3.8.3")
    before = path.read_text(encoding="utf-8")
    hub = docker_hub(DEFAULT_TAGS)

    result = run_updates(tmp_path, hub, "apply", "--yes")

    assert result.returncode == 3, result.stdout + result.stderr
    assert "pinned version is newer than Docker Hub" in result.stdout
    assert path.read_text(encoding="utf-8") == before


def test_major_update_is_labelled_and_ignored_when_only_prerelease(tmp_path, docker_hub):
    write_vars(tmp_path)
    tags = dict(DEFAULT_TAGS)
    tags["netbirdio/netbird-server"] = ["0.85.2", "1.0.0", "1.1.0-rc.1"]
    hub = docker_hub(tags)

    result = run_updates(tmp_path, hub, "check")

    assert result.returncode == 0, result.stdout + result.stderr
    assert "0.85.2 -> 1.0.0 (major)" in result.stdout
    assert "1.1.0" not in result.stdout


def test_docker_hub_pagination_is_followed(tmp_path, docker_hub):
    write_vars(tmp_path)
    tags = dict(DEFAULT_TAGS)
    tags["netbirdio/netbird-server"] = {
        "pages": [["0.85.2", "0.85.2-ubi"], ["0.86.0", "0.86.0-ubi"]]
    }
    hub = docker_hub(tags)

    result = run_updates(tmp_path, hub, "check")

    assert result.returncode == 0, result.stdout + result.stderr
    assert "0.85.2 -> 0.86.0 (minor)" in result.stdout


def test_missing_pin_is_rejected(tmp_path, docker_hub):
    path = write_vars(tmp_path)
    path.write_text(
        '---\nserver_version: "0.85.2"\ndashboard_version: "v2.103.0"\n',
        encoding="utf-8",
    )
    hub = docker_hub(DEFAULT_TAGS)

    result = run_updates(tmp_path, hub, "check")

    assert result.returncode == 1
    assert "traefik_version" in result.stderr
    assert "ERROR" in result.stderr
