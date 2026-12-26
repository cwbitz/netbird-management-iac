# Runbook

Operational procedures for the self-hosted NetBird server. See `README.md` for
the overview, `docs/components/` for component design, and `AGENTS.md` for
contracts, conventions and gotchas.

## 0. Prerequisites (once)

- Public domain whose A record points at the host, with **TCP 80/443** and
  **UDP 3478** open — verify *before* the first deploy.
- Control node: ansible-core (pinned), Python 3, `openssl`, and the Galaxy
  collections: `make install`. It also installs `sshpass` (only the
  `deploy` password probe needs it) and the Keychain ssh-agent fallback.
- A host entry: `make prep HOST=<hostname> IP=<address> [PORT=22]`
  — writes the connection address/port into `inventory/hosts.yml`, scaffolds
  `host_vars/<host>/` (comment-free) and encrypts a vault. Then set
  `server.domain_name`, `server.acme_email`, the `users.*.ssh.{public,private}_key`
  paths and other non-secret values in `inventory/host_vars/<host>/main.yml`;
  put passwords/secret values in the vault (`make edit HOST=<host>`) and tenant
  users/owner in `.config/netbird/tenant.yml`. The connection address/port live
  in the inventory, not the vault.
- The bootstrap creates the non-root `iac` service account and its key on the
  first `make deploy`; subsequent deploys connect as `iac` (unless
  `allow_root_login=true`).
- Host security: the base firewall is opt-in per host (the mesh contract stays
  open, see §5b); SSH is managed by `roles/sshd` on every `site.yml` run with
  key-only defaults after `make deploy` has authorized the `iac` key.
- The vault password file is auto-created by the make targets
  (`~/.config/projects/netbird-management-iac/ansible_vault_password`); keep it safe.

## 1. Deploy

```bash
make dry-run     # dry run (--check --diff)
make deploy      # deploy the server, apply the tenant state, then monitoring
                   # (TAGS=... keeps it server-only)
```

`make deploy` is the one-shot entry point: it runs `bootstrap.yml` (host init),
then the server deploy, then the tenant apply, then `monitoring.yml` (host
monitoring plus the overlay agent). The server deploy waits for the process to
log its HTTP listener (`server.server_ready_retries`, default 120 attempts) before it
checks the public TLS endpoint (`server.tls_wait_retries`, default 24) — a fresh volume
downloads the geolocation databases first, which can take several minutes on a
slow link. It probes `iac → root → admin`, creates the `iac` automation account when needed, ensures Docker Engine + Compose
v2, generates missing secrets into the encrypted `vault.yml`, renders
`config.yaml` / `dashboard.env` / `docker-compose.yml` to `{{ stack_dir }}`
(`/opt/netbird`), starts the stack, waits for TLS, then optionally creates the
first owner. The host init (`playbooks/bootstrap.yml`) runs first inside every
`make deploy`. Exact bootstrap rules (key vs. generated password,
`users.admin.username`): `AGENTS.md`.

`make lint` (syntax check + `ansible-lint`) is an internal CI check; it is hidden
from `make help`, but developers can still run it locally.

Focused tags: `netbird`, `netbird_preflight`, `netbird_config`,
`netbird_deploy`, `netbird_owner` (`make deploy TAGS=<tag>`), plus the host
security roles `firewall`, `users` and `sshd` (`site.yml` applies `sshd` on
every run; `firewall` is opt-in and all can be targeted with their tag).
Host monitoring/security is the separate `make monitoring` target.

Verify:

```bash
ansible -i inventory/hosts.yml management -m ansible.builtin.ping
curl -fsS https://<domain>/oauth2/.well-known/openid-configuration >/dev/null && echo ok
ssh <host> 'cd /opt/netbird && docker compose ps'
```

**First deploy / GeoLite2**: the server blocks startup while downloading the
GeoLite2 DBs from `pkgs.netbird.io`. If the readiness wait times out, re-run
`make deploy` (the DBs persist), or pre-seed the DBs into the volume and set
`server.disable_geolite_update: true`.

## 2. First owner and access token

- With an entry for the owner in `netbird_users` (`role: owner`, the single
  definition of the owner identity), the first owner is created automatically via
  `/api/setup` (works only while the instance has no accounts). The same run
  creates an `admin` service user and its PAT, stored as
  `vault_service_admin_access_token`.
