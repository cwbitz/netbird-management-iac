# AGENTS.md

Ansible control node that deploys the **self-hosted NetBird server** (combined
`Management + Signal + Relay + STUN` container) with the dashboard and a built-in
Traefik reverse proxy onto a public Debian-family VPS. Idempotent and
version-controlled.

This project deploys the **server**; the NetBird **client agent** lives in the
sibling `docker-stack-iac` project. Tenant resources (users, groups, setup keys,
policies, networks, DNS) are managed against the running server's REST API via the
`community.ansible_netbird` collection; desired state lives in the per-host vars
and is rendered by `playbooks/tenant.yml` (config-as-code). **Peers are enrolled
devices, not codifiable state** — only their settings are managed; desired
enrollment is expressed through groups/setup keys/policies.

Managed hosts live in `inventory/hosts.yml` (local-only/gitignored; committed
template `inventory/hosts.yml.example`, topology only) and are never hardcoded
into docs, roles, or templates; the project-owned baseline for every managed host
(engine range) is committed in `inventory/group_vars/all/main.yml`. The
`management` inventory group is the single source of truth: it runs the
self-hosted server stack (`roles/management`) and is the play target for every
playbook (`site.yml`, `tenant.yml`, `bootstrap.yml`,
`host_keys.yml`, `ssh_agent_load.yml`). `make deploy` targets one host
(`HOST=<name>`, default the single management node). Entry playbooks:
`playbooks/site.yml` (server deploy) and `playbooks/tenant.yml` (tenant
config-as-code).

## Integration contract (the mesh as a service)

This project owns the **mesh**: the management server, the tenant (groups,
networks, policies, DNS, setup keys) and the netbird agents of the hosts it
owns. Other projects consume the mesh **only through the running service's public
interface** — the management REST API and the embedded DNS — never by reading
this project's vars/vault. Rules:

- **Agent ownership = host ownership.** A host's netbird agent is owned by the
  project that owns the host (e.g. the central docker host's agent belongs to
  `docker-stack-iac`). A host is never split across projects; the mesh inputs it
  needs (`management URL` + a setup key) are credentials the operator supplies to
  that project's own vault.
- **Contract (the documented interface):** the tenant guarantees these groups,
  referenced by consumers by name:
  - `home-router` — routed-network gateways;
  - `observability` — the central monitoring stack host (scrapes `rhost` and
    `home-router`; their peers push logs to it);
  - `rhost` — observed-only remote hosts with no routes (e.g. this server host).
  Setup keys assign them: `home_router_setup_key` → [home-router];
  `rhost_setup_key` → [rhost]; `admin_setup_key` → [admin]. The
  `observability` group is not assigned automatically by a setup key in this
  tenant; add it explicitly to a peer or setup key when a consumer must join it.
