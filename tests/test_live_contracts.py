from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_management_readiness_does_not_stream_unbounded_docker_logs() -> None:
    text = (ROOT / "roles/management/tasks/main.yml").read_text()
    assert "docker logs --since" not in text
    assert "nsenter" in text
    assert "docker logs --tail 10" in text