- Without such an entry, open `https://<domain>/setup` and create the owner; then
  create an `admin` service user and an Access Token (Team → Service Users) and
  set `vault_service_admin_access_token` in `vault.yml`.
- PATs expire (max 365 days). When a tenant run reports the token rejected,
  recreate it in the Dashboard and update the vault.
- **Host reinstalled/reimaged**: `make deploy FORCE=1` prunes the declared
  host-returned secrets from the target host's `vault.yml` automatically — the
  `admin` service-user PAT plus one `vault_<setup-key-name>` per
  `netbird_setup_keys` entry — after backing the vault up under
  `backup/vaults/<host>/`. It prints the removed key names, never a value.
  - Only `deploy` prunes; `dry-run` never touches the vault.
  - The prune assumes a fresh server; if the server's data volume survived the
    reinstall, restore the token from the backup under `backup/vaults/<host>/`.
  - More than one deployable host requires `HOST=<name>` for the prune
    (`is_test_host: true` hosts are skipped unless named).
  - Keep everything else: deleting the whole vault would lose
    `vault_datastore_encryption_key` (a reinstall needs the same value), the SSH
    account passwords, `vault_owner_password` and the CrowdSec
    machine/bouncer credentials.
  - With an owner entry in `netbird_users`, the first-owner bootstrap writes a
    fresh PAT; the tenant play creates the new setup keys. Without an owner
    entry, set the PAT manually (see above). If the prune was skipped, delete
    the stale keys with `make edit` before the first run.

## 3. Day-2 changes (server)

- Edit `inventory/host_vars/<host>/main.yml` (non-secret) or the vault (secret),
  then `make deploy`. Config templates notify the restart handler, so the stack
  restarts when config changes.
- Image versions live in `roles/management/vars/main.yml`
  (Renovate-tracked); the dashboard is pinned and tracked there too.
- Never edit rendered files under `{{ stack_dir }}` on the host — rendering is
  the source of truth.
- Check for and apply newer pinned NetBird server-stack images with `make update`
  (see §7).

## 4. Tenant configuration as code

```bash
make plan          # read-only diff (safe default)
make apply         # apply desired state
```

Desired state uses the `community.ansible_netbird` collection's native variables in
`inventory/host_vars/<host>/.config/netbird/tenant.yml` (secret/PII in
`vault.yml`); the committed template is
`inventory/host_vars/example/.config/netbird/tenant.yml.example`, and
`make print HOST=<host>` prints the file along with the resolved host vars. The
play renders a generated, gitignored directory (`.cache/tenant_config/<host>/`) idempotently and applies it.
Before any API call or rendering, the play validates the effective state locally
(`scripts/validate_tenant_config.py`) and fails with a per-field report on an
unusable value. Requires a valid `vault_service_admin_access_token`. `make deploy`
already applies the tenant state after the server deploy; use `apply` to change
tenants without touching the server, or `TAGS=...` to keep `deploy` server-only.

Strict mode (also remove unmanaged resources) is off by default; enable it per
host with `tenant_strict: true` in `inventory/host_vars/<host>/.config/netbird/tenant.yml`
(or `-e tenant_strict=true`).

What you can codify:

| Resource | Codifiable? | Variable |
|---|---|---|
| Groups, Policies (ACL), Posture checks | Yes | `netbird_groups`, `netbird_policies`, `netbird_posture_checks` |
| Networks (routers/resources), DNS (nameservers/zones/settings) | Yes | `netbird_networks`, `netbird_dns_*` |
| Account settings (Dashboard settings) | Yes | `netbird_settings` |
| Services | Yes | `netbird_services`, `netbird_service_domains` |
| Users / service users | Yes* | `netbird_users`, `netbird_service_users`; embedded-IdP passwords are one-time |
| Setup keys | Yes* | `netbird_setup_keys`; expiry 1..31536000s (1 year max, never-expire not expressible); new secrets are persisted to `vault.yml` as `vault_<setup-key-name>` |
| Identity providers (external IdP) | No | Dashboard / `POST /api/identity-providers` (see `docs/IDP.md`) |
| Peers | No | enrolled devices: only settings are managed; devices re-enroll with setup keys |
| Audit / events | No | read-only |