- **Discovery inputs** for a consumer (held in the consumer's own vault): the
  management URL and a service-user PAT. Per-peer `ip` / `dns_label` / `groups`
  come straight from `GET /api/peers`; nothing needs to be exported from here.

## Secrets and local-only files

- `inventory/hosts.yml` — gitignored; holds each managed host's real name and
  connection address/port (`ansible_host` / `ansible_port`). The committed
  template `inventory/hosts.yml.example` carries the `CHANGE_ME_HOST_IP`
  placeholder, and the site preflight rejects it until it is replaced.
- `inventory/host_vars/<hostname>/vault.yml` — **gitignored, never committed**
  (even encrypted). The single per-host encrypted vault, holding **only
  credentials**: the SSH identity passwords (`vault_user_iac_pam_password` /
  `vault_user_admin_pam_password` / `vault_user_root_pam_password`), the optional
  first-owner password (`vault_owner_password`), values the control node generates
  when the user leaves them empty and passes TO the host
  (`vault_datastore_encryption_key`, `vault_session_cookie_encryption_key`,
  `vault_relay_auth_secret`, `vault_owner_password`, `vault_user_iac_pam_password`,
  `vault_user_admin_pam_password` (only when `users.admin.username` is true)), and the
  secrets the host returns (see below). Every non-secret value — the ACME
  contact email (`server.acme_email`), the first owner (the `netbird_users` entry with
  `role: owner`), hostnames, URLs, paths and toggles — lives in the `main.yml`
  next to it, with its real value, and the tenant desired state lives in
  `.config/netbird/tenant.yml` (next bullet); nothing non-secret is mirrored
  through the vault.
  Of the crypto keys, only `vault_datastore_encryption_key` is user-critical: it is
  **not** in any archive and must be reused after a reinstall, or the encrypted
  user data is unrecoverable. `vault_session_cookie_encryption_key` and
  `vault_relay_auth_secret` are auto-generated internals — leave them unedited
  (regenerating them only drops sessions / re-auths the relay; they must match
  across instances only for HA or an external relay, both out of scope here).
  Each identity may set a password (here) and/or a private key path (non-secret,
  in `main.yml`); SSH prefers the key, then the password. The public key path
  (`users.<id>.ssh.public_key`, also in `main.yml`) is authorized for that
  account by `make deploy` when set. Because these are inputs, set them here to
  bring your own value (e.g. a datastore key after a reinstall).
  Schema reference: `inventory/host_vars/example/vault.yml.example`.
  Secrets the host returns are stored here too (written by the role, never by
  hand): `vault_service_admin_access_token` (the `admin` service-user PAT,
  minted by NetBird during the first-owner bootstrap; expires, recreate it from
  the Dashboard) and `vault_<setup-key-name>` (one per new setup key; the API
  returns the secret only at creation, non-alphanumerics in the name replaced by
  `_`). Writes fill only missing values; existing non-empty values are preserved
  (never rotated).
- **After a host is reinstalled/reimaged** the host-returned values
  (`vault_service_admin_access_token` and the `vault_<setup-key-name>` keys)
  no longer exist on the new server. Because a present non-empty value is
  preserved, a stale token would survive and every tenant run would fail with
  "token rejected". The first run on the rebuilt host is
  `make deploy FORCE=1`: it accepts the new SSH host key (printing its
  fingerprint), drops the cached facts and the generated tenant render, and
  prunes the declared host-returned keys from the host's vault — the service PAT
  plus one `vault_<setup-key-name>` per `netbird_setup_keys` entry. The vault is
  backed up under `backup/vaults/<host>/` first and only the removed key names
  are printed, never a value. Only `deploy` prunes (`dry-run` never touches
  the vault); more than one deployable host requires `HOST=<name>` (hosts
  marked `is_test_host: true` are skipped unless named). With an owner entry
  in `netbird_users`, the first-owner bootstrap writes a fresh
  `vault_service_admin_access_token`; the tenant play writes the new
  `vault_<setup-key-name>` values. Without an owner entry, set the PAT manually
  (see the Dashboard flow above). If the prune is skipped
  (a missing tenant file), delete the stale keys with `make edit` before
  the first run.
- `inventory/host_vars/<hostname>/.config/netbird/tenant.yml` — **gitignored**
  operator content: the NetBird tenant desired state (`netbird_settings`,
  `netbird_groups`, `netbird_policies`, `netbird_posture_checks`,
  `netbird_networks`, `netbird_dns_nameserver_groups`, `netbird_dns_zones`,
  `netbird_dns_disabled_management_groups`, `netbird_setup_keys`,
  `netbird_services` + `netbird_service_domains`, `netbird_users`,
  `netbird_service_users`). Ansible ignores hidden directories when it loads
  inventory variables, so `playbooks/site.yml` (its first-owner bootstrap reads the
  owner entry), `playbooks/tenant.yml` and `playbooks/validate_knobs.yml` load it
  explicitly (`playbooks/tasks/tenant_vars.yml`), and `make print` prints it next
  to the resolved host vars. The committed template is
  `inventory/host_vars/example/.config/netbird/tenant.yml.example`; `make
  prep` scaffolds it comment-free, and the example audit keeps both example
  files a complete, value-accurate mirror of the operator knobs.
- Vault password file: `~/.config/projects/netbird-management-iac/ansible_vault_password`
  (pointed to by `ansible.cfg`; auto-generated by `make vault-init`). An
  encrypted vault cannot be read without it.
- Keep `vault.yml` (the datastore key) backed up off-host. The project does not
  archive the data volume; a full restore starts from a snapshot you keep
  outside this project and the same `vault.yml`.
- `vault_service_admin_access_token` — the `admin` service-user PAT used by
  `playbooks/tenant.yml`. Provisioned automatically on a fresh deploy; otherwise
  set it manually in `vault.yml`. **It expires (max 365 days) and cannot be
  renewed** — when a tenant run reports it rejected, recreate one for the `admin`
  service user in the Dashboard (Team → Service Users) and update the vault. The
  project fails fast with these instructions instead of rotating proactively.

## Commands

- Control-node prerequisites: ansible-core within the supported range (pinned in
  `.tool-versions`, currently 2.19.x; asserted by the `playbooks/site.yml`
  preflight), Python 3, `openssl`, and the Galaxy collections from
  `requirements.yml`.
- `make install` — install the pinned toolchain (mise/asdf), the Galaxy
  collections, `sshpass`, and Keychain 3. sshpass is ensured by the internal
  `ensure-sshpass` target: passwordless `apt-get` when available, otherwise
  rootless into `~/.local/bin/sshpass`; a failure is fatal (install it manually
  and re-run). Only the `make deploy` password probe needs sshpass;
  steady-state Ansible password auth uses ssh_askpass, so the server/tenant
  targets do not need it. Keychain is ensured by the internal `ensure-keychain`
  target: it downloads the pinned single-file zipapp (version + SHA256 in
  `keychain.pin`, Renovate-tracked) into `~/.cache/netbird-management-iac/` and installs it
  to `~/.local/bin/keychain`. It is a fallback ssh-agent used only when a
  configured private key has permissions OpenSSH rejects (e.g. WSL `/mnt/c`):
  every SSH-consuming target runs through the shared, project-agnostic
  `scripts/run-with-ssh-agent.sh` (driven by the `SSH_AGENT_*` environment
  variables), the internal `agent-fallback` prepares the agent (probe-gated by
  the internal `agent-needed`; `agent-ensure` is the unconditional variant) and
  loads the keys via `playbooks/ssh_agent_load.yml` — a key OpenSSH refuses is
  loaded only as an explicit escape hatch (`AGENT_ALLOW_INSECURE=1`) that goes
  through stdin with a warning, and identities expire after `agent_key_lifetime`
  (default `8h`) — and the runner retries once
  on a refused-key failure. The `keychain-*` / `ensure-keychain` /
  `verify-keychain-pin` / `agent-*` targets are internal and are never exposed as
  public `make` commands.
- `make vault-init` — create the vault password file if missing (internal,
  hidden from `make help`; runs before every deploy/lint target).
- `make view [HOST=<name>]` — print the decrypted `vault.yml`; **every host
  by default**, or a single host with HOST.
- `make edit [HOST=<name>]` — edit one host's `vault.yml` (HOST, or the
  single host when the inventory holds exactly one; the target list is printed
  when it is omitted and the inventory has several); a plaintext `vault.yml` is
  encrypted first, the keys are re-sorted alphabetically on save, and a save is
  refused when the vault changed while the editor was open (the edited text is
  kept for a merge).
