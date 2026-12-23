# Roles & playbooks

## Playbooks

- `playbooks/site.yml` — server preflight + the `firewall`, `users`,
  `management` and `sshd` roles.
- `playbooks/tenant.yml` — tenant config-as-code on `localhost` against the server
  API (see [tenant-config.md](tenant-config.md)).
- `playbooks/bootstrap.yml` — mandatory first-deploy host setup run by
  `make deploy` before `site.yml` (creates the `iac` account/key, installs
  Docker Engine + Compose when missing, and applies opt-in APT/Docker mirror
  tuning); never part of `site.yml` itself.
- `playbooks/monitoring.yml` — optional host monitoring + host security.
- `playbooks/backup.yml` — pre-update backup run by `make update`: stops the
  stack, copies the rendered configuration and the `/var/lib/netbird` data into
  `/var/backups/netbird/<UTC timestamp>/`, records the image list, and restarts
  the stack.
- `playbooks/host_keys.yml` / `ssh_agent_load.yml` — control-node SSH helpers.

## Roles

- `roles/users/` — the identity contract (`users.root` / `users.iac` /
  `users.admin`): accounts, authorized keys, PAM passwords and the single
  `/etc/sudoers.d/iac` drop-in.
- `roles/sshd/` — SSH policy drop-in, applied on every `site.yml` run (see
  [sshd-hardening.md](sshd-hardening.md)).
- `roles/firewall/` — optional base firewall (`firewall.enabled`). When disabled,
  `site.yml` runs the role's `cleanup.yml` (`tasks_from: cleanup`) to stop and
  disable the managed unit, drop the loaded `inet basefw` table and remove the
  unit and rendered ruleset.
- `roles/management/` — the deploy: preflight, secret provisioning, config
  rendering, `docker_compose_v2`, TLS readiness, first-owner bootstrap (see
  [server.md](server.md)). `vars/main.yml` holds every image tag behind a
  `_version` var.
- `roles/agent/` — runs the NetBird agent container (`agent_dir` =
  `/opt/netbird-agent`) so the host joins the overlay; used by `roles/monitoring`
  (no standalone playbook). `netbird_peer_setup_key` decides the peer's group.
  When monitoring is disabled, `monitoring.yml` runs the role's `cleanup.yml`
  (`tasks_from: cleanup`) to remove the agent compose stack, or a leftover
  `netbird` container, while keeping the rendered compose file; a missing or
  unreachable Docker daemon skips those Docker tasks without failing.
- `roles/monitoring/` — optional, opt-in (`make monitoring`): apt-installs
  `prometheus-node-exporter` + `crowdsec` + `crowdsec-firewall-bouncer` on a
  Debian-family host and includes the `agent` role. The play sets
  `gather_facts: false` and the role gathers facts itself. With every
  `monitoring` component disabled the play runs only the cleanup tasks (the
  role's `cleanup.yml` and the agent's `cleanup.yml`), which stop and disable
  the monitoring units, remove the Alloy containers (the compose project in
  `/opt/monitoring`), the CrowdSec blocklist importer container and the overlay
  agent stack, and keep the packages and rendered files; Docker-dependent
  removals are skipped when the daemon is unreachable; with
  any component enabled the full role runs and also converges every component
  toggle set to `false` off (see [RUNBOOK §5](../RUNBOOK.md)).
- `roles/helpers/` — a real role (no `tasks/main.yml`), always invoked via
  `include_role` + `tasks_from`: `control_node_prereqs.yml`, `install_docker.yml`,
  `load_agent_keys.yml`, `apt_lock_timeout.yml`, `apt_cache.yml`,
  `read_vault.yml` / `write_vault.yml`, and `dispatch_secrets.yml` /
  `generate_secrets.yml` / `store_secret.yml`.

## Supported platform

Debian-family Linux with Docker Engine + Compose v2. When Docker is missing the
preflight installs Docker CE via Docker's official install script
(`https://get.docker.com`; disable with `install_docker: false`, which then fails
with install guidance). Non-Debian support is best-effort; automatic install is
Debian-only. On Debian-family hosts the bootstrap, Docker install and monitoring
slices render `/etc/apt/apt.conf.d/99-lock-timeout`, so `apt` waits up to
`apt_lock_timeout` seconds for a lock held by a concurrent
`unattended-upgrades` / `apt-daily` run instead of failing, and ensure the APT
package cache is usable: a corrupted cached index that `apt` still reports as a
hit is cleared and re-downloaded.

## Image version baseline

Every image pin lives in role `vars/main.yml` (not `defaults/`) and carries a
`# renovate: datasource=docker depName=<image>` annotation so Renovate keeps it
current (see `renovate.json`).

| Component | Registry | Version var |
|---|---|---|
| netbird-server | dockerhub | `server_version` (`roles/management/vars/main.yml`) |
| netbird-dashboard | dockerhub | `dashboard_version` (`roles/management/vars/main.yml`) |
| traefik | dockerhub | `traefik_version` (`roles/management/vars/main.yml`) |
| netbird-agent | ghcr.io | `netbird_agent_version` (`roles/agent/vars/main.yml`) |
| alloy | dockerhub | `alloy_version` (`roles/monitoring/vars/main.yml`) |
| alloy verify receiver | dockerhub (nginx) | `alloy_verify_receiver_version` (`roles/monitoring/vars/main.yml`) |
| CrowdSec | packagecloud Debian repo | `crowdsec_version` (`roles/monitoring/vars/main.yml`) |
| CrowdSec bouncer | Debian package | `crowdsec_firewall_bouncer_version` (`roles/monitoring/vars/main.yml`) |
| CrowdSec blocklist importer | ghcr.io | `crowdsec_blocklist_import_version` (`roles/monitoring/vars/main.yml`) |

`make update` compares the management pins (`server_version`,
`dashboard_version`, `traefik_version`) against the latest stable Docker Hub
tags, rewrites the newer pins and runs the backup + deploy flow
(see [RUNBOOK §7](../RUNBOOK.md)).