`*` = the declaration is code, but a one-time secret is not reproducible; store it
in a secret manager. Unset options are skipped; a `netbird_networks.routers`
entry using by-name `routers[].peer` needs an enrolled peer (bindings through
`routers[].peer_groups` do not), and `netbird_services` /
`netbird_service_domains` need a registered proxy cluster.

Order for routed networks and exit nodes:

1. `make apply` — creates the `home-router` group, the setup key and the routed
   networks (bound by `routers[].peer_groups`, so no enrolled peer is needed yet),
2. enroll the client with that setup key — it auto-joins `home-router` and
   becomes the networks' routing peer automatically. No second `make apply` is
   needed for the networks to activate.

## 5. Host monitoring & security (optional)

```bash
make monitoring
```

Opt-in per host by enabling a component under `monitoring:` in
`inventory/host_vars/<host>/main.yml` (default off). Installs
`prometheus-node-exporter` and `crowdsec` (journald-based detection) plus the
`crowdsec-firewall-bouncer` (nftables enforcement), and joins the host to the
overlay through the `agent` role so a central Prometheus/Alloy can reach it with
no public port. The agent uses the route-less `rhost_setup_key` (group
`rhost`) by default (`netbird_peer_setup_key`, resolved from the host's own
vault); node_exporter binds the overlay address only (no local or public
listener), CrowdSec metrics bind the overlay address (`:6060`) and its LAPI
listens on the overlay address (`:8080`) so local clients and the central
CrowdSec web UI reach it over the mesh (never on a public interface); Alloy's own HTTP/metrics endpoint binds the overlay address
(`:12345`), and boot drop-ins wait for the overlay so the binds survive a reboot.

```yaml
# inventory/host_vars/<host>/main.yml
monitoring:
  node_exporter:
    enable: true
  alloy:
    enable: true                              # ship host logs to a central Loki
    loki_push_url: "http://<central-peer>.netbird.selfhosted:3100"   # or "<overlay-ip>:3100"
    prometheus_remote_write_url: "http://<central-peer>.netbird.selfhosted:9090"   # base URL
    verify_push: true                          # optional: fail when the push is not acknowledged
```

Both URLs are **bases**: the role appends `/loki/api/v1/push` and
`/api/v1/write` respectively, so a value that already carries one of those
paths is rejected by the knob gate (it would otherwise be sent twice).

On a test host with no central stack, let the role run an acknowledging
receiver and derive both URLs from it instead of hand-starting one:

```yaml
# inventory/host_vars/<host>/main.yml
monitoring:
  alloy:
    enable: true
    verify_receiver:
      mode: ack        # loopback-only, acknowledges + discards
      port: 3100       # optional, default 3100
```

`mode: ack` deploys a `verify-receiver` container next to Alloy (same compose
project, `127.0.0.1:<port>`, pinned nginx) that answers `/api/v1/write` and
`/loki/api/v1/push` with 2xx, derives `loki_push_url` and
`prometheus_remote_write_url` from that address, and runs the `verify_push`
check as usual. It applies only while `alloy.enable` is true, switches
`verify_push` on by itself, and both URL knobs must be empty (the receiver is
the only destination). It proves Alloy's configuration, scrape and write path
and that nothing was dropped; it does not prove that a real Loki/Prometheus
ingests the data, so keep it to test hosts. `mode: disabled` (the default) sends
to the configured central URLs.

When `monitoring.alloy.enable` is set and the central Loki does not answer from
the host (the peer has not enrolled yet after a rebuild, for example), the run
prints a warning and still deploys the Alloy stack; it starts shipping as soon
as the central peer is reachable. That probe is skipped when the local receiver
is enabled.

With `monitoring.alloy.prometheus_remote_write_url` set, Alloy also scrapes the
local exporters every `monitoring.alloy.scrape_interval` (default `15s`,
accepted range 1s-30s) and pushes the samples to the central Prometheus
remote-write receiver, tagged `source="agent"`. The cadence has to stay inside
the dashboards' 60s `rate()` window: at 60s each `rate()` query sees a single
sample and every panel built on one renders "No data".

