from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_management_readiness_does_not_stream_unbounded_docker_logs() -> None:
    text = (ROOT / "roles/management/tasks/main.yml").read_text()
    assert "docker logs --since" not in text
    assert "nsenter" in text
    assert "docker logs --tail 10" in text


def test_localhost_delegated_tasks_disable_ansible_become() -> None:
    for sub in ("roles", "playbooks"):
        for path in sorted((ROOT / sub).rglob("*.yml")):
            lines = path.read_text().splitlines()
            for idx, line in enumerate(lines):
                if "delegate_to:" in line and "localhost" in line:
                    win = "\n".join(lines[max(0, idx - 6) : min(len(lines), idx + 8)])
                    assert "ansible_become: false" in win, (
                        f"{path.relative_to(ROOT)}:{idx + 1} missing ansible_become: false"
                    )


def test_hostkeys_strips_crlf_before_comm() -> None:
    text = (ROOT / "Makefile").read_text()
    hostkeys_block = text.split("hostkeys: vault-init", 1)[1].split("\n\n", 1)[0]
    assert "tr -d '\\r'" in hostkeys_block
    assert "sort -u" in hostkeys_block


