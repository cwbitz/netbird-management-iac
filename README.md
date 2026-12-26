<div align="center">

# NetBird Management IaC

Ansible IaC that idempotently deploys the **self-hosted NetBird server** onto a
public Debian-family VPS: the combined `Management + Signal + Relay + STUN`
container, the NetBird dashboard, and a built-in Traefik reverse proxy that
issues Let's Encrypt certificates automatically.

Self-hosted NetBird, deployed as code

[![License](https://img.shields.io/badge/license-MIT-blue.svg?style=flat-square)](LICENSE)
</div>

- **Embedded Dex IdP** — local users out of the box, no external IdP required.
- **Pinned server and dashboard images** (Renovate-tracked).
- **Tenant as code** — groups, policies, networks, DNS, setup keys, users and more
  applied to the server's REST API via `make plan` / `make apply`.

Procedures live in [`docs/RUNBOOK.md`](docs/RUNBOOK.md); component design in
[`docs/components/`](docs/components/) and project conventions, contracts and
gotchas in [`AGENTS.md`](AGENTS.md).

## What it deploys

```
┌───────────────────────────── public VPS ──────────────────────────────┐
│  TCP 80/443                        UDP 3478                           │
│     │                                   │                             │
│  netbird-traefik ───────────────────────┼ netbird-server              │
│  (Let's Encrypt, TLS-ALPN)              │ (Management + Signal +      │
│     │                                   │  Relay + STUN + Dex)        │
│  netbird-dashboard                   (STUN)                           │
└───────────────────────────────────────────────────────────────────────┘
```

## Requirements

- A Linux VM with at least 1 CPU / 2 GB RAM, publicly reachable on **TCP 80 and
  443** and **UDP 3478**, with a **public domain** whose A record points at it.
- Docker Engine + the Compose v2 plugin — installed automatically via Docker's
  official install script when missing (Debian-family); set `install_docker:
  false` to require a preinstalled Docker instead.
- On the control node: `mise` (or `asdf`), Python 3, `openssl`, and SSH access.
  `make install` installs the pinned toolchain and collections, `sshpass` (only
  the `deploy` password probe needs it) and the Keychain ssh-agent
  fallback.

## Quickstart

```bash
# 1. Toolchain + collections
make install

# 2. Scaffold the host from the committed template: writes the inventory entry
#    (address/port) and an encrypted vault.yml, and creates host_vars/.
make prep HOST=netbird-1 IP=203.0.113.10 PORT=22
#    - inventory/host_vars/netbird-1/main.yml -> server.domain_name, ACME email,
#      SSH key paths, owner/account settings
#    - the encrypted vault (make edit HOST=netbird-1) -> passwords and other
#      secret values only
#    - .config/netbird/tenant.yml -> tenant groups/policies/networks/users

# 3. Dry-run, then deploy (deploy also applies the tenant state)
make dry-run
make deploy
```

`make deploy` is the one-shot entry point: it bootstraps the host, deploys the
server, then applies the tenant state (`TAGS=...` keeps it server-only).
`HOST=<name>` narrows every step to that host, e.g.
`make deploy HOST=<hostname> TAGS=netbird`. Deploys run as a non-root service
account. Hosts marked `is_test_host: true` are skipped by `make deploy`/`dry-run`
unless named explicitly with `HOST=<name>`. The first `make dry-run` needs a
bootstrapped host (run `make deploy` once so `iac` and its key exist). Connections,
secrets and the first-owner bootstrap are covered in the [runbook](docs/RUNBOOK.md).

## Node type

The host runs the self-hosted server stack; its inventory group
`management` is the single source of truth for `hosts:` play patterns and
`group_vars/<group>/`. The project-owned baseline for every managed host (engine
range) lives in the committed `inventory/group_vars/all/main.yml`, so `hosts.yml`
carries topology only. `make deploy HOST=<name>` targets one host,
defaulting to the single management node.

## Features

| Feature | Enable | Procedure |
|---|---|---|
| Tenant config-as-code (groups, policies, networks, DNS, setup keys, users, ...) | per-host vars | [Runbook §4](docs/RUNBOOK.md) |
| Host monitoring & security (node_exporter, CrowdSec, Alloy; per-component `enabled` toggles) | `monitoring.node_exporter.enable` / `monitoring.crowdsec.enable` / `monitoring.alloy.enable` | [Runbook §5](docs/RUNBOOK.md) |
| Host firewall (default-deny inbound; mesh contract 80/443/tcp, 3478/udp) | `firewall.enable: true` | [Runbook §5b](docs/RUNBOOK.md) |
| SSH hardening (key-only admin by default; root policy via `sshd.permit_root_login`) | applied by `site.yml` (`sshd.*`) | [Runbook §5b](docs/RUNBOOK.md) |
| Region-restricted APT / Docker mirrors | `mirrors.apt`, `mirrors.docker_registry` | [Runbook §6](docs/RUNBOOK.md) |
| Update pinned stack images (prompts/`CONFIRM=1`, backs up, then deploys) | `make update` | [Runbook §7](docs/RUNBOOK.md) |
| Rotate policy-eligible vault secrets (default: `vault_relay_auth_secret`; backup vault, then deploy) | `make rotate [SECRET...] HOST=<host>` | [Runbook §9](docs/RUNBOOK.md) |
| Set vault secrets from a hidden prompt (backup vault, then deploy; `set: manual` keys refused) | `make set <VAULT>... HOST=<host>` | [Runbook §9](docs/RUNBOOK.md) |
| External identity providers (OIDC) | Dashboard / API | [`docs/IDP.md`](docs/IDP.md) |

Vault and inspection helpers: `make view [HOST=<hostname>]` prints every
configured vault (or one with `HOST`), `make edit [HOST=<hostname>]` edits one,
`make print [HOST=<hostname>]` prints resolved host variables including
decrypted vault values, and `make help` lists the public targets.

## Layout

```
inventory/           # hosts.yml(.example), group_vars/{all}, host_vars/example
playbooks/site.yml   # server preflight + management role
playbooks/tenant.yml # tenant config-as-code (community.ansible_netbird)
roles/management     # defaults (image pins), tasks, templates/
roles/agent          # NetBird agent container (overlay join for monitoring)
roles/monitoring     # optional host security + exporters (+ the agent role)
roles/firewall       # optional base firewall (nftables; the mesh port contract)
roles/sshd           # SSH policy drop-in (managed on every deploy)
roles/users          # identity contract (root/iac/admin accounts, keys, sudoers)
roles/helpers/       # shared vault-secret provisioning
docs/RUNBOOK.md      # operations runbook (deploy, rollback)
docs/IDP.md          # external identity providers (runtime, not managed here)
```

## Secrets

Never commit vaults. The single per-host encrypted vault
`inventory/host_vars/<host>/vault.yml` holds user-supplied values, control-
generated inputs passed to the host (the datastore/session/relay keys, the
owner/iac passwords), and secrets the host returns (the `admin` PAT,
setup-key secrets). Only `vault_datastore_encryption_key` is user-critical:
**keep `vault.yml`** and reuse the same value after a reinstall, or encrypted user
data is unrecoverable. See [Runbook §9](docs/RUNBOOK.md).

## License

See `LICENSE`.