`monitoring.alloy.verify_push: true` checks the push itself: after the stack is
up, the run snapshots Alloy's counters on `http://<overlay-ip>:12345/metrics`
and fails when the receiver acknowledges no new scraped sample within ~90s
(`prometheus_remote_storage_queue_highest_sent_timestamp_seconds` does not
advance), or when a failed/dropped sample or a dropped log entry is recorded
while the check runs. Counters accumulated before the check are the baseline, so
a re-run after a transient outage passes once the receiver accepts writes again.
Keep it off where the receiver is expected to be unreachable at deploy time (a
central peer that has not re-enrolled yet) — that case stays the non-fatal
warning above — or use the local receiver above.

The toggles converge **off** as well as on: setting `node_exporter.enable: false`,
`crowdsec.enable: false` or `alloy.enable: false` stops and disables the
matching units (node_exporter; crowdsec + crowdsec-firewall-bouncer) and removes
the monitoring containers (the compose project in `/opt/monitoring` and the
CrowdSec blocklist importer). Setting `verify_receiver.mode` back to `disabled`
removes the local receiver on the next run. Packages, the compose file and the
rendered configuration are kept, so re-enabling needs no reinstall. With every
component disabled the playbook includes only the cleanup tasks, removes the
overlay agent stack (keeping its rendered compose file), and a unit that does
not exist on the host is left alone instead of failing.

node_exporter has no listen-address knob: it binds the host's **overlay address
only** — there is no local or public listener, and the central Prometheus scrapes
it over the mesh. A systemd drop-in
(`/etc/systemd/system/prometheus-node-exporter.service.d/10-overlay-wait.conf`)
makes that bind survive a reboot: the overlay address is created by the agent
container *after* systemd has started the unit, so the drop-in waits for the
address and retries instead of failing with `cannot assign requested address`.

## 5b. Host firewall & SSH hardening

The firewall is opt-in per host; SSH is managed by `roles/sshd` on every
`playbooks/site.yml` run. Both can be targeted with their own tag:

```bash
make deploy TAGS=firewall   # default-deny inbound (roles/firewall)
make deploy TAGS=sshd       # SSH policy (roles/sshd)
```

```yaml
# inventory/host_vars/<host>/main.yml
firewall:
  enable: true
sshd:
  permit_root_login: "no"
  password_authentication: false
  kbd_interactive_authentication: false
```

- **Firewall**: enforces the mesh contract (TCP 80/443, UDP 3478 —
  [`components/networking.md`](components/networking.md)) plus SSH and the
  overlay; everything else is reachable over the overlay only. The port matrix
  is not configurable: it follows `server.exposed_port` / `server.stun_port` and is
  re-verified from the control node after applying (skipped while the stack is
  not running). Details:
  [`components/firewall.md`](components/firewall.md).
- **SSH**: closes password and keyboard-interactive login by default
  (`sshd.password_authentication` / `sshd.kbd_interactive_authentication`, both
  `false`), applies `sshd.permit_root_login` (default `no`), proves a keyed login
  as the chosen identity (`iac`, or root when allowed) and rolls itself back on
  any failed verification. Set `password_authentication: true` to keep password
  login. The human `admin` account uses its password for `sudo`; authorize its
  key via `users.admin.ssh.public_key` and set `users.admin.ssh.private_key` to
  let the bootstrap probe use it as the last-resort fallback (`users.admin.username`
  must be set and `vault_user_admin_pam_password` must match the host). Details:
  [`components/sshd-hardening.md`](components/sshd-hardening.md).
- Rollback (or console recovery):
  set `firewall.enable: false` and run `make deploy TAGS=firewall` (or `make
  deploy`) to converge the firewall off; when SSH is already affected, recover
  from the provider console with
  `systemctl disable --now firewall && nft delete table inet basefw`, then set
  `firewall.enable: false`. For SSH,
  `rm /etc/ssh/sshd_config.d/00-sshd-hardening.conf && systemctl reload ssh`
  from the provider console, then set `sshd.password_authentication: true` so a
  later deploy keeps the recovered policy.

## 6. Mirrors for region-restricted hosts (optional)

`make deploy` can point a host at alternative package mirrors for hosts where
the defaults are slow or blocked. It is a no-op
unless the variables are set, and touches nothing in the deploy baseline. The
Debian security suite derives from the single base mirror (a `…/debian` path
maps to its `…/debian-security` sibling), so there is no separate security knob:

```yaml
# inventory/host_vars/<host>/main.yml
mirrors:
  apt: "https://mirrors.tuna.tsinghua.edu.cn/debian"
  docker_registry:
    - "https://docker.1ms.run"
```

