# Changelog

## [7.1.1](https://github.com/cwbitz/netbird-management-iac/compare/v7.1.0...v7.1.1) (2026-12-26)


### Bug Fixes

* **bootstrap:** add admin as the last SSH bootstrap identity ([#37](https://github.com/cwbitz/netbird-management-iac/issues/37)) ([be2693e](https://github.com/cwbitz/netbird-management-iac/commit/be2693e7bf511b05f8952b48cbfbe653c150da23))

## [7.1.0](https://github.com/cwbitz/netbird-management-iac/compare/v7.0.1...v7.1.0) (2026-12-25)


### Features

* **vault:** enforce rotate policy, add make set, and converge PAM passwords ([#33](https://github.com/cwbitz/netbird-management-iac/issues/33)) ([359e7b8](https://github.com/cwbitz/netbird-management-iac/commit/359e7b86fd88822b58c8b91cd0982698ab3f4369))

## [7.0.1](https://github.com/cwbitz/netbird-management-iac/compare/v7.0.0...v7.0.1) (2026-12-23)


### Bug Fixes

* **bootstrap:** read admin username in public key specs ([#31](https://github.com/cwbitz/netbird-management-iac/issues/31)) ([847abe9](https://github.com/cwbitz/netbird-management-iac/commit/847abe9b5434d4901299e134eaab07a588c437b4))

## [7.0.0](https://github.com/cwbitz/netbird-management-iac/compare/v6.2.4...v7.0.0) (2026-12-23)


### ⚠ BREAKING CHANGES

* **users:** migrate admin account schema and make bootstrap idempotent
* **config:** standardize project enable switches to enable

### Features

* **users:** migrate admin account schema and make bootstrap idempotent ([b4e8a1b](https://github.com/cwbitz/netbird-management-iac/commit/b4e8a1bffc0aacebbaa1fbe50459899542918af9))


### Code Refactoring

* **config:** standardize project enable switches to enable ([0d7949a](https://github.com/cwbitz/netbird-management-iac/commit/0d7949a6b78dcfa12c00956e77b3f20cd8d4e120))

## [6.2.4](https://github.com/cwbitz/netbird-management-iac/compare/v6.2.3...v6.2.4) (2026-12-23)


### Miscellaneous Chores

* **release:** prepare 6.2.4 ([6a98401](https://github.com/cwbitz/netbird-management-iac/commit/6a9840132fb505efbb0283cada3ff7a72327aec5))

## [6.2.3](https://github.com/cwbitz/netbird-management-iac/compare/v6.2.2...v6.2.3) (2026-12-21)


### Bug Fixes

* **monitoring:** reconcile canonical CrowdSec bouncer registration ([#16](https://github.com/cwbitz/netbird-management-iac/issues/16)) ([8008861](https://github.com/cwbitz/netbird-management-iac/commit/80088617f5f6dec80ab6b3175a42899e58cdfbe1))

## [6.2.2](https://github.com/cwbitz/netbird-management-iac/compare/v6.2.1...v6.2.2) (2026-12-21)


### Bug Fixes

* **monitoring:** prune stale CrowdSec firewall bouncer registrations ([#13](https://github.com/cwbitz/netbird-management-iac/issues/13)) ([bf16af4](https://github.com/cwbitz/netbird-management-iac/commit/bf16af42c814acc093b448de728f2f26463b9508))
* **tenant:** persist setup keys when an apply fails partway ([#12](https://github.com/cwbitz/netbird-management-iac/issues/12)) ([87c513c](https://github.com/cwbitz/netbird-management-iac/commit/87c513c80d38dbc8598812d3d89c3cdc48ebdf8d))

## [6.2.1](https://github.com/cwbitz/netbird-management-iac/compare/v6.2.0...v6.2.1) (2026-12-21)


### Bug Fixes

* **cleanup:** probe the Docker daemon before removing resources ([#10](https://github.com/cwbitz/netbird-management-iac/issues/10)) ([757fe10](https://github.com/cwbitz/netbird-management-iac/commit/757fe10c63c936761ec73e01d43bd5c3245adf80))
* **firewall:** propagate firewall tags to cleanup and verify tasks ([#9](https://github.com/cwbitz/netbird-management-iac/issues/9)) ([0ce8f8a](https://github.com/cwbitz/netbird-management-iac/commit/0ce8f8a614ff4c008436c33723ff90d36718f27b))

## [6.2.0](https://github.com/cwbitz/netbird-management-iac/compare/v6.1.0...v6.2.0) (2026-12-21)


### Features

* **agent:** converge the disabled overlay agent off ([#7](https://github.com/cwbitz/netbird-management-iac/issues/7)) ([eb3796a](https://github.com/cwbitz/netbird-management-iac/commit/eb3796aa45afbb7bb92693803ea9b4b355f14da0))
* **firewall:** converge the disabled base firewall off ([#6](https://github.com/cwbitz/netbird-management-iac/issues/6)) ([99504a6](https://github.com/cwbitz/netbird-management-iac/commit/99504a6b573794b658beb2423dcb296338824fa4))

## [6.1.0](https://github.com/cwbitz/netbird-management-iac/compare/v6.0.2...v6.1.0) (2026-12-21)


### Features

* **agent:** add cleanup tasks for the overlay agent ([#3](https://github.com/cwbitz/netbird-management-iac/issues/3)) ([4df9e44](https://github.com/cwbitz/netbird-management-iac/commit/4df9e4442a417d7c68e59fee51172fb9f107cb34))
* **firewall:** add cleanup tasks for the base firewall ([#4](https://github.com/cwbitz/netbird-management-iac/issues/4)) ([969059e](https://github.com/cwbitz/netbird-management-iac/commit/969059e8b0461fd7306793c25176edfe5691e7a8))

## [6.0.2](https://github.com/cwbitz/netbird-management-iac/compare/v6.0.1...v6.0.2) (2026-12-21)


### Miscellaneous Chores

* release 6.0.2 ([ca640d9](https://github.com/cwbitz/netbird-management-iac/commit/ca640d91b3db035c4fe956c819313954610bebef))

## [6.0.1](https://github.com/cwbitz/netbird-management-iac/compare/v6.0.0...v6.0.1) (2026-12-21)


### Bug Fixes

* **audit:** stop exempting retired ssh identity wiring names ([#92](https://github.com/cwbitz/netbird-management-iac/issues/92)) ([7150801](https://github.com/cwbitz/netbird-management-iac/commit/71508014bdd36f0242a1ddeba05426992082e293))

## [6.0.0](https://github.com/cwbitz/netbird-management-iac/compare/v5.1.1...v6.0.0) (2026-12-21)


### ⚠ BREAKING CHANGES

* **make:** `REBUILD=1` is replaced by `FORCE=1`, and the `REBUILD_PRUNE_SECRETS` and `REBUILD_BACKUP_DIR` make variables are removed.

### Features

* **make:** add rotate command for generated vault secrets ([#84](https://github.com/cwbitz/netbird-management-iac/issues/84)) ([388f77c](https://github.com/cwbitz/netbird-management-iac/commit/388f77c9c01983f242ae04bac9654b185f14d662))


### Bug Fixes

* **make:** reject unsupported command-line variables ([#85](https://github.com/cwbitz/netbird-management-iac/issues/85)) ([8058f51](https://github.com/cwbitz/netbird-management-iac/commit/8058f51b6f69070e30475674bb9c74623c35cc35))


### Code Refactoring

* **make:** unify rebuild and host-key overrides under FORCE=1 ([#82](https://github.com/cwbitz/netbird-management-iac/issues/82)) ([97f9d4a](https://github.com/cwbitz/netbird-management-iac/commit/97f9d4a9428e25f0b4a6d76326b8cc448d4e1e88))

## [5.1.1](https://github.com/cwbitz/netbird-management-iac/compare/v5.1.0...v5.1.1) (2026-12-21)


### Bug Fixes

* **make:** retry ssh-keyscan before failing host key verification ([#80](https://github.com/cwbitz/netbird-management-iac/issues/80)) ([6a4b6b2](https://github.com/cwbitz/netbird-management-iac/commit/6a4b6b2102110ecfd3116b524b757f91d794a344))

## [5.1.0](https://github.com/cwbitz/netbird-management-iac/compare/v5.0.2...v5.1.0) (2026-12-19)


### Features

* **update:** add pinned stack update with pre-update backup ([#78](https://github.com/cwbitz/netbird-management-iac/issues/78)) ([9416c66](https://github.com/cwbitz/netbird-management-iac/commit/9416c6602934895ff99e90c8db02d57e6f90c430))


### Bug Fixes

* **make:** surface ssh-keyscan failures in hostkeys ([#76](https://github.com/cwbitz/netbird-management-iac/issues/76)) ([8cdbd46](https://github.com/cwbitz/netbird-management-iac/commit/8cdbd46ef3053e01b56709dfe9b119cc76021702))

## [5.0.2](https://github.com/cwbitz/netbird-management-iac/compare/v5.0.1...v5.0.2) (2026-12-18)


### Bug Fixes

* **docker:** run the install script when Compose v2 is missing ([#74](https://github.com/cwbitz/netbird-management-iac/issues/74)) ([80c6c4c](https://github.com/cwbitz/netbird-management-iac/commit/80c6c4c6299663b6876d228171e2e38fd3a757b1))

## [5.0.1](https://github.com/cwbitz/netbird-management-iac/compare/v5.0.0...v5.0.1) (2026-12-18)


### Bug Fixes

* **apt:** ensure a usable package cache before package installs ([#72](https://github.com/cwbitz/netbird-management-iac/issues/72)) ([e81e7c0](https://github.com/cwbitz/netbird-management-iac/commit/e81e7c001f4ff4f005c686d491fc34fdcbb4755a))

## [5.0.0](https://github.com/cwbitz/netbird-management-iac/compare/v4.0.3...v5.0.0) (2026-12-18)


### ⚠ BREAKING CHANGES

* **users:** adopt shared users and sshd policy contract ([#65](https://github.com/cwbitz/netbird-management-iac/issues/65))

### Features

* **users:** adopt shared users and sshd policy contract ([#65](https://github.com/cwbitz/netbird-management-iac/issues/65)) ([5975b59](https://github.com/cwbitz/netbird-management-iac/commit/5975b59083377fa3c3a216f6bcf04477dbe33ddf))


### Bug Fixes

* **make:** resolve deployable hosts for rebuild reset and tenant targets ([#70](https://github.com/cwbitz/netbird-management-iac/issues/70)) ([7dbf7d3](https://github.com/cwbitz/netbird-management-iac/commit/7dbf7d3faad80ad94f9063b84f8f7bf60a2d6e48))
* **monitoring:** bind CrowdSec LAPI and Alloy to the overlay ([#66](https://github.com/cwbitz/netbird-management-iac/issues/66)) ([76d83e2](https://github.com/cwbitz/netbird-management-iac/commit/76d83e2518f7d04149151bc8e55aa3f6642e1cb9))
* **tenant:** validate desired state before API calls and reject unknown knobs ([#69](https://github.com/cwbitz/netbird-management-iac/issues/69)) ([465e7f8](https://github.com/cwbitz/netbird-management-iac/commit/465e7f8242b05d9ab9b9af19e1e7f321b5a3294a))

## [4.0.3](https://github.com/cwbitz/netbird-management-iac/compare/v4.0.2...v4.0.3) (2026-12-18)


### Bug Fixes

* **ci:** treat pre-1.0 minor bumps as potentially breaking ([#63](https://github.com/cwbitz/netbird-management-iac/issues/63)) ([cb3ad3d](https://github.com/cwbitz/netbird-management-iac/commit/cb3ad3dbafce017922686d62b95582d686b87293))

## [4.0.2](https://github.com/cwbitz/netbird-management-iac/compare/v4.0.1...v4.0.2) (2026-12-09)


### Bug Fixes

* **scripts:** resolve the ansible interpreter from either ansible binary ([#61](https://github.com/cwbitz/netbird-management-iac/issues/61)) ([ad66876](https://github.com/cwbitz/netbird-management-iac/commit/ad6687670d6dd43e4e34c6000f5ce0e6898313e4))

## [4.0.1](https://github.com/cwbitz/netbird-management-iac/compare/v4.0.0...v4.0.1) (2026-12-09)


### Bug Fixes

* **vault:** read vaults through the Ansible vault API ([#58](https://github.com/cwbitz/netbird-management-iac/issues/58)) ([173ef13](https://github.com/cwbitz/netbird-management-iac/commit/173ef131b3be169e1989224548f8740d70eba5a5))

## [4.0.0](https://github.com/cwbitz/netbird-management-iac/compare/v3.0.0...v4.0.0) (2026-11-21)


### ⚠ BREAKING CHANGES

* **inventory:** group SSH keys and mirrors into nested knobs ([#51](https://github.com/cwbitz/netbird-management-iac/issues/51))

### Features

* **bootstrap:** replace every distro APT source with the mirror ([#54](https://github.com/cwbitz/netbird-management-iac/issues/54)) ([2b34b6a](https://github.com/cwbitz/netbird-management-iac/commit/2b34b6a0fed536c26d9229a6f82352dcf52d2eb5))
* **make:** skip test hosts unless HOST is given ([#56](https://github.com/cwbitz/netbird-management-iac/issues/56)) ([40a859b](https://github.com/cwbitz/netbird-management-iac/commit/40a859be934f8733368c3880a46ac24f8a4b0432))
* **monitoring:** verify the Alloy push and add a local ack receiver ([#55](https://github.com/cwbitz/netbird-management-iac/issues/55)) ([6174a42](https://github.com/cwbitz/netbird-management-iac/commit/6174a42e30570c7029b5b84f2ccc7da76bc484d3))


### Bug Fixes

* **helpers:** wait up to 900s for a busy APT lock ([#53](https://github.com/cwbitz/netbird-management-iac/issues/53)) ([2fa898f](https://github.com/cwbitz/netbird-management-iac/commit/2fa898f860fa0d98b464652a65bfb6023788e651))


### Code Refactoring

* **inventory:** group SSH keys and mirrors into nested knobs ([#51](https://github.com/cwbitz/netbird-management-iac/issues/51)) ([5e8ad8a](https://github.com/cwbitz/netbird-management-iac/commit/5e8ad8aa709e1e73ca239aaf293628803ccfd7ed))

## [3.0.0](https://github.com/cwbitz/netbird-management-iac/compare/v2.4.1...v3.0.0) (2026-11-20)


### ⚠ BREAKING CHANGES

* **make:** `make host-init`, `make host-bootstrap`, `make hostkey-init`, `make vault-edit` and `make vault-view` are renamed or folded into `prep`, `deploy`, `hostkeys`, `edit` and `view`.
* **tenant:** the tenant group is `rhost` (was `endpoint`) and the setup key/vault key are `rhost_setup_key`/`vault_rhost_setup_key`. Rename them in the gitignored tenant file and vault before the next apply.
* **backup:** `make backup` and `make restore` and their playbooks are removed; a full restore now starts from an external snapshot plus the same `vault.yml`.

### Features

* **backup:** drop the volume backup and restore playbooks ([#40](https://github.com/cwbitz/netbird-management-iac/issues/40)) ([3ebe596](https://github.com/cwbitz/netbird-management-iac/commit/3ebe596f17b0b667d4c4569bae5726dcd10310cf))
* **make:** default prep HOST to the single inventory host ([#50](https://github.com/cwbitz/netbird-management-iac/issues/50)) ([ddab5d8](https://github.com/cwbitz/netbird-management-iac/commit/ddab5d8719e17129440cebfc6d09f9f33f8f6f2a))
* **ssh-agent:** expire loaded identities and gate the permission fallback ([#45](https://github.com/cwbitz/netbird-management-iac/issues/45)) ([402963b](https://github.com/cwbitz/netbird-management-iac/commit/402963b0e5a4fb4be778e8c6bd811a12da76659e))


### Bug Fixes

* **agent:** restart a needs-login container and verify overlay DNS ([#43](https://github.com/cwbitz/netbird-management-iac/issues/43)) ([19d3f1f](https://github.com/cwbitz/netbird-management-iac/commit/19d3f1f25d3597da12e3083e49deb3b20561e9ca))
* **helpers:** wait for a busy apt lock instead of failing ([#44](https://github.com/cwbitz/netbird-management-iac/issues/44)) ([f60b1a0](https://github.com/cwbitz/netbird-management-iac/commit/f60b1a0c17f839c49435161bb2244605be48dec3))


### Code Refactoring

* **make:** align the command surface with proxmox-iac ([#46](https://github.com/cwbitz/netbird-management-iac/issues/46)) ([334b0ff](https://github.com/cwbitz/netbird-management-iac/commit/334b0fff0defd615286db748ea8f71ec650b5760))
* **tenant:** rename the endpoint group and setup key to rhost ([#42](https://github.com/cwbitz/netbird-management-iac/issues/42)) ([88ecc57](https://github.com/cwbitz/netbird-management-iac/commit/88ecc573c11f92f5a9bfafcf614e53f4aeb08db4))

## [2.4.1](https://github.com/cwbitz/netbird-management-iac/compare/v2.4.0...v2.4.1) (2026-11-18)


### Bug Fixes

* **docs:** align the runbook firewall and sshd examples with the cascaded knobs ([#38](https://github.com/cwbitz/netbird-management-iac/issues/38)) ([c7953b6](https://github.com/cwbitz/netbird-management-iac/commit/c7953b635b56a67b479b41cb0927773948171adf))

## [2.4.0](https://github.com/cwbitz/netbird-management-iac/compare/v2.3.1...v2.4.0) (2026-11-18)


### Features

* **make:** prune host-returned vault secrets on REBUILD=1 ([#32](https://github.com/cwbitz/netbird-management-iac/issues/32)) ([50edc8d](https://github.com/cwbitz/netbird-management-iac/commit/50edc8dd323124e2de5b945817d3f07734b0387a))

## [2.3.1](https://github.com/cwbitz/netbird-management-iac/compare/v2.3.0...v2.3.1) (2026-11-16)


### Bug Fixes

* **management:** load the tenant state for the first-owner bootstrap ([#28](https://github.com/cwbitz/netbird-management-iac/issues/28)) ([3243bcb](https://github.com/cwbitz/netbird-management-iac/commit/3243bcb1518f6bc3b6578c3575f2657a2fc32538))

## [2.3.0](https://github.com/cwbitz/netbird-management-iac/compare/v2.2.6...v2.3.0) (2026-11-16)


### Features

* **make:** add a rebuilt-host reset switch ([#26](https://github.com/cwbitz/netbird-management-iac/issues/26)) ([deeb0e0](https://github.com/cwbitz/netbird-management-iac/commit/deeb0e057f9b9bb6fb7846d24f3d9a108af7760b))

## [2.2.6](https://github.com/cwbitz/netbird-management-iac/compare/v2.2.5...v2.2.6) (2026-11-16)


### Bug Fixes

* **tenant:** keep the knob validation play offline ([#24](https://github.com/cwbitz/netbird-management-iac/issues/24)) ([ac59745](https://github.com/cwbitz/netbird-management-iac/commit/ac59745b44713ba728d6cbb71208fa9201161e11))

## [2.2.5](https://github.com/cwbitz/netbird-management-iac/compare/v2.2.4...v2.2.5) (2026-11-16)


### Bug Fixes

* **monitoring:** skip the pre-upgrade backups on a fresh host ([#20](https://github.com/cwbitz/netbird-management-iac/issues/20)) ([ad87431](https://github.com/cwbitz/netbird-management-iac/commit/ad874313ba6ef46e551b01201d3b137681a8f436))

## [2.2.4](https://github.com/cwbitz/netbird-management-iac/compare/v2.2.3...v2.2.4) (2026-11-16)


### Bug Fixes

* **ssh:** detect a dead connection instead of hanging on it ([#18](https://github.com/cwbitz/netbird-management-iac/issues/18)) ([5c3b4f9](https://github.com/cwbitz/netbird-management-iac/commit/5c3b4f9364631721c6dec3bc249ba19e8fc97858))

## [2.2.3](https://github.com/cwbitz/netbird-management-iac/compare/v2.2.2...v2.2.3) (2026-11-16)


### Bug Fixes

* **ci:** reject vault backups as tracked credential files ([#15](https://github.com/cwbitz/netbird-management-iac/issues/15)) ([a982117](https://github.com/cwbitz/netbird-management-iac/commit/a982117ab75af40a37e246a80b65ed664c31919f))

## [2.2.2](https://github.com/cwbitz/netbird-management-iac/compare/v2.2.1...v2.2.2) (2026-11-12)


### Bug Fixes

* **ci:** stream the SSH runner output instead of buffering it ([#13](https://github.com/cwbitz/netbird-management-iac/issues/13)) ([b78e53a](https://github.com/cwbitz/netbird-management-iac/commit/b78e53a485348ddcc868433b25b8fb345febae6a))

## [2.2.1](https://github.com/cwbitz/netbird-management-iac/compare/v2.2.0...v2.2.1) (2026-11-12)


### Bug Fixes

* **vault:** refuse a vault edit that would drop newly written secrets ([#11](https://github.com/cwbitz/netbird-management-iac/issues/11)) ([2ac6e39](https://github.com/cwbitz/netbird-management-iac/commit/2ac6e39e560d07ef76d6f55c4e10c794a986b006))

## [2.2.0](https://github.com/cwbitz/netbird-management-iac/compare/v2.1.0...v2.2.0) (2026-10-28)


### Features

* **monitoring:** make the Alloy scrape interval configurable ([#8](https://github.com/cwbitz/netbird-management-iac/issues/8)) ([4360faa](https://github.com/cwbitz/netbird-management-iac/commit/4360faa72a06ad3a3d28a2c2bb7aebfb3afb97a9))

## [2.1.0](https://github.com/cwbitz/netbird-management-iac/compare/v2.0.0...v2.1.0) (2026-10-27)


### Features

* **monitoring:** add blocklist importer, metric push and web UI machine account ([#6](https://github.com/cwbitz/netbird-management-iac/issues/6)) ([8637be3](https://github.com/cwbitz/netbird-management-iac/commit/8637be3a4c2489f345ce0ec49f0d89259b2e6f90))

## [2.0.0](https://github.com/cwbitz/netbird-management-iac/compare/v1.0.0...v2.0.0) (2026-10-23)


### ⚠ BREAKING CHANGES

* **monitoring:** rename the raw journal matches and default components off
* **connection:** consolidate the managed-host wiring on the iac account
* **ssh:** host_vars must set host_admin_username and the host_<id>_ssh_* paths in main.yml; the old vault_* keys are no longer read.
* **bootstrap:** bootstrap_password and bootstrap_sudo_nopasswd are no longer read; set vault_host_ansible_password instead.
* **firewall:** firewall_ssh_port, firewall_public_tcp_ports and firewall_public_udp_ports are role constants; host_vars overrides are ignored (an -e extra var still wins).
* **monitoring:** host_vars must use the new names; the old keys are no longer read.
* **agent:** netbird_dns_manage is no longer read; remove it from host_vars.
* **management:** an existing override of admin_service_user_access_token_expire_in is ignored; operators must rename it to admin_service_user_access_token_expire_days.
* **monitoring:** the host_monitoring_* variables are renamed and the overlay/CrowdSec toggles are removed; enabling monitoring now always joins the host to the overlay and requires a setup key.
* **management:** the external Docker volume holding Traefik's ACME certificates is renamed, so an existing deployment creates a fresh empty volume and re-issues certificates on the next deploy.
* **vault:** existing hosts must merge vault_managed.yml into vault.yml before the next deploy.
* **vault:** SSH identity vault variables were renamed to the `vault_host_*` scheme, so existing `vault.yml` files must move the old `vault_root_*` / `vault_ansible_*` / `vault_admin_*` keys to their new names, and

### Features

* **agent:** run the NetBird agent as a standalone role ([800d7c5](https://github.com/cwbitz/netbird-management-iac/commit/800d7c5e880bc9127a646c42c7d85536987b950c))
* **audit:** cross-check the example knobs against the schema ([a400fef](https://github.com/cwbitz/netbird-management-iac/commit/a400feffe8f8d2ee264769a9931ac91e2c7cbdd2))
* **bootstrap:** add the host timezone knob ([226853d](https://github.com/cwbitz/netbird-management-iac/commit/226853d92b47bc8e60772044c527a528cea8d908))
* **bootstrap:** bootstrap one named host explicitly ([49c5aee](https://github.com/cwbitz/netbird-management-iac/commit/49c5aee4c9723f708abafb69979fa6db92f98b05))
* **host-init:** scaffold comment-free host vars and register the host ([62dd749](https://github.com/cwbitz/netbird-management-iac/commit/62dd74915bf7d378672610013c9b4893ee11a7d7))
* **host-security:** add opt-in firewall and SSH hardening roles ([ba32e38](https://github.com/cwbitz/netbird-management-iac/commit/ba32e386f002ac632ce4af4576abb461f4e7514f))
* **lint:** reject real identifiers in tracked files ([fe8faac](https://github.com/cwbitz/netbird-management-iac/commit/fe8faac655f5003924e82ea3a51d93b48b82a41f))
* **make:** converge monitoring in the one-shot deploy ([de0d4df](https://github.com/cwbitz/netbird-management-iac/commit/de0d4dfcd304a25d9cfb05fdef4c69b21ca570d0))
* **make:** optionally refresh SSH host keys before connecting ([06b4894](https://github.com/cwbitz/netbird-management-iac/commit/06b489455ac6d24ae3e3de697ba79d3a82fcbeed))
* **monitoring:** add opt-in host monitoring and host security ([745ad18](https://github.com/cwbitz/netbird-management-iac/commit/745ad189bbe0fc7e16fd0e7e4e9fd39e1bb3759c))
* **monitoring:** converge disabled components off ([c0e17a7](https://github.com/cwbitz/netbird-management-iac/commit/c0e17a7fd3256fc944e729bbbdcb03f47ab84e12))
* **monitoring:** rework the host monitoring role ([ba8c0ae](https://github.com/cwbitz/netbird-management-iac/commit/ba8c0ae3ad08d67287cf0c876e7cad9444e86c93))
* **monitoring:** ship journal presets to Loki and bind exporters to the overlay ([98cf2e7](https://github.com/cwbitz/netbird-management-iac/commit/98cf2e7480665d9325684386e2e436a847a56afb))
* **server:** gate the deploy on the server log, not on TLS retries ([806b253](https://github.com/cwbitz/netbird-management-iac/commit/806b253bedaffe7358918c8e0b0d9fa872c9d976))
* **tenant:** retry the apply on transient network failures ([1bf09e4](https://github.com/cwbitz/netbird-management-iac/commit/1bf09e4956351b75dd3fa9da8cdbeebdebacce9d))
* **tenant:** validate the desired state before rendering ([15abaae](https://github.com/cwbitz/netbird-management-iac/commit/15abaaeadf9020be5f66ad6b4478b1bb80336e62))
* **tooling:** audit the host example and normalise vault key order ([4b5190d](https://github.com/cwbitz/netbird-management-iac/commit/4b5190dae2f7e4db624d10acb4a88773520715a9))
* **validate:** gate the deploy on an operator knob schema ([9f8180a](https://github.com/cwbitz/netbird-management-iac/commit/9f8180a3c2b799dc52311d82b247879ab0d0e8b2))
* **vault-edit:** infer the host when the inventory holds a single host ([4dd9852](https://github.com/cwbitz/netbird-management-iac/commit/4dd9852a10f04b932a5ea56612e366c9c28f0032))


### Bug Fixes

* **backup:** keep the stack running across failed snapshot runs ([67a826d](https://github.com/cwbitz/netbird-management-iac/commit/67a826d47601e9c55e92b5810a87e8c590d0a20b))
* **bootstrap:** cap the SSH identity probe duration ([ca558de](https://github.com/cwbitz/netbird-management-iac/commit/ca558de78174c6fc53aa03c7b41c4a4ceaff848b))
* **bootstrap:** report the probe registration as a fact ([8d11fda](https://github.com/cwbitz/netbird-management-iac/commit/8d11fda2a5ee31ab6099f604ca8107bfa2431280))
* **bootstrap:** resolve the bootstrap target without a self-reference ([226a727](https://github.com/cwbitz/netbird-management-iac/commit/226a727fb779fe0e89f0811904899d7ea59b0077))
* **bootstrap:** verify password-sudo escalation ([15dc41e](https://github.com/cwbitz/netbird-management-iac/commit/15dc41e8fa2ad8a860b06d01207ad0f08df69b84))
* **bootstrap:** verify sudo escalation and install sudo before the grants ([034c28d](https://github.com/cwbitz/netbird-management-iac/commit/034c28d79921e7407d5c691d34639645cd6c8f7c))
* **compose:** pin the compose project names ([1772785](https://github.com/cwbitz/netbird-management-iac/commit/1772785996e5459659fb42a395c74cd1d08cdf69))
* **firewall:** only drop a legacy table that is loaded ([9e310d2](https://github.com/cwbitz/netbird-management-iac/commit/9e310d22cac25e0557e17f22a8b3ee761b1b1126))
* **helpers:** keep control-node tasks unprivileged under become ([863e796](https://github.com/cwbitz/netbird-management-iac/commit/863e7962b56e647e406ab53a59e50ea5d8320311))
* **helpers:** name store_secret in its validation error ([a90ffa4](https://github.com/cwbitz/netbird-management-iac/commit/a90ffa41f3ff029be4197cc89eb8ba651fb8f5e8))
* **hostkeys:** refresh known_hosts atomically and reject changed keys ([12c4b58](https://github.com/cwbitz/netbird-management-iac/commit/12c4b587c939aaf814e5808b1e425427409604a1))
* **make:** fail lint when a real host var is tracked ([7554fab](https://github.com/cwbitz/netbird-management-iac/commit/7554fab8ae0ace7459d8583a51ac2fdf955bfe06))
* **make:** keep validate-knobs a no-op without an inventory ([641c4f7](https://github.com/cwbitz/netbird-management-iac/commit/641c4f740dc5173c50c9999acc448e5c5b805a5d))
* **make:** strip blank lines from the scaffolded vault ([ba438f8](https://github.com/cwbitz/netbird-management-iac/commit/ba438f80d25169627ecfa6a2aff0c08aa20cda9c))
* **management:** default the stack directory ([a2aa286](https://github.com/cwbitz/netbird-management-iac/commit/a2aa2869ef3c1c7aec8a6c41bd25cd958aa7d22b))
* **monitoring:** warn instead of failing when the central Loki is unreachable ([449c468](https://github.com/cwbitz/netbird-management-iac/commit/449c468ab1f602a413006a4096cb577a27e1ce27))
* **playbooks:** stay unprivileged on the control node ([1f8cffa](https://github.com/cwbitz/netbird-management-iac/commit/1f8cffa63d05cd8f17e594b3e2c1ad89c86280c9))
* **preflight:** render the placeholder failure message ([d11ff15](https://github.com/cwbitz/netbird-management-iac/commit/d11ff15e347a36ae7306f9e9626456c47cd95425))
* **restore:** require the datastore key before touching data ([6343102](https://github.com/cwbitz/netbird-management-iac/commit/63431029d61ebfca687037f144294971f33b2b0b))
* **scripts:** default the inventory host helper to this project's group ([7e8936d](https://github.com/cwbitz/netbird-management-iac/commit/7e8936d541e190cb73702a59d64bf4bb58b6277d))
* **server:** converge an exposed-port change in one run ([2d915df](https://github.com/cwbitz/netbird-management-iac/commit/2d915df45c44186bc797c153e28b24216a082d23))
* **server:** publish the configured TLS port ([8cbc8dc](https://github.com/cwbitz/netbird-management-iac/commit/8cbc8dcd8128713a6b82453c8f74a500f1500ef8))
* **server:** shorten the TLS readiness wait and document the mirror knob ([8d3e5f4](https://github.com/cwbitz/netbird-management-iac/commit/8d3e5f45709d2bb6596dabcd2bf5e9e29131d5b5))
* **sshd:** run the key-only probe as the operator ([8e3b43e](https://github.com/cwbitz/netbird-management-iac/commit/8e3b43e303af8ef153e10e897389f6624e5a20d5))
* **tooling:** resolve the vault and cache paths from the project directory ([68ee2d0](https://github.com/cwbitz/netbird-management-iac/commit/68ee2d0bf143d901a0975a99926d961bb7a25bfa))


### Code Refactoring

* **agent:** always manage the host resolver ([8f60523](https://github.com/cwbitz/netbird-management-iac/commit/8f6052303d83ac2e2d63e3536626e6549e4045f9))
* **bootstrap:** drop the password and sudo passthrough knobs ([153a4f3](https://github.com/cwbitz/netbird-management-iac/commit/153a4f375403e15c5d7523a946096095827ef391))
* **connection:** consolidate the managed-host wiring on the iac account ([cedd10e](https://github.com/cwbitz/netbird-management-iac/commit/cedd10ea571694ae23516d05d245f7783a99c554))
* **firewall:** fix the port matrix in role constants ([2a14a4b](https://github.com/cwbitz/netbird-management-iac/commit/2a14a4beaa7ceb55c77b9afb692dec1f8f728999))
* **management:** encode the admin PAT lifetime unit in its name ([39feb6b](https://github.com/cwbitz/netbird-management-iac/commit/39feb6bc785df0e64ba143f516dd497bf72b4b61))
* **management:** rename netbird_server role to management ([cf24b34](https://github.com/cwbitz/netbird-management-iac/commit/cf24b3427b6df4b8ca2d13abbe5aaf9ec00a589c))
* **monitoring:** rename the Alloy journal knobs ([1399b6a](https://github.com/cwbitz/netbird-management-iac/commit/1399b6a1093fd2f5862f3ce9776be0d4cfab9b8e))
* **monitoring:** rename the raw journal matches and default components off ([9fd059a](https://github.com/cwbitz/netbird-management-iac/commit/9fd059a81d3d9e611a1159a9f117576466574aa9))
* **ssh:** keep the non-secret SSH identity settings in main.yml ([4562b40](https://github.com/cwbitz/netbird-management-iac/commit/4562b40effb5f635b0ef213646cce9f12853b6b0))
* **vault:** consolidate vault_managed.yml into a single vault.yml ([97571b8](https://github.com/cwbitz/netbird-management-iac/commit/97571b8ed8425256e31e216786b7883831a8d201))
* **vault:** unify identity variables and opt-in admin account ([5b6d753](https://github.com/cwbitz/netbird-management-iac/commit/5b6d75336e3bd210e52e00b1ac9d9cda1aff867f))

## 1.0.0 (2026-10-02)


### ⚠ BREAKING CHANGES

* **tenant:** fold apply-strict into apply via tenant_strict
* **secrets:** vault_managed.yml no longer holds control-generated keys. Run `make vault-migrate` once per existing host to move them into vault.yml.
* **make:** make targets were renamed/removed. Use install, lint, dry-run, deploy, print, ping, plan, apply, apply-strict, backup, restore.
* **tenant:** the committed netbird_config/ directory is removed; tenant resources must be declared as per-host variables and playbooks/tenant.yml no longer reads netbird_config/.
* **vars:** host_vars overrides must use the new names (host_ssh_*, domain_name, letsencrypt_email, owner_*, disable_geolite_update), and `-e tenant_commit=true` / `-e restore_from=...` replace the netbird_-prefixed extra vars.
* **netbird:** vault_pat is renamed to vault_admin_service_user_access_token (an empty/absent value on a fresh deploy is filled automatically), and the netbird_setup_pat_enabled / netbird_owner_create_pat variables are removed.
* **host-vars:** update any host_vars overrides to the new host_* names.
* **vault:** existing hosts must rename inventory/host_vars/<host>/vault_generated.yml to vault_managed.yml before the next deploy, otherwise the store/session encryption keys are regenerated and already-encrypted data becomes unrecoverable.

### Features

* **bootstrap:** authorize per-identity SSH public keys ([a2a75ef](https://github.com/cwbitz/netbird-iac/commit/a2a75ef755cf52176b28a6af67cc4f064548d2ee))
* **bootstrap:** provision a configured admin account ([15472a0](https://github.com/cwbitz/netbird-iac/commit/15472a016402d8b1702cfaf806b2f61963f3b391))
* **docker:** install Docker CE via the official get.docker.com script ([f87bc30](https://github.com/cwbitz/netbird-iac/commit/f87bc3029a383d1ffc5859fffd33ba5443a2f31b))
* **docker:** install Docker CE when it is missing ([88a6d07](https://github.com/cwbitz/netbird-iac/commit/88a6d073eaeee35db1599e155860d88c34e77172))
* **make:** apply the tenant state in deploy ([c8d699c](https://github.com/cwbitz/netbird-iac/commit/c8d699c4c4f3d8000e035f2db7ea091bd711eb2a))
* **make:** auto-install sshpass via check-deps ([5b2d764](https://github.com/cwbitz/netbird-iac/commit/5b2d764c55d1ae48a5b7eacdfcda970ea0267a7f))
* **make:** run host-bootstrap first in deploy and make tenant_strict strictly opt-in ([f503462](https://github.com/cwbitz/netbird-iac/commit/f503462f264620b511b81e28d19167b6101308b1))
* **netbird:** bootstrap the admin service-user access token ([1498ef9](https://github.com/cwbitz/netbird-iac/commit/1498ef9f17b9272700a7c1d6ec7bc40574cb33fb))
* **netbird:** generate the first-owner password ([4a834d4](https://github.com/cwbitz/netbird-iac/commit/4a834d46cc4f2375384628844b6597ff0cc98993))
* **tenant:** auto-converge routed networks on gateway enrollment ([0ccddbe](https://github.com/cwbitz/netbird-iac/commit/0ccddbe8a6a3b44d6deb91fdd2fd0e1f5482f5e9))
* **tenant:** persist newly created setup key secrets ([bde1b07](https://github.com/cwbitz/netbird-iac/commit/bde1b07cfb7bb79b3bb4bedf040bcbc6ec8f656e))


### Bug Fixes

* **bootstrap:** apply the probed SSH identity as play vars ([d8e4eb3](https://github.com/cwbitz/netbird-iac/commit/d8e4eb33248f6dfa4586bbd47ba483247a9badd9))
* **bootstrap:** avoid dynamic-only group and undefined-var lint warnings ([22bc3ed](https://github.com/cwbitz/netbird-iac/commit/22bc3ed0f0b3410935a164f9be8ba8b72a1d82c1))
* **example:** hardcode the root SSH user and drop vault_root_user ([71a9e6a](https://github.com/cwbitz/netbird-iac/commit/71a9e6a4ee6845a9ec620d4dfba64155c90666a9))
* **host-init:** scaffold an encrypted vault with safe permissions ([0ca5dc4](https://github.com/cwbitz/netbird-iac/commit/0ca5dc43c1b20326f6d6ca941e39c43d09457d61))
* **netbird:** make the check-mode dry-run work on a fresh host ([ff2f770](https://github.com/cwbitz/netbird-iac/commit/ff2f770680bf7b745c6c854869c8be5e75de2d76))
* **tenant:** drop the deprecated vault_pat fallback ([efe7561](https://github.com/cwbitz/netbird-iac/commit/efe75616c6cd17d6f7b337420855cab62afaccfa))
* **tenant:** resolve netbird_user auto_groups names to IDs ([6acb2d4](https://github.com/cwbitz/netbird-iac/commit/6acb2d4ce948fd6f6b3a23eb9744c5f2ac531985))


### Code Refactoring

* **host-vars:** rename netbird_* host knobs to host_* ([cf264d9](https://github.com/cwbitz/netbird-iac/commit/cf264d958b26f873fdd65ca8b6049730fdf56843))
* **make:** flatten and rename targets, drop ans-/netbird- prefixes ([84444f5](https://github.com/cwbitz/netbird-iac/commit/84444f5697ea0d53b8f184b4c6c9e7cf613b71e8))
* **secrets:** split vault.yml (control-authoritative) from vault_managed.yml (host-authoritative) ([42f8ef6](https://github.com/cwbitz/netbird-iac/commit/42f8ef68b52688b64c9a59c17ceef3c6cad24ee4))
* **tenant:** drive tenant config-as-code from per-host vars ([1b6f46c](https://github.com/cwbitz/netbird-iac/commit/1b6f46c34946200bfb9655b588a2e6f9bdb79073))
* **tenant:** fold apply-strict into apply via tenant_strict ([a7ffc1c](https://github.com/cwbitz/netbird-iac/commit/a7ffc1c64a82c059df4812f9112f492c4d17cbc6))
* **vars:** drop the netbird_ prefix from project-owned variables ([132b1c2](https://github.com/cwbitz/netbird-iac/commit/132b1c2916eb800e6fae192a9e465f66d56d298a))
* **vault:** rename vault_generated.yml to vault_managed.yml ([db8fba6](https://github.com/cwbitz/netbird-iac/commit/db8fba627ce66cc530462b3a9afc9155873dda78))