- `make prep [HOST=<name>] [IP=<addr>] [PORT=<port>]` — scaffold
  `inventory/hosts.yml` and `inventory/host_vars/<name>/` (including
  `.config/netbird/tenant.yml`) **comment-free** from the
  committed `example/` template, encrypt the scaffolded `vault.yml`, and add the
  host to the fixed `management` inventory group with its
  connection address/port (`IP` defaults to the `CHANGE_ME_HOST_IP`
  placeholder the site preflight rejects until replaced; `PORT` is omitted
  when unset). HOST defaults to the single inventory host, and a multi-host
  inventory requires HOST=<name> (`netbird-1` applies only when the inventory
  holds no host). Idempotent: existing files are kept,
  and an already-present host is left unchanged unless `FORCE=1`, which
  overwrites a conflicting address/port. Edit the vault with
  `make edit HOST=<name>`.
- Host bootstrap (`playbooks/bootstrap.yml`, `make deploy` runs it first so a
  fresh/rebuilt host gets its service account before `site.yml` connects):
  ensures Docker Engine + Compose v2 (installing Docker CE when missing), sets
  APT/Docker mirrors for region-restricted hosts, and probes [iac, root, admin] to
  create the `iac` automation account plus the `admin` account when
  `users.admin.username` is set. The mirror parts are no-ops unless their vars
  are set.