The mirror replaces the distro sources. Every distro definition
(`/etc/apt/sources.list`, plus the `*.list` / `*.sources` entries in
`/etc/apt/sources.list.d` signed by the Debian or Ubuntu archive keyring — the
deb822 layout Debian 13 ships) is backed up once as `<file>.bak.bootstrap` and
then disabled; third-party repositories keep their own definitions. The mirror
is rendered to `/etc/apt/sources.list.d/netbird-mirror.list`. To return to the
distro sources, restore the backups, remove that file and clear `mirrors.apt`.

## 7. Upgrade and rollback

- **Update**: `make update [HOST=<hosts>]` follows the NetBird upgrade contract.
  It queries Docker Hub for the latest stable tags of the pinned management
  images (`netbird-server`, `dashboard`, `traefik`), compares them with
  `roles/management/vars/main.yml` (the same pins Renovate tracks), prints the
  update plan and the consequences (brief stack restart, automatic
  `netbird-server` schema migrations that may be irreversible, release-notes
  review, the datastore encryption key needed for any restore, server before
  clients), and requires confirming with `y` at the `N/y` prompt
  (`CONFIRM=1` skips the interactive prompt while still printing the warning).
  On confirmation it:
  1. rewrites only the newer pins in `roles/management/vars/main.yml` (review
     `git diff` and commit through the normal pull-request flow; Renovate can
     still propose the same bumps);
  2. takes a pre-update backup on every target host under
     `/var/backups/netbird/<UTC timestamp>/` (`playbooks/backup.yml`): briefly
     stops the stack, copies `config.yaml`, `dashboard.env`,
     `docker-compose.yml` (mode `0600`), the `netbird/` copy of
     `/var/lib/netbird`, and `images.txt`, then restarts the stack;
  3. runs the full `make deploy` flow (server, tenant, monitoring; honors
     `HOST` and `TAGS`).
  With no newer stable release it exits without backing up or deploying. The
  backups contain server state and configuration secrets, are root-only, and
  accumulate on the host — remove old ones when no longer needed. If the
  backup or deploy fails after the pins were written, fix the cause and run
  `make deploy` (the pins are already updated).
- **Manual upgrade**: let Renovate bump the pinned tags (or edit
  `roles/management/vars/main.yml`), then `make deploy`.
- **Version rollback** after an upgrade: restore the previous pins (revert the
  pin change or edit `roles/management/vars/main.yml`), restore the pre-update
  data copy into the server container on the host, then run `make deploy` with
  the previous pins:
  ```bash
  ssh <host> 'cd /opt/netbird && docker compose stop netbird-server \
    && docker compose cp -a /var/backups/netbird/<UTC timestamp>/netbird/. netbird-server:/var/lib/netbird/'
  make deploy
  ```
  A schema migration may be irreversible, so restore the matching pre-update
  data backup rather than only reverting the images.
- **Full rollback**: reinstall from a snapshot you keep outside this project
  (the data volume **and** the same `vault.yml`).
- **Config rollback**: `git revert` or edit the per-host vars, then `make
  deploy`.
- **Firewall rollback**: set `firewall.enable: false` and run `make deploy
  TAGS=firewall` (or `make deploy`): the cleanup path stops and disables
  `firewall.service`, drops the loaded `inet basefw` table and removes the unit
  and rendered ruleset. Use the provider console if SSH is affected.
- **SSH hardening rollback**: `rm /etc/ssh/sshd_config.d/00-sshd-hardening.conf
  && systemctl reload ssh` (provider console), then set
  `sshd.password_authentication: true` and re-run.

## 8. Troubleshooting

