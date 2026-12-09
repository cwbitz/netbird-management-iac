"""Coverage for ``scripts/prune_rebuild_secrets.py``.

The helper imports ansible.parsing.vault, so the tests run it with the
ansible-core interpreter (skipped when it is absent) and a throwaway password
file; no real vault is touched.
"""
from __future__ import annotations

import stat

VAULT_TEXT = (
    "---\n"
    'vault_alpha: "a"\n'
    'vault_service_admin_access_token: "stale-token-value"\n'
    'vault_zeta: "z"\n'
)


def test_prunes_the_declared_keys_sorts_and_backs_up(
    tmp_path, run_ansible_python, vault_env, encrypted_vault
):
    vault = encrypted_vault(VAULT_TEXT)
    before = vault.read_bytes()
    backup = tmp_path / "backup"

    result = run_ansible_python(
        "prune_rebuild_secrets.py",
        vault,
        "--backup-dir",
        backup,
        "--key",
        "vault_service_admin_access_token",
        env=vault_env,
    )

    assert result.returncode == 0, result.stderr
    assert "pruned: vault_service_admin_access_token" in result.stdout
    assert "stale-token-value" not in result.stdout + result.stderr
    viewed = run_ansible_python("vault.py", "view", vault, env=vault_env)
    assert viewed.stdout == '---\nvault_alpha: "a"\nvault_zeta: "z"\n'
    assert stat.S_IMODE(vault.stat().st_mode) == 0o600
    backups = sorted(backup.glob("vault-*.yml"))
    assert len(backups) == 1
    assert backups[0].read_bytes() == before
    assert stat.S_IMODE(backups[0].stat().st_mode) == 0o600


def test_keys_file_with_comments(
    tmp_path, run_ansible_python, vault_env, encrypted_vault, write_file
):
    vault = encrypted_vault(
        "---\n"
        'vault_alpha: "a"\n'
        'vault_first: "1"\n'
        'vault_second: "2"\n'
    )
    keys = write_file("keys.txt", "# host-returned\nvault_first\n\nvault_second  # setup key\n")

    result = run_ansible_python(
        "prune_rebuild_secrets.py",
        vault,
        "--backup-dir",
        tmp_path / "backup",
        "--keys-file",
        keys,
        env=vault_env,
    )

    assert result.returncode == 0, result.stderr
    assert "pruned: vault_first, vault_second" in result.stdout
    viewed = run_ansible_python("vault.py", "view", vault, env=vault_env)
    assert viewed.stdout == '---\nvault_alpha: "a"\n'


def test_plaintext_vault_is_reencrypted(
    run_ansible_python, vault_env, write_file, tmp_path
):
    vault = write_file("vault.yml", VAULT_TEXT, mode=0o600)

    result = run_ansible_python(
        "prune_rebuild_secrets.py",
        vault,
        "--backup-dir",
        tmp_path / "backup",
        "--key",
        "vault_service_admin_access_token",
        env=vault_env,
    )

    assert result.returncode == 0, result.stderr
    assert vault.read_bytes().startswith(b"$ANSIBLE_VAULT")
    viewed = run_ansible_python("vault.py", "view", vault, env=vault_env)
    assert viewed.stdout == '---\nvault_alpha: "a"\nvault_zeta: "z"\n'


def test_dry_run_changes_nothing(
    tmp_path, run_ansible_python, vault_env, encrypted_vault
):
    vault = encrypted_vault(VAULT_TEXT)
    before = vault.read_bytes()

    result = run_ansible_python(
        "prune_rebuild_secrets.py",
        vault,
        "--backup-dir",
        tmp_path / "backup",
        "--key",
        "vault_service_admin_access_token",
        "--dry-run",
        env=vault_env,
    )

    assert result.returncode == 0, result.stderr
    assert "would prune: vault_service_admin_access_token" in result.stdout
    assert vault.read_bytes() == before
    assert not (tmp_path / "backup").exists()


def test_missing_keys_are_a_noop(
    tmp_path, run_ansible_python, vault_env, encrypted_vault
):
    vault = encrypted_vault(VAULT_TEXT)
    before = vault.read_bytes()

    result = run_ansible_python(
        "prune_rebuild_secrets.py",
        vault,
        "--backup-dir",
        tmp_path / "backup",
        "--key",
        "vault_not_there",
        env=vault_env,
    )

    assert result.returncode == 0, result.stderr
    assert "nothing to prune" in result.stdout
    assert vault.read_bytes() == before
    assert not (tmp_path / "backup").exists()


def test_missing_vault_is_a_noop(tmp_path, run_ansible_python, vault_env):
    result = run_ansible_python(
        "prune_rebuild_secrets.py",
        tmp_path / "missing.yml",
        "--backup-dir",
        tmp_path / "backup",
        "--key",
        "vault_alpha",
        env=vault_env,
    )

    assert result.returncode == 0, result.stderr
    assert "no vault" in result.stdout


def test_no_declared_keys_is_a_noop(
    tmp_path, run_ansible_python, vault_env, encrypted_vault
):
    vault = encrypted_vault(VAULT_TEXT)
    before = vault.read_bytes()

    result = run_ansible_python(
        "prune_rebuild_secrets.py",
        vault,
        "--backup-dir",
        tmp_path / "backup",
        env=vault_env,
    )

    assert result.returncode == 0, result.stderr
    assert "no host-returned secrets declared" in result.stdout
    assert vault.read_bytes() == before
    assert not (tmp_path / "backup").exists()


def test_requires_a_backup_dir_unless_dry_run(
    run_ansible_python, vault_env, encrypted_vault
):
    vault = encrypted_vault(VAULT_TEXT)
    before = vault.read_bytes()

    result = run_ansible_python(
        "prune_rebuild_secrets.py",
        vault,
        "--key",
        "vault_service_admin_access_token",
        env=vault_env,
    )

    assert result.returncode == 2
    assert "--backup-dir is required" in result.stderr
    assert vault.read_bytes() == before