- The internal `make lint` (`--syntax-check` + `ansible-lint` +
  `scripts/audit_example_knobs.py`, the host-key and repository-privacy checks,
  and the `gitleaks` tree scan) is run by CI and hidden from `make help`
  (developers can still invoke it). The audit keeps `host_vars/example/main.yml`
  a complete, value-accurate mirror of every operator knob. The privacy check
  rejects tracked local-only trees, credential files and real addresses or host
  names; CI additionally scans the full history with `gitleaks`.
- `make rotate [SECRET...] HOST=<host>` — rotate only keys declared eligible in
  `rotate_policy.yml` (default: `vault_relay_auth_secret`), backing up the vault
  under `backup/vaults/<host>/` and deploying afterward; `rotate: never` keys are
  refused even when named.
- `make monitoring` — apply `playbooks/monitoring.yml` (node_exporter, CrowdSec,
  Alloy and the overlay agent); `monitoring.*` component toggles live under
  `monitoring` in `host_vars/<host>/main.yml`.
- `make update` — compare the pinned management images (`server_version`,
  `dashboard_version`, `traefik_version` in `roles/management/vars/main.yml`)
  with Docker Hub's latest stable tags, print the consequences and require
  explicit confirmation (`N/y`; `CONFIRM=1` skips the prompt but still prints
  the warning), rewrite the newer pins, take the pre-update host backup
  (`playbooks/backup.yml` → `/var/backups/netbird/<UTC timestamp>/` with the
  rendered config, `netbird/` data copy and `images.txt`), then run `make
  deploy`; `HOST`/`TAGS` are honored. No newer stable release exits without
  backup or deploy.
- `make dry-run` / `make deploy` — dry-run / deploy. The first `make dry-run`
  needs a bootstrapped host (run `make deploy` once so `iac` and its key exist).
  `deploy` is the one-shot
  entry point: it runs `bootstrap.yml` (host init), then the server playbook,
  then applies the tenant state (`tenant.yml -e tenant_commit=true`), then
  converges the host monitoring (`monitoring.yml`, which also joins the overlay
  through the agent); add
  `TAGS=...` to skip the tenant apply and run only the server, and
  `HOST=<name>` to reach only that host — every playbook in the chain, including
  `hostkeys`, then stays inside that selection. Tags:
  `netbird`, `netbird_preflight`, `netbird_config`, `netbird_deploy`,
  `netbird_owner`. Host security roles live in the same playbook with their own
  tags: `users` (accounts/keys/sudoers), `firewall` (default-deny inbound base
  firewall, see
  `docs/components/firewall.md`, opt-in via `firewall.enable`) and `sshd`
  (`roles/sshd`, see `docs/components/sshd-hardening.md`, applied on every
  `site.yml` run with `sshd.password_authentication` /
  `sshd.kbd_interactive_authentication` / `sshd.permit_root_login`) —
  `make deploy TAGS=firewall` / `TAGS=sshd` targets one of them. `FORCE=1` is
  the rebuilt-host one-shot: `deploy` and `dry-run` then accept a changed SSH
  host key (`hostkeys`), drop `.cache/facts` and
  `.cache/tenant_config`, and keep every other behaviour unchanged.