| Symptom | Check / action |
|---|---|
| TLS / OIDC not answering | Domain A record resolves to the host; TCP 80/443 open; `docker logs netbird-traefik`. |
| STUN / relay clients fail | UDP 3478 open; Traefik owns `172.30.0.10`. |
| `prometheus-node-exporter` failed after a reboot | The overlay address was never created: the drop-in waits ~90s then gives up (5 retries). Check `docker ps` / `ip -br addr show wt0` / `journalctl -u prometheus-node-exporter`. A manual `systemctl start prometheus-node-exporter` clears it once the overlay is up. |
| Dashboard/API answer locally but not from the internet (firewall applied) | `nft list table inet basefw` — the declared TCP ports must be there (the NetBird agent adds one extra `iifname "wt0" counter … accept` rule of its own; that is expected). `make deploy TAGS=firewall` re-verifies them from the control node. Roll back by setting `firewall.enable: false` and running `make deploy TAGS=firewall` (provider console if SSH is affected). |
| `make deploy TAGS=sshd` failed and the host kept its previous SSH policy | Expected: the role reverted the drop-in and failed. Read the failing task (the key-only login probe is the usual one): the `iac` key must be authorized by `make deploy` and accepted by OpenSSH (`make agent-load` for a `/mnt/c` key). |
| No usable SSH login after hardening | Recover from the provider console: `rm /etc/ssh/sshd_config.d/00-sshd-hardening.conf && systemctl reload ssh`, then set `sshd.password_authentication: true` and re-run. |
| `make dry-run` fails before gathering facts with `Permission denied` | The host has no `iac` account yet; the first run must be `make deploy` (bootstrap creates the account/key). |
| `make dry-run` fails with `python3-apt must be installed to use check mode` | The target lacks `python3-apt`; a normal bootstrap run installs it through the `apt` module, or install it directly and re-run. |
| Readiness times out on first deploy | GeoLite2 download (§1); re-run or pre-seed the DBs. |
| node-exporter panels show "No data" although the target is up | The push cadence is too slow for the dashboards' 60s `rate()` windows: keep `monitoring.alloy.scrape_interval` at 15s (30s works, 60s yields a single sample per window). Check with `count_over_time(node_load1{instance="<host>"}[5m])` (≈20 points at 15s) and re-run `make monitoring`. |
| `verify_push` fails: Alloy acknowledged no sample | The receiver rejected or never answered the write. Check `docker logs alloy`, then POST `<prometheus_remote_write_url>/api/v1/write` and `<loki_push_url>/loki/api/v1/push` from the host: both must return 2xx. The knobs take base URLs; the role appends the path. On a test host with no central stack set `monitoring.alloy.verify_receiver.mode: ack` (leave both URL knobs empty) and the role runs the acknowledging receiver itself. |
| Tenant run: token rejected | PAT expired — recreate it for the `admin` service user and update the vault (§2). |
| Host reinstalled / reimaged | Run `make deploy FORCE=1 HOST=<host>`: it verifies/accepts the new SSH host key, backs up `vault.yml`, prunes declared host-returned secrets, and drops cached facts and the generated tenant render. (`FORCE=1` on `dry-run` leaves the vault untouched.) |
| A vault file is unreadable | It must be ansible-vault encrypted; the helpers re-encrypt a plaintext file on the next run. |
| SSH refuses the private key (`UNPROTECTED PRIVATE KEY FILE`, `are too open`) | The shared `scripts/run-with-ssh-agent.sh` starts the pinned Keychain agent, loads the configured keys and retries once automatically. If it still fails, check the `users.<id>.ssh.private_key` paths in the host's `main.yml` and run `make agent-load`. |

Useful commands:

```bash
make print [HOST=<host>]                        # resolved vars incl. vault (HOST optional if single host)
ssh <host> 'cd /opt/netbird && docker compose logs -f netbird-server'
ssh <host> 'cd /opt/netbird && docker compose ps'
```

## 9. Secrets and safety

- Never commit `vault.yml` (gitignored).
- The vault password file is required to decrypt any vault.
- Keep a copy of `vault.yml` (which holds the datastore key) off-host.
- Rotate policy-eligible secrets with `make rotate HOST=<host>` (optional
  positional/`SECRET=` names to limit the set): the committed `rotate_policy.yml`
  declares each key's owner and strategy, and only `delete-redeploy` /
  `api-handler` keys are eligible (default: `vault_relay_auth_secret`; operator,
  shared and persistent keys are `rotate: never` and refused). The vault is
  backed up under `backup/vaults/<host>/`, the selected values are rotated, then
  `make deploy` applies them.
- Monitoring knobs in `host_vars/<host>/main.yml`: per-component
  `monitoring.node_exporter.enable` / `monitoring.crowdsec.enable` /
  `monitoring.alloy.enable`, `monitoring.node_exporter.collectors`,
  `monitoring.crowdsec.generate_webui_machine_password`, and Alloy journal
  presets (`monitoring.alloy.journal_presets` / `journal_extras`).

## 10. Manual verification on a disposable or designated host

The cases `tests/` cannot cover. Prefer a throwaway host with a throwaway domain;
a live host explicitly designated by the operator may also be used after saving
the encrypted vault and backing up host state, restoring the desired state
afterwards. Read-only checks first, destructive ones last, and keep evidence
under `/tmp/opencode/test-run-<stamp>/artifacts/<case>/`, redacted. The
expected result is the contract — a deviation is a defect to record, not a reason
to skip.

### Render, proxy, monitoring and security roles

- [ ] Re-run the `management` role: `changed=0`, both containers healthy.
- [ ] Hand-edit `/opt/netbird/config.yaml`, re-run: the file is restored (rendering
      is the source of truth).
- [ ] `server.exposed_port: 8443`: compose publishes `8443:443`, `config.yaml`
      advertises it, the firewall allows it.
- [ ] A moved `server.stack_dir`: the deploy renders there; the project name
      stays pinned.
- [ ] Unset `vault_rhost_setup_key` and run `make monitoring`: fails before
      starting the container and names the variable.
- [ ] `make monitoring` with a key: the peer joins `rhost` with no routes; the
      exporter listens on the overlay only (`ss -lntp`, plus a probe from off-host),
      Alloy's HTTP/metrics endpoint listens on the overlay address only, CrowdSec's
      metrics listens on the overlay and its LAPI on the overlay address (`:8080`,
      reachable by the central web UI over the mesh; local clients use the same
      address); both CrowdSec
      units are active and the bouncer is loaded.
- [ ] `monitoring.alloy.enable: true` with a reachable `loki_push_url`: SSH
      journal events arrive; an unreachable Loki is a warning, not a failure.
- [ ] `monitoring.alloy.verify_receiver.mode: ack` (with both URL knobs empty):
      the run passes, the `verify-receiver` container is up, it listens only on
      `127.0.0.1:<port>`, and
      `prometheus_remote_storage_queue_highest_sent_timestamp_seconds` moves off
      zero. Flipping `mode` back to `disabled` removes the container on the next run.
- [ ] `verify_push: true` with a central receiver on a closed port (no local
      receiver) fails the run and names the knob.
- [ ] `firewall.enable: true`: only 80/TCP, 443/TCP and 3478/UDP (plus SSH and
      WireGuard) are open; the rule set is identical on a re-run.
- [ ] `firewall.enable: false`: the unit is stopped and disabled, the loaded
      `inet basefw` table and the unit/ruleset files are removed; a re-run
      changes nothing; re-enabling renders and loads the table again.
- [ ] `sshd` with `password_authentication: false` and no keyed login: refuses
      before writing; break the verification on purpose and the config rolls back.
- [ ] Each `sshd.permit_root_login` value (`no`, `prohibit-password` — the latter
      may report as `without-password`) matches `sshd -T`.
- [ ] Unknown operator knobs (including removed keys such as
      `sshd.hardening_enabled`) are rejected with the offending key named.
- [ ] Run each role with an empty and then a pre-filled vault: missing secrets are
      generated once, non-empty values are never rotated, the file stays encrypted
      and `-vvv` shows no value.

### End-to-end

- [ ] `make dry-run` on a bootstrapped host exits 0; a fresh host needs
      `make deploy` first (bootstrap creates the `iac` account/key); a placeholder
      `ansible_host` is refused with `make prep` named.
- [ ] `make update` requires confirming `y` at the `N/y` prompt (or
      `CONFIRM=1`), prints the consequences, rewrites only newer pins, saves
      `/var/backups/netbird/<UTC timestamp>/` with the config, `netbird/` data
      and `images.txt`, then deploys; cancelling or having no updates leaves
      pins and hosts untouched.
- [ ] `make deploy`: `iac` created with passwordless sudo and the configured
      keys; a second run changes nothing.
- [ ] `make deploy`: server, dashboard and proxy up; 80/443 and 3478 reachable, the
      certificate valid for the throwaway domain, dashboard 200, API 401, relay
      WebSocket answered.
- [ ] A second `make deploy`: `changed=0` outside the documented non-idempotent
      steps.
- [ ] `make plan` changes nothing on the server (its local `.cache/tenant_config`
      render is idempotent); `make apply` converges and a second apply is
      `changed=0`; an expired token stops with the Dashboard recovery steps; an
      invalid value fails locally before any API call.