- `make plan` — tenant config-as-code, **read-only diff** on the server (safe
  default; the gitignored local render cache is idempotent). Honors `HOST=`.
- `make apply` — apply the tenant desired state. Requires
  `vault_service_admin_access_token`. Honors `HOST=`. Use it to change tenants
  without redeploying the server. Both plan and apply first run the local value
  gate (`scripts/validate_tenant_config.py`) over the effective desired state
  before any API call or rendering and fail with a per-field report when a value
  is unusable. Strict
  mode (also remove unmanaged resources) is off by
  default — absent, empty, or `false` `tenant_strict` means non-strict; only
  `tenant_strict: true` in `inventory/host_vars/<host>/.config/netbird/tenant.yml`
  (or `-e tenant_strict=true`) enables it. The apply (and `deploy`'s tenant step) is
  retried on a transient network-level failure via `scripts/retry-transient.sh`,
  because the pinned collection does not retry its API calls; a configuration or
  token error still fails fast.
- `make monitoring` (hidden from `make help`; `deploy` converges it last) —
  optional host monitoring + host security (Debian-family); honors `HOST=`:
  installs `prometheus-node-exporter`, `crowdsec` (journald-based detection) and
  the `crowdsec-firewall-bouncer` (nftables enforcement), and joins the host to
  the overlay through the shared `agent` role. Opt-in per host by enabling a
  component under `monitoring` in `host_vars/<host>/main.yml`
  (`node_exporter`, `crowdsec`, `alloy`); default off. node_exporter,
  CrowdSec metrics (`:6060`), the CrowdSec LAPI (`:8080`, reachable by the
  central CrowdSec web UI over the mesh as well as local clients) and Alloy's
  HTTP endpoint (`:12345`) bind the overlay address only (no public/listener;
  boot drop-ins wait for the overlay so the binds survive a reboot). With every
  component disabled `monitoring.yml` runs the monitoring and agent cleanup
  tasks, removing the stack and overlay agent container while keeping packages
  and rendered files. The agent resolves its setup key
  (`netbird_peer_setup_key`) from the host's own vault
  (the route-less `rhost_setup_key`, which assigns the `rhost` group and
  grants no exit/LAN routes)
  and the exporters bind the overlay
  address; with `monitoring.alloy.enable: true`
  + `loki_push_url` an Alloy container ships journald SSH events to a central Loki
  over the overlay (an overlay IP, or preferably the central peer's NetBird name
  `<peer>.netbird.selfhosted`, resolved by the container through the agent). With
  `prometheus_remote_write_url` set (a base URL; the role appends
  `/api/v1/write`, as it appends `/loki/api/v1/push` to `loki_push_url`) it also
  scrapes the local exporters every
  `scrape_interval` (default `15s`, 1s-30s) and remote-writes the samples to
  the central Prometheus, tagged `source="agent"`; the cadence has to stay inside
  the dashboards' 60s `rate()` window. `verify_push` (default false) makes the
  run assert Alloy acknowledged a new scraped sample and dropped none while the
  check ran (counters from before are the baseline, so a re-run after a transient
  outage can pass); leave it off where the receiver may be unreachable at deploy
  time. On a test host,
  `monitoring.alloy.verify_receiver.mode: ack` deploys a loopback-only
  (`127.0.0.1:<port>`) receiver in the same compose project that answers both
  write paths with 2xx, derives both push URLs from it (the two URL knobs stay
  empty), and lets `verify_push` prove the pipeline with no central stack. It
  applies only while `alloy.enable` is true, switches `verify_push` on, and
  discards the data; `disabled` is the default and keeps Alloy pointed at the
  configured central URLs.
- `make print [HOST=<name>]` — resolved host vars incl. decrypted vault; HOST
  is auto-detected when the inventory has a single host.

## Change workflow

- **Every change lands through a pull request.** Work on a `<type>/<slug>` branch
  (`fix/vault-path`, `feat/host-timezone`, `ci/pr-title-gate`), open a PR against
  `main`, wait for the required checks, and squash-merge it.
- **The PR title becomes the commit on `main`.** Squash sets it verbatim, so it
  must be a Conventional Commit: `<type>(<scope>)?: <description>` with
  `feat | fix | chore | docs | refactor | test | ci | build | perf`. The `pr-title`
  check rejects anything else, because release-please cuts the release from that
  title and an invalid one silently drops out of the changelog.
- **Squash is the only merge method.** Merge commits and rebase are disabled, so
  the PR title is exactly the commit that lands and the `pr-title` check is what
  release-please reads. Merged branches are deleted automatically.
- **Required checks** on the `Protect main` ruleset: `lint` and `pr-title`, with
  the branch up to date with `main`. There are no required approvals, so a solo
  change merges as soon as CI is green. The ruleset also forbids deleting `main`
  and force-pushing to it, and it carries **no bypass actor**: neither the owner
  nor an agent working with the owner's credentials can push to `main` directly.
- **One concern per PR.** Unrelated fixes, dependency bumps and docs for a
  different concern belong in their own PR, so each squash commit stands alone and
  can be reverted on its own.
- **Break-glass is a ruleset change, not a bypass.** When the checks themselves are
  unusable (a GitHub Actions outage, or a required check that cannot pass), the
  owner temporarily disables the `Protect main` ruleset, lands the fix, and
  re-enables it. That is an explicit, visible action; there is no standing bypass.
- **Release PRs take the same path.** release-please opens one on
  `release-please--branches--main`, and the `release-please` workflow enables
  auto-merge for a patch release and, once the project is at `1.0.0` or later, a
  minor release; a major release — and a pre-1.0 minor, where a feature and a
  breaking change both bump the minor — stays open for a manual merge.

## Important gotchas

- The public domain's A record must point at the host and **TCP 80/443 + UDP 3478**
  must be open **before** deploy, or Let's Encrypt (TLS-ALPN-01) and STUN will not
  work. The full contract is in `docs/components/networking.md`. The optional host
  firewall (`firewall.enable`) enforces exactly that contract rather than
  replacing it — it defaults to the same three ports and re-verifies them from the
  control node after applying. When disabled, `site.yml` runs the role's cleanup
  tasks (`tasks_from: cleanup`) to stop and disable the unit, drop the loaded
  table and remove the unit and rendered ruleset.
- SSH hardening (`roles/sshd`) is applied by `site.yml` on every deploy and is
  **self-protecting**: it closes password and keyboard-interactive logins by
  default (`sshd.password_authentication: false`,
  `sshd.kbd_interactive_authentication: false`), so it refuses to run unless a
  keyed login survives it — the `iac` account's key, or root's key with
  `sshd.permit_root_login: prohibit-password` — and it reverts itself when a
  verification fails. Set `sshd.password_authentication: true` to keep password
  login. The human `admin` account uses its password for `sudo`: give it
  `users.admin.ssh.public_key` to authorize SSH access and
  `users.admin.ssh.private_key` so the bootstrap probe can log in with it when
  `iac`/root are unavailable.
- The deploy **requires the non-root service account**: `playbooks/site.yml`
  asserts `ansible_user == iac` (override with `allow_root_login=true`).
  `make deploy` probes [iac, root, admin] and uses the first that works; when it is not
  `iac` it creates `iac`. Every explicitly set `users.<id>.ssh.public_key` is
  authorized for the matching account (unset ignored, never generated); for
  `iac`, both `users.iac.ssh.public_key` and `users.iac.ssh.private_key` paths are
  required by role preflight (the generated `vault_user_iac_pam_password` is
  still applied as its PAM password). The optional human `admin`
  account is created only when `users.admin.username` is set and always gets a
  password (generated into `vault_user_admin_pam_password` when empty) plus any
  configured key. The admin probe fallback logs in with
  `users.admin.ssh.private_key` (or SSH password auth) and verifies password
  sudo (`sudo -S`) with `vault_user_admin_pam_password`, so that password must
  match the host when the admin path is the only available one. Passwords are hashed with a per-account random salt and applied
  with `update_password: on_create`, so re-runs are idempotent and a host-side
  password rotation is preserved. `iac` gets passwordless sudo; `admin` gets
  password sudo (`ALL=(ALL) ALL`) in the single `/etc/sudoers.d/iac` drop-in.
- The vault file must never stay plaintext: `write_vault` always encrypts, and a
  plaintext `vault.yml` (e.g. restored from backup) is re-encrypted on the next
  write by the vault helpers.
- Config files are rendered to `server.stack_dir` (`stack_dir` for the roles) and
  applied with `community.docker.docker_compose_v2`. **Rendering is the source of
  truth**; never edit the files on the target host (see
  `docs/components/roles.md`).
- `vault_service_admin_access_token` expires (max 365 days) and cannot be
  renewed — recreate it from the Dashboard when a tenant run reports it rejected
  (see Secrets above).

## Ansible conventions: probe & bootstrap host targeting

Shared by the `*-iac` repos; keep this chain statically resolvable so
`--syntax-check` stays clean:

- **Control-node-only plays** (preflight, the SSH probe, `host_keys`,
  `ssh_agent_load`) use `hosts: localhost` + `connection: local` — never
  `hosts: all` + `connection: local`.
- **The action play that follows a probe** targets a host/group that resolves
  from the static inventory. Never target a dynamic-only group: it forces either
  an empty-group declaration in the inventory or a `--syntax-check`
  "Could not match supplied host pattern" warning.
- **Single-host bootstrap** targets the probed host **by name**, with a safe
  default — `hosts: "{{ bootstrap_host | default(groups['<group>'] | default([]) | first | default('', true)) }}"` —
  and `make <target> HOST=<name>` passes `-e bootstrap_host=<name>`.
- **Multi-host bootstrap** targets the real inventory group. `add_host` only
  injects the probed identity/vars onto a host already present in the inventory;
  it never creates a play target.
- **The probe must verify escalation, not just login.** An identity other than
  `root` is usable only when it can actually become root: proven with
  `sudo -n true` for the NOPASSWD `iac` account, while the password-sudo
  `admin` identity is proven with `sudo -S` and its password. The probe order is
  `iac` then `root` then `admin`; a half-provisioned account (login OK, sudoers
  not yet written) must never be chosen, or the bootstrap can no longer repair
  that host.

## Testing and verification

Two layers, and only one of them is executable:

- **Automated** — `make lint` (syntax check, ansible-lint, the knob schema, the
  example audit, the host-key and repository-privacy checks, `gitleaks`) and
  `make test` (the helper suite under `tests/`). Both run in CI on every change.
- **Manual** — the cases that need a designated host, a throwaway domain and
  destructive steps. They are a checklist in `docs/RUNBOOK.md` §10 and are re-run
  when a role or the bootstrap changes. They are not automated:
  `tests/` covers the helpers, not a live SSH session.

### Environment and safety boundaries

- **State-changing and destructive cases** run on a disposable Debian-family
  host (systemd, Docker Engine with Compose v2, nftables, sshd) whenever one is
  available, or on a live host explicitly designated by the operator after
  backing up the encrypted vault and host state; restore the desired state
  afterwards.
- **Isolate a disposable test environment**: its own inventory (never the real
  `inventory/hosts.yml`), its own vault password file, its own domain and DNS
  record. Reusing a live domain on a disposable host breaks ACME validation and
  the STUN contract. A designated live host may use its real inventory and domain
  after the backup above.
- **Ask before creating resources** — hosts, domains, DNS records — and before
  anything that costs money or touches a system outside the test host.
- **Order of work**: read-only checks first, then state-changing cases, then
  destructive ones; snapshot or back up before every destructive step.
- **Never print, paste or commit secrets.** Redact evidence before quoting it; a
  secret in a log or a report is itself a defect to record.

### Execution rules

- Write the expected result before running a case; never backfill it.
- Cases are independently runnable; declare prerequisites where order matters.
- A defect gets a reproducing case before anything else happens.
- Separate product defects from environment failures, and state the evidence for
  that call.
- Skip only with a recorded reason; never count an unexecuted case as a pass.
- No change to the product to make a case pass; no drive-by fixes.

### Recording and defects

- Keep raw logs, `-vvv` output, `docker inspect`, `systemctl status` and probe
  responses under `/tmp/opencode/test-run-<UTC stamp>/artifacts/<case>/`; never
  store a decrypted vault, and redact before quoting.
- Severity: `blocker` (data loss, outage, security), `major` (feature unusable, or
  docs contradict behaviour), `minor`, `nit`. Each entry carries a minimal
  reproduction, expected vs actual, impact, evidence path and a suggested fix;
  merge entries that share a root cause.

### Definition of done

- `make lint` and `make test` green;
- the manual checklist passes on the designated host, and a second run at the
  same desired state reports `changed=0` outside the documented non-idempotent
  steps;
- every destructive path fails safely with an actionable message;
- no unexplained high-severity security finding;
- every conclusion points at evidence, and every unexecuted check names the
  reason and what would unblock it.

## Scope

- **In scope**: self-hosted server + dashboard + built-in Traefik, embedded Dex
  IdP (local users), optional first-owner bootstrap (which also provisions the
  `admin` service-user PAT for tenant automation), tenant/ACL config-as-code
  (`playbooks/tenant.yml` + per-host vars), optional host monitoring/host
  security (`playbooks/monitoring.yml`), optional host base firewall
  (`roles/firewall`) and SSH policy hardening (`roles/sshd`).
- **Not codifiable** (inherent): **peers** are enrolled devices (only settings are
  managed; devices re-enroll with setup keys), local-user **passwords** (returned
  once at creation), setup-key/PAT **secret values** (returned once), IdP client
  secrets (store in vault), and **audit/events** (read-only).
- **Out of scope (here)**: the general client fleet (owned by
  `docker-stack-iac`) and the NetBird Proxy / Agent Network quickstart
  components, plus external reverse-proxy modes beyond `server.trusted_peers`.
  This project's single `roles/agent` only joins the server host itself as a
  monitoring peer; it does not manage the client fleet.

## Detailed documentation

- `docs/components/server.md` — combined server container (management + signal +
  relay + STUN), `config.yaml`, startup, first-owner bootstrap.
- `docs/components/dashboard.md` — the dashboard container.
- `docs/components/identity.md` — the embedded Dex IdP.
- `docs/components/traefik.md` — the built-in reverse proxy / TLS.
- `docs/components/networking.md` — network & port contract.
- `docs/components/firewall.md` — the base firewall (port matrix, verification).
- `docs/components/sshd-hardening.md` — SSH policy (password/login knobs, root policy, rollback).
- `docs/components/data-and-volumes.md` — volumes and encryption keys.
- `docs/components/tenant-config.md` — tenant config-as-code + collection gotchas.
- `docs/components/roles.md` — playbooks/roles layout, platform, image baseline.
- `docs/RUNBOOK.md` — operational procedures, including §10 the manual
  verification checklist for a disposable or designated host.
- `docs/IDP.md` — external identity providers.