- [ ] A tenant apply that fails after creating setup keys persists their
      one-time secrets in `vault.yml` before failing; a retry does not need the
      keys recreated.
- [ ] `make view` / `make edit`: per-host decrypt, edits stay encrypted
      and sorted, and a save is refused when the vault changed during the edit.
- [ ] `make prep HOST=<name> IP=<addr>`: comment-free scaffold, encrypted
      vault, idempotent; `FORCE=1` replaces the address.
- [ ] `make hostkeys`: refreshes the entries; a changed key is refused with its
      fingerprint and the `FORCE=1` hint; one unreachable host leaves the file
      intact.

### Negative and destructive

- [ ] A plaintext `vault.yml`: the next write re-encrypts it.
- [ ] Kill the agent container process (`kill -9` on its host PID, not a manual
      `docker kill`/`docker stop`, which keep it stopped until `docker start`) and
      the exporter process (`systemctl kill -s KILL prometheus-node-exporter`):
      they come back on their own; after a reboot the overlay binds before the
      exporter starts.

### Security surface

- [ ] `git ls-files` shows only `example/` under `inventory/host_vars`; `make lint`
      (gitleaks plus the privacy check) is green.
- [ ] The vault on disk is `0600` and encrypted.
- [ ] sudoers: `iac` passwordless, `admin` password sudo, no stray entries.
- [ ] `sshd -T`: password login off after hardening, keyed login works.
- [ ] A `-vvv` run of the secret-bearing playbooks shows no vault value.
- [ ] `docker inspect`: read-only Docker socket, no unnecessary published ports or
      capabilities.
- [ ] No production exporter (node_exporter, CrowdSec metrics/LAPI, Alloy metrics)
      listens on a public or loopback address; the test-only `verify-receiver`
      stays loopback-only (`127.0.0.1:<port>`) by design.

### Convergence and contracts

- [ ] Disable each monitoring component in turn: the units stop and are
      disabled, the Alloy stack and the CrowdSec blocklist importer are removed,
      packages are kept; re-enabling restores it without reinstalling.
- [ ] Disable every monitoring component: the overlay agent stack is removed as
      well, its rendered compose file is kept, and a re-run changes nothing;
      re-enabling deploys the agent again.
- [ ] With Docker stopped (stale `/var/run/docker.sock`), disabling monitoring
      skips the Docker-dependent cleanup tasks without failing; the resources
      and rendered files are left untouched.
- [ ] The CrowdSec firewall bouncer is registered once as
      `cs-firewall-bouncer` at the overlay address; stale other-address/name
      registrations are pruned and the service stays authenticated.
- [ ] A component whose package was never installed is skipped, not failed.
- [ ] `GET /api/peers` returns stable `ip`, `dns_label` and `groups`; the three
      setup keys map to the documented groups; embedded DNS resolves a peer name
      from inside the overlay.
- [ ] `AGENTS.md`, `docs/components/` and this runbook match observed behaviour; a
      contradiction is recorded as a defect.

### CrowdSec engine and blocklist importer

The engine is pinned to `crowdsec_version` (currently 1.8.3) from the packagecloud
bookworm repository; Debian's own trixie package is older. The pre-upgrade backup
is written to `/var/backups/crowdsec-pre-<version>.tgz`.

The optional blocklist importer runs next to the LAPI and is controlled by:

- `crowdsec.blocklist_import.enable` — deploy the importer;
- `crowdsec.blocklist_import.preset` — `embedded` (~20k high-confidence IPs),
  `server` (conservative server set), or `max` (all feeds);
- `crowdsec.blocklist_import.interval` — seconds between runs;
- `crowdsec.blocklist_import.max_decisions` — total decision cap (`0` = no cap);
- `crowdsec.blocklist_import.batch_size` — API batch size;
- `crowdsec.blocklist_import.decision_duration` — decision TTL;
- `crowdsec.blocklist_import.extra_env` — extra importer environment variables
  (for example per-feed `ENABLE_*` toggles).

Credentials are generated into the host vault as
`vault_crowdsec_blocklist_import_machine_password` and
`vault_crowdsec_blocklist_import_bouncer_key`; the machine account writes decisions and
the bouncer key reads existing decisions for deduplication.
